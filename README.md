# stickman-engine

Code-driven 2D stick-figure explainer videos. Everything visual is drawn in code (canvas in headless Chrome). AI is used for the voice only (Kokoro-82M, Apache-2.0, free, CPU). No generative video.

## Layout
- `engine/engine.js` figure renderer (acting layer: breathing, sway, gestures while talking, blink, eye look, expressions), props, captions with real word timing, render loop.
- `engine/library.js` reusable library: `EXPR` (neutral, happy, sad, worried, angry, surprised, smug, thinking, relieved, sly), `POSES` (idle, point_left, point_up, shrug, present, stop, shock, facepalm, thinking, cheer, thumbsup, crossed, slump, phone...), `act()` pose timeline by name, `walk()`, `WT()` (time of a spoken word), props (door, key, speed lines, zzz).
- `scripts/tts.py` Kokoro voice per line + faster-whisper word alignment -> `timeline.json`.
- `scripts/mix.py` voice + soft pad + synthesized SFX (`sfx.json`).
- `scripts/render.mjs` frame renderer, `scripts/build.sh` full build -> `out.mp4`.
- `videos/<name>/` `lines.json` (script), `scenes.js` (one function per spoken line), `sfx.json`.

## Build
```
npm i puppeteer-core ; pip install kokoro-onnx soundfile faster-whisper numpy pillow
# models: kokoro-v1.0.onnx + voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx (release model-files-v1.0) -> $KOKORO_DIR
scripts/build.sh videos/passwords am_michael
```
Needs Google Chrome at /usr/bin/google-chrome, ffmpeg, node 20+. Scene N covers spoken line N; scene 0 starts at t=0.
`videos/scam-text` is the older video (Piper voice timeline kept as-is).
