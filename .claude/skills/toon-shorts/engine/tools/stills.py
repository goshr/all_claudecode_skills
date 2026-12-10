"""Render check stills and a contact sheet.
python stills.py --ws <ws> --slug <slug> --tag r1 (--frames 20,90,150 | --every 45) [--scale 0.5] [--timeout 600]
writes <ws>/<slug>/qa/<tag>_<frame>.jpg and <ws>/<slug>/qa/<tag>_sheet.jpg (frame numbers printed on each tile).
Look at the sheet with the Read tool after every run."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
from sheet import make_sheet

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--slug", required=True)
ap.add_argument("--comp", default=None)
ap.add_argument("--tag", default="r1")
ap.add_argument("--frames", default=None)
ap.add_argument("--every", type=int, default=0)
ap.add_argument("--scale", default="0.5")
ap.add_argument("--timeout", type=int, default=600)
ap.add_argument("--cols", type=int, default=8)
a = ap.parse_args()
ws = ws_of(a.ws)
c = load_cfg(ws)
proj = project_dir(ws, c)
comp = a.comp or next((v["comp"] for v in load_registry(proj) if v["slug"] == a.slug), None)
if not comp:
    raise SystemExit(f"no composition registered for {a.slug} (run new_video.py)")
if a.frames:
    frames = [int(x) for x in a.frames.split(",") if x.strip()]
else:
    tot = total_frames(proj, a.slug)
    step = a.every or 45
    frames = list(range(15, tot, step)) + [tot - 10]
qa = os.path.join(ws, a.slug, "qa")
os.makedirs(qa, exist_ok=True)
prefix = os.path.join(qa, f"{a.tag}_").replace("\\", "/")
env = dict(os.environ, COMP=comp, REMOTION_TMP=tmp_dir(ws, "stills-" + a.slug).replace("\\", "/"), STILL_TIMEOUT=str(a.timeout * 1000))
ch = chrome()
if ch:
    env["CHROME"] = ch
r = run([exe("node"), "scripts/toon-stills.mjs", prefix, ",".join(map(str, frames)), a.scale], cwd=proj, env=env, check=False)
done = [f for f in frames if os.path.exists(f"{prefix}{f}.jpg")]
if not done:
    raise SystemExit("no stills were rendered - read the error above (TypeScript error? run: npx tsc --noEmit -p .)")
out = os.path.join(qa, f"{a.tag}_sheet.jpg")
make_sheet([f"{prefix}{f}.jpg" for f in done], out, a.cols)
print(f"sheet: {out}  ({len(done)}/{len(frames)} stills)")
if r.returncode != 0:
    print("WARN: the still renderer exited with an error; some frames may be missing")
