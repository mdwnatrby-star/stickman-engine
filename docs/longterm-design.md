# Long-term design: staying monetizable for years, and audit of the factory (2026-12-05)

Trigger: the user's TikTok account was rejected from Creator Rewards on Dec 4 2026 for five videos flagged low quality / not original (a love-story format, Nov 21-23, made by another agent). That format is not in this repo (this repo only builds fact videos from Wikipedia articles). This document audits what THIS factory would be flagged for, using official policy text first.

## 1. What the platforms say (official pages first)

YouTube, "YouTube channel monetization policies", https://support.google.com/youtube/answer/1311392?hl=en (read 2026-12-05):
- Content must "Be your original creation" and "Not be mass-produced, generic, repetitive, or manipulative."
- "Our reviewers will check your channel and content ... our reviewers may focus on your channel's: Main theme, Most viewed videos, Newest videos." The unit of judgment is the channel, not one video.
- Generic or repetitive content "includes content that looks like it's made with a template, or that may feel repetitive to viewers after watching several videos in a row from the same channel." "the substance of each video should be materially varied and deliver creative, educational, or other value."
- Not allowed to monetize (examples): "Similar or repetitive content with low educational value, commentary, narratives, or minimal variation across videos"; "Videos where characters are put in the same situation over and over again with the same outcome"; "Image slideshows, templated storylines, or scrolling text with minimal or no narrative, commentary, or educational value"; "AI-generated content made with generic or unoriginal templates giving the impression of mass production without adding the creator's original, authentic insights or perspective".
- Reused content: "repurpose content that's already on YouTube or another online source without adding significant original commentary, substantive modifications, or educational or entertainment value ... applies to your channel as a whole ... if we cannot clearly tell that you made the content, monetization may be removed from your entire channel."
- A separate "off-putting" category (distress or emotional manipulation as a repeated theme) and "AI personas on sensitive topics" (health, legal, finance, politics).
- YouTube Partner Program July 2025 renaming of "repetitious" to "inauthentic content", and TeamYouTube's examples of mass-produced: "A channel that uploads narrated stories with only superficial differences between them", "A channel that uploads slideshows that all have the same narration". Also: "channels that use AI in their content remain eligible to monetize." https://support.google.com/youtube/thread/356734251/response-to-creator-questions-about-ypp-policies-july-2025?hl=en-GB
- YouTube trust and safety chief Matt Halprin (July 2026): AI "can allow you to make lots of videos really quickly that are very similar. They're very generic and don't really have a narrative arc and don't really show your creativity." (TechCrunch, 2026-07-20) https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
- Disclosure: creators must disclose realistic altered or synthetic content; "Not realistic" animation and "production assistance, like using generative AI tools to create or improve a video outline, script" do not need it. https://support.google.com/youtube/answer/14328491 . YouTube also labels more aggressively since May 2026: https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/

TikTok:
- Creator Rewards FAQ: videos must be "at least one minute long"; a video or account can fail review because "It may violate Community Guidelines due to, for example, unoriginal or low-quality content, dangerous activities, spam, or deceptive behavior." No reason is given with the notice. 30 days to appeal. https://www.tiktok.com/support/faq_detail?id=7581821550694013452
- Integrity and Authenticity policy: "Content is also ineligible for the FYF if it includes unoriginal or reused material without anything new." Label AI-generated content "that shows realistic-looking scenes or people." https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity
- Labels listed in Creator Academy (quoted by a third-party summary, not fetched from TikTok directly because the Creator Academy page did not render): Unoriginal = "copied from others or has minimal original input or edits"; Low quality = "split screens, meaningless reactions, low-quality images, or slide videos"; Clickbait. https://creatortribune.com/tiktok-creator-rewards-rejected/ (third-party)
- Newsroom: the formula rewards "originality, play duration, search value and audience engagement." https://newsroom.tiktok.com/en-us/introducing-the-new-creator-rewards-program/

