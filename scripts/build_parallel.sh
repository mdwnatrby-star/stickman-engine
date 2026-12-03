#!/bin/bash
# usage: STAGE=audio|render|encode scripts/build_parallel.sh <videoDir> [voice]   (JOBS=4 parallel Chrome processes)
# Same result as build.sh, split in stages so each stage fits a short-lived shell.
set -e;D=$1;J=${JOBS:-4}
case $STAGE in
audio) python3 scripts/fit_audio.py $D ${2:-am_michael} ${SPEED:-1.0} ${GAP:-0.5}; python3 scripts/mix.py $D;;
render) N=$(python3 -c "import json;print(round(json.load(open('$D/timeline.json'))['end']*24))")
 node scripts/render.mjs $D full 0 0 >/dev/null 2>&1 || true   # prepares page.html, clears frames
 rm -rf $D/build/frames; mkdir -p $D/build/frames
 S=$(( (N+J-1)/J )); for i in $(seq 0 $((J-1))); do a=$((i*S)); b=$(( (i+1)*S )); [ $b -gt $N ] && b=$N; [ $a -lt $N ] && node scripts/render.mjs $D full $a $b keep & done; wait
 echo frames $(ls $D/build/frames | wc -l) of $N;;
encode) ffmpeg -y -loglevel error -framerate 24 -i $D/build/frames/f%04d.png -i $D/build/mix.wav -c:v libx264 -pix_fmt yuv420p -crf 18 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 160k -ar 44100 -shortest -movflags +faststart $D/out.mp4; echo done $D/out.mp4;;
esac
