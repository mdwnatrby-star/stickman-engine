# Scene cell: no templates (Med, 9 Dec)

Rule: no fixed card types in the video path. No hook, myth/fact, stat, title, text card or badge layouts. Every scene of every video is drawn by a creative model from that video's script line. The engine is an executor.

## Pieces
1. Look cell (one model call per video): from the topic and script it decides palette, background, mood, how the figure is staged, motion style. Output is a small JSON "look". There is no shared default look.
2. Scene cell (one call per script line): returns a scene spec: shapes, SVG paths, text, a stick figure with pose or keyframes, positions, motion. It sees the look.
3. Engine (engine/templates.js TPL.free): draws generic primitives only (rect, circle, ellipse, line, poly, path, text, figure) with position, scale, rotation, alpha, timing and motion.
4. Technical checks only (scripts/scene_cell.py sanitize): valid JSON, known primitives, numbers finite, everything clamped inside the frame, text fits. One retry with the technical problem sent back. No judgement of creativity.

## Removed from the video path
Fixed card templates (hook, compare, stat, title, keycard, icon badges) and the shared default palette. Old code is deleted, not kept as a fallback. If a line cannot be drawn after one retry, the video stays unpublished and the failure is recorded. No template fallback.

## Status (honest)
- Renderer tested with hand-written specs only. Real model quality is being measured in CI: lab run 48198816432 (scene-lab.yml), 3 Octopus stand-in lines across Gemini and NVIDIA models.
- Not yet done: look cell, wiring make_videos.py to the scene cell, deleting the card templates.
- Voice stays AI. Nothing is published until Main confirms.
