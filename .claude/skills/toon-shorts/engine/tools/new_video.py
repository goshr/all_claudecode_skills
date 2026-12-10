"""Create a new video from the closest example and register its composition.
python new_video.py --ws <ws> --slug <slug> --base <windows|pee|rats|emu|stink|bridge|any existing video> [--comp CompName] [--force]
- copies the base code to <project>/src/videos/<slug>/ (from the project if it has that video, else from the plugin examples)
- points Bridge.tsx at public/<slug>/voice.wav and copies <ws>/<slug>/voice/{voice.wav,words.json} there
- adds the composition to videos.json and regenerates src/Root.tsx
- creates <ws>/<slug>/{audio,qa} and records the video in toon-shorts.json"""
import argparse, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--slug", required=True)
ap.add_argument("--base", default="windows")
ap.add_argument("--comp", default=None)
ap.add_argument("--title", default="")
ap.add_argument("--force", action="store_true")
ap.add_argument("--remove", action="store_true", help="unregister the composition (keeps the code folder)")
a = ap.parse_args()
ws = ws_of(a.ws)
c = load_cfg(ws)
proj = project_dir(ws, c)
slug = re.sub(r"[^a-z0-9_]", "_", a.slug.lower()).strip("_")
if a.remove:
    save_registry(proj, [v for v in load_registry(proj) if v["slug"] != slug])
    c["videos"] = [v for v in c.get("videos", []) if v.get("slug") != slug]
    save_cfg(ws, c)
    print(f"unregistered {slug}")
    raise SystemExit(0)
comp = a.comp or ("".join(w.capitalize() for w in slug.split("_")) + "Short")
if not re.match(r"^[A-Za-z][A-Za-z0-9]*$", comp):
    raise SystemExit("composition id must be letters/digits only")

dst = os.path.join(proj, "src", "videos", slug)
if os.path.exists(dst) and not a.force:
    raise SystemExit(f"{dst} already exists (use --force to overwrite)")
src = os.path.join(proj, "src", "videos", a.base)
if not os.path.exists(os.path.join(src, "story.ts")):
    src = os.path.join(ENGINE, "examples", a.base, "code")
if not os.path.exists(os.path.join(src, "story.ts")):
    raise SystemExit(f"base '{a.base}' not found (examples: {', '.join(sorted(os.listdir(os.path.join(ENGINE, 'examples'))))})")
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.bak", "stills.mjs"))

bt = os.path.join(dst, "Bridge.tsx")
t = open(bt, encoding="utf-8").read()
t2 = re.sub(r'staticFile\("[^"]*voice\.wav"\)', f'staticFile("{slug}/voice.wav")', t)
open(bt, "w", encoding="utf-8").write(t2)

pub = os.path.join(proj, "public", slug)
os.makedirs(pub, exist_ok=True)
vd = os.path.join(ws, slug, "voice")
for f in ["voice.wav", "words.json"]:
    if os.path.exists(os.path.join(vd, f)):
        shutil.copy(os.path.join(vd, f), os.path.join(pub, f))
# the base example's bridge kit folder is referenced by world.ts; make sure it exists (it may be empty)
os.makedirs(os.path.join(proj, "public", "bridge", "kenney"), exist_ok=True)

reg = [v for v in load_registry(proj) if v["slug"] != slug and v["comp"] != comp]
reg.append({"slug": slug, "comp": comp})
save_registry(proj, reg)

for d in ["audio", "qa", "voice"]:
    os.makedirs(os.path.join(ws, slug, d), exist_ok=True)
vids = [v for v in c.get("videos", []) if v.get("slug") != slug]
vids.append({"slug": slug, "comp": comp, "base": a.base, "title": a.title, "status": "building"})
c["videos"] = vids
save_cfg(ws, c)
print(f"created {dst}\n  composition {comp}  (base: {a.base})\n  public/{slug}/  voice files: {', '.join(os.listdir(pub)) or 'none yet'}\n  workspace folder: {os.path.join(ws, slug)}")
