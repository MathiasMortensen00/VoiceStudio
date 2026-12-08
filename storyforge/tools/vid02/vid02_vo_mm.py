# VO v2 (MiniMax): splice pickups, normalisér pauser (komma 0.20, punktum 0.33), sæt reveal-pauser, saml bidder, crisp
import json,subprocess,numpy as np,re,os
from faster_whisper import WhisperModel
D='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02'; V=D+'/vo_mm'
SR=48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
wm=WhisperModel("small.en",device="cpu",compute_type="int8")
def words(a):
    segs,_=wm.transcribe(a[::3],language='en',word_timestamps=True,condition_on_previous_text=False,beam_size=5)
    return [dict(w=w.word.strip(),s=w.start,e=w.end) for s in segs for w in s.words]
NUM={'0':'zero','1':'one','3':'three','5':'five','8':'eight','10':'ten','11':'eleven','12':'twelve','14':'fourteen','21':'twentyone','22':'twentytwo'}
def norm(s): s=re.sub(r"[^a-z0-9]","",s.lower()); return NUM.get(s,s)
def toks(p): return [y for y in (norm(x) for x in p.replace('-',' ').split()) if y]
def find(W,phrase):
    p=toks(phrase); B=[norm(x['w']) for x in W]
    for i in range(len(W)-len(p)+1):
        if B[i:i+len(p)]==p: return i,i+len(p)-1
    # tal kan være slået sammen ("twenty one" -> "21")
    pj=''.join(p)
    for i in range(len(W)):
        acc=''
        for j in range(i,min(i+6,len(W))):
            acc+=B[j]
            if acc==pj: return i,j
            if not pj.startswith(acc): break
    raise Exception('nf '+phrase)
def fade(a,n=240):
    a=a.copy(); n=min(n,len(a)//2); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n); return a
def trim(a,th=0.01):
    i=np.where(np.abs(a)>th)[0]; return a[max(0,i[0]-int(.03*SR)):i[-1]+int(.12*SR)]
SPL={4:('In the morning','you decide','k1'),8:("Lily's party",'Neither do you','k2')}
# mål-pause EFTER frasen (sek)
PAU={0:[('broken ankle',0.45),('covered in marks',0.42)],
 1:[('Six forty',0.6)],2:[('You count them',0.9),('Twenty one',1.0)],
 3:[('Callout time',0.6),("It can't",0.0)],4:[('Day one',0.6),('Short Slow',0.5)],
 5:[('Count again',0.6),('remember making three',0.5),('There are five',0.9)],
 6:[('The other light',0.6),('Then you see it',0.7)],7:[('new line on the wall',0.7)],
 8:[('The last piece',0.6),('The wall says eleven',0.6),('stone in your hand',0.6)],
 9:[('Every extra line was you',0.6),('Your head was',0.9)],
 10:[('Knock',0.6),('Then you hear it',0.5),('Not your heart',0.3)],
 11:[('shakes his head',0.5),('count your lines',0.6)],
 12:[('The last mark',0.6),('skin of stone',0.6),('anymore',0.7),('twenty two',1.1)],
 13:[('about the wall',0.8)]}
env_thr=0.015
chunks=json.load(open(V+'/chunks.json')); out=[]
for c in chunks:
    i=c['i']; a=load(V+'/c%02d.mp3'%i); W=words(a)
    if i in SPL:
        s0,s1,p=SPL[i]; j0,_=find(W,s0); _,j1=find(W,s1)
        t0=(W[j0-1]['e']+W[j0]['s'])/2 if j0>0 else 0; t1=(W[j1]['e']+W[j1+1]['s'])/2 if j1+1<len(W) else len(a)/SR
        pk=trim(load(V+'/%s.mp3'%p))
        a=np.concatenate([fade(a[:int(t0*SR)]),np.zeros(int(.25*SR),np.float32),fade(pk),np.zeros(int(.3*SR),np.float32),fade(a[int(t1*SR):])]); W=words(a)
        print(i,'splice',p)
    tgt={}
    for ph,sec in PAU.get(i,[]):
        try: _,j=find(W,ph); tgt[j]=sec
        except Exception: print('MISS',i,ph)
    if i==11:
        for k,x in enumerate(W):
            if norm(x['w'])=='fourteen' and k+1<len(W): tgt.setdefault(k,0.7)
    env=np.convolve(np.abs(a),np.ones(480)/480,'same'); thr=env_thr*env.max()
    segs=[];pos=0
    for k in range(len(W)-1):
        g0,g1=int(W[k]['e']*SR),int(W[k+1]['s']*SR)
        if g1<=g0: continue
        while g0<g1 and env[g0]>thr: g0+=1
        while g1>g0 and env[g1-1]>thr: g1-=1
        cur=(g1-g0)/SR; w=W[k]['w']
        if k in tgt and tgt[k]>0: t=tgt[k]
        elif w.endswith((',',';',':')): t=0.20
        elif w[-1:] in '.?!"': t=0.33
        else: t=None
        if t is None or abs(cur-t)<0.03: continue
        mid=(g0+g1)//2
        segs.append(a[pos:mid])
        if cur>t: pos=mid+int((cur-t)*SR)
        else: segs.append(np.zeros(int((t-cur)*SR),np.float32)); pos=mid
    segs.append(a[pos:]); a=trim(np.concatenate(segs),0.005)
    out.append(a); print(i,round(len(a)/SR,1),flush=True)
heads={c['i'] for c in chunks if c['text'].startswith('Day ')}
final=[np.zeros(int(0.6*SR),np.float32)]; meta=[]
for k,a in enumerate(out):
    if k>0:
        g=1.8 if k in heads else 0.5
        if k==1: g=2.2
        final.append(np.zeros(int(g*SR),np.float32))
    meta.append(dict(i=k,t0=sum(len(x) for x in final)/SR)); final.append(a)
vo=np.concatenate(final); raw=D+'/build/vo_raw.f32'; vo.tofile(raw)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i',raw,D+'/build/vo_raw.wav'])
here=os.path.dirname(os.path.abspath(__file__))
subprocess.run(['bash',here+'/vid02_crisp.sh',D+'/build/vo_raw.wav',D+'/build/vo_crisp.wav'])
c=load(D+'/build/vo_crisp.wav'); c.tofile(D+'/build/vo48.f32')
json.dump(meta,open(D+'/build/vo_meta.json','w')); print('TOTAL',len(c)/SR)
