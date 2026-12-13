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

echo "== YouTube research tools (repos/yt-dlp, repos/markitdown, repos/ytb-research-skills)"
pip install -q -r "$ROOT/repos/ytb-research-skills/requirements.txt" >/dev/null 2>&1 && pip install -q "$ROOT/repos/yt-dlp" "$ROOT/repos/markitdown/packages/markitdown[all]" >/dev/null 2>&1 \
  && ok "yt-dlp, markitdown, ytb-research tools (YouTube may ask cloud sessions to sign in)" || warn "pip failed"

echo "== Manim Community (repos/manim-community, command: manim; ManimGL above is manimgl)"
if ! command -v manim >/dev/null; then
  dpkg -s libcairo2-dev >/dev/null 2>&1 || apt-get install -y -q libcairo2-dev >/dev/null 2>&1
  # srt fails to build with Ubuntu's old setuptools unless built in isolation
  pip install -q --use-pep517 srt >/dev/null 2>&1; pip install -q "$ROOT/repos/manim-community" >/dev/null 2>&1
fi
command -v manim >/dev/null && ok "manim (render: manim -ql scene.py Name; LaTeX not installed)" || warn "manim community failed"

echo "== claude-animation-skills kit (repos/claude-animation-skills: /graph, /map-route, /stick-figure ...)"
AK="$ROOT/repos/claude-animation-skills/kit"
# fonts and the example voice are LFS files; a plain clone leaves pointers that break every render
( cd "$ROOT" && git lfs pull --include "repos/claude-animation-skills/**" ) >/dev/null 2>&1
# GSAP from npm (cdnjs is blocked here)
if [ ! -s "$AK/vendor/gsap.min.js" ]; then
  T=$(mktemp -d); ( cd "$T" && npm pack -s gsap@3.12.5 >/dev/null && tar xzf gsap-3.12.5.tgz ) \
    && mkdir -p "$AK/vendor" && cp "$T/package/dist/gsap.min.js" "$AK/vendor/"; rm -rf "$T"
fi
# the kit's Playwright 1.49 wants chromium-1148 / ffmpeg-1010 (its CDN is blocked): point them at the pre-installed browser
PB=/opt/pw-browsers
if [ -d "$PB" ]; then
  C=$(ls -d "$PB"/chromium-[0-9]*/chrome-linux64 2>/dev/null | grep -v 1148 | tail -1)
  S=$(ls "$PB"/chromium_headless_shell-[0-9]*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | grep -v 1148 | tail -1)
  F=$(ls -d "$PB"/ffmpeg-[0-9]* 2>/dev/null | grep -v 1010 | tail -1)
  [ -n "$C" ] && mkdir -p "$PB/chromium-1148" && ln -sfn "$C" "$PB/chromium-1148/chrome-linux" && touch "$PB/chromium-1148/INSTALLATION_COMPLETE"
  [ -n "$S" ] && mkdir -p "$PB/chromium_headless_shell-1148/chrome-linux" && ln -sf "$S" "$PB/chromium_headless_shell-1148/chrome-linux/headless_shell" \
    && touch "$PB/chromium_headless_shell-1148/INSTALLATION_COMPLETE"
  [ -n "$F" ] && mkdir -p "$PB/ffmpeg-1010" && ln -sf "$F"/* "$PB/ffmpeg-1010/"
fi
bash "$AK/setup.sh" --voice >/tmp/anim_setup.log 2>&1
[ -s "$AK/vendor/gsap.min.js" ] && [ -d "$AK/models" ] && ok "animation kit (all 11 skills, voice + word timings)" \
  || warn "animation kit incomplete, see /tmp/anim_setup.log"

echo "== Blender (Ubuntu package; its Cycles has no denoiser, set use_denoising=False)"
command -v blender >/dev/null || apt-get install -y -q --no-install-recommends blender >/dev/null 2>&1
command -v blender >/dev/null && ok "$(blender --version 2>/dev/null | head -1)" || warn "blender failed"

if [ "${1:-}" = "--ffmpeg" ]; then
  echo "== FFmpeg 9.1 from source into /usr/local (about 6 minutes; Ubuntu's ffmpeg stays as fallback)"
  if ! ffmpeg -version 2>/dev/null | grep -q 'version n9.1'; then
    apt-get install -y -q nasm libx264-dev libx265-dev libvpx-dev libopus-dev libmp3lame-dev libfreetype-dev libass-dev \
      libfontconfig-dev libharfbuzz-dev libfribidi-dev libdav1d-dev libsvtav1enc-dev libvorbis-dev libwebp-dev >/dev/null 2>&1
    T=$(mktemp -d); git clone -q --depth 1 --branch n9.1 https://github.com/FFmpeg/FFmpeg.git "$T/ff" && ( cd "$T/ff" \
      && ./configure --prefix=/usr/local --enable-gpl --enable-version3 --enable-libx264 --enable-libx265 --enable-libvpx \
         --enable-libopus --enable-libmp3lame --enable-libfreetype --enable-libass --enable-libfontconfig --enable-libharfbuzz \
         --enable-libfribidi --enable-libdav1d --enable-libsvtav1 --enable-libvorbis --enable-libwebp \
      && make -j"$(nproc)" && make install ) >/tmp/ffmpeg_build.log 2>&1; rm -rf "$T"; hash -r
  fi
  ffmpeg -version 2>/dev/null | grep -q 'version n9.1' && ok "ffmpeg 9.1" || warn "ffmpeg build failed, see /tmp/ffmpeg_build.log"
fi

echo "== HyperFrames and Remotion CLIs come from npx on first use; Remotion uses the pre-installed headless Chrome when present"
echo "   (if Remotion cannot download its browser: --browser-executable=/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell)"
echo "== TubeLab skills need the TubeLab connector (paid, OAuth); OpenMotion needs its cloud MCP (OAuth)"
echo "setup done"
