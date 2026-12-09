# Scene cell: free drawing by a creative model (design, 9 Dec 2026)

Problem (Med, 9 Dec): the engine draws a few fixed card layouts (hook, story, myth/fact, stat, text card). Patching those layouts is still template work.

## Design
- One creative LLM call per script line. The model sees the whole script, the line, and a drawing reference. It returns a scene spec: background, optional ground, and an ordered list of elements.
- Elements the engine can execute: rect, circle, ellipse, line, poly, SVG path, text, and the stick figure (named poses or raw arm angles, expressions, pose keyframes). Per element: position, scale, rotation, alpha, appear time, entrance (pop, fade, grow), glide, bob, sway, wiggle, spin, pulse.
- Engine (engine/templates.js, TPL.free) only executes the spec. It has no layout of its own.
- Technical safety only (scripts/scene_cell.py sanitize): valid JSON, known element kinds, numbers in range, path data characters, at most 45 elements, nothing wholly off screen. A failed technical check is sent back to the model once as an error message; code never replaces or edits the drawing.
- No code veto on taste: no icon list, no card types, no tag rules. The old fixed types stay only as a fallback the cell may choose by emitting that type itself.
- Package: scenes.js carries the specs, scenes.json records model, attempts and technical problems. Sealed with hashes like every other cell.

## Files
- engine/templates.js: TPL.free
- scripts/scene_cell.py: brief, sanitize, draw_scene
- scripts/scene_lab.py and .github/workflows/scene-lab.yml: every enabled provider draws the same lines, stills and a report are committed to labs/out/

## Status
Engine and cell are built and tested with hand-written specs. Real model quality is measured in labs/out (see the report). Not yet wired into the daily run.
