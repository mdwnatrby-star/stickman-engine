# Self-critique log
Format: date, what I got wrong, evidence, what I changed.

## 2026-12-03
- Built a generator as one fixed template (hook, story, N fixes, cta). Wrong for a channel that must not feel templated. Changed to composed sequences with 9 scene kinds and seeded style.
- Used an LLM-judged similarity idea first. Wrong: token cost and storage. Changed to 92-byte code fingerprints; 5000 comparisons take about 0.125 s.
- First proof video (Great Emu War): hand-fixed missing spaces after commas in the LLM text and picked speed by hand. Fixed clean() in gen.py and added scripts/fit_audio.py (auto speed fit to 62-88 s).
- Icons did not match topics (apple and cart in an emu story) and white-on-white symbols made a blank circle on the stat scene. Added 24 icons, a keyword alias map (emu->bird, army->tank, coins->money...), and a readable color for the stat icon.
- Layout overlaps (figure over timeline and stat text). Fixed after viewing frames.
- My checker flagged sub-pixel label shrinks as weak and would have triggered pointless regeneration; make_videos ignores overflow notes that only shrink a label.
- Topic engine: nature series category was empty, random fallback added. Some picked topics are thin on facts (Rossiter-McLaughlin effect got 2-3 specific lines of 12). The generator then uses the best of 6 attempts. Next: choose another topic instead.
- Did not listen to audio in any video so far. Next run: transcribe the final mp4 with whisper and compare to lines.json as an automatic check.

## 2026-12-03 16:10 UTC, review of the 4-video end-to-end run
- Videos 1-3 (psychological-inertia, rossiter-mclaughlin-effect, confirmation-bias) finished from one command. Fit 77.2s / 72.5s / 84.5s, text similarity to earlier videos 0.00-0.03, max scene-sequence similarity 0.50.
- WRONG: tts.py crashed when whisper returned zero words for a line (IndexError). Video 4 died there. Changed: zero-word lines now get evenly spaced word times and count as "interpolated". Video 4 was restarted with --count 1, so the run was not one uninterrupted command. A restart is a failure of the claim, not a pass.
- WRONG: rossiter-mclaughlin-effect shipped with 2 of 12 lines carrying a specific fact (gate wants more). After 6 attempts the code kept the best one. Better fix: pick another topic when attempts fail. Not done yet.
- WRONG: the free LLM endpoint rate-limits (402) and one script generation took over 10 minutes. Needs a backoff cap and a fallback topic.
- Cosmetic: "text too wide" overflow flags on labels (ROTATION, CROSSING, QUESTION). Ignored by the loop; real text is shrunk, not cut.
- Not verified: no audio listened to by me, facts not independently checked.

## 2026-12-03 16:35 UTC, changes after the user's review
- Topic safety: added scripts/safe.py. Plain keyword code, no LLM. topics.fresh skips a topic when the title or summary has a hard term (genocide, massacre, terror, murder and similar) or 2+ different soft terms (war, religion, politics, crime, death and similar). gen.py also rewrites a script that contains a hard term. It never shows a warning or refusal to the tool user; the topic is just not picked. Weakness: keyword lists are blunt. They will skip harmless articles (the Great Emu War is skipped now) and can miss a risky topic phrased with other words. I do not claim this guarantees ad suitability.
- Scene-order diversity: video 4 hit 0.67 sequence similarity. Mistake: compose drew one random sequence per attempt and only checked similarity afterwards, so the check could only block at 0.8. Change: compose now draws up to 40 candidates and keeps the one least like every earlier sequence (edit distance, plus hue/palette closeness). Test against the 7 existing fingerprints: 8 seeds gave 0.36-0.45 max similarity. The fixed opener H and closer X set a floor around 0.2-0.3, so below that needs more scene kinds, not more luck.
- Audio checks in code: check.py now measures silence gaps over 0.9s inside the speech, sample peak and flat-topped samples. All four videos pass (no gaps, sample peaks about -1.3 to -1.4 dBFS). This checks the signal, not how the voice sounds. I have still not heard it.

