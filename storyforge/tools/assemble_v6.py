import json, subprocess, numpy as np, re, difflib
SR=48000
U=json.load(open('units.json')); A=json.load(open('asr_ai.json'))
norm=lambda s: re.sub(r"[^a-z0-9]","",s.lower())
def load(i):
    p='clips_ai/u%03d.wav'%i if __import__('os').path.exists('clips_ai/u%03d.wav'%i) else 'clips/u%03d.mp3'%i
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def trim(a):
    fr=int(SR*0.01); n=len(a)//fr
    e=np.array([np.sqrt(np.mean(a[k*fr:(k+1)*fr]**2)+1e-12) for k in range(n)])
    db=20*np.log10(e); on=np.where(db>-48)[0]
    s=max(0,on[0]-4)*fr; t=min(n,on[-1]+8)*fr
    return a[s:t], s/SR
short=lambda u: len(u['text'].split())<=4
def gap(prev,cur):
    if prev is None: return 0.6
    if cur['kind']=='head': return 2.0
    if prev['kind']=='head': return 1.7
    if prev['i'] in (11,12,13): return 0.65
    if short(cur) or short(prev): return 1.25
    if prev['i']==0: return 0.55
    return 0.8
out=[]; t=0.0; words=[]; meta=[]; prev=None
for u in U:
    a,off=trim(load(u['i'])); g=gap(prev,u)
    fr=a[np.abs(a)>0.02]; r=np.sqrt(np.mean(fr**2)) if len(fr) else 0.1; a=a*(0.12/r)
    out.append(np.zeros(int(g*SR),np.float32)); t+=g
    n=min(240,len(a)//4); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
    start=t; out.append(a); t+=len(a)/SR
    meta.append(dict(i=u['i'],kind=u['kind'],ch=u['ch'],s=round(start,3),e=round(t,3)))
    # ord: whisper-tider, manuskript-stavning
    W=A[str(u['i'])]['words']; ref=u['text'].split()
    hw=[norm(w['w']) for w in W]; rw=[norm(x) for x in ref]
    sm=difflib.SequenceMatcher(None,hw,rw,autojunk=False); res=[]
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal' or (op=='replace' and i2-i1==j2-j1):
            for k in range(i2-i1): res.append(dict(w=ref[j1+k],s=W[i1+k]['s'],e=W[i1+k]['e']))
        elif op in('replace','insert') and j2>j1:
            s0=W[i1]['s'] if i1<len(W) else W[-1]['e']; e0=W[i2-1]['e'] if i2>i1 else s0+0.2
            for k in range(j2-j1): res.append(dict(w=ref[j1+k],s=s0+(e0-s0)*k/(j2-j1),e=s0+(e0-s0)*(k+1)/(j2-j1)))
    for w in res: words.append(dict(w=w['w'],s=round(start+w['s']-off,3),e=round(start+w['e']-off,3),unit=u['i'],head=u['kind']=='head'))
    prev=u
out.append(np.zeros(int(3.0*SR),np.float32))
v=np.concatenate(out); v=v/np.max(np.abs(v))*0.89
import wave
with wave.open('narration_v6.wav','wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((v*32767).astype(np.int16).tobytes())
json.dump(words,open('words_v6.json','w')); json.dump(meta,open('units_timed_v6.json','w'))
print('længde',round(len(v)/SR,2),'ord',len(words))
for m in meta:
    if m['kind']=='head': print(f"{int(m['s']//60)}:{m['s']%60:05.2f} {m['ch']}")
