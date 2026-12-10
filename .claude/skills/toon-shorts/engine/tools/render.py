"""Final 2K render + audio mux + phone copy + automatic checks. Only ONE render runs at a time (lock file); others wait.
python render.py --ws <ws> --slug <slug> --name <Output_File_Name> [--comp Comp] [--concurrency 2]
writes <ws>/<slug>/<name>.mp4 (1440x2560), <name>_phone.mp4 (<30 MB), qa/render_check.jpg, qa/render_report.txt
Run it in the background (it takes ~10-50 min depending on the GPU and on other renders)."""
import argparse, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
from sheet import make_sheet

ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None)
ap.add_argument("--slug", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--comp", default=None)
ap.add_argument("--concurrency", type=int, default=2)
ap.add_argument("--skip-render", action="store_true", help="reuse <slug>_raw.mp4 (only redo mux/phone/checks)")
a = ap.parse_args()
ws = ws_of(a.ws)
c = load_cfg(ws)
proj = project_dir(ws, c)
comp = a.comp or next((v["comp"] for v in load_registry(proj) if v["slug"] == a.slug), None)
if not comp:
    raise SystemExit(f"no composition for {a.slug}")
vd = os.path.join(ws, a.slug)
raw = os.path.join(vd, f"{a.slug}_raw.mp4")
final = os.path.join(vd, f"{a.name}.mp4")
phone = os.path.join(vd, f"{a.name}_phone.mp4")
qa = os.path.join(vd, "qa")
os.makedirs(qa, exist_ok=True)


def pid_alive(pid):
    try:
        if IS_WIN:
            r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
            return str(pid) in r.stdout
        os.kill(pid, 0)
        return True
    except Exception:
        return False


lock = os.path.join(private_dir(ws), "render.lock")
if not a.skip_render:
    waited = 0
    while os.path.exists(lock):
        try:
            other = int(open(lock).read().split()[0])
        except Exception:
            other = -1
        if other <= 0 or not pid_alive(other):
            break
        if waited % 300 == 0:
            print(f"waiting for another render (pid {other}) to finish ...", flush=True)
        time.sleep(30)
        waited += 30
        if waited > 4 * 3600:
            raise SystemExit("waited 4 h for the render lock - check for a stuck render")
    open(lock, "w").write(f"{os.getpid()} {a.slug}")
    try:
        tmp = tmp_dir(ws, "render-" + a.slug)
        env = dict(os.environ, TEMP=tmp, TMP=tmp, TMPDIR=tmp)
        base = [exe("npx"), "remotion", "render", "src/index.ts", comp, raw.replace("\\", "/"), "--scale", "1.3333", "--gl=angle",
                "--timeout=300000", "--crf", "16", "--log=error"]
        ch = chrome()
        if ch:
            base += ["--browser-executable", ch]
        ok = False
        for conc in [a.concurrency, 1]:
            print(f"rendering {comp} (concurrency {conc}) ...", flush=True)
            r = subprocess.run(base + [f"--concurrency={conc}"], cwd=proj, env=env)
            if r.returncode == 0 and os.path.exists(raw):
                ok = True
                break
            print("render failed, retrying with concurrency 1 ...", flush=True)
        if not ok:
            raise SystemExit("render failed twice - run stills for the failing frames and check `npx tsc --noEmit -p .`")
        shutil.rmtree(tmp, ignore_errors=True)
    finally:
        try:
            if open(lock).read().split()[0] == str(os.getpid()):
                os.remove(lock)
        except Exception:
            pass

# mux (Remotion writes a silent/voice-only track: always replace it with the mix)
audio = os.path.join(vd, "audio", "mix.wav")
if not os.path.exists(audio):
    audio = os.path.join(vd, "voice", "voice.wav")
    print("WARN: audio/mix.wav missing - using the bare voice")
ffmpeg(["-i", raw, "-i", audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", final])
d = duration(final)
vbit = int(max(1200, min(4500, (27 * 8e6 / max(d, 1)) / 1000 - 170)))
ffmpeg(["-i", final, "-vf", "scale=1080:1920", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vbit}k", "-maxrate", f"{int(vbit * 1.2)}k",
        "-bufsize", f"{vbit * 2}k", "-c:a", "aac", "-b:a", "160k", phone])

# checks
tiles = []
for i in range(12):
    t = (i + 0.5) * d / 12
    p = os.path.join(qa, f"rc_{int(t * 30)}.jpg")
    ffmpeg(["-ss", f"{t:.2f}", "-i", phone, "-frames:v", "1", "-vf", "scale=360:-1", p], check=False)
    tiles.append(p)
make_sheet(tiles, os.path.join(qa, "render_check.jpg"), 6, w=240)
for p in tiles:
    try:
        os.remove(p)
    except OSError:
        pass
det = subprocess.run(["ffmpeg", "-hide_banner", "-i", phone, "-vf", "blackdetect=d=0.2:pix_th=0.06,freezedetect=n=0.002:d=0.6",
                      "-an", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", det)
freezes = re.findall(r"freeze_start: ([\d.]+)", det)
L = lufs(final)
size = os.path.getsize(phone) / 1e6
rep = [f"final  {final}  ({os.path.getsize(final) / 1e6:.0f} MB, {d:.2f} s)", f"phone  {phone}  ({size:.1f} MB)",
       f"loudness {L:.1f} LUFS (target -14 +-1)", f"black spans: {blacks or 'none'}", f"frozen spans >=0.6 s at: {freezes or 'none'}",
       f"check sheet: {os.path.join(qa, 'render_check.jpg')}"]
if abs(L + 14) > 1.5:
    rep.append("WARN: loudness off target")
if size > 30:
    rep.append("WARN: phone copy over 30 MB")
open(os.path.join(qa, "render_report.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep))
for v in c.get("videos", []):
    if v.get("slug") == a.slug:
        v["status"] = "rendered"
        v["file"] = final
save_cfg(ws, c)
