# Byg endelig VO: splice rettede linjer, indsæt pauser ved afsløringer, saml bidder
import json,subprocess,numpy as np,re
from faster_whisper import WhisperModel
D='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02'
SR=48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
wm=WhisperModel("small.en",device="cpu",compute_type="int8")
def words(a):
    a16=a[::3]
    segs,_=wm.transcribe(a16,language='en',word_timestamps=True,condition_on_previous_text=False,beam_size=5)
    return [dict(w=w.word.strip(),s=w.start,e=w.end) for s in segs for w in s.words]
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
def find(W,phrase,start=0):
    p=[norm(x) for x in phrase.split()]; p=[x for x in p if x]
    for i in range(start,len(W)-len(p)+1):
        if all(norm(W[i+k]['w'])==p[k] for k in range(len(p))): return i,i+len(p)-1
    raise Exception('nf '+phrase)
def gap_after(W,j):  # cut mellem ord j og j+1
    return (W[j]['e']+W[j+1]['s'])/2 if j+1<len(W) else W[j]['e']
def trim(a,th=0.01):
    i=np.where(np.abs(a)>th)[0]; return a[max(0,i[0]-int(.03*SR)):i[-1]+int(.12*SR)]
def fade(a,n=240):
    a=a.copy(); n=min(n,len(a)//2); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n); return a
# (chunk, startfrase, slutfrase, pickup)
SPL={6:('ten degrees down','clothes are wet','p23'),9:('Whoever made them','stopped counting','p22'),10:('The battery dies','of a','p24')}
# pauser: (chunk, frase der slutter før pausen, sek)
PAU={2:[('You count them',0.9),('Then they stop',0.0)],4:[('Short Slow',0.5)],
 5:[('remember making 3',0.5),('There are 5',0.9)],6:[('Then you see it',0.7)],
 7:[('new line on the wall',0.7)],8:[('stone in your hand',0.6)],9:[('Your head was',0.9)],
 10:[('Then you hear it',0.5),('Not your heart',0.3)],
 11:[('shakes his head',0.5),('count your lines',0.6)],
 12:[('skin of stone',0.6),('anymore',0.7),('There are',0.0)],
 13:[('the wall',0.8),('you wake up at',0.0)]}
chunks=json.load(open(D+'/vo/chunks.json')); out=[]; meta=[]
for c in chunks:
    i=c['i']; a=load(D+'/vo/c%02d.mp3'%i); W=words(a)
    if i in SPL:
        s0,s1,p=SPL[i]; j0,_=find(W,s0); _,j1=find(W,s1)
        if i==6: j0-=1  # "It's"
        if i==10: j1+=1 # "count."
        t0=(W[j0-1]['e']+W[j0]['s'])/2 if j0>0 else 0; t1=gap_after(W,j1)
        pk=trim(load(D+'/vo/%s.mp3'%p)); print(i,'splice',W[j0]['w'],'..',W[j1]['w'],round(t0,2),round(t1,2))
        a=np.concatenate([fade(a[:int(t0*SR)]),np.zeros(int(.08*SR),np.float32),fade(pk),np.zeros(int(.12*SR),np.float32),fade(a[int(t1*SR):])]); W=words(a)
    ins=[]
    for ph,sec in PAU.get(i,[]):
        try: _,j=find(W,ph)
        except Exception as e: print('MISS',i,ph); continue
        if sec>0: ins.append((gap_after(W,j),sec))
    # særlig: "Twenty-one." i c02/c12 og "twenty-two" c12, "Fourteen." c11
    for k,w in enumerate(W):
        n=norm(w['w'])
        if i==2 and n in('21','twentyone','one') and k>0 and norm(W[k-1]['w']) in('them','twenty',''):
            ins.append((gap_after(W,k),0.9))
        if i==12 and n in('22','twentytwo','two') and k+1<len(W): ins.append((gap_after(W,k),1.1))
        if i==11 and n=='fourteen': ins.append((gap_after(W,k),0.7))
    ins=sorted(set(ins)); segs=[];p=0
    for t,sec in ins:
        x=int(t*SR); segs+=[a[p:x],np.zeros(int(sec*SR),np.float32)]; p=x
    segs.append(a[p:]); a=trim(np.concatenate(segs),0.005)
    print(i,'pauser',[(round(t,2),s) for t,s in ins])
    out.append(a)
# gaps mellem bidder: før overskrift længere (kort + whoosh)
heads={c['i'] for c in chunks if c['text'].startswith('Day ')}
final=[]; t=0.6; final.append(np.zeros(int(0.6*SR),np.float32))  # lidt luft til Seedance-hook
for k,a in enumerate(out):
    if k>0:
        g=1.8 if k in heads else 0.55
        if k==1: g=2.2
        final.append(np.zeros(int(g*SR),np.float32))
    meta.append(dict(i=k,t0=sum(len(x) for x in final)/SR)); final.append(a)
vo=np.concatenate(final); vo.tofile(D+'/build/vo48.f32')
json.dump(meta,open(D+'/build/vo_meta.json','w')); print('TOTAL',len(vo)/SR)
