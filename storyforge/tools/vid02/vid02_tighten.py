# Cap inter-word silences: comma 0.20 s, stop 0.33 s; overrides by preceding word.
import sys,subprocess,json,numpy as np
from faster_whisper import WhisperModel
src,dst,over=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
SR=48000
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).copy()
a16=a[::3]
m=WhisperModel("small.en",device="cpu",compute_type="int8")
w=[x for s in m.transcribe(a16,word_timestamps=True,language="en")[0] for x in s.words]
env=np.convolve(np.abs(a),np.ones(480)/480,'same'); thr=0.02*env.max()
out=[];pos=0
for i in range(len(w)-1):
    g0,g1=int(w[i].end*SR),int(w[i+1].start*SR)
    # expand to true silence by energy
    while g0<g1 and env[g0]>thr: g0+=1
    while g1>g0 and env[g1-1]>thr: g1-=1
    cur=(g1-g0)/SR; word=w[i].word.strip()
    t=over.get(word.lower().strip(".,"), 0.20 if word.endswith(",") else 0.33 if word[-1:] in ".?!" else None)
    if t is None or cur<=t+0.02: continue
    cut=int((cur-t)*SR); mid=(g0+g1)//2; c0=mid-cut//2
    out.append(a[pos:c0]); pos=c0+cut
out.append(a[pos:]); b=np.concatenate(out)
b.astype(np.float32).tofile(dst+".f32")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i",dst+".f32",dst])
print(src, round(len(a)/SR,2),"->",round(len(b)/SR,2))
