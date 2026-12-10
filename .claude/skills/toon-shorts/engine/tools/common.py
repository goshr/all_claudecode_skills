"""Shared helpers for the Toon Shorts tools (config, paths, keys, browser, ffmpeg)."""
import json, os, re, shutil, subprocess, sys, platform

TOOLS = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(TOOLS)
SKILL = os.path.dirname(ENGINE)
IS_WIN = platform.system() == "Windows"

VOICE_DEFAULT = {"id": "Dslrhjl3ZpzrctukrQSN", "name": "Brad - Clear Narrator for Documentary", "model": "eleven_multilingual_v2",
                 "stability": 0.55, "similarity": 0.8, "style": 0.15, "speed": 1.2}
CFG_DEFAULT = {"channel": "", "project": "cartoon3d", "voice": VOICE_DEFAULT, "used_titles": [], "videos": []}


def ws_of(arg):
    return os.path.abspath(arg or os.getcwd())


def cfg_file(ws):
    return os.path.join(ws, "toon-shorts.json")


def load_cfg(ws):
    c = json.loads(json.dumps(CFG_DEFAULT))
    p = cfg_file(ws)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for k, v in d.items():
            if k == "voice" and isinstance(v, dict):
                c["voice"].update(v)
            else:
                c[k] = v
    return c


def save_cfg(ws, c):
    with open(cfg_file(ws), "w", encoding="utf-8") as f:
        json.dump(c, f, indent=2, ensure_ascii=False)


def project_dir(ws, c=None):
    c = c or load_cfg(ws)
    p = c.get("project") or "cartoon3d"
    return p if os.path.isabs(p) else os.path.join(ws, p)


def private_dir(ws):
    d = os.path.join(ws, ".toon-shorts")
    os.makedirs(d, exist_ok=True)
    return d


def api_key(ws):
    """ElevenLabs key: env ELEVENLABS_API_KEY, else <ws>/.toon-shorts/key.txt. Never print it."""
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if k:
        return k
    p = os.path.join(ws, ".toon-shorts", "key.txt")
    if os.path.exists(p):
        return open(p, encoding="utf-8").read().strip()
    return ""


def tmp_dir(ws, name):
    d = os.path.join(ws, "remotion-tmp", name)
    os.makedirs(d, exist_ok=True)
    return d


def chrome():
    env = os.environ.get("CHROME")
    if env and os.path.exists(env):
        return env
    cands = []
    if IS_WIN:
        for base in [os.environ.get("PROGRAMFILES", r"C:\Program Files"), os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                     os.environ.get("LOCALAPPDATA", "")]:
            if base:
                cands.append(os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"))
    elif platform.system() == "Darwin":
        cands.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    else:
        for n in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]:
            w = shutil.which(n)
            if w:
                cands.append(w)
    for c in cands:
        if c and os.path.exists(c):
            return c.replace("\\", "/")
    return None


def exe(name):
    """Resolve npx/npm/node on Windows (.cmd shims)."""
    if IS_WIN:
        for n in [name + ".cmd", name + ".exe", name]:
            w = shutil.which(n)
            if w:
                return w
    return shutil.which(name) or name


def run(cmd, cwd=None, env=None, check=True, capture=False):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=capture, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        if capture:
            sys.stderr.write((r.stdout or "")[-3000:] + (r.stderr or "")[-3000:])
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(map(str, cmd))[:300]}")
    return r


def ffmpeg(args, check=True):
    return run(["ffmpeg", "-hide_banner", "-v", "error", "-y", *args], check=check)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else -70.0


def total_frames(project, slug):
    p = os.path.join(project, "src", "videos", slug, "story.ts")
    m = re.search(r"export const TOTAL\s*=\s*(\d+)", open(p, encoding="utf-8").read())
    if not m:
        raise SystemExit(f"TOTAL not found in {p}")
    return int(m.group(1))


# ---------------- composition registry (src/Root.tsx is generated from videos.json) ----------------
def registry_file(project):
    return os.path.join(project, "videos.json")


def load_registry(project):
    p = registry_file(project)
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    # first run on an existing project: read the hand-written Root.tsx
    root = os.path.join(project, "src", "Root.tsx")
    reg = []
    if os.path.exists(root):
        t = open(root, encoding="utf-8").read()
        comp_slug = {}
        for m in re.finditer(r'import \{\s*BridgeShort(?:\s+as\s+(\w+))?\s*,\s*BRIDGE_FRAMES(?:\s+as\s+\w+)?\s*\}\s*from\s*"\./videos/([\w-]+)/Bridge"', t):
            comp_slug[m.group(1) or "BridgeShort"] = m.group(2)
        for m in re.finditer(r'<Composition\s+id="(\w+)"\s+component=\{(\w+)\}', t):
            if m.group(2) in comp_slug:
                reg.append({"slug": comp_slug[m.group(2)], "comp": m.group(1)})
    return reg


def save_registry(project, reg):
    with open(registry_file(project), "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2)
    root = os.path.join(project, "src", "Root.tsx")
    if os.path.exists(root) and not os.path.exists(root + ".orig"):
        shutil.copy(root, root + ".orig")
    lines = ['// GENERATED by toon-shorts (tools/new_video.py) from videos.json - edit videos.json, not this file.',
             'import React from "react";', 'import { Composition } from "remotion";']
    for i, v in enumerate(reg):
        lines.append(f'import {{ BridgeShort as C{i}, BRIDGE_FRAMES as F{i} }} from "./videos/{v["slug"]}/Bridge";')
    lines.append("")
    lines.append("export const Root: React.FC = () => (")
    lines.append("  <>")
    for i, v in enumerate(reg):
        lines.append(f'    <Composition id="{v["comp"]}" component={{C{i}}} durationInFrames={{F{i}}} fps={{30}} width={{1080}} height={{1920}} />')
    lines.append("  </>")
    lines.append(");")
    with open(root, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
