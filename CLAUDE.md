# Everyday Genius — daily TikTok pipeline

This repo is the working folder for the owner's faceless TikTok account **Everyday Genius**:
short animated explainers on how everyday things secretly work. Each daily run makes ONE
video, publishes the file here, and schedules it on TikTok through Metricool.

## THE GOAL: earn $25 a month from TikTok (set by the owner, 23 Nov 2026)

$25 a month pays for Metricool's paid plan (the owner subscribed to Starter on 24 Nov 2026), so the account pays for itself. The route is TikTok's
**Creator Rewards Program**, which needs (TikTok newsroom + programme terms, checked 23 Nov 2026):
- **10,000 followers** and **100,000 video views in the last 30 days**, all authentic.
- A **personal account** in good standing in an eligible country (the UK is). The owner doesn't want a Business
  account, and that's correct for this programme anyway. Never suggest switching.
- Only videos **at least 1 minute long** earn. **Length is flexible for now** (owner, 24 Nov 2026): short videos
  (about 30–45 s) are fine, and so are videos over a minute. Pick what suits the topic: a single fast fact can be
  short; a topic with enough for a minute should run over 62 s so it can earn later.

Every decision serves this: hooks and retention that win followers, four strong videos a day (three explainers and The Pennys),
and nothing that risks the account (no fake engagement, no rewards for likes or follows, no copied content,
and keep the AI disclosure). Report progress towards 10k followers and 100k views in 30 days when the
analytics log shows it.

## Fixed facts

