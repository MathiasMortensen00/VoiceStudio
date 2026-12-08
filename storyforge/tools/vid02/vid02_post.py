# ASS (undertekster 3-5 ord, kapitelkort, dagtæller) + lydmiks (VO, musik pr. kapitel, SFX) + endelig mux m. 15s outro
import json,re,subprocess,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(__file__)); from vid02_shots import CARDS; from vid02_warp import W
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02'; B=S+'/build'; SR=48000
A=json.load(open(B+'/align.json')); WD=[w for w in A['words'] if not w['head']]
vo=np.fromfile(B+'/vo48.f32',np.float32); BODY=len(vo)/SR+0.8; OUT=15.0; END=BODY+OUT
def ts(t):
    t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
NUMW=set('one two three five six eight nine ten eleven twelve fourteen twenty-one twenty-two twenty 6:40 400 2018 1962 0'.split())
def isnum(w): x=re.sub(r"[^\w:-]","",w.lower()); return x in NUMW or bool(re.match(r'^\d',x)) or x.startswith('twenty') or x.startswith('fourteen')
# grupper
groups=[];cur=[]
for i,w in enumerate(WD):
    cur.append(w); end=re.search(r'[.?!,:;"]$',w['w']) or re.search(r'[.?!]"?$',w['w'])
    nxt=WD[i+1] if i+1<len(WD) else None
    gap=nxt and nxt['s']-w['e']>0.35
    if len(cur)>=5 or (end and len(cur)>=2) or (re.search(r'[.?!]"?$',w['w'])) or gap:
        groups.append(cur); cur=[]
if cur: groups.append(cur)
ev=[]
for k,g in enumerate(groups):
    s=g[0]['s']; e=g[-1]['e']+0.25
    if k+1<len(groups): e=min(e,groups[k+1][0]['s']-0.02)
    txt=' '.join(('{\\c&H0080FF&}'+w['w']+'{\\c&HFFFFFF&}') if isnum(w['w']) else w['w'] for w in g)
    ev.append(f"Dialogue: 1,{ts(s)},{ts(max(e,s+0.3))},Cap,,0,0,0,,{{\\fad(60,60)}}{txt}")
# kort
for t,l1,l2 in CARDS:
    ev.append(f"Dialogue: 0,{ts(t-0.1)},{ts(t+2.7)},Box,,0,0,0,,{{\\fad(250,450)\\an7\\pos(0,0)\\1c&H000000&\\1a&H60&\\p1}}m 0 0 l 1920 0 1920 1080 0 1080{{\\p0}}")
    ev.append(f"Dialogue: 2,{ts(t)},{ts(t+2.6)},Card,,0,0,0,,{{\\fad(250,450)\\an5\\pos(960,500)\\fscx112\\fscy112\\t(0,2600,\\fscx100\\fscy100)}}{l1}")
    ev.append(f"Dialogue: 2,{ts(t+0.25)},{ts(t+2.6)},Sub,,0,0,0,,{{\\fad(300,450)\\an5\\pos(960,620)}}{l2}")
# dagtæller (vises fra Day 0, skjules i outro). Twist: DAY 10 -> DAY 14 ved "Fourteen."
fourteen=next(w['s'] for w in WD if w['w'].startswith('"Fourteen'))
marks=[(c[0],c[1]) for c in CARDS]+[(fourteen,'DAY 14')]; marks.sort()
for (t,lab),nx in zip(marks,marks[1:]+[(BODY,None)]):
    col='\\c&H0080FF&' if (t==fourteen) else ''
    eff='\\fad(400,0)' if t!=fourteen else '\\fad(0,0)\\t(0,200,\\fscx130\\fscy130)\\t(200,600,\\fscx100\\fscy100)'
    ev.append(f"Dialogue: 3,{ts(t+2.6 if t!=fourteen else t)},{ts(nx[0]+(2.6 if nx[1] and nx[0]!=fourteen else 0))},Cnt,,0,0,0,,{{{eff}{col}}}{lab}")
