import json,glob,sys,subprocess,numpy as np
from faster_whisper import WhisperModel
d=sys.argv[1]
wm=WhisperModel("small.en",device="cpu",compute_type="int8")
out={}
for f in sorted(glob.glob(d+'/c*.mp3')):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    segs,_=wm.transcribe(a,language="en",word_timestamps=True)
    out[f.split('/')[-1]]=[dict(w=w.word.strip(),s=round(w.start,3),e=round(w.end,3)) for s in segs for w in s.words]
    print(f,len(out[f.split('/')[-1]]),flush=True)
json.dump(out,open(d+'/asr.json','w'))