| Thing | Value |
| --- | --- |
| GitHub repo | `jacktomrod10-rgb/tiktok-videos.` (the name ends with a dot) — clone to `/home/claude/tiktok-videos._` |
| Public file URL | `https://raw.githubusercontent.com/jacktomrod10-rgb/tiktok-videos./main/videos/<file>.mp4` |
| Metricool | brand/blogId `8305380`, timezone `Europe/London`, TikTok account linked (jackrodgers102) |
| Metricool plan | **Starter (paid) since 24 Nov 2026**: no monthly post cap (Metricool's fair-use policy applies). Before that: Free, 20 posts a month |
| Post times | **Four videos a day in total** (owner, 6 Dec 2026): explainers at **07:00, 16:00 and 19:00 Europe/London**, and The Pennys at 13:00. Explainer runs: **09:43** ("Daily TikTok video") makes the **19:00** video the same day; **12:17** ("Daily TikTok video (7am explainer)") makes the **next morning's 07:00** video; **13:29** ("Daily TikTok video (4pm explainer)") makes the **16:00** video the same day. If a same-day run is already within 30 min of its slot or past it, use one hour from now. Before scheduling, each run checks Metricool for a post already in its slot and stops if one is there, so a slot never gets two. History: a 16:00 run (24 Nov) was paused on 25 Nov after the four short videos of 24 Nov got 3–4 views each (short length, not the time slot, was the likely cause); two a day from 30 Nov; four a day from 7 Dec |
| Posting route | **Metricool only.** The Chrome / TikTok Studio route is retired (24 Nov 2026): the format tests posted that way showed 0 views after several hours. Don't use it unless the owner asks |
| Voice | Kokoro `bm_george` (British male, chosen by the owner), set in `studio/kit.py` |
| Stats (optional) | Windsor connector `tiktok_organic`, account `_000od0_ziCgbX4rS4Lw3KlPBn_Doym-UYGw` (read-only) |

## Daily run procedure

1. **Set up.** `pip install --break-system-packages -q kokoro-onnx soundfile`. Voice models download
   automatically from GitHub on first use. Work from the repo root.
2. **Pick and claim the topic.** Pull main, then take the first `- [ ]` line in `topics.md`. Lines marked `- [~]` are
   claimed by another explainer run: skip them. Claim yours straight away so two runs never make the same topic:
   change it to `- [~]`, add `(claimed <date> for <slot>)`, commit and push before researching. If the run stops
   without posting, set it back to `- [ ]` and push. Episode number = number of ticked topics that were actually
   posted (ignore lines marked `NOT POSTED` or `SKIPPED`) + number of `[~]` lines above yours + 1.
3. **Research.** Look up every factual claim you plan to use (WebSearch/WebFetch). Each claim needs one
   primary/official source or two independent reputable ones. Drop any claim you can't verify. If the
   topic doesn't hold up, mark it `[x] SKIPPED: reason` and take the next one. Save the sources to
   `videos/<YYYY-MM-DD>-<slug>/sources.md` (claim → URL).
4. **Write the script** as `videos/<YYYY-MM-DD>-<slug>/make.py`, copying the structure of
   `examples/uk_plug.py`:
   - Length is flexible (see THE GOAL): either **short, 30–45 s** (about 80–120 words in 5–8 lines: hook, the surprising
     fact, two or three supporting beats, comment ask, follow) or **long, 63–75 s** (about 180–200 words in 8–12 lines).
     Never between 46 and 62 s: too long to be snappy, too short to earn.
   - Line 1 is the hook, 10 words or fewer, a surprising claim ("X is secretly genius", "You've been
     using X wrong", "There's a reason X is Y").
   - Line 2 must be the most surprising concrete fact, said straight away. No "the answer is…" or
     "let me explain" filler, and no jargon or background before the payoff. Day-1 data: the microwave
     video's filler line 2 lost over half of its remaining viewers by 10 s (see `notes/performance.md`).
   - Ask the comment question in the voiceover, in the second-to-last line, e.g. "Did you know this one?
     Tell me in the comments." Caption questions alone got zero comments.
   - Last line ends with "Follow for more everyday genius."
   - Pass `title="<the question the video answers, with 1–2 *highlighted* words>"` to `Video(...)`: it shows as a
     headline under the series tag for the whole video (see `videos/2026-11-23-microwave-door/make.py`).
   - Captions are automatic: word-by-word highlight, timed to the voice's pauses. Keep `display` punctuation
     matching `lines` so the timing lines up.
   - `lines` = what the voice says: write numbers, years and units as words ("nineteen forty-seven",
     "thirteen amps"). `display` = the captions: digits allowed, mark 1–3 key words per line with `*word*`.
5. **Voice.** `python3 -I videos/<dir>/make.py tts`. Read the printed phonemes; if a word or number is
   mispronounced, respell it in `lines` and rerun. Check the TOTAL is 28–48 s (short) or 62–80 s (long). Fix it by adding or cutting a line, not by changing the voice speed.
6. **Visuals.** One `@V.scene(...)` per idea, 3–5 scenes for a short video or 4–7 for a long one, using the kit (`Pen`, `pill`, `tick`, `cross`,
   `sparkle`, `big_number`, `flow_dots`, `bar_chart`, `arrow`). Rules:
   - Draw simple flat diagrams of the thing being explained; something should move at all times.
   - Keep everything inside x 60–1000, y 300–1150 (captions live around y 1270, the top bar above 300).
   - No real people, no brand logos or mascots, no copyrighted characters. Naming a brand as a fact is fine.
7. **Check stills before rendering.** `python3 -I videos/<dir>/make.py stills <t1> <t2> ...` at the busiest
   moment of every scene, then **Read the contact sheet image** and fix overlaps, clipped labels or empty
   frames. Repeat until clean.
8. **Render.** `python3 -I videos/<dir>/make.py render videos/<YYYY-MM-DD>-<slug>.mp4`. Pull 3–4 frames from
   the finished file with ffmpeg and look at them.
9. **Publish the file.** `git add` the mp4, `make.py` and `sources.md`; commit; then
   `git -c push.negotiate=true push`. Confirm the raw URL returns HTTP 200 with `curl -sIL`.
10. **Schedule in Metricool** with `createScheduledPost` (blogId `8305380`). Use this `info`, filled in:
    ```json
    {"autoPublish": true, "descendants": [], "draft": false, "firstCommentText": "", "hasNotReadNotes": false,
     "media": ["<raw URL>"], "mediaAltText": [], "providers": [{"network": "tiktok"}],
     "publicationDate": {"dateTime": "<YYYY-MM-DD>T19:00:00 (4pm run: T16:00:00; 7am run: <next day>T07:00:00)", "timezone": "Europe/London"},
     "shortener": false, "smartLinkData": {"ids": []}, "videoCoverMilliseconds": 1500,
     "text": "<hook sentence>. <question for comments>? #howitworks #everydaygenius #<topic> #<topic> #learnontiktok · AI voiceover",
     "tiktokData": {"disableComment": false, "disableDuet": false, "disableStitch": false,
                    "privacyOption": "PUBLIC_TO_EVERYONE", "commercialContentThirdParty": false,
                    "commercialContentOwnBrand": false, "title": "<short title>", "autoAddMusic": false,
                    "photoCoverIndex": 0, "isAigc": false}}
    ```
    - The caption is one line (TikTok drops line breaks) and **must end with `· AI voiceover`**. The owner
      chose this caption disclosure instead of TikTok's AI badge, so keep `isAigc` false.
    - If Metricool returns a plan or post-limit error, don't retry. Tell the owner (step 12).
    - **Plan:** the account has been on Metricool Starter (no monthly post cap) since 24 Nov 2026, so there's no
      20-a-month count any more. If Metricool returns a plan or post-limit error, the plan may have lapsed: don't
      retry, and tell the owner.
11. **Log it.** Tick the topic in `topics.md` (`[~]` → `[x]`, dropping the claim note) with the date, post time, episode number
    and Metricool `uuid`. Commit and push.
12. **Tell the owner.** `SendUserMessage`: the title, the post time ("posts at 19:00", "posts at 16:00", or "posts at 07:00 tomorrow"), the Metricool `plannerUrl`, and a note
    that they can delete it there before then if they don't like it. Then `SendUserFile` the mp4.
    If anything failed, post nothing broken: send one message saying what failed and what's needed.

## The Pennys (second series on this account)

A separate daily run makes the interactive family series at 13:00; its instructions are in
`series/pennys/SERIES.md`. The explainers post at 07:00, 16:00 and 19:00, so they don't clash. Don't edit `series/` from
the explainer run.

## Content rules

- Topics: how everyday objects, systems and inventions work. Keep them international, not UK-only, unless
  the topic is inherently British.
- Avoid: medical or health advice, financial or investment advice, politics, news, crime, anything about
  real private individuals, and dangerous "how to" content (no DIY electrics instructions etc.).
- No superlatives ("the safest", "the first") unless a source says so explicitly.
- Vary the hooks and the scene layouts from video to video (three explainers a day now), so the feed doesn't look
  templated.
- When fewer than 9 topics are left unticked, research and append 15 new ones that fit these rules (at three a day
  the queue empties fast). Favour objects whose trick the camera can show working; the analytics log found these
  hold viewers better than invisible electronics.

## Analytics (handled elsewhere, don't run your own)

The owner's separate "TikTok analytics team" chat adds each day's stats at midnight to the Claude Doc
**TikTok Analytics Log: Everyday Genius** (https://claude.ai/artifact/37JKLVeXi2CuAdtBPofn7s; with the docs
tools: `read` with ref `{"object":"project","id":"37JKLVeXi2CuAdtBPofn7s"}`, then read its tab).
- Before writing the script (step 4), read that doc's findings and "Next video" sections if the docs tools are
  available, and apply what it recommends where it fits these rules. If it can't be read, carry on without it.
- Don't edit that doc, and don't pull analytics yourself (no Windsor or Metricool stats calls). The owner, 24 Nov 2026:
  this chat makes the TikToks; for any numbers, ask the "TikTok analytics team" chat. Read the log doc first; if it
  doesn't answer the question, message that chat with SendMessage when ListAgents shows it, otherwise tell the owner
  what you'd like the analytics team to check. (Exception: The Pennys run still reads comments to count A/B/C votes.)
  `notes/performance.md` keeps the day-1 lessons.
