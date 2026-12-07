import json, subprocess, numpy as np, re, difflib
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=8)
U=json.load(open('units.json')); out={}
norm=lambda s: re.sub(r"[^a-z0-9']","",s.lower())
for u in U:
    p='clips/u%03d.mp3'%u['i']
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,np.float32)
    segs,_=m.transcribe(a,language="en",word_timestamps=True,initial_prompt=u['text'])
    W=[dict(w=w.word.strip(),s=round(w.start,3),e=round(w.end,3)) for s in segs for w in s.words]
    hyp=' '.join(norm(w['w']) for w in W); ref=' '.join(norm(x) for x in u['text'].split())
    r=difflib.SequenceMatcher(None,hyp.split(),ref.split()).ratio()
    out[u['i']]=dict(words=W,dur=len(a)/16000,ratio=r)
    if r<0.9: print(u['i'],round(r,2),'|',u['text'],'|',' '.join(w['w'] for w in W),flush=True)
json.dump(out,open('asr.json','w'))
print('done')
