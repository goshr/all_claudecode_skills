import numpy as np, subprocess, json
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i","voice.mp3","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
segs,info=m.transcribe(a,beam_size=3,word_timestamps=True,language="en",vad_filter=False)
out=[]
with open("transcript.txt","w") as f:
  for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text.strip(),"words":[{"w":w.word,"s":w.start,"e":w.end} for w in s.words]})
    f.write(f"{s.start:7.2f}-{s.end:7.2f} {s.text.strip()}\n"); f.flush()
json.dump(out,open("words.json","w"))
print("DONE",len(out))
