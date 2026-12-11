# 3 Shorts (1080x1920) ud af VID-03 v1: blurret baggrund, 4:3-udsnit, store undertekster, hook øverst, slutkort.
import json,subprocess,os,re
S='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid03'; B=S+'/build'; O=S+'/shorts'
os.makedirs(O,exist_ok=True)
W,H=1920,1080
words=json.load(open(B+'/words.json'))
CLIPS=[('1_fridge',0.0,31.6,"IF THE POWER GOES OUT,\\NDON'T OPEN THE FRIDGE."),
       ('2_forty_minutes',73.4,127.6,"DO THIS IN THE FIRST\\N40 MINUTES."),
       ('3_you_lied',377.6,427.6,"HE ASKED FOR WATER.\\NYOU LIED."),
       ('4_generator',564.2,613.2,"THE GENERATOR THAT\\NALMOST KILLED THEM.")]
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
FG_Y=440; FG_H=810
def groups(ws):
    g=[];cur=[]
    for w in ws:
        if cur and (len(' '.join(x['w'] for x in cur+[w]))>18 or w['s']-cur[-1]['e']>0.45): g.append(cur);cur=[]
        cur.append(w)
        if re.search(r'[.!?,"]$',w['w']): g.append(cur);cur=[]
    if cur: g.append(cur)
    return g
END=2.8
for name,a,b,hook in CLIPS:
    D=b-a+END
    ws=[dict(w,s=w['s']-a,e=w['e']-a) for w in words if a<=w['s']<b-0.2]
    ev=[]
    gs=groups(ws)
    for k,g in enumerate(gs):
        e=g[-1]['e']+0.25
        if k+1<len(gs): e=min(e,gs[k+1][0]['s']-0.02)
        ev.append(f"Dialogue: 1,{ts(g[0]['s'])},{ts(e)},Cap,,0,0,0,,{' '.join(x['w'] for x in g).upper()}")
    ev.append(f"Dialogue: 2,{ts(0)},{ts(b-a)},Hook,,0,0,0,,{{\\fad(250,300)}}{hook}")
    ev.append(f"Dialogue: 3,{ts(b-a)},{ts(D)},End,,0,0,0,,{{\\fad(300,0)}}FULL STORY\\N{{\\fs50}}30 Days Without Power\\N{{\\fs44\\c&H001F5AFF&}}▶ linked below")
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,2,8,60,60,{FG_Y+FG_H+70},1
Style: Hook,Inter Display Black,64,&H001F5AFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,5,2,2,60,60,{1920-FG_Y+40},1
Style: End,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC0000000,0,0,0,0,100,100,1,0,3,26,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev)+'\n'
    open(f"{O}/{name}.ass",'w').write(ass)
    cw=int(H*4/3)
    fc=(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={END},split[s1][s2];"
        f"[s1]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18:saturation=0.8[bg];"
        f"[s2]crop={cw}:{H},scale=1080:{FG_H}[fg];"
        f"[bg][fg]overlay=0:{FG_Y},subtitles={O}/{name}.ass,fade=t=in:st=0:d=0.25[v];"
        f"[1:a]atrim={a}:{b+END},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.15,afade=t=out:st={b-a}:d=0.4,apad=whole_dur={D}[a]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',B+'/video.mp4','-i','/home/user/VoiceStudio/storyforge/VID03/0_VIDEO_VID03_v1.mp4','-filter_complex',fc,'-map','[v]','-map','[a]',
        '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',
        f"{O}/VID03_short_{name}.mp4"],check=True)
    print(name,round(D,1),'s',flush=True)
