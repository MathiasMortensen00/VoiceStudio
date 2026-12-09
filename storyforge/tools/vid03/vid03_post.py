# VID-03: ASS (undertekster, kapitelkort, vandtæller) + SRT + lydmiks (VO, VID-02-musik, SFX)
import json,re,subprocess,numpy as np
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid03'; B=S+'/build'; SR=48000
M2='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02/music'
R='/home/user/VoiceStudio/storyforge/VID03'
WD=json.load(open(B+'/words.json'))
ch=json.load(open(S+'/vo/chunks.json'))
vo=np.fromfile(B+'/vo48.f32',np.float32); BODY=len(vo)/SR+0.8; OUT=15.0; END=BODY+OUT
def ts(t):
    t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
def srt(t):
    t=max(t,0); ms=int(round(t*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
NUM=set('one two three four five six seven eight nine ten eleven twelve fourteen sixteen nineteen twenty thirty forty fifty hundred thousand'.split())
def isnum(w): return re.sub(r"[^a-z]","",w.lower()) in NUM
def find(seq,chn=None,start=0):
    ks=[re.sub(r'[^a-z0-9]','',x.lower()) for x in seq.split()]
    for i in range(start,len(WD)):
        if (chn is None or WD[i]['ch']==chn) and [w['k'] for w in WD[i:i+len(ks)]]==ks: return WD[i]['s']
    raise SystemExit('ikke fundet: '+seq)
# --- undertekster (grupper på 2-5 ord)
groups=[];cur=[]
for i,w in enumerate(WD):
    cur.append(w); nxt=WD[i+1] if i+1<len(WD) else None
    hard=re.search(r'[.?!]"?$',w['w']); soft=re.search(r'[,:;"]$',w['w'])
    gap=nxt and nxt['s']-w['e']>0.35
    if len(cur)>=5 or hard or (soft and len(cur)>=2) or gap or (nxt and nxt['ch']!=w['ch']):
        groups.append(cur); cur=[]
if cur: groups.append(cur)
ev=[];sr=[]
for k,g in enumerate(groups):
    s=g[0]['s']; e=g[-1]['e']+0.25
    if k+1<len(groups): e=min(e,groups[k+1][0]['s']-0.02)
    e=max(e,s+0.3)
    txt=' '.join(('{\\c&H0080FF&}'+w['w']+'{\\c&HFFFFFF&}') if isnum(w['w']) else w['w'] for w in g)
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fad(60,60)}}{txt}")
    sr.append(f"{k+1}\n{srt(s)} --> {srt(e)}\n{' '.join(w['w'] for w in g)}\n")
open(R+'/VID03_english.srt','w').write('\n'.join(sr))
# --- kapitelkort
CARDS=[]
for c in ch[1:]:
    t=next(w['s'] for w in WD if w['ch']==c['i'])-1.3
    l1,l2=c['sec'].split(': ',1); CARDS.append((t,l1.upper(),l2))
for t,l1,l2 in CARDS:
    ev.append(f"Dialogue: 0,{ts(t-0.1)},{ts(t+2.7)},Box,,0,0,0,,{{\\fad(250,450)\\an7\\pos(0,0)\\1c&H000000&\\1a&H60&\\p1}}m 0 0 l 1920 0 1920 1080 0 1080{{\\p0}}")
    ev.append(f"Dialogue: 2,{ts(t)},{ts(t+2.6)},Card,,0,0,0,,{{\\fad(250,450)\\an5\\pos(960,500)\\fscx112\\fscy112\\t(0,2600,\\fscx100\\fscy100)}}{l1}")
    ev.append(f"Dialogue: 2,{ts(t+0.25)},{ts(t+2.6)},Sub,,0,0,0,,{{\\fad(300,450)\\an5\\pos(960,620)}}{l2}")
# --- vandtæller (øverst til venstre) fra Hour 1
CT={2:46,3:46,4:43,5:40,6:33,7:24,8:21,9:9,10:32,11:14}
marks=[(CARDS[i-1][0]+2.6,v,False) for i,v in CT.items()]
marks.append((find('thirty two gallons',9),32,True))
marks.sort()
for (t,v,flash),nx in zip(marks,marks[1:]+[(BODY,None,False)]):
    col='\\c&H0080FF&' if v<=14 else ''
    eff='\\fad(400,0)' if not flash else '\\t(0,200,\\fscx130\\fscy130)\\t(200,600,\\fscx100\\fscy100)'
    ev.append(f"Dialogue: 3,{ts(t)},{ts(nx[0])},Cnt,,0,0,0,,{{{eff}{col}}}WATER: {v} GAL")
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,6,3,2,140,140,105,1
Style: Card,Inter Display Black,170,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,4,0,5,0,0,0,1
Style: Sub,Inter Display Black,62,&H000080FF,&H000080FF,&H00000000,&H00000000,0,0,0,0,100,100,14,0,1,3,0,5,0,0,0,1
Style: Box,Inter Display Black,10,&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Cnt,Inter Display Black,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,4,0,1,3,1,7,60,0,48,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(B+'/subs.ass','w').write(hdr+'\n'.join(ev)+'\n'); print('ass',len(groups),'grupper',len(CARDS),'kort')
# ---------- LYD
N=int(END*SR)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
M={k:dec(f'{M2}/m{k}.mp3') for k in (1,5,3,4)}; M[2]=M.pop(5)
def dip(x,lo=350,hi=3500,db=-7):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); g=np.ones_like(f); m=(f>=lo)&(f<=hi); g[m]=10**(db/20); return np.fft.irfft(X*g,len(x)).astype(np.float32)
def agc(x,win=1.5,amt=0.6):
    e=np.sqrt(np.convolve(x**2,np.ones(int(win*SR))/int(win*SR),'same'))+1e-4; return (x/(e/np.median(e))**amt).astype(np.float32)
