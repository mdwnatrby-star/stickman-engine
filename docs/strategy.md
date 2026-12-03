# Strategy

Goal: an installable factory that an outside agent can run daily ("make N videos on channel X") with no human review, producing videos that differ from each other in substance, not only in skin.

## Principles
1. Substance first. Every video starts from a distinct real source (today's Wikipedia events, category members, random articles) and must carry names and numbers from it. The script is a retelling, measured against the source for copying.
2. Variety by composition. Scene sequence, characters, hue, palette, pacing are generated from seeded rules. No list of templates.
3. Silent self-steering. Similarity (fingerprints, 92 bytes per video) and weak-result review run inside the generator and quietly re-compose. The person using the tool is never asked or warned.
4. Free and local. Voice, timing, rendering run on CPU. The only network calls are Wikipedia and a free LLM endpoint.
5. Policy text is quoted, not paraphrased (docs/youtube-policy.md; check.py prints rule lines verbatim).

## Next steps (in order)
1. Quality of scripts: gate on the share of lines with a source-specific fact, regenerate topics that give few specifics (done as steering; next: skip the topic and pick another instead of using the best bad attempt).
2. Better scene variety: more scene kinds (map pan, list reveal, split timeline, object demo), second character look beyond colors, props that follow nouns in the line.
3. Better timing: replace tiny.en word alignment with a larger model or forced alignment so captions never interpolate.
4. Topic engine: more sources with real stories (Wikipedia featured articles, historical case files, public-domain texts). Keep dedup by title and by script fingerprint.
5. Rolling evaluation: after each batch, write a one-page report (durations, similarity, weak points) to videos/<date>/report.txt and use it to tune parameters.
6. Operations: a daily command and a log of what each run changed. No publishing step is built in; the tool makes videos.

## Self-review cadence
After every batch: read review.txt of each video, look at one frame sheet, log mistakes and fixes in docs/critique-log.md, then change code. A follow-up task is scheduled for this.
