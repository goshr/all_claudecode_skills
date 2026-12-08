import numpy as np, subprocess, json
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i","voice.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=4)
segs,info=m.transcribe(a,beam_size=5,word_timestamps=True,language="en",vad_filter=False)
words=[]
for s in segs:
  for w in s.words: words.append({"word":w.word.strip(),"start":round(w.start,3),"end":round(w.end,3)})
json.dump({"words":words},open("words.json","w"),indent=0)
print(" ".join(f"{w['word']}@{w['start']:.2f}" for w in words))