Reputable analysis (third party, not policy): VidBlitz, "Can AI-Assisted Faceless Channels Stay Original and Monetizable?" proposes treating originality as a channel system, a per-episode "editorial fingerprint", a production trail, and four tests: the title-swap test (remove titles and names: can you still explain how episodes differ?), the consecutive-view test (do openings, narration rhythm, scenes, turns and conclusions feel interchangeable across three episodes?), the contribution test (can a reviewer see what the channel adds inside the video?), and the trace test (can claims and assets be tied to sources?). https://vidblitz.ai/blog/original-monetizable-faceless-ai-channel
Caveat: the policy pages tell what is not allowed. Nobody outside the platforms knows exactly what reviewers or classifiers measure, and TikTok gives no reasons. Everything below about "what to change" is a design bet against the published criteria, not a guarantee.

## 2. Honest audit of this factory against those criteria

Would likely FAIL or be at risk (my judgment, ranked):
1. Reused content / contribution test. Every script is a retelling of one Wikipedia article. Facts are not ours. The only "contribution" is selection, simplification and animation. Nothing in a video states a point of view, a comparison across sources, a computed number, or a stated uncertainty. This is the biggest risk and the gates do not measure it (the copy check only proves we did not copy sentences).
2. Consecutive-view test / templated look. One stick figure with the same face and body in every video (only shirt, cap and palette colours change), same caption bar style, same stat and timeline cards, same sound effects, one narrator voice family (Kokoro), same 60-90 s length. I observed the generator writing the same shapes: openers "Did you know that ...", closers "Could you imagine ..." in the two latest videos, caused by the prompt asking each video to end with a question. This is exactly "looks like it's made with a template".
3. Volume. channel.json asked for 4 videos a day. A fresh channel with 4 a day on a single skeleton reads as mass production.
4. Visuals are generic icons (stars, generic bird) that do not show the specific fact. Low "educational value" per frame.
5. Truth risk. Claim check is lexical. Missed a reversed claim once (birds kept away vs present). Fixed with direction rules and a regression test, but still lexical.
6. Disclosure. Voice is synthetic. Stick figures are not "realistic", so YouTube does not require a label for them, but TikTok and YouTube may ask; nothing in the repo produced a disclosure text before today.

