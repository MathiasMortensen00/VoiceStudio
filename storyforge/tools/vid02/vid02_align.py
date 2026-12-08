# ASR på endelig VO -> overfør tider til manuskriptets ord (til undertekster + billed-ankre)
import json,re,difflib,numpy as np
from faster_whisper import WhisperModel
D='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02'
a=np.fromfile(D+'/build/vo48.f32',np.float32)[::3].copy()
wm=WhisperModel("small.en",device="cpu",compute_type="int8")
segs,_=wm.transcribe(a,language='en',word_timestamps=True,beam_size=5)
H=[dict(w=w.word.strip(),s=w.start,e=w.end) for s in segs for w in s.words]
json.dump(H,open(D+'/build/asr_final.json','w'))
# manuskript-ord med linjenr
t=open('/home/user/VoiceStudio/storyforge/VID02/VID02_manuskript_v3.txt').read()
t=t.replace("Ten sounds mild","Ten degrees sounds mild")
S=[];L=[]
for ln in [l.strip() for l in t.splitlines() if l.strip()]:
    m=re.match(r'^\[(.+)\]$',ln)
    if m:
        if m.group(1)=='Cold open': continue
        ln=m.group(1).replace(':','.')+'.'; head=True
    else: head=False
    L.append(dict(text=ln,head=head))
    for w in ln.split(): S.append(dict(w=w,line=len(L)-1,head=head))
num={'0':'zero','1':'one','3':'three','5':'five','8':'eight','9':'nine','10':'ten','11':'eleven','12':'twelve','14':'fourteen','20':'twenty','21':'twentyone','22':'twentytwo','400':'fourhundred','640':'sixforty','2018':'2018','1962':'1962'}
def n(s):
    s=re.sub(r"[^a-z0-9]","",s.lower()); return num.get(s,s)
a_=[n(x['w']) for x in S]; b_=[n(x['w']) for x in H]
sm=difflib.SequenceMatcher(None,a_,b_,autojunk=False)
for tg,i1,i2,j1,j2 in sm.get_opcodes():
    if tg=='equal':
        for k in range(i2-i1): S[i1+k]['s']=H[j1+k]['s']; S[i1+k]['e']=H[j1+k]['e']
    elif j2>j1:
        s0,e0=H[j1]['s'],H[j2-1]['e']
        for k in range(i2-i1):
            S[i1+k]['s']=s0+(e0-s0)*k/(i2-i1); S[i1+k]['e']=s0+(e0-s0)*(k+1)/(i2-i1)
# fyld huller (interpolér)
for k,x in enumerate(S):
    if 's' not in x:
        p=next((S[j]['e'] for j in range(k-1,-1,-1) if 's' in S[j]),0)
        q=next((S[j]['s'] for j in range(k+1,len(S)) if 's' in S[j]),p+0.3)
        x['s']=p; x['e']=q
for i,l in enumerate(L):
    ws=[x for x in S if x['line']==i]; l['s']=ws[0]['s']; l['e']=ws[-1]['e']
json.dump(dict(words=S,lines=L),open(D+'/build/align.json','w'),indent=0)
print('ratio',round(sm.ratio(),3),'lines',len(L),'last',L[-1])
