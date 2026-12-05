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