Already prevented by existing gates: copied text (6-gram copy), unsupported numbers and names, near-duplicate scripts (minhash), near-duplicate scene skeletons, weak audio, wrong duration (60-90 s, which also satisfies TikTok's one-minute floor), spoken artifacts, caption overflow, blank first frame.
Not prevented before today: repeated opener/closer wording, volume, thin sources, any measurement of originality, portfolio-level view.

## 3. Changes applied today (pushed)
- fp.py: a video whose scene-order skeleton is 75% or more like an earlier one is now blocked on its own. Before, it also needed the same colour and palette, so a re-skin of the same video passed.
- make_videos.py: daily cap per channel (channel.json `max_per_day`, default 2, set to 2); silently clamps the count. Writes `frames.tsv` (opener and closer per video) and a `publish.txt` with title, description draft, source credit, and a disclosure line (synthetic voice, code-generated animation, platform AI label hints).
- check.py: thin-script gate (claims must rest on at least 5 distinct source sentences); repeated-frame gate (opener or closer wording too close to an earlier one, or same first three words as one of the last 8 videos). Tested: against a seeded history, the latest ant followers video is flagged ("starts the same way") and gets regenerated.
- audit.py: body-of-work audit over the last N videos (distinct skeletons, closest pair, text overlap, opener/closer repeats, palette spread), PASS/FAIL. Run weekly: `python3 scripts/audit.py state/<channel> 12`.
- channel.json: videos_per_day 2.
- test_claims.py + direction rules in claims.py (earlier today).

## 4. What must change so it holds for years (design)
The policies judge a channel's identity and contribution. A factory that only varies skin will drift to "template at scale". The design principle: move variation and contribution from skin to substance, and make every video carry something a viewer cannot get by reading the article.

A. Editorial identity per channel (channel.json `constitution`): audience, point of view, evidence standard, what the channel always states (uncertainty, what is disputed), banned shortcuts. The script prompt must use it, and the video must show the point of view (not "retell article").
B. Original contribution layer, required per video and checked in code:
   - at least two sources when available (article plus a primary source or paper, as with the ant followers study), and a stated disagreement or limit between them;
   - a computed comparison or scale the sources do not state (units converted, per-year rates, ratios), generated by code from source numbers and shown on screen;
   - one explicit "what is disputed or unknown" line;
   - a claim ledger file per video (each spoken fact with its source sentence, link and verdict).
C. Real structural variety, not only colour: several episode formats (investigation of a claim, timeline, two-source comparison, myth versus evidence, how-it-works, what-we-still-don't-know) with different scene grammar and narration arcs; per-episode thesis written first and checked for being different from the last 20 theses.
D. Visual and audio identity with real variation: multiple character designs (heads, bodies, props), icons that follow the specific noun, scene types that draw the fact (map, scale bar, diagram) rather than generic icons; 4+ narrator voices assigned per series, plus pacing variation; music beds optional and licensed or generated by code.
E. Upload pacing: ramp (a few per week while a new channel proves itself), cap per day, spread out over the day, no burst uploads. Quality over count: the factory should be allowed to produce zero videos on a day.
F. Portfolio gates run in the generator: audit.py as a blocking step before the next batch, plus a rule that the next video must differ from the last 3 in skeleton, opener type, closer type and voice.
G. Human or agent-reviewed sample each week (reading 3 videos in a row, the consecutive-view test), logged. A real person's name and channel description stating the method and sources (authorship visible on public surfaces).
H. Disclosure: publish.txt carries it; set the platform AI label when a platform asks or when realistic imagery appears (not for stick figures on YouTube today).
I. Never produce: fiction story formats on a loop, distress or shock hooks, health, legal or finance advice in an AI persona voice, unlabeled realistic AI imagery, clips from others.

## 5. Prioritized roadmap
P0 (done today): items in section 3.
P1 (next 1-2 weeks): original-contribution layer (B: second source + computed scale + disputed line + claim ledger); remove the forced "end with a question" closer and give closers 5 forms; add `constitution` to channel.json and the script prompt.
P2 (2-4 weeks): second and third character designs; icon matching by noun with specific drawings (maps, scale bars); 4 narrator voices by series; episode formats (six) with their own scene grammar.
P3 (ongoing): pacing ramp config (`ramp`), weekly audit job (audit.py) blocking batches when FAIL, weekly consecutive-view sample report to Main.
Not promised: acceptance into YPP or Creator Rewards. Both are discretionary and reviewers' criteria are not public beyond the text quoted above.

## 6. Core format: stickman characters or explainer cards?

Question from the user: keep character-driven stickman as the core, or move to explainer templates (stat cards, compare cards, timelines) as the factory mostly did?

Evidence, with its quality stated:
- Policy (official). Neither format is penalized by name. The text targets sameness: "looks like it's made with a template", "Image slideshows, templated storylines, or scrolling text with minimal or no narrative, commentary, or educational value" (https://support.google.com/youtube/answer/1311392?hl=en); TikTok lists "slide videos" under low quality (third-party quote, https://creatortribune.com/tiktok-creator-rewards-rejected/). A video made mostly of cards on a grid looks closest to those examples. A character who acts, reacts and carries a point of view gives a reviewer something visible that is "the creator's original, authentic insights". But "characters put in the same situation over and over again" is also on the list, so one figure in one pose in every video fails too.
- Retention. I found no controlled study comparing stickman and card explainers for factual shorts. What exists is weak: a studio blog (Moonb, a vendor who sells motion graphics) says use 2D characters "when the story is about a person" and motion graphics when the subject is "invisible, abstract, or process-shaped"; characters "cost more and take longer" (https://www.moonb.io/blog/motion-graphics-explainer-videos). A case study of Sam O'Nella Academy (crude hand-drawn figures, 4.5M subscribers) argues that script and voice carry the channel and viewers stayed through a three-year gap, "not the animation style" (https://becomeviral.com/blog/sam-onella-academy-case-study; third-party, one channel, survivorship bias). A vendor eye-tracking write-up of two skincare videos favours a character mascot (https://jeena.tech/blog/skincare-pixar-vs-expert; n=2, vendor, I do not rely on it). Honest summary: nothing here proves one format retains better; the best evidence is that distinctive writing and voice matter more than the rendering style.
- Cost. Cards are cheaper (shapes, type, numbers, already built and code-driven). Characters need poses, props, lip movement; the figure is already rigged in code, so the added cost is mostly new poses and props, not a new pipeline.
- Distinctiveness and copyability. Cards and icon scenes are the default look of mass AI video and trivially copied. The stick-figure style itself is common too (many faceless channels use it, e.g. Alan Becker 34.5M subscribers per https://bestproductivityresources.com/faceless-youtube-channels, stats dated 2026-12-03), so style is not a moat. What is hard to copy: a recurring cast with roles, a consistent voice and humour, and editorial positions.

Recommendation: character-led core with data scenes as seasoning (hybrid, weighted to the character). The character is the identity and the narrator-on-screen. Cards stay, but as props inside the character's world, at most two per video, never the whole structure. Do not bet the channel on stickman style alone: the contribution has to come from writing, cast and evidence layer (section 4).

Repo changes for this:
- Applied now (gen.py): character scenes (story, duo) weighted 5 and 3, cards (stat, compare, timeline) weighted 1 each; at most two card scenes (stat + compare) per video. Over 2000 seeded compositions: average 1.09 card scenes per video, maximum 2 (before: stat up to 2 plus compare, timeline runs of 2-3).
- Next (P2): a recurring cast of 2-3 named characters (host, skeptic, expert-who-might-be-wrong) assigned per series with their own look and speech habit; new scene kinds that draw the fact with the character (scale bar the figure stands next to, map with figure pointing, demo of a mechanism, reaction to the data); icons chosen by the specific noun.
- Next (P2): stat and compare cards render as objects in the character's scene (figure beside the number, figure pushing the two options), not full-screen cards.
- Measure: run audit.py weekly and add "share of frames dominated by text cards" to it.

## 7. Facebook / Meta (priority platform with YouTube; TikTok third)

Source quality, stated plainly. I could fetch these official Meta pages:
- https://transparency.meta.com/enforcement/taking-action/repeatedly-posting-low-quality-content/ (updated Jan 19, 2022): "we demote posts from accounts, Pages and publishers that repeatedly share engagement bait or unoriginal or repurposed content." And: "When publishers repeatedly post unoriginal or repurposed content from other sources, without adding new value, we demote it. If publishers continue to post this content, we implement new demotions for a set period of time."
- https://transparency.meta.com/features/approach-to-ranking/cdgs-changes-corrections (July 2025 entry): Meta removed fourteen older distribution guidelines, including "Domains with Limited Original Content" and "Unoriginal News Articles". This is a change log only; it does not say originality stopped mattering, and the July 2025 and March 2026 announcements below say the opposite.
I could NOT fetch the official creator pages (creators.facebook.com content-monetization-policies and the July 2025 blog post, facebook.com Business Help original-content guidelines): the fetch tool returned SOURCE_NOT_AVAILABLE. Their wording below is therefore second-hand, from press and a vendor guide, and the monthly review must retry the official URLs first.

What is reported (second-hand, quotes are as those outlets quote Meta):
- July 14, 2025, Meta (Facebook for Creators, "Combating Unoriginal Content to Protect and Elevate Creators"): accounts that repeatedly reuse others' videos, photos or text "will not only lose access to Facebook monetization programs for a period of time, but will also receive reduced distribution on everything they share"; duplicates get less distribution; Meta does not penalize reactions, trends or "adding their own takes". Its tips say not to just stitch clips or add a watermark, to favour "authentic storytelling", and that captions should be good quality. Reported by TechCrunch https://techcrunch.com/2025/07/14/following-youtube-meta-announces-crackdown-on-unoriginal-facebook-content/ and, with the Meta quotes, by the vendor guide https://www.clyper.io/guides/facebook-unoriginal-content-policy (third-party, tool vendor).
- March 2026 updated original-content guidelines, via MediaPost https://www.mediapost.com/publications/article/413530/meta-defines-original-content-tests-protection.html : "Facebook prioritizes original content in Feed and Reels recommendations." Original = filmed or created by the publisher. "Enhanced" content (added educational, critical or entertainment value, commentary, new storyline) can qualify. Unoriginal = fully duplicated posts, or third-party material with only minor changes, including basic reaction videos and compilations. "Creators who are not adding substantial creative value will see their content deprioritized, and they may see their account deemed non-recommendable and demonetized, if they continue to post primarily unoriginal content." Meta reports original Reels views and watch time roughly doubled in H2 2025.
- Penalty length: the vendor guide says a limited-originality violation usually means 90 days without monetization. Treat that figure as unconfirmed.
- Content protection and duplicate detection exist (Business Standard, https://www.business-standard.com/technology/tech-news/meta-tightens-rules-against-unoriginal-content-on-facebook-new-facebook-rules-125111800782_1.html): copies of someone's Reel are detected and demoted.

What this means for us (my reading, not Meta's words):
- Our videos are created by us (code-drawn animation, our own script), so the "original" test is about whether the script adds value or is a thin retelling of Wikipedia. That is the same risk as YouTube's. Wikipedia text is third-party material under CC BY-SA; we credit it, but crediting is not enhancement. Meta says permission and credit do not by themselves make content original.
- Template and sameness risk: Meta lists "authentic storytelling" and warns against low-value shorts. Mass-produced identical structure is the fastest way to look like a mass producer.
- Duplicate detection: we must never post the same video twice or near-identical variants across Pages. The gate fp.py blocks near-identical skeletons within one channel; there is no cross-channel guard, so one channel per Page and no reposting the same file is a manual rule.
- No evidence that AI voice alone is penalized on Facebook. Meta's AI labelling applies to realistic AI imagery; our figures are obviously drawn. We still disclose the synthetic voice in the description.

Gate mapping (already in code): thin-script gate (5+ source sentences) and the evidence layer roadmap address "added value"; opener/closer and skeleton gates address mass-production; claim gate addresses accuracy; publish.txt carries source credit and disclosure.

Gaps and next steps (P1): add an "added value" field to every script (one thing the video says that the source does not: a comparison, a scale, a counterpoint), checked by check.py; record the Page-level rule "no cross-posting duplicates"; at the monthly review retry the official creators.facebook.com and Business Help pages and replace second-hand quotes with verbatim ones.

Monthly review order: Facebook and YouTube first, TikTok third.

## 8. One video, three platforms, equal priority (user decision, Dec 5)

The same video goes to YouTube, Facebook and TikTok, so each video must pass every platform's gate. Stricter, not faster.

Per-video requirements (all enforced by check.py or publish.txt unless marked manual):
- Length window per profile in config/lengths.json (default long80 = 62-90 s; mid60 and short40 are the YouTube/Facebook A/B). TikTok needs over one minute (2 s margin against rounding). Source for the TikTok rule: https://www.tiktok.com/support/faq_detail?id=7581821550694013452 (already quoted in section 2; re-verify monthly).
- Synthetic-voice disclosure and source credit in publish.txt, used on all three platforms (YouTube altered/synthetic disclosure, TikTok AI-generated content label, Meta AI labelling). Manual step for whoever publishes: tick the platform's AI/altered-content toggle where it exists.
- Added value over the source (YouTube and Meta "enhanced" test, TikTok originality): thin-script gate now; added-value field queued (P1).
- No near-duplicate across videos, and the same file is not re-uploaded as a second variant on one platform (manual).

Topic policy:
- High-demand topics with a fresh angle. The topic engine now has two "most read" series (Most Read, Trending Now) out of nine, and the space series was removed. channel.json sets max_series_share 0.34 and audit.py fails if one series exceeds 40% of the last 12 videos.
- Honest limit: topic demand comes from Wikipedia pageviews, which is demand for reading, not proof of short-video demand. No platform trend data is used; adding it would need an API I do not have. "Fresh angle" is only enforced as far as the added-value field will enforce it, which is not built yet.

Weekly audit now adds: series spread, videos under the shortest profile minimum, disclosure present in publish.txt. These read state/series.tsv and videos/*/*/publish.txt, which exist only for runs from now on, so for a few weeks those checks cover few videos.

Monthly review additions: re-read YouTube, Facebook Reels and TikTok rules in that equal-priority order, with the Meta official URLs retried first because they were unreachable on Dec 5.