## 2026-12-03 17:20 UTC, fresh-clone test setup
- Mistake found before running: files pushed through GitHub's web editor lose the executable bit, so `scripts/build_parallel.sh` and `bin/make-videos` were not executable in a clean clone. My earlier runs only worked because the local copies kept the bit. Change: make_videos.py now calls `bash scripts/build_parallel.sh`, and the README says to run `bash bin/make-videos`.
- Changed the dedupe index from a 92-byte-per-record binary file to a text file (state/<channel>/index.tsv, hex plus title) so it can live in git. Existing 7 records were converted; the first two are labeled "earlier video" because I could not map their ids back to titles.
- Added scripts/claims.py: claim-support check by word overlap, wired into gen.py. Drafts with unsupported sentences are rewritten up to 6 times, then the topic is dropped (exit code 3) and the next topic is tried. On the 4 existing videos it flags 3-4 sentences each, mostly framing sentences that carry a name (for example "Berlin's") or derived counts ("two named gates"), so it is strict. Weakness: strict by design, will cause retries and rejected topics; and it cannot catch a reworded false claim.

## 2026-12-03 18:10 UTC, fresh-clone test 1 stopped by me, claim threshold was wrong
- Test 1 (commit ae8299d03c224fd062b00f462bbdd3b750ff7b1d, one command): dropped 3 topics in a row (Overconfidence effect, Not invented here, Escalation of commitment), each after 6 rewrites, then I stopped it. Cause: the claim check demanded 35% shared content words. Correct paraphrases scored 0.20-0.33 (for example "performance of R&D groups declines after about five years" vs "a research team gets worse after five years"). Those were false rejects, not invented facts. Wrong call on my side: I picked 0.35 from 4 old videos without a paraphrase-heavy sample.
- Kept as real catches: numbers that are not in the source. "20% wrong" derived from "80% right", and "one in five", are flagged. That is the intended behaviour: a derived number is not a stated fact.
- Change: threshold 0.20. With it the check mostly guards numbers and proper names; the word-overlap part is weak evidence of meaning. Rerun as test 2 on a new commit.
- Environment finding: background jobs in my sandbox only run while one of my tool calls is open, so long runs need active polling. Not a repo bug, but it makes a 60 minute unattended run impossible to prove from here.

## 2026-12-03 19:30 UTC, test 2 findings and fixes
- Test 2 (commit 348fdbd89dfd8d47bc1506448a0f3124ce952f8f) produced videos but dropped many topics: 4 dropped before video 2 passed on its 5th and last pick, and video 4 needed several more. Cause 1: a hedged sentence with no number or name ("It might seem like a team just needs time.") counted as a factual claim and had nothing to match. Fix: hedged or rhetorical sentences with no number or proper name are framing. Re-checked on the saved drafts: the Not invented here draft would now pass; the drafts that failed on derived numbers (four in five, one hundred million to one billion kelvin) still fail, which is intended.
- Cause 2: the specific-lines gate (half of the lines need a name or number) drops thin articles (Mass balance had 1 of 12). That is by design but costs picks. The 5-pick limit is a real risk: a run can end with "no acceptable topic". Not changed yet.
- Weak point: gen.py has no total time budget. A single topic sat 13+ minutes in LLM rate-limit waits (402). To do: cap the time per topic and move on.
- Added optional Gemini TTS (TTS_BACKEND=gemini, key from env, Kokoro fallback for the whole video on any failure). Tested: default, missing key, invalid key (reaches the real API, gets a 400, falls back), and a mock of the success path. NOT tested against the real service because there is no key yet. API shape taken from Google's current speech-generation doc (Interactions API, model gemini-3.8-flash-tts), which differs from older docs.

