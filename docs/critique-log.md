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
