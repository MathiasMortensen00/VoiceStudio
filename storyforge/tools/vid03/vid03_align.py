# ASR af endelig VO -> ordtider for manuskriptet (undertekster) + tider for shot-ankre
import json,re,difflib,numpy as np
from faster_whisper import WhisperModel
D='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid03'
R='/home/user/VoiceStudio/storyforge/VID03'
a=np.fromfile(D+'/build/vo48.f32',np.float32)
if a.ndim==1 and len(a)>0: a=a[::3].copy()
wm=WhisperModel("small.en",device="cpu",compute_type="int8")
segs,_=wm.transcribe(a,language='en',word_timestamps=True,beam_size=5)
H=[dict(w=w.word.strip(),s=w.start,e=w.end) for s in segs for w in s.words]
json.dump(H,open(D+'/build/asr.json','w'))
O=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen']
T=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety']
def words(n):
    if n<20: return [O[n]]
    if n<100: return [T[n//10]]+([O[n%10]] if n%10 else [])
    if n<1000: return [O[n//100],'hundred']+(words(n%100) if n%100 else [])
    return words(n//1000)+['thousand']+(words(n%1000) if n%1000 else [])
def norm_asr(tok):
    t=tok.lower().replace(',','')
    m=re.fullmatch(r'(\d+)(st|nd|rd|th)?[.,!?%]*',t)
    if m: return words(int(m.group(1)))
    t=re.sub(r'[^a-z0-9]','',t); return [t] if t else []
ch=json.load(open(D+'/vo/chunks.json'))
S=[]
for c in ch:
    for w in c['text'].split():
        k=re.sub(r'[^a-z0-9]','',w.lower())
        if k: S.append(dict(w=w,k=k,ch=c['i']))
B=[]
for h in H:
    for k in norm_asr(h['w']): B.append(dict(k=k,s=h['s'],e=h['e']))
sm=difflib.SequenceMatcher(None,[x['k'] for x in S],[x['k'] for x in B],autojunk=False)
for tg,i1,i2,j1,j2 in sm.get_opcodes():
    if tg=='equal':
        for q in range(i2-i1): S[i1+q]['s']=B[j1+q]['s']; S[i1+q]['e']=B[j1+q]['e']
    elif tg=='replace' and j2>j1:
        s0,e0=B[j1]['s'],B[j2-1]['e']; n=i2-i1
        for q in range(n): S[i1+q]['s']=s0+(e0-s0)*q/n; S[i1+q]['e']=s0+(e0-s0)*(q+1)/n
# interpolér huller
idx=[i for i,x in enumerate(S) if 's' in x]
for i,x in enumerate(S):
    if 's' not in x:
        p=max([j for j in idx if j<i],default=idx[0]); n=min([j for j in idx if j>i],default=idx[-1])
        x['s']=x['e']=S[p]['e'] if p<i else S[n]['s']
print('matched',len(idx),'/',len(S))
json.dump(S,open(D+'/build/words.json','w'))
# shot-ankre
SH=json.load(open(R+'/shots.json')); out=[]
for sh in SH:
    ak=[re.sub(r'[^a-z0-9]','',w.lower()) for w in sh['anchor'].split()]; ak=[k for k in ak if k]
    cand=[i for i,x in enumerate(S) if x['ch']==sh['ch'] and [y['k'] for y in S[i:i+len(ak)]]==ak]
    if not cand: print('MISS',sh['n'],sh['anchor']); continue
    out.append(dict(n=sh['n'],t=S[cand[0]]['s']))
out.sort(key=lambda x:x['t'])
bad=[(a['n'],b['n']) for a,b in zip(out,out[1:]) if b['n']<a['n']]
print('order issues',bad)
json.dump(out,open(D+'/build/shot_times.json','w'))
for x in out: print(x['n'],round(x['t'],1),end=' | ')
