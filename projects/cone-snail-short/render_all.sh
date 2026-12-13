#!/bin/bash
# Renders every shot's frames into frames/ (global frame numbers), skipping shots already done.
cd "$(dirname "$0")"
B=/opt/blender/blender-4.2.5-linux-x64/blender
export RW=${RW:-540} RH=${RH:-960} SAMPLES=${SAMPLES:-12}
mkdir -p frames logs
for s in $(python3 -c "import re;print(' '.join(re.findall(r'^def (s\d\d_\w+)\(', open('shots.py').read(), re.M)))"); do
  [ -f logs/$s.done ] && continue
  echo "$(date +%T) start $s"
  $B -b -P shots.py -- $s render $PWD/frames > logs/$s.log 2>&1 && touch logs/$s.done || echo "FAILED $s"
done
echo "$(date +%T) ALL DONE"
