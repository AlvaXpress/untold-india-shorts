# Untold India YouTube (and the AlvaX AI reel maker)

## What this repo does
1. **Untold India YouTube Shorts** (Hindi, faceless):
   - `daily-short.yml` posts one Short a day at about 4:53 pm India.
   - Scripts wait in `content/queue/` and are rendered by `pipeline/run.py`.
   - Style: story videos with AI cinematic pictures (Cloudflare FLUX, Apache-2.0) and Wikimedia photos, animated fx (`pipeline/fx.py`), 2–3 word captions with yellow `*keywords*`, Part 1/Part 2 cliffhangers, and a bold thumbnail (`pipeline/thumbnail.py`).
   - When AI pictures are used, `containsSyntheticMedia` is set to true.
   - Script refill runs on GitHub alone: `refill.yml` (Mon + Thu) writes new scripts with the free Gemini key when 8 or fewer are queued. `CLAUDE_WEEKLY_PROMPT.md` is only for hand-written batches.
2. **AlvaX daily AI reel (the maker only):**
   - `alvax-reel.yml` runs twice a day: 9:15 am India for the morning reel and 6:15 pm India for the evening reel. `tools/alvax_reel/make.py` builds the reel and publishes it as the release `alvax-reel-latest`.
   - It is **posted** from the `AlvaXpress/alvax-reels` repo (its `aireel.yml`) to the **AlvaX** Instagram and Facebook. It never goes to AlvaXpress.
   - 13 stories rotate, one new story per reel (`concepts.py`).
   - Hindi voice that alternates female and male; on-screen subtitles in Hinglish (`hinglish.py`); Hinglish caption.
   - Site link is alvax.in plus WhatsApp +91 89715 92040. UPI only; no Cash on Delivery.
   - Facts: DTF print; 180 GSM tees, 220 GSM oversized, 320 GSM hoodies.