## 2026-12-03 20:15 UTC, review of Franklin video from test 2, and LLM outage
Found by the reviewer looking at a frame sheet, NOT by my own checks (my mistake: I had no check for any of this):
- Timeline scenes drew every passed label under its node, so labels stacked into unreadable text (scenes 6 and 8). Fix: only the active node gets a label, wider box. The new overlap check flags the old build (14 overlaps) and passes the fixed build (0).
- Frame 0 was a blank yellow card: hook title and icon popped in after 0.05s, so the thumbnail was empty. Fix: both start at 60% scale from frame 0. New check `firstEmpty` renders t=0 and needs a text of 3+ characters; it flags the old template and passes the new one.
- Scene cuts used an 85% opaque flash for 0.18s, which sampled as pale ghost figures. Now 40% for 0.12s.
- Stat counter started at 0, so "0 book requested" read as a fact. It now starts at 60% of the value. The label wording is still decided by the LLM; I did not add a check for it.
- Checks added to scripts/check.mjs: overlapping text boxes (text rectangles after transforms, overlap above 20% of the smaller box) and empty first frame. Both feed the existing silent regenerate loop. Limits: only text drawn through txt() is measured, not icons or captions.
LLM outage, found while polling test 2: text.pollinations.ai now answers HTTP 200 with a message that the key budget is reached (and 402 on other calls), so my earlier "the tiny request returns 200" reading was wrong, the 200 was an error text. The fallback free endpoint (api.llm7.io, models gpt-oss:20b and mistral-Nemo) also reports its free allowance as used up ("retry in 3600 seconds"). Nothing free answered for 30+ minutes, which is why video 4 never finished.
Changes: gen.py rotates providers, treats quota or budget text in a 200 answer as a failure, skips a cooling provider until its retry time, caches drafts in .cache/llm inside the repo dir (gitignored), and has one TOPIC_BUDGET (default 1200s) per topic; on expiry it exits with code 4. make_videos.py treats code 4 as an outage: pauses 120s growing to 600s, retries the same topic without using up one of the 5 picks, and stops honestly after OUTAGE_WAIT (default 3600s). If GEMINI_API_KEY is in the environment, Gemini is tried first (model from GEMINI_TEXT_MODEL, default guessed: gemini-3.8-flash; NOT tested against the real API, an invalid key was only seen returning 400 and being skipped).
Not solved: with no free endpoint answering, no new script can be written. The engine cannot make a video 4 until a provider answers.

## 2026-12-03 20:30 UTC, Gemini key tested for real
- The first saved key was 12 characters and Google answered "API key not valid"; the user re-saved it and the second works (models list returned). My earlier claim "text model id gemini-3.8-flash" turned out to exist in the live models list, but it and several others (3.7-flash, 3.1-flash-lite) answered 503 high demand during the test. gemini-2.5-flash and gemini-2.5-flash-lite answered. So gen.py now tries a chain (GEMINI_TEXT_MODELS, default gemini-2.5-flash, gemini-3.8-flash, gemini-2.5-flash-lite), each a provider with its own cooldown, then the free endpoints.
- Verified with the real key: one full script generation for "Benjamin Franklin effect" in 6 seconds (3 attempts, last one passed all gates), and Gemini TTS (gemini-3.8-flash-tts, voice Kore) produced a 5.9s wav, timeline.json says tts_backend gemini. I have not listened to it; only level checked (mean -15.2 dB, max -2.4 dB).
- The key lives in the vault and is passed as an environment variable only. It is not in the repo.

## 2026-12-03 20:55 UTC, fresh-clone test 3 (commit 6866c0f0cedca26eca7866e5d679bbbb09ccde93)
Result: EXIT 0, four videos in about 22 minutes with Gemini as the script writer (test 2 never finished). 8 more topics rejected (Mars, The Who concert disaster, British Museum, World Forum for Harmonization of Vehicle Regulations, Sato Company, Aquaculture Advisory Committee, Cardiothoracic surgery, Himalia), all by the claim check or the specific-lines gate.
What I got wrong or have not fixed, found after the run:
- Christiaan Barnard shipped at 58.0s (target 60-90s) with 4 claims flagged unsupported. The loop in make_videos.py tries 3 renders and then keeps the result even when it is still weak. A video that fails its own checks must not count as made. Not fixed yet.
- The 4 flagged Barnard lines are false alarms of the claim check: the script spells numbers out for the voice ("fifty four", "nineteen fifty five", "December third nineteen sixty seven") while the source has digits (54, 1955, 3 December 1967), so the lexical overlap is low. claims.py needs spelled-out number normalization. Not fixed yet. This probably also caused many of the 14 rejected topics.
- gen.py crashed once on an HTTP 429 from Wikipedia (source() has no retry). The outage loop in make_videos.py recovered after a 120s pause, but the fetch needs its own backoff. Not fixed yet.
- The topic "The Who concert disaster" (crowd crush deaths) passed the topic safety filter and was only dropped later by the claim check. The keyword list in topics.py/safe.py misses it; luck, not design.
- Hook frame 0 shows only the first word of the hook, which makes a weak thumbnail. Two stat scenes with the same label can sit back to back in one video (Essence). I have not listened to any audio. Loudness is -17 LUFS, inside my own window but on the quiet side.

