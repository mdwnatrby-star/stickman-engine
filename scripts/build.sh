#!/bin/bash
# usage: scripts/build.sh <videoDir> [voice]   -> <videoDir>/out.mp4
set -e;D=$1
[ -f $D/timeline.json ] && [ -z "$REVOICE" ] || python3 scripts/tts.py $D ${2:-am_michael} ${SPEED:-1.0}
python3 scripts/mix.py $D
node scripts/render.mjs $D full
ffmpeg -y -loglevel error -framerate 24 -i $D/build/frames/f%04d.png -i $D/build/mix.wav -c:v libx264 -pix_fmt yuv420p -crf 18 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 160k -ar 44100 -shortest -movflags +faststart $D/out.mp4
echo done $D/out.mp4
