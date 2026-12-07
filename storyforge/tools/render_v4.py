# Smooth render: subpixel Ken Burns (OpenCV), én bevægelse pr. billede, crossfades, kunstpause efter kapitelkort
import json, os, subprocess, numpy as np, pandas as pd, cv2, matplotlib
matplotlib.use('Agg')
nb=json.load(open('VID01_billeder_colab_V3.ipynb'))
code=[''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
cell=lambda k: next(c for c in code if k in c)
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad'; V=S+'/vid01'
G=dict(os=os,glob=__import__('glob'),np=np,ROOT=V,OUT=V+'/final',WORK='x',display=print)
for k in ('FORMAT = "16:9"','CAST = {','SEQUENCE = [s for','import re, unicodedata'): exec(cell(k),G)
src=cell('def render_video'); src=src[src.index('import subprocess'):src.index('def render_video')]; exec(src,G)
W,H,FPS=1920,1080,30; BAR=int((H-W/2.39)/2)
PAUSE=float(os.environ.get('PAUSE','1.2')); XF=0.6; CARD_FADE=0.8
TMP=V+'/render_v4'; os.makedirs(TMP,exist_ok=True)

tl=pd.read_csv(V+'/timeline_ai_v3.csv')
cuts=sorted(float(r.slut) for _,r in tl.iterrows() if str(r.fil).startswith('VID01_CARD'))
def f(t): return t+PAUSE*sum(1 for c in cuts if c<=t+1e-6)
def fs(t): return t+PAUSE*sum(1 for c in cuts if c<t-1e-6)   # starter præcis på et cut flyttes med
words=json.load(open(S+'/audio_ai/transcript_fixed_v2.json'))['words']
words=[dict(x,s=fs(x['s']),e=fs(x['e'])) for x in words]

# lyd: indsæt stilhed efter hvert kort
sr=48000
raw=subprocess.run(['ffmpeg','-v','error','-i',S+'/audio_ai/ai.mp3','-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,np.float32).reshape(-1,2); segs=[]; p=0
for c in cuts:
    i=int(c*sr); seg=a[p:i].copy(); n=min(480,len(seg)); seg[-n:]*=np.linspace(1,0,n)[:,None]; segs+= [seg,np.zeros((int(PAUSE*sr),2),np.float32)]; p=i
seg=a[p:].copy(); n=min(480,len(seg)); seg[:n]*=np.linspace(0,1,n)[:,None]; segs.append(seg)
vo=np.concatenate(segs); vo.tofile(TMP+'/vo.f32'); TOTAL=len(vo)/sr

# shots
shots=[]; pend=None; mv=0
for _,r in tl.iterrows():
    s,e,fil=fs(float(r.start)),fs(float(r.slut)),str(r.fil)
    if fil.startswith('VID01_CARD'):
        pend=(V+'/final/'+fil,s,f(float(r.slut))); continue
    img=V+'/final/'+fil
    if fil.startswith('VID01_RULES') and shots and shots[-1]['kind']=='rules':
        shots[-1]['layers'].append((s,img)); shots[-1]['t1']=e; continue
    if shots and shots[-1]['layers'][-1][1]==img and pend is None:
        shots[-1]['t1']=e; continue
    kind='rules' if fil.startswith('VID01_RULES') else ('punch' if int(r.billede) in G['PUNCH'] else G['MOVES'][mv%4])
    if kind not in ('rules','punch'): mv+=1
    sh=dict(t0=s,t1=e,layers=[(s,img)],kind=kind,card=None)
    if pend: sh['card']=pend; sh['t0']=pend[1]; pend=None
    shots.append(sh)
shots[0]['t0']=0; shots[-1]['t1']=max(shots[-1]['t1'],TOTAL)
for i in range(len(shots)-1): shots[i]['t1']=shots[i+1]['t0']
print(len(shots),'shots, længde',round(TOTAL,2),flush=True)

cache={}
def load(p):
    if p not in cache:
        if len(cache)>12: cache.pop(next(iter(cache)))
        im=cv2.imread(p,cv2.IMREAD_COLOR)
        cache[p]=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA) if im.shape[:2]!=(H,W) else im
    return cache[p]
def warp(im,z,cx,cy):
    hw,hh=W/(2*z),H/(2*z)
    px=min(max(cx*W,hw),W-hw); py=min(max(cy*H,hh),H-hh)
    M=np.float32([[z,0,W/2-z*px],[0,z,H/2-z*py]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
ease=lambda u: u*u*(3-2*u)
def render_shot(sh,t):
    a0,a1=sh['t0']-XF/2,sh['t1']+XF/2; u=min(max((t-a0)/(a1-a0),0),1); k=sh['kind']
    if k=='rules':
        z=1+0.30*u; cx=0.70; cy=0.46+0.22*u
        im=None
        for j,(ts,p) in enumerate(sh['layers']):
            if t>=ts-0.15 or j==0:
                nxt=load(p)
                if im is None: im=nxt.copy()
                else:
                    w=min(max((t-(ts-0.15))/0.3,0),1); im=cv2.addWeighted(im,1-w,nxt,w,0)
    else:
        im=load(sh['layers'][0][1]); cx=cy=0.5
        if k=='punch': z=1+0.16*(1-(1-min(max(t-sh['t0'],0)/0.7,1))**3)+0.04*u
        elif k=='in': z=1+0.09*u
        elif k=='out': z=1.09-0.09*u
        else:
            z=1.09; d=(1-1/z)/2*0.95; cx=0.5-d+2*d*u if k=='right' else 0.5+d-2*d*u
    fr=warp(im,z,cx,cy)
    if sh['card']:
        cp,c0,c1=sh['card']; al=1.0 if t<c1-CARD_FADE else max(0.0,(c1-t)/CARD_FADE)
        if al>0: fr=cv2.addWeighted(fr,1-ease(al),load(cp),ease(al),0)
    return fr

enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',TMP+'/video.mp4'],stdin=subprocess.PIPE)
N=int(os.environ.get('NF',round(TOTAL*FPS))); si=0
for n in range(N):
    t=n/FPS
    while si+1<len(shots) and t>=shots[si+1]['t0']-XF/2: si+=1
    cur=shots[si]; fr=render_shot(cur,t)
    if si+1<len(shots) and t>=shots[si+1]['t0']-XF/2:  # (dækket af while)
        pass
    if si>0 and t<cur['t0']+XF/2:
        w=ease(min(max((t-(cur['t0']-XF/2))/XF,0),1))
        if cur['kind']=='rules' and shots[si-1]['kind']=='rules': w=1
        fr=cv2.addWeighted(render_shot(shots[si-1],t),1-w,fr,w,0)
    fr[:BAR]=0; fr[H-BAR:]=0
    enc.stdin.write(fr.tobytes())
    if n%3000==0: print('frame',n,'/',N,flush=True)
enc.stdin.close(); enc.wait()

G['write_ass'](words,TMP+'/caps.ass')
sfx_t=pd.DataFrame({'start':[0]+[s['t0'] for s in shots[1:]]})
G['sfx_track'](sfx_t,TOTAL+1,TMP+'/sfx.wav')
tempo=653.4/TOTAL
mix=(f"[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][key];"
     f"[2:a]aformat=channel_layouts=stereo[sfx];[3:a]atempo={tempo:.5f},volume=0.32[mu];[mu][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
     "[vo][sfx][duck]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i',TMP+'/video.mp4','-f','f32le','-ar',str(sr),'-ac','2','-i',TMP+'/vo.f32','-i',TMP+'/sfx.wav','-i',S+'/music/music_bed_v2.wav',
  '-vf',f"subtitles={TMP}/caps.ass:fontsdir={G['FONT_DIR']}",'-filter_complex',mix,'-map','0:v','-map','[a]',
  '-c:v','libx264','-preset','medium','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',V+'/0_VIDEO_VID01_FINAL_v4.mp4'],check=True)
# kapitler + srt
json.dump(dict(cards=[(str(r.tekst),fs(float(r.start))) for _,r in tl.iterrows() if str(r.fil).startswith('VID01_CARD')]),open(TMP+'/chapters.json','w'))
json.dump(words,open(TMP+'/words.json','w'))
print('DONE')
