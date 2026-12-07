# Policy-driven changes

Format: date, platform, what the policy says (with source), what changed in the repo.

## 2026-12-05
- YouTube (https://support.google.com/youtube/answer/1311392?hl=en): inauthentic / mass-produced and templated content. Added thin-script gate, repeated opener/closer gate, scene-skeleton blocking, daily cap of 2, weekly scripts/audit.py. Character scenes weighted over card scenes (max 2 cards).
- TikTok (https://www.tiktok.com/support/faq_detail?id=7581821550694013452): Creator Rewards originality. Caption-free default thumbnail; same gates.
- Facebook/Meta (https://transparency.meta.com/enforcement/taking-action/repeatedly-posting-low-quality-content/ plus second-hand March 2026 guidelines, see docs/longterm-design.md section 7): unoriginal / repurposed content demoted and demonetized. No new code beyond the above; added-value field is queued as P1. Official creators.facebook.com pages were not fetchable; retry at the next review.
- Claim gate: reversed-claim direction rules (accuracy; found while verifying a source, not a platform rule).

## 2026-12-05 (later), user decision: same video on YouTube, Facebook, TikTok
- TikTok Creator Rewards length over 1 min (https://www.tiktok.com/support/faq_detail?id=7581821550694013452): check.py minimum duration 60 -> 62 s.
- All three platforms: synthetic-voice disclosure checked weekly in audit.py (publish.txt).
- Topic selection: removed the space series, added a second most-read series, added series.tsv and audit.py series-share check (limit 40%).

## 2026-12-07
- Scheduling (https://ai.google.dev/gemini-api/docs/rate-limits, page undated): Gemini rate limits are per project and daily quotas reset at midnight Pacific time (08:00 UTC in winter). Our own measurement: the 06:17 UTC run found the previous day quota used up (HTTP 429 on all Gemini models) and NVIDIA timed out. Moved the main daily cron from 06:17 UTC to 08:20 UTC (extractive floor stays on for it); the second attempt stays at 15:17 UTC (no floor).
- Release step: one release per video, extractive videos marked "needs rights check", and the run fails when no video was produced.
