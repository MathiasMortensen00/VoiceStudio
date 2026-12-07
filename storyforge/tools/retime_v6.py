import json, re, difflib, pandas as pd, numpy as np
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad'
norm=lambda s: re.sub(r"[^a-z0-9]","",s.lower())
OW=json.load(open(S+'/audio_ai/transcript_fixed_v2.json'))['words']
NW=json.load(open('words_v6.json')); meta=json.load(open('units_timed_v6.json'))
NB=[w for w in NW if not w['head']]
sm=difflib.SequenceMatcher(None,[norm(w['w']) for w in OW],[norm(w['w']) for w in NB],autojunk=False)
mp={}
for a,b,n in sm.get_matching_blocks():
    for k in range(n): mp[a+k]=b+k
print('matchede ord',len(mp),'af',len(OW))
oi=np.array(sorted(mp)); ni=np.array([mp[k] for k in oi])
def new_t(old_t):
    k=next((j for j,w in enumerate(OW) if w['s']>=old_t-0.15),len(OW)-1)
    if k in mp: j=mp[k]
    else: j=int(round(np.interp(k,oi,ni)))
    return NB[min(j,len(NB)-1)]['s']-0.12
tl=pd.read_csv(S+'/vid01/timeline_ai_v3.csv')
heads=[m for m in meta if m['kind']=='head']
CH={'The last plane':('THE LAST PLANE',''),'The station':('THE STATION',''),}
for h in heads:
    if h['ch'].startswith('Day'):
        a,b=h['ch'].split(':'); CH[h['ch']]=(a.upper(),b.strip().upper())
cards=tl[tl.fil.str.startswith('VID01_CARD')].reset_index(drop=True)
rows=[]; first_of={}
for _,r in tl.iterrows():
    if str(r.fil).startswith('VID01_CARD'): continue
    rows.append(dict(r, start=new_t(float(r.start))))
# kort
out=[]
for n,(h,(_,c)) in enumerate(zip(heads,cards.iterrows()),1):
    nxt=next(m for m in meta if m['s']>h['s'] and m['kind']=='para')
    cs,ce=h['s']-0.35,nxt['s']-0.05
    a,b=CH[h['ch']]
    out.append(dict(klip=0,billede=-n,fil=c.fil,start=round(cs,3),slut=round(ce,3),tekst=f'[{h["ch"]}]',next=c.next,A=a,B=b))
    # fjern billeder inden i kortet; kapitlets første billede starter ved kortets slut
    first=[r for r in rows if r['fil']==c.next and abs(r['start']-ce)<12]
    for r in rows:
        if cs-0.01<=r['start']<ce and r['fil']!=c.next: r['drop']=True
    if first: first[0]['start']=ce
    else: rows.append(dict(klip=0,billede=int(c.next[7:9]),fil=c.next,start=ce,slut=ce+1,tekst='(kapitelbillede)',next=None)); print('indsat',c.next)
rows=[r for r in rows if not r.get('drop')]
nt=pd.DataFrame(rows+out).sort_values(['start']).reset_index(drop=True)
for j in range(len(nt)-1): nt.loc[j,'slut']=nt.loc[j+1,'start']
nt.loc[len(nt)-1,'slut']=727.99
bad=nt[nt.slut-nt.start<0.4]
print('korte rækker:\n',bad[['fil','start','slut']])
nt.to_csv(S+'/vid01/timeline_ai_v6.csv',index=False)
print(len(nt),'rækker')
