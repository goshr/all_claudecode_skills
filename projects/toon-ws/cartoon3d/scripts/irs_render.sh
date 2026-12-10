#!/bin/bash
# Resumable CPU render of the IRS short at 1080x1920: 120-frame chunks (skipped when already done), lens blur off
# (SwiftShader cost), then concat into <ws>/irs/irs_raw.mp4 for render.py --skip-render (mux, phone copy, checks).
set -e
cd "$(dirname "$0")/.."
export PATH=/opt/node22/bin:$PATH TMPDIR=$PWD/../remotion-tmp/rt
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
OUT=../irs/chunks; mkdir -p $OUT $TMPDIR
rm -rf ../remotion-tmp/bundle && npx remotion bundle src/index.ts --out-dir ../remotion-tmp/bundle --log=error >/dev/null
TOTAL=$(grep -oP 'export const TOTAL = \K\d+' src/videos/irs/story.ts)
for ((a=0; a<TOTAL; a+=120)); do
  b=$((a+119)); ((b>=TOTAL)) && b=$((TOTAL-1)); f=$(printf "$OUT/c_%04d.mp4" $a)
  [ -s "$f" ] && continue
  echo "$(date +%T) chunk $a-$b"
  npx remotion render ../remotion-tmp/bundle IrsShort "$f.tmp.mp4" --frames=$a-$b --scale 1 --muted --crf 16 \
    --props '{"post":{"lens":false,"pre":false}}' --gl=swangle --concurrency=1 --browser-executable $B --timeout=300000 --log=error
  mv "$f.tmp.mp4" "$f"
done
ls $OUT/c_*.mp4 | sed "s|.*/|file '|; s|$|'|" > $OUT/list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i $OUT/list.txt -c copy ../irs/irs_raw.mp4
echo "$(date +%T) DONE $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 ../irs/irs_raw.mp4) frames"
