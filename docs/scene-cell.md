# Scene cell: no templates (Med, 9 Dec)

Rule: no fixed card types in the video path. Every scene of every video is drawn by a creative model from that video's script line, and the visual identity (palette, background, mood, figure staging, motion, camera) is decided per video by a look cell. The engine is an executor.

## Pieces
1. Look cell (scripts/look_cell.py): one model call per video, from topic and script. Returns palette, mood, figure colours, ground, camera, staging, motion. No shared default look.
2. Scene cell (scripts/scene_cell.py): one call per script line. Returns a scene spec of generic primitives: rect, circle, ellipse, line, poly, SVG path, text, stick figure (pose or keyframes), with position, scale, rotation, alpha, timing, motion.
3. Self-critique (scripts/paint.py): the scene is rendered, the same Gemini model sees its own still and redraws once or keeps it. A creative step, not a rule. NVIDIA models are text-only here, so their scenes skip this and the report says "skipped".
4. Paint step (scripts/paint.py): runs the look cell, then all scene calls in parallel across providers. A scene that fails on one provider is retried on the others. If a line can't be drawn, the video fails and stays unpublished, with the reason in paint_report.json. No fallback exists.
5. Engine (engine/templates.js, engine/engine.js): draws the specs. Only shared UI left: caption pill and top progress bar.
6. Technical checks only (scene_cell.sanitize, approve.py scenes): valid JSON, known primitives, numbers in range, nothing wholly off screen, one valid free scene per line, look.json present. No taste rules.

## Removed from the video path
Card types hook, story, title, step, cta, compare, stat, timeline, duo. The icon set, keycard and badge helpers. The shared pastel palette, the dot/grid background decoration and the shared floor strip. The script writer (gen.py) still plans a scene-type sequence, used only as script structure. Visuals ignore it.

## Measured (our own measurement, Octopus stand-in lines, CI)
- Run 48198816432 (single router, one provider at a time, 240 s budget): Gemini models were rate limited (HTTP 429) and drew 0 of 3; mistral-large-4 timed out; nemotron-3-ultra drew 2 of 3 in about 4 minutes.
- Run 48209309822 (parallel across providers, retry on others): look cell and 3 of 3 scenes drawn on the first attempt in 403 s (gemini-3.5-flash and gemini-3-flash-preview). One run only, so reliability is not shown.
- Quality seen in the frames: scene 1 clearly an octopus. Scene 2 the dog barely readable. Scene 3 reads more like a jellyfish, a label touches the arms, figure legs low contrast on a dark background. This is why the self-critique pass exists. Its measured effect is in the next run.
- Sheet: labs/paint/sheet.png.

## Status
Wired into the daily path (make_videos.py). Nothing is published without Main's confirmation. Pre-review renders are workflow artifacts only (no releases).
