"""Write the YouTube caption file from the same caption chunks the video burns in. python3 make_srt.py out.srt"""
import sys
from kit2 import CAPS
def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
out = sys.argv[1] if len(sys.argv) > 1 else "captions_en.srt"
with open(out, "w") as f:
    for i, (line, a, b) in enumerate(CAPS, 1):
        f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{line}\n\n")
print(out, len(CAPS))
