import json, re, difflib, subprocess, numpy as np, wave
SR=48000
norm=lambda s: re.sub(r"[^a-z0-9]","",s.lower())
U=json.load(open('units.json')); AW=json.load(open('../audio_ai/transcript_fixed.json'))['words']
raw=subprocess.run(["ffmpeg","-v","error","-i","../audio_ai/ai.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
A=np.frombuffer(raw,np.float32)
ref=[];own=[]
for u in U:
    if u['kind']=='para':
        for x in u['text'].split(): ref.append(norm(x)); own.append(u['i'])
sm=difflib.SequenceMatcher(None,[norm(w['w']) for w in AW],ref,autojunk=False)
m={}
for a,b,n in sm.get_matching_blocks():
    for k in range(n): m[b+k]=a+k
span={}
for j,uid in enumerate(own):
    if j in m: span.setdefault(uid,[m[j],m[j]]); span[uid][1]=m[j]
paras=[u for u in U if u['kind']=='para']; out={}
for k,u in enumerate(paras):
    a,b=span[u['i']]
    s=max(0,AW[a]['s']-0.12); e=AW[b]['e']+0.30
    if k>0: pa,pb=span[paras[k-1]['i']]; s=max(s,(AW[pb]['e']+AW[a]['s'])/2)
    if k+1<len(paras): na,nb=span[paras[k+1]['i']]; e=min(e,(AW[b]['e']+AW[na]['s'])/2)
    seg=A[int(s*SR):int(e*SR)]
    ws=[dict(w=w['w'],s=w['s']-s,e=w['e']-s) for w in AW[a:b+1]]
    CAP=0.9
    for q in range(len(ws)-2,-1,-1):
        g=ws[q+1]['s']-ws[q]['e']
        if g>CAP:
            c0=int((ws[q]['e']+0.35)*SR); c1=int((ws[q+1]['s']-(CAP-0.35))*SR); xf=480
            seg=np.concatenate([seg[:c0+xf],seg[c1+xf:]]); 
            seg[c0:c0+xf]=seg[c0:c0+xf]  # stilhed, kort overgang er nok
            d=(c1-c0)/SR
            for w in ws[q+1:]: w['s']-=d; w['e']-=d
    with wave.open('clips_ai/u%03d.wav'%u['i'],'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(seg,-1,1)*32767).astype(np.int16).tobytes())
    out[str(u['i'])]=dict(words=[dict(w=w['w'],s=round(w['s'],3),e=round(w['e'],3)) for w in ws],dur=len(seg)/SR)
asr=json.load(open('asr.json'))
for u in U:
    if u['kind']=='head': out[str(u['i'])]=asr[str(u['i'])]
json.dump(out,open('asr_ai.json','w'))
missing=[u['i'] for u in paras if str(u['i']) not in out]
print('afsnit fra din optagelse:',len(paras),'mangler',missing)
