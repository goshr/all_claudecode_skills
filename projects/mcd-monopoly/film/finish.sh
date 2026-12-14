#!/usr/bin/env bash
# bash finish.sh <silent.mp4> <out.mp4> [video-bitrate e.g. 26M]   (audio: one linear gain to ~-14 LUFS + -1 dBFS limiter)
set -e; V="$1"; O="$2"; BR="${3:-}"
I=$(ffmpeg -nostats -i mix_raw.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(-14 - ($I))")
ffmpeg -v error -y -i mix_raw.wav -af "volume=${G}dB,alimiter=limit=0.891:level=false" -ar 48000 mix.wav
if [ -n "$BR" ]; then
  ffmpeg -v error -y -i "$V" -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v "$BR" -maxrate "$BR" -bufsize 60M -pix_fmt yuv420p -c:a aac -b:a 320k -shortest -movflags +faststart "$O"
else
  ffmpeg -v error -y -i "$V" -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$O"
fi
ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height -of compact "$O"
echo "--- QA"; ffmpeg -i "$O" -vf "freezedetect=n=0.0005:d=0.4,blackdetect=d=0.05" -an -f null - 2>&1 | grep -E "freeze_start|black_start" || true
ffmpeg -i "$O" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
