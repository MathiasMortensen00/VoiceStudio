# VID-03 render: Ken Burns pr. shot (tider fra shot-ankre) + 5 Hailuo-klip + støv på natbilleder
import json,os,subprocess,numpy as np,cv2
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid03'; B=S+'/build'
W,H,FPS=1920,1080,30; XF=0.35; SR=48000
TOTAL=len(np.fromfile(B+'/vo48.f32',np.float32))/SR+0.8
CLIP={4:'A004',40:'A040',73:'A073',79:'A079',86:'A086'}
PUNCH={88,82,84,60,30}          # afsløringer: hurtig punch-in
MOVES=['in','right','out','left']
ST=json.load(open(B+'/shot_times.json')); ST[0]['t']=0.0
raw=[(x['t'],x['n']) for x in ST]+[(TOTAL,None)]
shots=[];mv=0
for (t0,n),(t1,_) in zip(raw,raw[1:]):
    if n in CLIP:
        cap=cv2.VideoCapture(f"{S}/anim/{CLIP[n]}.mp4"); dur=cap.get(7)/cap.get(5); cap.release()
        e=min(t1,t0+dur-0.1); shots.append(dict(t0=t0,t1=e,n=n,kind='clip'))
        if t1-e>0.3: shots.append(dict(t0=e,t1=t1,n=n,kind='hold'))
        continue
    segs=max(1,int(np.ceil((t1-t0)/5.5)))
    for k in range(segs):
        a=t0+(t1-t0)*k/segs; b=t0+(t1-t0)*(k+1)/segs
        kind='punch' if (n in PUNCH and k==0) else MOVES[mv%4]; mv+=1
        if n==88: kind='slowin'
        shots.append(dict(t0=a,t1=b,n=n,kind=kind))
print(len(shots),'segmenter',round(TOTAL,1),flush=True)
json.dump(shots,open(B+'/segments.json','w'))
cache={};night={}
def load(n):
    if n not in cache:
        if len(cache)>12: cache.pop(next(iter(cache)))
        im=cv2.imread(f"{S}/img/s{n:03d}.png"); cache[n]=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
        night[n]=cache[n].mean()<85
    return cache[n]
vcache={}
def vframe(n,t):
    if n not in vcache:
        cap=cv2.VideoCapture(f"{S}/anim/{CLIP[n]}.mp4"); fr=[]
        while True:
            ok,f=cap.read()
            if not ok: break
            fr.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC))
        vcache.clear(); vcache[n]=(fr,cap.get(5))
    fr,fps=vcache[n]; return fr[min(int(t*fps),len(fr)-1)]
def warp(im,z,cx,cy):
    hw,hh=W/(2*z),H/(2*z); px=min(max(cx*W,hw),W-hw); py=min(max(cy*H,hh),H-hh)
    M=np.float32([[z,0,W/2-z*px],[0,z,H/2-z*py]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
ease=lambda u: u*u*(3-2*u)
def render(sh,t):
    k=sh['kind']; u=min(max((t-sh['t0']+XF/2)/(sh['t1']-sh['t0']+XF),0),1)
    if k=='clip': return vframe(sh['n'],max(t-sh['t0'],0))
    if k=='hold':  # sidste klipbillede, let zoom (undgår spring tilbage til stillbilledet)
        fr=vframe(sh['n'],99); return warp(fr,1.0+0.05*u,0.5,0.5)
    im=load(sh['n']); cx=cy=0.5
    if k=='punch': z=1+0.12*(1-(1-min(max(t-sh['t0'],0)/0.6,1))**3)+0.05*u
    elif k=='slowin': z=1.0+0.35*ease(u)
    elif k=='in': z=1+0.10*u
    elif k=='out': z=1.10-0.10*u
    else:
        z=1.10; d=(1-1/z)/2*0.95; cx=0.5-d+2*d*u if k=='right' else 0.5+d-2*d*u
    return warp(im,z,cx,cy)
rng=np.random.default_rng(7); NP=45
P=np.c_[rng.uniform(0,W,NP),rng.uniform(0,H,NP),rng.uniform(-6,6,NP),rng.uniform(-3,8,NP),rng.uniform(1,2.6,NP),rng.uniform(40,110,NP)]
def particles(fr,t,n):
    if not night.get(n): return fr
    for x,y,vx,vy,r,b in P:
        px=int((x+vx*t+8*np.sin(t*0.4+y))%W); py=int((y+vy*t)%H)
        cv2.circle(fr,(px,py),int(r),(b*0.85,b*0.95,b),-1,cv2.LINE_AA)
    return fr
N=int(round(TOTAL*FPS)); NF=int(os.environ.get('NF',N))
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',B+'/video.mp4'],stdin=subprocess.PIPE)
si=0
for f in range(NF):
    t=f/FPS
    while si+1<len(shots) and t>=shots[si+1]['t0']: si+=1
    cur=shots[si]; fr=render(cur,t)
    if si>0 and t<cur['t0']+XF and not (cur['kind']=='hold'):
        w=ease(min((t-cur['t0'])/XF,1)); fr=cv2.addWeighted(render(shots[si-1],t),1-w,fr,w,0)
    if cur['kind'] not in('clip','hold'): fr=particles(fr,t,cur['n'])
    enc.stdin.write(fr.tobytes())
    if f%3000==0: print('frame',f,'/',NF,flush=True)
enc.stdin.close(); enc.wait(); print('VIDEO DONE')
