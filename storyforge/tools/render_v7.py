# v7 = v6 + 15 s outro til slutskærm: sidste billede holdes og toner ud, musikken klinger ud.
import subprocess,os,importlib.util
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V=S+'/vid01'; TMP=V+'/render_v6'
import matplotlib
G={'FONT_DIR':os.path.join(matplotlib.get_data_path(),'fonts','ttf')}
BASE=728.0; TAIL=15.0; TOT=BASE+TAIL
mix=(f"[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur={TAIL},asplit=2[vo][key];"
     f"[2:a]aformat=channel_layouts=stereo,apad=pad_dur={TAIL}[sfx];"
     f"[3:a]atempo={653.4/TOT:.5f},volume=0.32,afade=t=out:st={TOT-9}:d=8.5[mu];[mu][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
     "[vo][sfx][duck]amix=inputs=3:normalize=0:duration=longest,atrim=0:%.3f,alimiter=limit=0.95[a]"%TOT)
vf=(f"subtitles={TMP}/caps.ass:fontsdir={G['FONT_DIR']},tpad=stop_mode=clone:stop_duration={TAIL},"
    f"fade=t=out:st={BASE+0.8}:d=4:color=black")
subprocess.run(['ffmpeg','-v','error','-y','-i',TMP+'/video.mp4','-f','f32le','-ar','48000','-ac','2','-i',TMP+'/vo.f32','-i',TMP+'/sfx.wav','-i',S+'/music/music_bed_v2.wav',
  '-vf',vf,'-filter_complex',mix,'-map','0:v','-map','[a]','-t',str(TOT),
  '-c:v','libx264','-preset','medium','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',V+'/0_VIDEO_VID01_FINAL_v7.mp4'],check=True)
