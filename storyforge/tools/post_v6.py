import json,re
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid01/render_v5'
R='/home/user/VoiceStudio/storyforge/VID01'
w=[x for x in json.load(open('/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vo3/words_v6.json')) if not x['head']]
import pandas as pd
T=pd.read_csv('/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid01/timeline_ai_v6.csv')
ch=[(r.tekst,r.start) for _,r in T[T.fil.str.contains('CARD')].iterrows()]
def ts(t): h,r=divmod(t,3600); m,s=divmod(r,60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s%1)*1000))%1000:03d}"
g=[];cur=[]
for k,x in enumerate(w):
    if cur and len(' '.join(y['w'] for y in cur+[x]))>50: g.append(cur);cur=[]
    cur.append(x); gap=w[k+1]['s']-x['e'] if k+1<len(w) else 9
    if x['w'][-1:] in '.!?' or gap>0.5: g.append(cur);cur=[]
if cur:g.append(cur)
out=[]
for i,c in enumerate(g):
    e=min(c[-1]['e']+0.3,g[i+1][0]['s']-0.02 if i+1<len(g) else 1e9)
    out.append(f"{i+1}\n{ts(c[0]['s'])} --> {ts(e)}\n{' '.join(y['w'] for y in c)}\n")
open(R+'/VID01_english_AI.srt','w').write('\n'.join(out))
mm=lambda t: f"{int(t//60)}:{int(t%60):02d}"
lines=["0:00 Cold open"]
for txt,t in ch:
    lines.append(f"{mm(t)} "+txt.strip('[]'))
print('\n'.join(lines))
open('/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vo3/chapters.txt','w').write('\n'.join(lines))
