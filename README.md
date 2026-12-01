# Untold India — automatic YouTube Shorts (free)

Every day, GitHub makes one history Short and uploads it to your channel:

```
Claude writes scripts (weekly)  →  content/queue/*.json
GitHub Actions (daily, free)    →  AI voice (edge-tts) → Wikimedia images (licence-checked)
                                →  video 1080x1920 + word-by-word captions + music
                                →  YouTube upload with sources + image credits + AI label
```

**Cost: ₹0.** Keep this repo **public** so GitHub Actions minutes are unlimited. Your YouTube keys stay hidden in GitHub Secrets.

---

## One-time setup (about 30 minutes)

### 1. Make the YouTube channel
- Sign in to YouTube with your Google account → **Create a channel** → name it *Untold India* (or your choice).
- Add a profile picture and banner, and write a 2-line description.

### 2. Put this code on GitHub
- Make a **new public repository**, e.g. `untold-india-shorts`.
- Upload all these files, keeping the folders as they are (especially `.github/workflows/`).

### 3. Get the YouTube upload key (Google Cloud, free)
1. Open https://console.cloud.google.com → **New project** → name it `untold-india`.
2. **APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.
3. **Google Auth Platform / OAuth consent screen** → **External** → app name `Untold India Uploader`, enter your email, and save.
   - **Data access / Scopes** → add `https://www.googleapis.com/auth/youtube.upload`.
   - **Audience** → click **Publish app** so it's "In production". ⚠️ If you skip this, the key stops working after 7 days.
4. **Credentials → Create credentials → OAuth client ID → Web application**.
   - Under **Authorized redirect URIs**, add `https://developers.google.com/oauthplayground`.
   - Save, then copy the **Client ID** and **Client secret**.
5. Open https://developers.google.com/oauthplayground
   - Click the ⚙️ (top right) → tick **Use your own OAuth credentials** → paste the Client ID and secret.
   - In "Step 1", type `https://www.googleapis.com/auth/youtube.upload` in the box → **Authorize APIs**.
   - Sign in with the account that owns the channel and choose the channel. When "Google hasn't verified this app" appears, tap **Advanced → Go to… (unsafe)**. This is safe because it's your own app.
   - "Step 2" → **Exchange authorization code for tokens** → copy the **Refresh token**.

### 4. Save the keys in GitHub
Repo → **Settings → Secrets and variables → Actions → New repository secret**. Add these 3:

| Name | Value |
|---|---|
| `YT_CLIENT_ID` | Client ID |
| `YT_CLIENT_SECRET` | Client secret |
| `YT_REFRESH_TOKEN` | Refresh token |

### 5. Edit `config.json`
- Set `contact_email` to your email. Wikimedia asks automated tools to include one.

### 6. Test it
- Repo → **Actions** tab → enable workflows → **Daily Short** → **Run workflow** → choose upload = **no**.
- When it finishes (about 3–5 minutes), open the run → **Artifacts** → download `short-video` and watch it.
- If you're happy with it, run it again with upload = **yes**. After that it runs on its own every day at 7:07 pm India time.

---

## Important: uploads start as *Private*

YouTube keeps videos uploaded through a new, unaudited API project **private**. This is a YouTube rule for all new apps.

- **Until you're audited:** open the YouTube Studio app → the new Short → set it to **Public**. One tap a day. This also lets you check every video, which is good for the first weeks.
- **To go fully automatic:** fill in the free audit form at https://support.google.com/youtube/contact/yt_api_form ("API Services – Audit and Quota Extension"). Explain that it's a personal channel uploading its own videos. After approval, change `"privacy_status": "private"` to `"public"` in `config.json`.

## Weekly: refill the scripts
The queue has 7 scripts, which is 1 week. Every week, open Claude and paste `CLAUDE_WEEKLY_PROMPT.md`, or let Claude do it as a weekly scheduled task. If the queue runs empty, nothing is posted. It never posts junk.

## Channel-safety features built in
- **Images:** only public domain, CC0, CC BY or CC BY-SA from Wikimedia Commons. Author, licence and link go into every description automatically.
- **Music:** only the files you add from the YouTube Audio Library ("Attribution not required").
- **Voice:** free Microsoft neural voice. "Altered or synthetic content" is declared automatically (`contains_synthetic_media`).
- **Every script needs 2 or more sources.** They're listed in the description.
- **Safety check before every run:** word limits, required fields, and a blocked list of sensitive words (religion conflict, caste, politics). A script that fails is **not** posted.
- **No two videos look the same:** motion styles are shuffled per video (zoom in, zoom out, pan, blurred-frame). Hooks and endings vary.
- **At most 1 upload a day.** No bulk posting.

## Settings you can change (`config.json`)
- `voice`: `hi-IN-MadhurNeural` (Hindi male, default) or `hi-IN-SwaraNeural` (Hindi female). For English: `en-US-AndrewNeural`, `en-IN-PrabhatNeural`.
- Background music: generated automatically for every video (copyright-free). `music_volume` sets how loud it is (0.3 = soft). Add your own YouTube Audio Library mp3s to `assets/music/` to use those instead. Set `auto_music` to false for voice only.
- `voice_rate`: speed, e.g. `+0%` to `+10%`.
- `max_uploads_per_run`: keep this at 1.
- Posting time: change the `cron` line in `.github/workflows/daily-short.yml`. It's in UTC.
