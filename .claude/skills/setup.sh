#!/usr/bin/env bash
# One-time setup in a new session (Claude runs this): bash .claude/skills/setup.sh
# Safe to run again: each step skips what is already installed.
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
ok(){ echo "  [ok] $*"; }; warn(){ echo "  [!!] $*"; }

echo "== system packages (ffmpeg, pango, xvfb)"
need=""; for p in ffmpeg xvfb libpango1.0-dev pkg-config libegl1 fonts-dejavu; do dpkg -s $p >/dev/null 2>&1 || need="$need $p"; done
if [ -n "$need" ]; then (apt-get install -y -q $need >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q $need >/dev/null 2>&1)) && ok "installed$need" || warn "apt install failed:$need"; else ok "present"; fi

echo "== Python for the TechCM 2D engine (deepgulp films)"
pip install -q pycairo numpy scipy faster-whisper >/dev/null 2>&1 && ok "pycairo numpy scipy faster-whisper" || warn "pip failed"
pip install -q opencv-python-headless yt-dlp >/dev/null 2>&1 && ok "opencv yt-dlp (youtube-seo-skills)" || warn "opencv/yt-dlp failed"

echo "== stickman skill runtime"
( cd "$HERE/directing-stickman-videos" && npm ci --no-audit --no-fund >/dev/null 2>&1 && node scripts/autopilot.mjs doctor >/dev/null 2>&1 ) && ok "directing-stickman-videos" || warn "stickman npm ci failed"

echo "== Agent Reach CLI (v1.6.1 wheel; the PyPI package of that name is a different project)"
W="$HERE/agent-reach/dist/agent_reach-1.6.1-py3-none-any.whl"
(uv tool install --force "$W" >/dev/null 2>&1 || pip install -q "$W" >/dev/null 2>&1) && ok "agent-reach" || warn "agent-reach failed"

echo "== claude-seo (website SEO skills, installs into ~/.claude/skills because its files point there)"
if [ ! -x "$HOME/.claude/skills/seo/scripts/claude-seo" ]; then
  T=$(mktemp -d); git clone -q --depth 1 --branch v2.7.1 https://github.com/AgriciDaniel/claude-seo "$T/cs" \
    && ( cd "$T/cs" && bash install.sh >/tmp/claude_seo_install.log 2>&1 ); rm -rf "$T"
fi
[ -x "$HOME/.claude/skills/seo/scripts/claude-seo" ] && ok "claude-seo" || warn "claude-seo, see /tmp/claude_seo_install.log"

echo "== ManimGL (repos/manim)"
python3 -c "import manimlib" 2>/dev/null || pip install -q "$ROOT/repos/manim" >/dev/null 2>&1
python3 -c "import manimlib" 2>/dev/null && ok "manimgl (render: xvfb-run -a manimgl scene.py Name -w --hd)" || warn "manimgl failed"

echo "== OpenMontage (repos/OpenMontage)"
OM="$ROOT/repos/OpenMontage"
if [ ! -d "$OM/.venv" ]; then ( cd "$OM" && make setup >/tmp/om_setup.log 2>&1 ); fi
[ -d "$OM/.venv" ] && ok "OpenMontage (zero-key demo: cd repos/OpenMontage && .venv/bin/python render_demo.py world-in-numbers)" || warn "OpenMontage, see /tmp/om_setup.log"

echo "== HyperFrames and Remotion CLIs come from npx on first use; Remotion uses the pre-installed headless Chrome when present"
echo "setup done"