## 2026-12-03 21:00 UTC, fixes after test 3
- Hook frame 0 now shows every hook word and the icon (words keep a staggered pop but never start below 70% scale). Checked on a rendered Essence frame 0.
- Big stat numbers get thousands separators (142,000). Checked on a rendered frame.
- "Back-to-back stat scenes with the same label": I was wrong. The compose rules already forbid two scenes of one kind in a row. My sheet sampled every 200th frame and one long stat scene (more than 8s) landed in two tiles. The real defect is that a stat scene can last that long; not changed.
- MYTH box with a check mark: the template draws a cross for myth and a check for fact, but the LLM could pick the check icon as the main icon of the myth side. gen.py now maps check/cross icons on the myth side to cross and on the fact side to check.
- make_videos.py: a render that is still weak after 3 tries (unsupported claims, duration outside 60-90s, overlap, blank first frame) is now dropped like a rejected draft: logged in rejects.tsv, next topic, 6 picks. check.py now counts unsupported claims as weak. Before, the loop shipped Barnard at 58s.
- claims.py: spelled-out numbers are read as digits (fifty four = 54, nineteen fifty five = 1955, twenty twenty five = 2025, "December third" = 3, two hundred = 200). Re-checked the Barnard draft: 0 unsupported now (was 4). Re-checked the other three test 3 drafts and three test 2 drafts: still 0. Risk: the check is now more lenient on number words, still lexical only.
- gen.py source(): Wikipedia 429/5xx is retried with growing waits.

## 2026-12-03 21:20 UTC, test 4 (commit 75cea03fdf865d431358d740c95da40a80014908) shows my number fix was incomplete
Test 4 dropped 6 topics for video 2 in a row (Sony Interactive Entertainment, Groote Schuur Hospital, PlayStation, The Who, Freda Du Faur, plus Claremont for video 1). Reading the rejects: many sentences were rejected only because the claim check could not read spelled-out numbers I had not covered: "twenty ten" (2010), "twenty sixteen", "two thousand six", "thirteen hundred", and plain framing lines ("Let us examine...", "Did you know...") counted as factual claims. Added those forms and framing phrases to claims.py. Unit-checked 11 spelled-number forms and re-ran the check on the saved Suncook River draft and the 4 test 3 drafts (0 unsupported each). The dropped drafts were not saved (rejected drafts leave no lines.json), so I cannot replay the exact rejected sentences. That is itself a gap: rejected drafts should be kept for review.
Also seen in test 4: Gemini free tier answers 429 in bursts and 503 on the newer models, so one video takes about 9 minutes instead of 3. The provider chain keeps working but is slow.

## 2026-12-03 21:45 UTC, test 4 result
Test 4 (commit 75cea03fdf865d431358d740c95da40a80014908) finished EXIT 0 in 40 minutes with four videos (Suncook River 60.9s, NBC 84.2s, Chonky (slang) 82.6s, Reggae 66.4s), all with 0 unsupported claims and no weak points in review.txt. 7 topics dropped. The never-ship-weak rule did not fire in this run, so it is untested in practice (written, parsed, but no video hit it).
Weak, not fixed: loosely matched icons (flame for landscape, sun for Peacock, star for bass guitar); Suncook stat unit repeated ("25-50m meters per hour"); fragment captions ("COMIN."); Chonky (slang) is a thin topic that passes my gates; Reggae has a lone MYTH box. The claim check is lexical, facts are not independently verified, audio not listened to.

## 2026-12-03 21:50 UTC, fixes after test 4 (Main's list)
1 Topic value filter (topics.py): plain-code regex on the first 260 characters of the extract skips pages about a company, brand, hotel, venue, committee, slang or meme, school, hospital, song, album, series. Among 6 valid candidates the one with the highest story score wins (years, and words like because, discovered, mistake, experiment, first). Unit check: NBC, Chonky (slang), Claremont Hotel skipped; Reggae, Suncook River, Christiaan Barnard kept. Limit: first-sentence regex only, it will miss some and may skip good pages ("is a ... school of thought"). The score is a crude proxy for "a lesson or a surprise", not a measure of it.
2 Stat unit: "25-50m" with label "meters per hour" now shows "25-50". A suffix is dropped only when the label's first word starts with the same letter.
3 Icons: an icon the LLM names (fire, sun, house, flag ...) is kept only if the line text mentions one of that icon's keywords; otherwise the best keyword match, otherwise a neutral bulb. Spot checks: landscape+fire gives bulb, Peacock+sun gives bulb, bass guitar+star gives bulb, a real fire line keeps fire, "king crowned" gives crown. Cost: more bulbs. Not rendered end to end yet.
4 Captions: a one-word chunk merges into the previous chunk when the pair stays within 19 characters (my first try used 24 and the overflow check caught it at 725-787px). Re-run on the Reggae and Chonky drafts: no caption overflow.
5 MYTH/FACT: the "lone MYTH box" was timing, the FACT box popped at 1.6s or 42% of the scene. It now pops at 1.1s or 30%.
6 Timeline runs: one run per video, 2-3 scenes (was any number of runs of 2-4).

