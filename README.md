# stickman-engine

An installable video factory. Point an outside agent at this repo, say "make 4 videos a day on channel X", and it needs nothing else: no review, no prompts, no questions.

```
bash bin/make-videos --channel channel.json --count 4
```

Each video: a real topic found from a real source, a script written from that source's facts, a composed scene structure, a voice, rendered stick-figure animation (drawn in code), a self-review, and a saved fingerprint. 720x1280, about 75 seconds.

## Philosophy
1. **The channel is an identity, not a prompt.** `channel.json` holds niche, audience, voice and several distinct series. Videos rotate through series, so a day of four videos is four different kinds of video.
2. **Fresh topics come from real sources, found by code.** `scripts/topics.py` takes today's Wikipedia "on this day", category members, or random articles, skips anything already used (`videos/topics_done.txt`), and needs an article with enough facts. Every video starts from a different real story or question. No LLM tokens are spent on finding topics.
3. **Variety is composed, not picked from a list.** `compose()` in `scripts/gen.py` builds each video's scene sequence from weighted rules (never the same scene kind twice in a row, runs of steps or timeline stages, a title before numbered points, 9-12 scenes), then a seeded hue gives the characters' shirt, cap and accent colors, plus palette, number of characters, voice speed and pause length. Scene kinds: hook, story, duo (two characters), compare (myth vs fact), stat (animated number), timeline, step, title, cta. There is no list of templates to run out of.
4. **The script is a retelling of the source.** The LLM (free, no key) gets the source text and the composed scene order, and fills in words only. Code measures how much of the source it copied and how many lines carry real names or numbers.
5. **Similarity is plain code, silent, and steers.** Each video leaves a 92-byte fingerprint in `videos/fingerprints.bin` (scene-type letters, hue, palette, speed, 32-slot minhash of the lines' word pairs). A new script is compared against all of them with integer loops (5000 videos in about 0.1 s). If it is too close, generation quietly re-composes and rewrites with a different angle. It never refuses and never shows the user anything.
6. **Self-review loop.** After rendering, `scripts/check.py` measures length, loudness, caption fit, frozen scenes, word-timing fallbacks, and writes `review.txt`. If something is weak, `make_videos.py` regenerates that video on its own (up to 3 tries). Nothing waits for a human.
7. **YouTube's conditions are kept exactly as written.** `docs/youtube-policy.md` is the fetched page, unmodified, with the fetch date. `check.py` reads the rule lines from that file and prints each one verbatim next to what it measured for the video. Rules are never paraphrased.
8. **Free to run.** Kokoro-82M voice (CPU), faster-whisper for word timing, headless Chrome for frames, ffmpeg. No GPU, no paid API.

## Layout
- `bin/make-videos`, `scripts/make_videos.py` entry point. `channel.json` channel identity.
- `scripts/topics.py` topic engine. `scripts/gen.py` source -> composed spec -> script. `scripts/fp.py` fingerprints and similarity.
- `engine/engine.js` figure and renderer; `engine/library.js` poses, expressions, props; `engine/templates.js` generic scene renderers and icon set.
- `scripts/tts.py`, `mix.py`, `render.mjs`, `build.sh`, `build_parallel.sh` (stages audio / render in parallel Chrome processes / encode), `check.py`, `check.mjs`.
- `videos/` output: per video `lines.json`, `scenes.js` (generated), `meta.json`, `source.txt`, `review.txt`, `out.mp4`.

## Setup
```
npm i puppeteer-core ; pip install kokoro-onnx soundfile faster-whisper numpy pillow
# Kokoro models (kokoro-v1.0.onnx, voices-v1.0.bin): github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0 -> $KOKORO_DIR (default /tmp/kk)
```
Needs Google Chrome at /usr/bin/google-chrome, ffmpeg, Python 3.10+, node 20+.

## Known weak spots
Icons are a fixed set of 19 drawings, so an icon does not always match the topic. Word timing falls back to interpolation on some lines. Facts come from the source article and a free LLM retelling; they are not independently verified.
`videos/passwords` and `videos/scam-text` are hand-scripted early videos kept as examples.

## State that survives a fresh clone
`state/<channel-name>/index.tsv` is the dedupe index: one text line per finished video (184 hex chars = the 92-byte fingerprint, a tab, the title). `state/<channel-name>/topics_done.txt` lists topics already used or rejected, and `rejects.tsv` says why a draft was dropped. These are plain text, so they diff and merge in git. Commit them after each run (`git add state && git commit`); the next clone starts with the same memory.

## Claim support
Each video gets `claims.json` and `claims.txt`: every factual sentence of the script, the source sentence it matches, and a verdict. A factual sentence needs its numbers to appear in the source, its proper names to appear in the source, and enough shared content words with one source sentence. Unsupported sentences make the draft not ready: it is rewritten, and if it still fails the topic is dropped and the next topic is tried. This is word overlap. It cannot catch a sentence that reuses source words but changes the meaning, so it narrows the risk of invented facts and does not remove it.

## Optional Gemini voice
Default voice is Kokoro on CPU, no key. To try Gemini TTS: `export TTS_BACKEND=gemini GEMINI_API_KEY=...` (key from the environment only, never stored in the repo). If the key is missing, the SDK is missing, or the API fails (429 after retries or any error), the whole video is voiced again with Kokoro so a video never mixes two voices. The backend used is recorded in `timeline.json` as `tts_backend`. Needs `pip install google-genai`. The success path has only been tested against a mock, not the real API.
