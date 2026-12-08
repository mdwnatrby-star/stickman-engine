# Policy-driven changes

Format: date, platform, what the policy says (with source), what changed in the repo.

## 2026-12-08
- Stage 0 topic proposer (scripts/propose_topics.py, workflow step before make video): keeps 3 approved plan rows ahead. A strong model proposes a how/why hook per candidate article, stage 1 vets it, only passing rows reach plan.tsv (with their topic.json). Rewrites the last unmade row's 'Next video' to the first new title. No model, nothing added.
- Approval chain (docs/pipeline.md): quality is built upstream. Stage 1 topic+hook vetting (scripts/vet_topic.py, topic.json), stage 2 script approval and stage 3 scene-script approval (scripts/approve.py), and make_videos.py renders only when all three pass and their sha256 still match. Unplanned topics are refused (ALLOW_UNPLANNED=1 is off). The writer prompt now answers the plan hook using the approved spine instead of picking its own most-surprising story. Gates unchanged as the last safety net. Tests: scripts/test_vet.py (fake model). The audit of what still decides content inside the factory is in docs/pipeline.md.
- Prompt (gen.py PROMPT): every spoken line must state a concrete source fact; banned announcing/filler lines ('Let us examine', 'three astonishing facts', etc.) and side facts that do not help answer the hook. Reason: run #13 (Octopus) was rejected by the claim gate for a filler opener. Gates unchanged. Not testable locally: no LLM key exists outside GitHub secrets, so the first real test is the next CI run. Octopus stays skipped until a CI run shows the prompt works.
- Schedule: both scheduled runs on 2026-12-08 (08:20 and 15:17 UTC) never appeared; GitHub says scheduled runs can be delayed or dropped under load (https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows, undated). The 2026-12-09 08:20 UTC run is the next schedule test.
- Run #12 (normal dispatch): the planned topic Refrigerator was rejected after 3 drafts (article source is mostly history, judge: only 1 line answers the hook). No video, nothing published. Gates unchanged.
- Floor tier (extractive) hook-answered gate (our own measurement, not a platform rule: the 8 Dec floor video for Refrigerator ignored its hook). A heading glued to a sentence is stripped. At least 3 chosen lines must carry a hook keyword (the article's own title words do not count). If not, the floor refuses and the run fails with NO VIDEO PRODUCED instead of shipping an unanswered hook.
- Extractive output goes to DRAFT releases only until the rights check and CC BY-SA credit are done (https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content, undated).
- Length profiles, 1080p rendering, provider router: see docs/provider-router.md and config/lengths.json.

## 2026-12-05
- YouTube (https://support.google.com/youtube/answer/1311392?hl=en): inauthentic / mass-produced and templated content. Added thin-script gate, repeated opener/closer gate, scene-skeleton blocking, daily cap of 2, weekly scripts/audit.py. Character scenes weighted over card scenes (max 2 cards).
- TikTok (https://www.tiktok.com/support/faq_detail?id=7581821550694013452): Creator Rewards originality. Caption-free default thumbnail; same gates.
- Facebook/Meta (https://transparency.meta.com/enforcement/taking-action/repeatedly-posting-low-quality-content/ plus second-hand March 2026 guidelines, see docs/longterm-design.md section 7): unoriginal / repurposed content demoted and demonetized. No new code beyond the above; added-value field is queued as P1. Official creators.facebook.com pages were not fetchable; retry at the next review.
- Claim gate: reversed-claim direction rules (accuracy; found while verifying a source, not a platform rule).

## 2026-12-05 (later), user decision: same video on YouTube, Facebook, TikTok
- TikTok Creator Rewards length over 1 min (https://www.tiktok.com/support/faq_detail?id=7581821550694013452): check.py minimum duration 60 -> 62 s.
- All three platforms: synthetic-voice disclosure checked weekly in audit.py (publish.txt).
- Topic selection: removed the space series, added a second most-read series, added series.tsv and audit.py series-share check (limit 40%).

## 2026-12-07 length profiles
- Duration windows and word targets moved to config/lengths.json (scripts/lens.py). Default long80 = 62-90 s, 172 words (unchanged behaviour). mid60 = 45-68 s, short40 = 28-44 s, micro20 = 15-26 s for the YouTube/Facebook A/B; RENDER_SCALE=1.5 renders 1080x1920; meta.json, publish.txt and state/*/ab.tsv record the profile. Select with LEN_PROFILE or the len_profile dispatch input. Replaces hard-coded 62 s in check.py, audit.py, fit_audio.py and the gen.py prompts. Reason: the 62 s rule came only from TikTok Creator Rewards; YouTube Shorts (https://support.google.com/youtube/answer/15424877) states no minimum.

## 2026-12-07 provider router
- scripts/router.py + config/providers.json: all LLM calls go through an ordered provider list with failover (full history resent), per-provider cooldown and per-call provider logging. Replaces the inline provider loop in gen.py. scripts/test_router.py runs in the workflow. Decision vs LiteLLM in docs/provider-router.md.

## 2026-12-08 rights
- Extractive (floor) outputs are created as DRAFT releases (visible to repo collaborators only, not publicly downloadable) until the rights check is done. All releases carry the CC BY-SA 4.0 credit, the license URL and the list of changes in their notes. Terms: https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content (credit authors via link to the page, state the license with a URL, modified versions under CC BY-SA 4.0; undated; the page says the reuser must determine how the license applies, not legal advice).
