# Creative cells (design of 8 Dec 2026, Med's philosophy)

The factory has no decisions. Three LLM cells create and own their output. Each delivers a sealed package under approvals/<channel>/<slug>/ (files plus sha256, plus the cell's own recorded fact and rights notes). The factory (scripts/make_videos.py) checks the package is complete and unchanged, then voices, renders, encodes, packages. If something is missing it stops and reports.

| Cell | Code today | Brief | Output |
|---|---|---|---|
| Topic | scripts/propose_topics.py (stage 0), scripts/vet_topic.py (stage 1) | pick an everyday question whose Wikipedia article answers it; record URL, license, verbatim quotes | plan.tsv row, topic.json |
| Script | prompt in scripts/gen.py (PROMPT, plan rules) | write a 15-90 s script answering the hook from the source, own words, twist late, last line "Next video: X"; revise itself when its own claim check finds unsupported sentences | lines.json, claims.json, script.json (notes and publish_blockers recorded) |
| Scene | scene composition in scripts/gen.py (compose, build) | pick scene types, icons, emotions, style, hue; style recorded in scenes.js | scenes.js, scenes.json |

What is recorded instead of vetoed: word count, hook-keyword count, grounded-line count, filler, judge verdict (answers hook, payoff, off-topic lines), similarity to earlier videos, render measurements (loudness, overlap, duration).
What blocks hand-over (recorded as publish_blockers in publish.txt, decided by Main): unsupported factual claims, safety-wording flags, extractive output without a rights check, flagged render measurements.
What stops the factory: missing or changed package files (hash mismatch), last line without the "Next video" pointer, speaker labels in the script, 6-gram copying of the source.

Migration status (8 Dec): approve.py, gen.py judge/soft gates and make_videos.py reject/regenerate loops converted. Still to do: move the writer prompt and director into standalone cell scripts with their own brief files; remove the random compose() choices from gen.py once the scene cell records its style.
