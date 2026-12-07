import json, os, glob, subprocess, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
nb=json.load(open('VID01_billeder_colab_V3.ipynb'))
code=[''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
cell=lambda k: next(c for c in code if k in c)
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad'
V=S+'/vid01'
G=dict(os=os,glob=glob,np=np,ROOT=V,OUT=V+'/final',WORK='x',display=print)
for k in ('FORMAT = "16:9"','CAST = {','SEQUENCE = [s for','import re, unicodedata'): exec(cell(k),G)
G['WORDS']=json.load(open(S+'/audio_ai/transcript_fixed_v2.json'))['words']
src=cell('def render_video'); src=src[src.index('import subprocess'):src.index('def render_video')]
src=src.replace('TMP = "/content/render"','TMP = "%s/render_v3"'%V)
exec(src,G)
OUT_W,OUT_H,FPS=1920,1080,30
bar=int((OUT_H-OUT_W/2.39)/2)
BARS=f",drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill"
TMP=G['TMP']
def enc(args,out): subprocess.run(['ffmpeg','-v','error','-y',*args,'-c:v','libx264','-preset','veryfast','-crf','18','-r',str(FPS),'-pix_fmt','yuv420p',out],check=True)
def clip(move,img,dur,out,shot,fade_out=False,force_in=False):
    fr=max(1,round(dur*FPS))
    kb=G['kenburns'](0 if force_in else move,fr,None if force_in else shot)
    vf=f"scale={int(OUT_W*1.5)}:{int(OUT_H*1.5)}:flags=lanczos,zoompan={kb}:d={fr}:s={OUT_W}x{OUT_H}:fps={FPS},format=yuv420p"+BARS
    if fade_out: vf+=f",fade=t=out:st={max(0,dur-0.3):.2f}:d=0.3"
    enc(['-i',img,'-vf',vf,'-frames:v',str(fr)],out)
def card(next_img,card_png,dur,out):
    fr=max(1,round(dur*FPS))
    fc=(f"[0:v]scale={OUT_W}:{OUT_H},format=yuv420p[b];[1:v]scale={OUT_W}:{OUT_H},format=rgba,fade=t=out:st={max(0.3,dur-0.6):.2f}:d=0.6:alpha=1[c];"
        f"[b][c]overlay=format=auto,fade=t=in:st=0:d=0.3{BARS}[v]")
    enc(['-loop','1','-t',f'{dur:.3f}','-i',next_img,'-loop','1','-t',f'{dur:.3f}','-i',card_png,'-filter_complex',fc,'-map','[v]','-frames:v',str(fr)],out)
os.makedirs(TMP,exist_ok=True)
def rules(img,off,tot,dur,out):
    fr=max(1,round(dur*FPS)); T=round(tot*FPS); O=round(off*FPS)
    z=f"1.0+0.30*(on+{O})/{T}"
    vf=(f"scale={int(OUT_W*1.5)}:{int(OUT_H*1.5)}:flags=lanczos,zoompan=z='{z}':x='min(max(iw*0.70-iw/zoom/2,0),iw-iw/zoom)':y='min(max(ih*0.46-ih/zoom/2,0),ih-ih/zoom)':d={fr}:s={OUT_W}x{OUT_H}:fps={FPS},format=yuv420p"+BARS)
    enc(['-i',img,'-vf',vf,'-frames:v',str(fr)],out)
tl=pd.read_csv(V+'/timeline_ai_v3.csv').reset_index(drop=True)
parts=[];move=0
for i,r in tl.iterrows():
    dur=float(r.slut)-float(r.start); nxt=tl.iloc[i+1] if i+1<len(tl) else None
    if str(r.fil).startswith('VID01_CARD'):
        o=f'{TMP}/c{i:03d}.mp4'; card(f"{V}/final/{r.next}",f"{V}/final/{r.fil}",dur,o); parts.append(o); continue
    if str(r.fil).startswith('VID01_RULES'):
        R=tl[tl.fil.str.startswith('VID01_RULES')]; t0=float(R.start.min()); tot=float(R.slut.max())-t0
        o=f'{TMP}/c{i:03d}.mp4'; rules(f"{V}/final/{r.fil}",float(r.start)-t0,tot,dur,o); parts.append(o); continue
    prev_card = i>0 and str(tl.iloc[i-1].fil).startswith('VID01_CARD')
    next_card = nxt is not None and str(nxt.fil).startswith('VID01_CARD')
    n=max(1,int(np.ceil(dur/G['MAX_SHOT'])))
    for k in range(n):
        o=f'{TMP}/c{i:03d}_{k}.mp4'
        clip(move,f"{V}/final/{r.fil}",dur/n,o,int(r.billede) if k==0 else None,fade_out=(next_card and k==n-1),force_in=(prev_card and k==0))
        parts.append(o); move+=1
    if i%10==0: print('klip',i+1,'/',len(tl),flush=True)
open(f'{TMP}/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{TMP}/list.txt','-c','copy',f'{TMP}/video.mp4'],check=True)
G['write_ass'](G['WORDS'],f'{TMP}/caps.ass')
G['sfx_track'](tl[~tl.fil.isin(['VID01_RULES_1.png','VID01_RULES_2.png','VID01_RULES_3.png'])],float(tl.slut.iloc[-1])+1,f'{TMP}/sfx.wav')
mix=("[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][key];"
     "[2:a]aformat=channel_layouts=stereo[sfx];[3:a]volume=0.32[mu];[mu][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
     "[vo][sfx][duck]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{TMP}/video.mp4','-i',S+'/audio_ai/ai.mp3','-i',f'{TMP}/sfx.wav','-i',S+'/music/music_bed_v2.wav',
  '-vf',f"subtitles={TMP}/caps.ass:fontsdir={G['FONT_DIR']}",'-filter_complex',mix,'-map','0:v','-map','[a]',
  '-c:v','libx264','-preset','veryfast','-crf','23','-maxrate','5M','-bufsize','10M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',V+'/0_VIDEO_VID01_FINAL_v3.mp4'],check=True)
print('DONE')
