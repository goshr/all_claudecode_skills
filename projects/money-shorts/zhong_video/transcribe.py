import json, os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
import subprocess, numpy as np
raw=subprocess.run(["ffmpeg","-v","error","-i","voice.wav","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
aud=np.frombuffer(raw,np.float32)
segs, _ = m.transcribe(aud, word_timestamps=True, language="en")
W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]
json.dump(W, open("words.json", "w"), indent=0)
print(" ".join(f"{x['w']}@{x['s']}" for x in W))