M[3]=agc(M[3])
for k in M: M[k]=dip(M[k]); M[k]=M[k]/(np.sqrt(np.mean(M[k]**2))+1e-9)*0.05
def tile(x,n,xf=3.0):
    out=np.zeros(n,np.float32); p=0; L=len(x); f=int(xf*SR); r=np.linspace(0,1,f)
    while p<n:
        seg=x[:min(L,n-p)].copy()
        if p>0: seg[:min(f,len(seg))]*=r[:min(f,len(seg))]
        if len(seg)==L and p+L<n: seg[-f:]*=r[::-1]
        out[p:p+len(seg)]+=seg; p+=L-f
    return out
ct=[0.0]+[c[0] for c in CARDS]+[END]   # kapitelgrænser
TR={0:1,1:2,2:2,3:2,4:3,5:3,6:3,7:3,8:3,9:4,10:4,11:1}
plan=[];a=0
for i in range(12):
    k=TR[i]; b=ct[i+1]
    if plan and plan[-1][2]==k: plan[-1]=(plan[-1][0],b,k)
    else: plan.append((ct[i],b,k))
mus=np.zeros(N,np.float32)
for a,b,k in plan:
    i,j=int(a*SR),min(int(b*SR),N); x=tile(M[k],j-i)
    fi=int(1.2*SR); fo=int(1.5*SR); x[:fi]*=np.linspace(0,1,fi); x[-fo:]*=np.linspace(1,0,fo); mus[i:j]+=x
fo=int(8*SR); mus[N-fo:]*=np.linspace(1,0,fo)
rng=np.random.default_rng(3); sfx=np.zeros(N,np.float32)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x)).astype(np.float32)
def put(t,x,g=1.0):
    i=int(t*SR); j=min(i+len(x),N); sfx[i:j]+=x[:j-i]*g
def whoosh(d=1.3):
    n=int(d*SR); x=rng.normal(0,1,n).astype(np.float32); env=np.sin(np.linspace(0,np.pi,n))**2; out=np.zeros(n,np.float32); k=8
    for s in range(k):
        a,b=s*n//k,(s+1)*n//k; lo=200+1800*s/k; out[a:b]=bp(x,lo,lo*2.5)[a:b]
    return out*env*0.5
def hit(d=2.5):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*42*t)*np.exp(-t*1.6)*0.8+bp(rng.normal(0,1,n).astype(np.float32),30,200)*np.exp(-t*3)*0.5).astype(np.float32)
def hum(d=3.0):
    n=int(d*SR); t=np.arange(n)/SR; e=np.minimum(1,t/0.4)*np.exp(-np.maximum(0,t-1.5)*2)
    return ((np.sin(2*np.pi*60*t)+0.5*np.sin(2*np.pi*120*t)+0.25*np.sin(2*np.pi*180*t))*0.25*e).astype(np.float32)
for t,_,_ in CARDS: put(t-0.35,whoosh(),0.9)
for seq,c in [('Nobody lives there',6),('Except one',11),('Then off',11)]:
    try: put(find(seq,c)-0.05,hit(),0.7)
    except SystemExit as e: print(e)
put(find('A hum',11)-0.1,hum(),1.0)
v=np.zeros(N,np.float32); v[:len(vo)]=vo; v*=0.25/np.percentile(np.abs(vo[np.abs(vo)>0.01]),99)
env=np.convolve(np.abs(v),np.ones(int(0.05*SR))/int(0.05*SR),'same'); duck=np.where(env>0.01,0.38,1.0).astype(np.float32)
duck=np.convolve(duck,np.ones(int(0.4*SR))/int(0.4*SR),'same').astype(np.float32)
mix=v+mus*duck*0.9+sfx*0.6; mix=np.tanh(mix*1.1)/1.1*0.95
np.repeat(mix[:,None],2,1).astype(np.float32).tofile(B+'/mix.f32')
open(B+'/end.txt','w').write(f"{BODY:.3f}"); print('mix ok',round(END,1))
