# VID-02 render: Ken Burns + animationer + partikler (video), ASS (undertekster/kort/tæller), lyd (VO+musik+SFX), outro
import json,os,subprocess,numpy as np,cv2,sys,re
sys.path.insert(0,os.path.dirname(__file__)); from vid02_shots import SHOTS,CARDS,NOPART,BRIGHT,COUNT
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02'; B=S+'/build'
W,H,FPS=1920,1080,30; XF=0.35; SR=48000
vo=np.fromfile(B+'/vo48.f32',np.float32); TOTAL=len(vo)/SR+0.8
from vid02_warp import W as TW
TENSE=[(TW(a),TW(b)) for a,b in [(60,73),(139,160),(195,200),(267,303),(343,366),(402,460),(512,538)]]
def thr(t): return 3.8 if any(a<=t<b for a,b in TENSE) else 5.8
CLIP={'A01s':'anim/A01_seedance.mp4','A01':'anim/A01.mp4','A18':'anim/A18.mp4','A28':'anim/A28.mp4','A41':'anim/A41.mp4',
      'A50':'anim/A50.mp4','A66':'anim/A66.mp4','A80':'anim/A80.mp4','A92':'anim/A92.mp4'}
STILL_OF={'A01s':'S001','A01':'S001','A18':'S018','A28':'S029','A41':'S041','A50':'S050','A66':'S066','A80':'S080','A92':'S092'}
PUNCH={'S018','S037','S055','S062','S087','S092','S068','S020','S091','S101','S005'}
MOVES=['in','right','out','left']
# --- udvid shots
raw=[(t,src) for t,src in SHOTS]+[(TOTAL,None)]
shots=[];mv=0
for (t0,src),(t1,_) in zip(raw,raw[1:]):
    if src in CLIP:
        cap=cv2.VideoCapture(S+'/'+CLIP[src]); n=int(cap.get(7)); fps=cap.get(5); dur=n/fps; cap.release()
        e=min(t1,t0+dur-0.05); shots.append(dict(t0=t0,t1=e,src=src,kind='clip'))
        if t1-e>0.3: shots.append(dict(t0=e,t1=t1,src=STILL_OF[src],kind='hold'))
        continue
    segs=max(1,int(np.ceil((t1-t0)/thr(t0)))) if src!='S029' else 1
    for k in range(segs):
        a=t0+(t1-t0)*k/segs; b=t0+(t1-t0)*(k+1)/segs
        kind='punch' if (src in PUNCH and k==0) else MOVES[mv%4]; mv+=1
        if k>0: kind=['in','punchin2','out','right'][k%4]
        if src in COUNT and kind not in('punch',): kind=['out','in'][k%2]
        if src=='S101': kind='nails'
        shots.append(dict(t0=a,t1=b,src=src,kind=kind,sub=k))
print(len(shots),'shots',round(TOTAL,1),flush=True)
json.dump(shots,open(B+'/shots.json','w'))
cache={}
def load(src):
    if src not in cache:
        if len(cache)>16: cache.pop(next(iter(cache)))
        im=cv2.imread(S+'/img/'+src+'.png')
        if src in BRIGHT:
            g=BRIGHT[src]; lut=np.clip(255*((np.arange(256)/255)**(1/g)),0,255).astype(np.uint8); im=cv2.LUT(im,lut)
        cache[src]=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    return cache[src]
vcache={}
def vframe(src,t):
    if src not in vcache:
        cap=cv2.VideoCapture(S+'/'+CLIP[src]); fr=[]
        while True:
            ok,f=cap.read()
            if not ok: break
            fr.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC))
        vcache.clear(); vcache[src]=(fr,cap.get(5))
    fr,fps=vcache[src]; return fr[min(int(t*fps),len(fr)-1)]
def warp(im,z,cx,cy):
    hw,hh=W/(2*z),H/(2*z); px=min(max(cx*W,hw),W-hw); py=min(max(cy*H,hh),H-hh)
    M=np.float32([[z,0,W/2-z*px],[0,z,H/2-z*py]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
ease=lambda u: u*u*(3-2*u)
def render(sh,t):
    k=sh['kind']; u=min(max((t-sh['t0']+XF/2)/(sh['t1']-sh['t0']+XF),0),1)
    if k=='clip': return vframe(sh['src'],max(t-sh['t0'],0))
    im=load(sh['src']); cx=cy=0.5
    if sh['src']=='S029': return im
    if k=='hold': z=1.0+0.05*u
    elif k=='punch': z=1+0.14*(1-(1-min(max(t-sh['t0'],0)/0.6,1))**3)+0.05*u
    elif k=='nails': z=1.0+0.45*ease(u); cx,cy=0.5,0.78
    elif k=='punchin2': z=1.16+0.05*u; cx,cy=0.42,0.45
    elif k=='in': z=1+0.10*u
    elif k=='out': z=1.10-0.10*u
    else:
        z=1.10; d=(1-1/z)/2*0.95; cx=0.5-d+2*d*u if k=='right' else 0.5+d-2*d*u
    return warp(im,z,cx,cy)
rng=np.random.default_rng(7); NP=70
P=np.c_[rng.uniform(0,W,NP),rng.uniform(0,H,NP),rng.uniform(-6,6,NP),rng.uniform(4,18,NP),rng.uniform(1,3.2,NP),rng.uniform(40,120,NP)]
def particles(fr,t,src):
    if src in NOPART: return fr
    for x,y,vx,vy,r,b in P:
        px=int((x+vx*t+8*np.sin(t*0.4+y))%W); py=int((y+vy*t)%H)
        cv2.circle(fr,(px,py),int(r),(b*0.9,b*0.95,b),-1,cv2.LINE_AA)
    return fr
N=int(round(TOTAL*FPS)); NF=int(os.environ.get('NF',N))
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',B+'/video.mp4'],stdin=subprocess.PIPE)
si=0
for n in range(NF):
    t=n/FPS
    while si+1<len(shots) and t>=shots[si+1]['t0']: si+=1
    cur=shots[si]; fr=render(cur,t)
    if si>0 and t<cur['t0']+XF and cur['src']!='S029' and shots[si-1]['src']!='S029':
        w=ease(min((t-cur['t0'])/XF,1)); fr=cv2.addWeighted(render(shots[si-1],t),1-w,fr,w,0)
    if cur['kind']!='clip': fr=particles(fr,t,cur['src'])
    enc.stdin.write(fr.tobytes())
    if n%3000==0: print('frame',n,'/',NF,flush=True)
enc.stdin.close(); enc.wait(); print('VIDEO DONE')