hdr=f"""[Script Info]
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
open(B+'/subs.ass','w').write(hdr+'\n'.join(ev)+'\n'); print('ass',len(groups),'grupper')

# ---------- LYD
N=int(END*SR)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
M={k:dec(f'{S}/music/m{k}.mp3') for k in (1,5,3,4)}
M[2]=M.pop(5)
def dip(x,lo=350,hi=3500,db=-7):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); g=np.ones_like(f); m=(f>=lo)&(f<=hi); g[m]=10**(db/20); return np.fft.irfft(X*g,len(x)).astype(np.float32)
def agc(x,win=1.5,amt=0.6):
    e=np.sqrt(np.convolve(x**2,np.ones(int(win*SR))/int(win*SR),'same'))+1e-4; return (x/(e/np.median(e))**amt).astype(np.float32)
M[3]=agc(M[3])
for k in M: M[k]=dip(M[k])
for k in M: M[k]=M[k]/ (np.sqrt(np.mean(M[k]**2))+1e-9)*0.05   # ens RMS
def tile(x,n,xf=3.0):
    out=np.zeros(n,np.float32); p=0; L=len(x); f=int(xf*SR); r=np.linspace(0,1,f)
    while p<n:
        seg=x[:min(L,n-p)].copy()
        if p>0: seg[:min(f,len(seg))]*=r[:min(f,len(seg))]
        if len(seg)==L and p+L<n: seg[-f:]*=r[::-1]
        out[p:p+len(seg)]+=seg; p+=L-f
    return out
mus=np.zeros(N,np.float32)
PLAN=[(W(a),W(b) if b!=END else END,k) for a,b,k in [(0,97.0,1),(103.7,195.0,2),(198.5,226.3,2),(226.3,296.5,3),(302.5,452.4,3),(452.4,512.4,4),(512.4,518.0,3),(528.5,541.5,3),(541.5,END,4)]]
for a,b,k in PLAN:
    i,j=int(a*SR),min(int(b*SR),N); x=tile(M[k],j-i)
    fi=int(1.2*SR); fo=int(1.5*SR); x[:fi]*=np.linspace(0,1,fi); x[-fo:]*=np.linspace(1,0,fo)
    mus[i:j]+=x
fo=int(8*SR); mus[N-fo:]*=np.linspace(1,0,fo)
# SFX (syntetiske)
rng=np.random.default_rng(3); sfx=np.zeros(N,np.float32)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x)).astype(np.float32)
def put(t,x,g=1.0):
    i=int(t*SR); j=min(i+len(x),N); sfx[i:j]+=x[:j-i]*g
def whoosh(d=1.3):
    n=int(d*SR); x=rng.normal(0,1,n).astype(np.float32); env=np.sin(np.linspace(0,np.pi,n))**2
    out=np.zeros(n,np.float32); k=8
    for s in range(k):
        a,b=s*n//k,(s+1)*n//k; lo=200+1800*s/k; out[a:b]=bp(x,lo,lo*2.5)[a:b]
    return out*env*0.5
def scrape(d=0.9):
    n=int(d*SR); x=bp(rng.normal(0,1,n).astype(np.float32),1500,6000)
    g=(np.sin(np.linspace(0,np.pi*14,n))>0.2).astype(np.float32)*np.sin(np.linspace(0,np.pi,n))
    return x*g*0.35
def thump(d=0.35,f0=70):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f0*t*(1-0.4*t))*np.exp(-t*14)*0.9+bp(rng.normal(0,1,n).astype(np.float32),100,900)*np.exp(-t*40)*0.3).astype(np.float32)
def hit(d=2.5):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*42*t)*np.exp(-t*1.6)*0.8+bp(rng.normal(0,1,n).astype(np.float32),30,200)*np.exp(-t*3)*0.5).astype(np.float32)
def click():
    n=int(0.05*SR); return (bp(rng.normal(0,1,n).astype(np.float32),2000,8000)*np.exp(-np.arange(n)/SR*120)*0.5).astype(np.float32)
for t,_,_ in CARDS: put(t-0.35,whoosh(),0.9)
for t in (158.5,298.0,351.0,408.5,521.3,583.4): put(W(t),scrape(),0.8)
kn=[w['s'] for w in WD if w['w'].startswith('Knock')]
for t in kn: put(t-0.05,thump(),1.0)
hitw=[w['s'] for w in WD if w['w'] in('Three','times.')]
for t in (432.8,433.3,433.8): put(W(t),thump(f0=90),0.8)
for t in (W(99.2),W(197.0),W(298.2),fourteen,W(521.3),W(583.1)): put(t-0.05,hit(),0.7)
for t in (139.6,193.4,296.9,402.7): put(W(t),click(),0.8)
rum=bp(rng.normal(0,1,int(6*SR)).astype(np.float32),25,160); rum*=np.minimum(1,np.linspace(0,6,len(rum)))*np.linspace(1,0,len(rum))**0.5; put(0,rum*1.2)
# VO
v=np.zeros(N,np.float32); v[:len(vo)]=vo
v*=0.25/np.percentile(np.abs(vo[np.abs(vo)>0.01]),99)
# ducking af musik under stemme
env=np.convolve(np.abs(v),np.ones(int(0.05*SR))/int(0.05*SR),'same'); duck=np.where(env>0.01,0.38,1.0).astype(np.float32)
duck=np.convolve(duck,np.ones(int(0.4*SR))/int(0.4*SR),'same').astype(np.float32)
mix=v+mus*duck*0.9+sfx*0.6
mix=np.tanh(mix*1.1)/1.1*0.95
st=np.repeat(mix[:,None],2,1).astype(np.float32); st.tofile(B+'/mix.f32')
print('audio done',END)
open(B+'/end.txt','w').write(str(BODY))
