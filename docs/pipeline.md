# Pipeline: quality is built upstream, the factory only executes

Owner rule (Med, 8 Dec 2026): quality is decided BEFORE the factory. Topic and hook, then script, then visual-scene script are
approved as separate artifacts. The factory renders only items that carry all three approvals. Gates stay as a last safety net.

## Approval chain (committed under approvals/<channel>/<slug>/)
| Stage | Script | Artifact | Pass needs |
|---|---|---|---|
| 1 topic + hook | scripts/vet_topic.py | topic.json | article body >= 3500 chars without history/reference sections; >= 6 non-history sentences carry the hook's own keywords; a strong model quotes 5+ sentences that answer the hook step by step and every quote is found verbatim in the article (checked in code). The quotes are the ANSWER SPINE the writer must follow. No model available = not approved. |
| 2 script | scripts/approve.py script | script.json | topic approved; 0 unsupported claims; word count inside the length profile; no filler or announcing lines; last line ends with "Next video:"; >= 3 lines carry hook keywords; >= 70% of lines carry a number or spine facts; sha256 of lines.json stored. |
| 3 scenes (free drawing) | scripts/paint.py then approve.py scenes | scenes.json, look.json, paint_report.json | look cell + one scene-cell drawing per approved line, each with one self-critique pass; technical checks only: one valid free scene per line (known primitives, numbers in range, inside the frame), look.json present, sha256 of scenes.js and lines.json recorded. No scene types, no icon lists, no first/last scene rules. If any line cannot be drawn, paint.py exits 5 and the video stays unpublished. |
| render | scripts/approve.py verify | (none) | the factory refuses to voice or render unless all three pass AND the hashes still match the files on disk. A regenerated script needs new approvals. |

Unplanned topics are refused (ALLOW_UNPLANNED=1 is the only override, off in CI). A stage-1 failure drops the row before any script
exists and logs the reason in state/<channel>/rejects.tsv. A model outage during vetting does NOT drop the topic.

## Scene path (9 Dec 2026, Med: no visual templates, every video has its own look)
- No fixed card types exist anywhere in the video path (hook, myth/fact, stat, title, step, cta, timeline, duo, icons, keycards, badges, shared palette, shared background decoration and floor are deleted from engine/).
- Look cell (scripts/look_cell.py): one model call per video decides palette, background, figure colours, ground, camera, staging and motion from the topic and script. No shared default.
- Scene cell (scripts/scene_cell.py): one model call per script line returns a free scene spec of generic primitives (rect, circle, ellipse, line, poly, SVG path, text, stick figure with pose or keyframes, with position, scale, rotation, alpha, timing and motion).
- Self-critique (scripts/paint.py): each scene is rendered, the same Gemini model sees its own still and redraws once or keeps it. Creative step, not a veto. NVIDIA models are text-only here and skip it; paint_report.json records redrawn, kept or skipped per scene.
- Paint step (scripts/paint.py, run by make_videos.py after the script and before packaging): scene calls run in parallel across providers, a failed scene is retried on the others (PAINT_BUDGET, PAINT_ROUNDS). A line that cannot be drawn makes the video fail and stay unpublished, with the cause in paint_report.json. There is no template fallback.
- Engine (engine/templates.js, engine/engine.js): executes specs only. Shared UI left: caption pill and top progress bar.
- gen.py still plans a scene-type sequence as part of script structure (hook, body, last line "Next video: X"). Visuals ignore it. Removing that plan from gen.py is open work.
- Measured quality and reliability: docs/scene-cell.md.

## Review packages and distribution (9 Dec 2026)
- A render is a pre-review package: workflow artifact "review-package" (mp4, thumbnail, publish.txt), 7 days. The workflow creates no GitHub releases (the old release step made unreviewed videos public and was removed). Technical pass is not approval to distribute.
- The factory owner sends Main the frame contact sheet, publish.txt and the mp4. Main reviews and decides, then dispatches to the YouTube, Facebook and TikTok publishers. No sheets go to Med for approval. The factory never publishes.
- Before sending: the title must match the narration; publish.txt carries the line "This video was made with AI (script, voice and animation)." (Med, 9 Dec: the disclosure covers the whole video, not only the voice) plus platform labels, 10 tags, one playlist, CC BY-SA credit and source URL, honest weak points.

## Publishing rule (Med's standing authority, 8 Dec 2026)
A video that passes the approval chain (topic, script, scenes), the quality bar and the rights check is published automatically to YouTube, Facebook and TikTok. Med is not asked. Since 9 Dec Main reviews every package (frame sheet, publish.txt, mp4) and dispatches to the channel agents. A video that fails any of the three stays unpublished. The engine itself never publishes: it hands the package (mp4, thumbnail, text, approval artifacts, rights status) to the channel agents. Extractive (floor) output never passes the rights check by itself: it is a DRAFT release only, needs a rights check, and is not re-uploaded.
