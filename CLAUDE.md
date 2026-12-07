# Untold India YouTube (and the AlvaX AI reel maker)

## What this repo does
1. **Untold India YouTube Shorts** (Hindi, faceless):
   - `daily-short.yml` posts one Short a day at about 4:53 pm India.
   - Scripts wait in `content/queue/` and are rendered by `pipeline/run.py`.
   - Style: story videos with AI cinematic pictures (Cloudflare FLUX, Apache-2.0) and Wikimedia photos, animated fx (`pipeline/fx.py`), 2–3 word captions with yellow `*keywords*`, Part 1/Part 2 cliffhangers, and a bold thumbnail (`pipeline/thumbnail.py`).
   - When AI pictures are used, `containsSyntheticMedia` is set to true.
   - The weekly script refill is a Claude scheduled task. See `CLAUDE_WEEKLY_PROMPT.md`.
2. **AlvaX daily AI reel (the maker only):**
   - `alvax-reel.yml` runs twice a day: 9:15 am India for the morning reel and 6:15 pm India for the evening reel. `tools/alvax_reel/make.py` builds the reel and publishes it as the release `alvax-reel-latest`.
   - It is **posted** from the `AlvaXpress/alvax-reels` repo (its `aireel.yml`) to the **AlvaX** Instagram and Facebook. It never goes to AlvaXpress.
   - 13 stories rotate, one new story per reel (`concepts.py`).
   - Hindi voice that alternates female and male; on-screen subtitles in Hinglish (`hinglish.py`); Hinglish caption.
   - Site link is alvax.in plus WhatsApp +91 89715 92040. UPI only; no Cash on Delivery.
   - Facts: DTF print; 180 GSM tees, 220 GSM oversized, 320 GSM hoodies.

## Rules
- Free only. This repo is public, so GitHub minutes are free.
- The owner types all tokens and secrets himself. Secrets here: CF_ACCOUNT_ID, CF_AI_TOKEN, YT_*, GEMINI_API_KEY.
- Ask the owner before anything is posted publicly.
- Test runs: `video-test.yml` (input `only`) and `alvax-reel.yml` (inputs `concept`, `voice`). Download results from the releases.
