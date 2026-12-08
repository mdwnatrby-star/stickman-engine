# Pipeline: quality is built upstream, the factory only executes

Owner rule (Med, 8 Dec 2026): quality is decided BEFORE the factory. Topic and hook, then script, then visual-scene script are
approved as separate artifacts. The factory renders only items that carry all three approvals. Gates stay as a last safety net.

## Approval chain (committed under approvals/<channel>/<slug>/)
| Stage | Script | Artifact | Pass needs |
|---|---|---|---|
| 1 topic + hook | scripts/vet_topic.py | topic.json | article body >= 3500 chars without history/reference sections; >= 6 non-history sentences carry the hook's own keywords; a strong model quotes 5+ sentences that answer the hook step by step and every quote is found verbatim in the article (checked in code). The quotes are the ANSWER SPINE the writer must follow. No model available = not approved. |
| 2 script | scripts/approve.py script | script.json | topic approved; 0 unsupported claims; word count inside the length profile; no filler or announcing lines; last line ends with "Next video:"; >= 3 lines carry hook keywords; >= 70% of lines carry a number or spine facts; sha256 of lines.json stored. |
| 3 scene script | scripts/approve.py scenes | scenes.json | one scene per approved line; first scene hook, last scene pointer; valid types, drawable icons, valid emotions, tags <= 18, stats have values; sha256 of scenes.js and lines.json stored. |
| render | scripts/approve.py verify | (none) | the factory refuses to voice or render unless all three pass AND the hashes still match the files on disk. A regenerated script needs new approvals. |

Unplanned topics are refused (ALLOW_UNPLANNED=1 is the only override, off in CI). A stage-1 failure drops the row before any script
exists and logs the reason in state/<channel>/rejects.tsv. A model outage during vetting does NOT drop the topic.

## Audit against the rule: what still decides content inside the factory (to rebuild, not patch)
1. gen.py compose(): picks the scene sequence, style, hue, speed and gap at random. This is the visual-scene script, decided by the factory.
2. gen.py make_blueprint(): story architecture (entry, journey, exit, beats) chosen by a model inside the factory, never approved.
3. gen.py build(): turns lines into scenes (types, icons, tags). Director logic inside the factory.
4. gen.py writer and extractive floor: the script is written and its lines selected inside the factory process.
5. make_videos.py: series rotation, the 6-pick fallthrough, and the regenerate-on-weak loop can change content after approval (the loop now needs re-approval); publish.txt title/description text is composed in the factory.
6. fp.py / mood.py / tts.py: voice speed, gap, music mood and palette are chosen per video. Presentation, but they must be recorded in the scene approval.
Rebuild plan: write_script.py (stage 2 writer, uses spine) and direct_scenes.py (stage 3 director, deterministic from approved lines, seeded style recorded in scenes.json) replace gen.py; the factory becomes: verify -> voice -> render -> encode -> package from approved text.

## Publishing rule (Med's standing authority, 8 Dec 2026)
A video that passes the approval chain (topic, script, scenes), the quality bar and the rights check is published automatically to YouTube, Facebook and TikTok. Nobody is asked. A video that fails any of the three stays unpublished. The engine itself never publishes: it hands the package (mp4, thumbnail, text, approval artifacts, rights status) to the channel agents. Extractive (floor) output never passes the rights check by itself: it is a DRAFT release only, needs a rights check, and is not re-uploaded.
