import re, sys
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(HERE)
from kit2 import ts, te, w, T0, PLAN
bad = 0; n = 0
for fn in [f for f in ["fa.py", "fb.py", "fc.py", "fd.py"] if os.path.exists(f)]:
    src = open(fn).read()
    for m in re.finditer(r'wd\("([^"]+)",\s*(\d+)\)', src):
        p, i = m.group(1), int(m.group(2)); n += 1
        try: t = w(p, ts(i) - .3)
        except KeyError: print("MISSING", fn, i, p); bad += 1; continue
        if not (ts(i) - .3 <= t <= te(i) + .05):
            print(f"OUT-OF-SHOT {fn} shot {i} [{ts(i):.2f}-{te(i):.2f}] '{p}' found at {t:.2f}"); bad += 1
# shot anchors: every shot starts exactly on its anchor word
for i, s in enumerate(PLAN.S, 1):
    if i > 1 and abs(w(s[0], ts(i) - .05) - ts(i)) > .02: print("ANCHOR drift", i, s[0]); bad += 1
print(f"checked {n} word triggers + {len(PLAN.S)} shot anchors -> {bad} problems")
