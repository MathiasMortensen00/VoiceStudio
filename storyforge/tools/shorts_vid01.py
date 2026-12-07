# 3 Shorts (1080x1920) ud af VID01 v7: blurret baggrund, 4:3-udsnit, store undertekster, hook øverst, slutkort.
import json,subprocess,os,re
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V=S+'/vid01'; R=V+'/render_v6'; O=V+'/shorts'
FONTS='/usr/share/fonts/truetype/dejavu'
W,H,BAR=1920,1080,int((1080-1920/2.39)/2)
words=[w for w in json.load(open(R+'/words.json')) if not w['head']]
CLIPS=[('1_fire',259.85,308.1,"FIRE AT MINUS 60°C.\\NNOWHERE TO RUN."),
       ('2_doctor',309.0,362.0,"NO PLANE. NO HOSPITAL.\\NJUST ONE DOCTOR."),
       ('3_headcount',577.8,606.2,"WE WERE 13.\\NTHE RADIO SAID 14.")]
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
for name,a,b,hook in CLIPS:
    D=b-a
    ws=[dict(w,s=w['s']-a,e=w['e']-a) for w in words if a<=w['s']<b-0.2]
    ev=[]
    for g in groups(ws):
        e=g[-1]['e']+0.25
        ev.append(f"Dialogue: 1,{ts(g[0]['s'])},{ts(e)},Cap,,0,0,0,,{' '.join(x['w'] for x in g).upper()}")
    ev.append(f"Dialogue: 2,{ts(0)},{ts(D-2.6)},Hook,,0,0,0,,{{\\fad(250,300)}}{hook}")
    ev.append(f"Dialogue: 3,{ts(D-2.6)},{ts(D)},End,,0,0,0,,{{\\fad(300,0)}}FULL STORY\\N{{\\fs50}}13 of Us Stayed Behind in Antarctica\\N{{\\fs44}}▶ linked below")
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,6,2,8,60,60,{FG_Y+FG_H+70},1
Style: Hook,DejaVu Sans,62,&H0000D7FF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,5,2,2,60,60,{1920-FG_Y+40},1
Style: End,DejaVu Sans,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC0000000,1,0,0,0,100,100,1,0,3,26,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev)+'\n'
    open(f"{O}/{name}.ass",'w').write(ass)
    cw=int((H-2*BAR)*4/3)
    fc=(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={W}:{H-2*BAR}:0:{BAR},split[s1][s2];"
        f"[s1]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18:saturation=0.8[bg];"
        f"[s2]crop={cw}:{H-2*BAR},scale=1080:{FG_H}[fg];"
        f"[bg][fg]overlay=0:{FG_Y},subtitles={O}/{name}.ass:fontsdir={FONTS},fade=t=in:st=0:d=0.25[v];"
        f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.15,afade=t=out:st={D-1.2}:d=1.2[a]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',R+'/video.mp4','-i',V+'/0_VIDEO_VID01_FINAL_v7.mp4','-filter_complex',fc,'-map','[v]','-map','[a]',
        '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',
        f"{O}/VID01_short_{name}.mp4"],check=True)
    print(name,round(D,1),'s')
