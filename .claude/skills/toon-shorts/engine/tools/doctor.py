"""Toon Shorts setup check.  python doctor.py --ws <workspace> [--fix] [--key-from <file>]
Checks Python/Pillow, Node 18+, npm, ffmpeg/ffprobe, curl, Chrome, disk space, the Remotion project and the ElevenLabs key.
--fix installs what is missing (pip Pillow; winget/brew for Node and ffmpeg; copies the Remotion project and runs npm install)."""
import argparse, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--fix", action="store_true")
ap.add_argument("--key-from", default=None, help="copy an ElevenLabs key from this file into <ws>/.toon-shorts/key.txt")
a = ap.parse_args()
ws = ws_of(a.ws)
os.makedirs(ws, exist_ok=True)
problems, notes = [], []


def ok(name, good, fix_hint=""):
    print(f"  [{'OK' if good else '!!'}] {name}" + ("" if good else f"  -> {fix_hint}"))
    if not good:
        problems.append(name)
    return good


def ver(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else ""
    except Exception:
        return ""


def winget(pkg):
    if not IS_WIN or not shutil.which("winget"):
        return False
    print(f"  installing {pkg} with winget ...")
    r = subprocess.run(["winget", "install", "-e", "--id", pkg, "--accept-source-agreements", "--accept-package-agreements", "--silent"])
    return r.returncode == 0


def brew(pkg):
    if not shutil.which("brew"):
        return False
    return subprocess.run(["brew", "install", pkg]).returncode == 0


print(f"Toon Shorts doctor  (workspace: {ws})")

# config
c = load_cfg(ws)
if not os.path.exists(cfg_file(ws)):
    c["channel"] = c["channel"] or os.path.basename(ws.rstrip("\\/"))
    save_cfg(ws, c)
    notes.append(f"created {cfg_file(ws)}")

# python + Pillow
try:
    import PIL  # noqa
    ok("Python Pillow", True)
except ImportError:
    if a.fix:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "Pillow"])
    try:
        import PIL  # noqa
        ok("Python Pillow", True)
    except ImportError:
        ok("Python Pillow", False, "pip install Pillow")

# node / npm
nv = ver([exe("node"), "-v"])
if (not nv or int(nv.lstrip("v").split(".")[0]) < 18) and a.fix:
    winget("OpenJS.NodeJS.LTS") or brew("node")
    nv = ver([exe("node"), "-v"])
ok(f"Node.js 18+ ({nv or 'missing'})", bool(nv) and int(nv.lstrip("v").split(".")[0]) >= 18,
   "install Node.js LTS from nodejs.org, then reopen the terminal")
ok("npm", bool(ver([exe("npm"), "-v"])), "comes with Node.js")

# ffmpeg
if not (shutil.which("ffmpeg") and shutil.which("ffprobe")) and a.fix:
    winget("Gyan.FFmpeg") or brew("ffmpeg")
ok("ffmpeg + ffprobe", bool(shutil.which("ffmpeg") and shutil.which("ffprobe")),
   "winget install Gyan.FFmpeg (Windows) / brew install ffmpeg (Mac) / apt install ffmpeg; reopen the terminal")
ok("curl", bool(shutil.which("curl")), "install curl")

# browser
ch = chrome()
if ch:
    ok(f"Chrome ({ch})", True)
else:
    notes.append("Google Chrome not found: Remotion will download its own headless browser on first render (needs internet).")

# disk
try:
    free = shutil.disk_usage(ws).free / 1e9
    ok(f"free space on the workspace drive ({free:.0f} GB)", free >= 15, "free at least 15 GB (renders and temp bundles are big)")
except Exception:
    pass

# Remotion project
proj = project_dir(ws, c)
if not os.path.exists(os.path.join(proj, "package.json")):
    if a.fix:
        print(f"  creating the Remotion project at {proj} ...")
        shutil.copytree(os.path.join(ENGINE, "project"), proj, dirs_exist_ok=True)
        os.makedirs(os.path.join(proj, "src", "videos"), exist_ok=True)
        os.makedirs(os.path.join(proj, "public"), exist_ok=True)
        save_registry(proj, [])
    else:
        ok("Remotion project", False, "run doctor.py --fix")
# make sure our still script is there (new file; never overwrites the user's own scripts)
src_still = os.path.join(ENGINE, "project", "scripts", "toon-stills.mjs")
dst_still = os.path.join(proj, "scripts", "toon-stills.mjs")
if os.path.exists(os.path.join(proj, "package.json")):
    os.makedirs(os.path.dirname(dst_still), exist_ok=True)
    if not os.path.exists(dst_still) or open(dst_still, encoding="utf-8").read() != open(src_still, encoding="utf-8").read():
        shutil.copy(src_still, dst_still)
        notes.append("installed scripts/toon-stills.mjs")
    nm = os.path.join(proj, "node_modules", "remotion")
    if not os.path.exists(nm) and a.fix and nv:
        print("  npm install (first time takes a few minutes) ...")
        env = dict(os.environ, npm_config_cache=os.path.join(ws, ".npm_cache"))
        subprocess.run([exe("npm"), "install", "--no-audit", "--no-fund"], cwd=proj, env=env)
    ok(f"Remotion project + packages ({proj})", os.path.exists(nm), "run doctor.py --fix (needs internet)")
    if not os.path.exists(registry_file(proj)):
        save_registry(proj, load_registry(proj))
        notes.append("created videos.json (composition list) and regenerated src/Root.tsx (old one saved as Root.tsx.orig)")

# key
if a.key_from and os.path.exists(a.key_from):
    k = open(a.key_from, encoding="utf-8").read().strip()
    if k:
        with open(os.path.join(private_dir(ws), "key.txt"), "w", encoding="utf-8") as f:
            f.write(k)
        notes.append("saved the ElevenLabs key to .toon-shorts/key.txt")
ok("ElevenLabs API key", bool(api_key(ws)),
   "set env ELEVENLABS_API_KEY or put the key in <ws>/.toon-shorts/key.txt (ask the user to paste it)")

for n in notes:
    print("  note:", n)
print("READY" if not problems else "NOT READY: " + ", ".join(problems))
sys.exit(0 if not problems else 1)
