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