3. **Instagram cross-post to desmon_alva: STOPPED 2026-12-12** (`ig-crosspost.yml` is disabled, don't re-enable). Old notes:
   - `ig-crosspost.yml` (7:47 pm Dubai, backups 8:47 and 10:17 pm) posts each new `short-*` release as a Reel to the owner's personal Instagram desmon_alva with `tools/ig_crosspost.py` (Instagram Graph API).
   - Double-post guard: an `ig-posted.txt` asset is added to the release after posting; the same title already on Instagram also counts as posted.
   - Secrets IG_TOKEN (Facebook Page token, never expires; or an Instagram-login token starting "IG", which expires in 60 days) and IG_USER_ID. Without them the job just skips.
   - Manual run: "Run workflow" with dry = yes checks the token and shows what would post.

4. **Daily Jesus / Bible story reel to desmon_alva: STOPPED 2026-12-26** (owner: amazing facts instead; `jesus-daily.yml` is disabled, don't re-enable unless the owner asks). Old notes:
   - `jesus-daily.yml` (8:23 am Dubai + backups 10:13 am, 12:43 pm, 4:33 pm) refills the story queue, makes the next story from `content/jesus/queue/` into release `jesus-YYYYMMDD-<id>`, then posts it with `tools/ig_crosspost.py` (KIND=jesus, one per run, same marker guard).
   - `tools/jesus_refill.py` writes 7 new stories with the free Gemini key from `content/jesus/topics.json` when fewer than 4 are queued (state in `content/jesus/used.json`). If Gemini fails and the queue is empty it re-uses the oldest story, so a reel still goes out.
   - Manual run: input post = dry (default, shows what would post), yes, or no.
   - Theme + verse (owner rule 2026-12-13: inspirational topics, Bible names and Bible words only): every story has `theme`/`theme_hi` (Vishwas, Maafi, Himmat, Prem...) and `verse` (English ref). `make.py` adds an "Aaj ka vachan" scene before the end scene that reads the verse word for word from `content/jesus/hindi_bible.json.gz` (Hindi O.V., via `tools/hindi_bible.py`), shows the theme on the end card and puts verse + theme in the caption. Verses are never AI-written; `topics.json` holds a hand-checked verse per topic, and the refill prompt gives Gemini the Hindi passage so spoken lines use the Bible's own words. Note: that Hindi file is off by one verse in John 2, so check any new verse ref by printing it (`python3 tools/hindi_bible.py "Luke 2:10"`).
   - Language (owner rule 2026-12-15): voice-over is Kannada on odd days and Hindi on even days (Dubai date, epoch-day parity; 16 Dec 2026 = Kannada); on-screen text and caption stay Hinglish. Kannada days speak each scene's `vo_kn` with the free edge-tts voice kn-IN-GaganNeural and read the verse from `content/jesus/kannada_bible.json.gz` (`tools/hindi_bible.py` lang "kn"; `clean_kn` only fixes that file's split words/dashes). A story with no full `vo_kn` stays Hindi. Gemini refill writes `vo_kn` too. Manual run inputs: lang (auto/hi/kn) and sample=yes (release `jesus-sample-<lang>-<id>`, never posted, story stays queued).
   - Names (owner rule 2026-12-12): only names that appear in the Bible passage, never invented ones, spelled as the Hindi Bible does (voice: यीशु, मरियम, यूसुफ़, पतरस...; on-screen/title: Yeshu, Mariyam, Yusuf, Patras...). `tools/jesus_names.py` fixes English forms automatically; image prompts stay English.

5. **alvax.in backup timers** (`alvax-timers.yml`, desmon approved 14 Dec 2026): GitHub stopped firing scheduled runs in AlvaXpress/alvaxpress-autopost on 13 Dec, so this repo starts its jobs (challenge reel, shop guide, ig-reply, inventory, growth stats, keep-alive) at their usual times with secret AUTOPOST_TOKEN (fine-grained, autopost only, Actions read/write). Those jobs skip if already posted.

6. **Daily reel to desmon_alva: 3D cartoon first, true story as the backup (desmon 27 Dec 2026):**
   - One reel a day, never two. `tools/facts_reel/pick.py` chooses: a finished cartoon (release `cartoon-YYYYMMDD-<id>` with reel.mp4, cover.jpg, caption.txt; YYYYMMDD = the Dubai day it should go out) is posted by `facts-daily.yml` as it is; on a day without one, the next true story is made and posted. An unposted cartoon stays due on later days; a future-dated one waits.
   - `facts-daily.yml` (every 15 minutes 8:04-11:49 am Dubai, then hourly until 8:23 pm; one reel a day) takes the first folder in `content/facts/queue/`, makes release `facts-YYYYMMDD-<id>`, posts it (`tools/ig_crosspost.py`, KIND=facts) and moves the folder to `content/facts/done/`.
   - Steps in `tools/facts_reel/`: `assets.py` (pictures, depth maps, voice with word times), `geo.py` (map zoom and real Sentinel-2 pictures), `render.py` (edit), `sound.py` (own music and effects).
   - Stories are written by hand (Claude) and every fact is checked against a source named in the caption. The queue does not refill itself; an empty queue fails the job. Real people are shown only from behind.
   - `cap` (Hinglish) must have exactly as many words as `vo` (Hindi); word numbers in `title`/`shots`/`bars` count from 0.
   - Manual run with post = preview makes a test video in release `facts-assets-<id>` without posting; its pictures are re-used on the day.
   - **Must never cost money:** at most 16 pictures a run (~210 of the 10,000 free Cloudflare neurons each), 7-12 per story, one story a day.
   - Mix (desmon 27 Dec 2026): true stories that vary day by day between real incidents, thrillers, amazing rescues and surprises. Every story needs a `cover` dict (proper thumbnail). Posted directly, no previews.
   - Real incidents (desmon asked 26 Dec 2026, same format): only events confirmed by several news sources, nothing invented, no real person shown, `ai_label` in the story puts "AI VISUALS, NOT REAL FOOTAGE" on the pictures. `content/facts/next.txt` names a story that must go first.
   - `local-pictures.yml` makes a story's pictures with the same FLUX model on GitHub's own CPU (no Cloudflare use), 20-50 minutes; the daily job then re-uses them.

8. **@alvax.in: two music-only reels a day (desmon, 27 Dec 2026; replaces section 7, the Challenge and all older @alvax.in reels):**
   - `alvax-reels.yml` + `tools/real_reel/daily.py`: 11 AM and 5 PM India, every time another format and another track. Queue `content/alvaxreal/queue/<NNN-id>/`, posted ones in `done/`. Spare reels are made ahead as releases `alvaxready-<id>`; the day's reels are `alvaxfacts-<India date>-am|pm-<id>`; alvaxpress-autopost `alvax-facts-post.yml` posts them. No old reel fills an empty slot.
   - `gold.json` = design reel (`gold.py`: scenes hook, wipe, versus, slices, shutter, moves, strip, pair, grid, fan, views, details, ready, colours, where, comment; "theme" sets colours and photo shape). `shop.json` = 3D boutique room (brown wall, ring light, bulbs, palms, shelves, the owner's round AlvaX Women's Fashion logo: small on the wall in the wall's own gold (approved 28 Dec), full colour on the end screen, never redrawn; desmon 28 Dec: "Perfect go with this format for alvax.in reels") (`boutique.py`; background picture from `shop_scene.py`; outfits cut out with masks). `hold.txt` in a folder keeps it from posting.
   - Since 30 Dec boutique reels open with four beats where every colour (or close-up) flashes by under a question (`opening()` in `boutique.py`; optional "question" in shop.json). To go back: set `S["open"]` to 0 and LOOK to "-gold" in `daily.py` (those reels are still in the releases).
   - Rules: real alvax.in products exactly as in the shop photos (never redrawn, no see-through), no voice, no singing, loud CC0 music only (`song.py`, about -9.5 LUFS, source and licence noted in the caption), 30 s or more, HD (under 14.4 MB so the poster never re-encodes the picture), no price, at most 5 hashtags, strong first second, proper cover, end card visit alvax.in / follow @alvax.in. Facts only from the product page. Avoid photos with supplier codes, watermarks or people who may be real or famous.
   - Both reels = boutique, ONE product in all its colours (desmon 28 Dec: "one dress with different colour"): colours come from `colorImages` on the product page, one photo and one number per colour. A product with one colour (gown, lehenga, set) keeps the same format but every change shows another detail: each look has its own `close` or `detail` {photo, crop} (desmon 28 Dec). Morning AND evening are this boutique format only (desmon 28 Dec 2026); design reels (`gold.json`) stay in the queue unused. `swap.txt` ("<India date> <slot> <id>") changes a loaded reel. "face": 0.3 in reel.json = the top part of the photos has a face, so it is never sharpened.
   - Outfits stand on the round stage of the shop (desmon 28 Dec: "not in the air, see legs, keep standing position"): prefer photos with feet or a full hem, never a cut-off hem; close-ups zoom into the same room. Every reel has its own track; `daily.py` stops on a repeated one.
   - The product is the hero (desmon 28 Dec, reference picture): outfit about 65% of the picture height, evenly lit, shop behind dark and soft, small serif words beside the outfit, never across it, colour name only in close-ups.
   - The queue does not refill itself: crops, words and tracks are chosen by Claude and checked by eye. An empty queue fails the job.

7. **@alvax.in product reel in the facts format (LIVE from 26 Dec 2026, desmon approved):**
   - Real alvax.in products only, for @alvax.in only (never desmon_alva). Same maker as section 6, own queue `content/alvaxfacts/queue/`.
   - Scenes with "photo" use the product's own shop photo (`tools/facts_reel/photos.py`, untouched, no depth warp, gentle zoom); no AI pictures. Facts only from the product page, plus true fabric origin. No price. Avoid watermarked photos. A story can carry a `cover` dict for a proper thumbnail (boards inside the 3:4 grid crop).
   - desmon "change format every day": it posts at 5 PM India on **Wed + Sat** only (`alvax-facts.yml` crons, poster `alvax-facts-post.yml` in alvaxpress-autopost); other days the colour reel rotates formats. When the queue is empty, the scheduled run writes the next story itself with `tools/facts_reel/autostory.py` (no AI writer): Saturday = funny reel from its hand-written joke bank (each joke once, `content/alvaxfacts/used.json`), other days = product story with facts from the product page and a true craft-origin map from its ORIGINS table (map dropped if geo fails). Voice en-IN-NeerjaNeural reading Roman Hinglish.
   - The 8 PM Challenge reel (alvaxpress-autopost `challengereel.yml`) uses this maker on even Day numbers (`.github/challenge/story.py`), the classic look on odd days.

8. **@alvax.in from 28 Dec 2026 (desmon: strictly the new realistic reels, no Challenge, "don't miss posting"):** two reels a day, prereleases `alvaxfacts-YYYYMMDD-am-<id>` (11 AM India) and `-pm-<id>` (5 PM), posted by alvaxpress-autopost `alvax-facts-post.yml`. The Challenge, morning, colour and Wed/Sat story reels are switched off (not deleted); no backup reel fills an empty slot. `alvax-timers.yml` starts the poster 3 times per slot.

## Rules
- Free only. This repo is public, so GitHub minutes are free.
- The owner types all tokens and secrets himself. Secrets here: CF_ACCOUNT_ID, CF_AI_TOKEN, YT_*, GEMINI_API_KEY, IG_TOKEN, IG_USER_ID.
- Ask the owner before anything is posted publicly.
- Test runs: `video-test.yml` (input `only`) and `alvax-reel.yml` (inputs `concept`, `voice`). Download results from the releases.