## 22:30 narration (user feedback: voice unpleasant, must fit each topic)
- What I got wrong: one fixed Kokoro voice (am_michael) for every video, whatever the topic. I never listened to it either; I only checked timings.
- Change: scripts/mood.py picks a mood (dramatic, upbeat, calm, energetic, neutral) from the script words, plain keyword count, no LLM. Each mood sets a Gemini voice and style prompt, and a Kokoro fallback voice and speed. mood.txt in a video folder forces one. Default TTS backend is now auto: Gemini when the key is set, Kokoro otherwise.
- Not verified: I cannot hear audio. Samples were made for the user to judge. The keyword picker is crude (a history topic with no war words falls to neutral).

## 22:55 count-4 review (commit 713f945)
- Wrong: stat scenes showed years as "1,552" and "1,985" because the formatter put a thousands comma on every number of 1000 or more. I missed it in my own check. Main-style sheet review caught it.
- Change: a 4-digit value from 1000 to 2100 with no unit gets no comma.
- Still open: bulb icon fallback, tiny near-empty scenes, lone one-word captions ("A", "PATH."), figure overlapping MYTH/FACT boxes, 5 of 9 topics rejected by the claim gate (Gemini invents numbers; short stubs make it worse).

## 23:20 Gemini TTS hang
- Wrong: tts.py had no HTTP timeout. In the fresh6 run one Gemini call hung for 10 minutes (process at 1s CPU), so the whole pipeline stalled and the Kokoro fallback never ran. I only found it by looking at CPU time.
- Change: 60 s client timeout, timeouts retried twice, then the existing whole-video Kokoro fallback.

## 00:10 Gemini TTS fails slow, not loud
- Wrong: my 60 s timeout with 2 retries still let a degraded Gemini TTS burn up to 3 minutes per line, over 30 minutes per video, before Kokoro took over. In the fresh7 run the audio stage ran 12 minutes with no output and no log line. A direct call hung past 70 s.
- Change: 30 s timeout and no retry on timeout. The first timeout throws the Gemini audio away and the whole video goes to Kokoro (429/503 keep their short retries).
- Also: topics.py now skips titles that look like sports seasons, derbies, divisions, institutes, districts, and wants 1600+ chars of source. Nothing yet shows whether this raises yield.
- Open: tts.py prints nothing while it waits. A progress line per line is still missing.

## 00:35 the claim gate was rejecting true sentences
- Found by reading the rejected drafts of fresh8 instead of assuming the LLM invented things. Three gate bugs: (1) "February twenty third 1971" was read as the number 20 because "twenty third" was not combined, so a true sentence failed; (2) "Politecnica" counted as an invented name against the source's "Politécnica" (no accent folding); (3) "fifty thousand", "three hundred fifty", "two million" were never matched to the source's 50,000, 350, 2,000,000.
- Change in scripts/claims.py: ordinal after tens, accent folding on both sides, compound number words. Tested on the failing sentences, all now supported.
- Risk: a looser gate can pass a wrong sentence. The overlap and name checks are unchanged, so a sentence with a number the source lacks still fails. Not yet checked on a full run.
- Correction to my 22:20 note: I blamed Gemini inventing numbers for all rejections. Some were real ("exactly 7 awards", "26 tracks" for Jaz Dhami), some were these gate bugs.

## 00:40 topic engine got my IP throttled, then found no topic
- Wrong: after many runs the Wikipedia API answered 429 ("too many requests") to the generic user agent, so fresh8 and fresh9 ended with "no topic found" (fresh9 exited in 90 s). My stricter title filter and 1600-char minimum also left fewer candidates, and nothing retried.
- Change: user agent names the repo (Wikimedia policy), 0.4 s spacing between calls, Retry-After honoured, up to 5 more random batches with a lower source minimum (down to 900 chars) before giving up. The script prompt now says every number, date, count and name must appear in the source, no rounding or "exactly N".
- Not yet verified on a full run.

## 00:55 the Gemini TTS timeout I shipped did not work
- Wrong: the SDK `timeout` option does not cover the interactions endpoint. The socket sat in CLOSE-WAIT and the process waited forever in select (found with /proc, not from any log). My 22:20 and 00:10 "fixes" both claimed a fail-fast that never happened.
- Change: a hard 40 s SIGALRM around each Gemini TTS call. Tested: with Gemini hanging, tts.py now falls back to the mood-matched Kokoro voice after about 45 s and records tts_backend=kokoro in timeline.json.
- Open: Gemini TTS has hung every call since about 00:00 UTC (an earlier call at 22:26 worked). Cause unknown (quota or the preview model name). Until it recovers, videos get the Kokoro mood voices.

## 01:05 first full video after the gate, topic and TTS fixes (fresh11, Climate finance in Guatemala)
- Result: 67 s, claims 0 unsupported, no weak points, finished in about 3 minutes (Gemini TTS timed out in 40 s, whole video went to Kokoro; mood dramatic/other see timeline.json).
- Wrong again: stat scene shows "0.08%%" (value already has % and the unit adds another). Fix: drop a unit the value already ends with. Years show without comma (earlier fix held). Icons are mostly on topic here (cloud, globe, drop, sun, shield, bolt).
- Weak: topic is dry (climate finance policy), captions like "2020." and "CLIMATE EVENTS." are fragments, the figure is tiny in stat scenes, voice not verified by ear.

## 07:30 daily self-review (fresh clone a1e636c, Arena Football '95)
- Result: 62 s, 0 unsupported claims, no weak points, -16.8 LUFS, peak -1.4 dBFS, word alignment interpolated on 1 of 11 lines. About 8 minutes in total, first topic passed the gate.
- MYTH and FACT boxes now appear together. Icons mostly fit; "Builders" still gets the bulb.
- Weak: Gemini TTS still times out at 40 s, so the voice was Kokoro am_adam (mood energetic, which is a stretch for a cancelled video game; the keyword picker saw "game", "console", "launch"). Captions break mid-phrase and end on articles and prepositions ("AN EXCLUSIVE", "APPEARANCE IN", "WOULD YOU BUY A"). Last scene is a mostly empty night sky with a small figure. Voice not heard by me.
- Not fixed today. Next candidate: do not end a caption chunk on a, an, the, in, of, to, and.

## 07:40 fixes from the daily review (Main's list)
1. Captions: a chunk can no longer end on a, an, the, in, of, to, and, would, you and similar small words; the word moves to the next chunk (engine.js and the same logic in check.mjs). Overflow check still runs.
2. Closing card: figure is 1.3x (was 1.0), the closing word pops at 30% of the scene instead of the last 2 seconds, so the scene is no longer empty for most of its length.
3. Mood picker: default is now calm. A mood needs 3 or more keyword hits and a lead over the runner-up. Removed game, music, singer, record, launch, speed, car, engine from the mood lists (they pushed history and product stories into upbeat or energetic).
4. Gemini TTS: the interactions endpoint kept hanging, but generateContent with gemini-2.5-flash-preview-tts answers in about 3 s per line on the same key. tts.py now uses that (style goes in the prompt text). A 2-line test took 10 s and gave tts_backend gemini, voice Charon. The 40 s hard timeout and the whole-video Kokoro fallback stay. I did not add a third engine: Kokoro is the second, and I judged an unofficial endpoint (edge-tts) not worth the policy risk.
- Not verified yet: any of this on a full video, and I still cannot hear the voices.

## 08:10 review of the first batch with the review fixes (r4)
- Gemini TTS: both videos fell back to Kokoro (bf_emma, mood calm). The generateContent preview TTS model answers 429 RESOURCE_EXHAUSTED right now (quota), although it worked at 07:33 and 08:07. An 11-line video needs 11 calls, so a free quota of a few requests per minute or per day cannot cover it. Idea not built yet: one call per video with the whole script, then split lines by word timing.
- Wrong: the bigger closing figure (1.3x) put its head over the closing word ("WHAT NEXT" behind the head). Now 1.15x and the word sits at y=320.
- Wrong: captions still end on small words ("DETECTOR AND", "SETUP FEATURING A") because I only moved a word when the next chunk stayed at 18 chars or less. Limit is now 20; the overflow check still decides.
- Weak: topics are niche and dry (Electronic anticoincidence, British South Africa Company). Stat scenes with a tiny figure. Light-bulb icon still the fallback.
