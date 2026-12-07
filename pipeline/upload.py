"""Upload to YouTube with the free YouTube Data API (OAuth refresh token from GitHub Secrets)."""
import os
import re
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _youtube():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


DEVANAGARI = re.compile(r"[\u0900-\u097F]")


def yt_title(script):
    """YouTube title in Hinglish (Hindi in Roman letters) when the script has one."""
    return script.get("yt_title") or script["title"]


def build_description(script, credits, cfg):
    lines = [(script.get("yt_description") or script["description"]).strip(), ""]
    lines.append("📚 Sources:")
    lines += [f"• {s}" for s in script["sources"]]
    wiki = [c for c in credits if not c.get("ai")]
    if len(wiki) < len(credits):
        lines += ["", "🎨 Pictures: AI-generated illustrations (not real photos of the people or events)."]
    if wiki:
        lines += ["", "🖼 Image credits (Wikimedia Commons):"]
    seen = set()
    for c in wiki:
        if c["title"] in seen:
            continue
        seen.add(c["title"])
        lines.append(f"• {c['title'].replace('File:', '')} — {c['author']} — {c['licence']} — {c['page']}")
    lines += ["", "🎙 Narration: AI voice. Script researched and fact-checked from the sources above.", ""]
    tags = cfg["base_hashtags"] + [h for h in script.get("hashtags", []) if h not in cfg["base_hashtags"]]
    if script.get("yt_title"):  # Hinglish video: keep hashtags in Roman letters too
        tags = [h for h in tags if not DEVANAGARI.search(h)]
    lines.append(" ".join(tags))
    return "\n".join(lines)[:4900]


def upload(video_path, script, credits, cfg, thumb_path=None):
    body = {
        "snippet": {
            "title": yt_title(script)[:100],
            "description": build_description(script, credits, cfg),
            "tags": script.get("tags", [])[:15],
            "categoryId": cfg["category_id"],
            "defaultLanguage": cfg["default_language"],
            "defaultAudioLanguage": cfg["default_language"],
        },
        "status": {
            "privacyStatus": cfg["privacy_status"],
            "selfDeclaredMadeForKids": cfg["made_for_kids"],
            "containsSyntheticMedia": bool(cfg["contains_synthetic_media"] or any(c.get("ai") for c in credits)),
        },
    }
    yt = _youtube()
    req = yt.videos().insert(
        part="snippet,status", body=body,
        media_body=MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True),
    )
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    if thumb_path and cfg.get("set_thumbnail", True):
        set_thumbnail(yt, vid, thumb_path)
    return vid


def set_thumbnail(yt, video_id, thumb_path, tries=8, wait=45):
    """Best effort: Shorts accept a custom thumbnail only after processing,
    and only on verified channels. Never fails the run."""
    for i in range(tries):
        time.sleep(wait)
        try:
            yt.thumbnails().set(videoId=video_id,
                                media_body=MediaFileUpload(str(thumb_path), mimetype="image/jpeg")).execute()
            print("🖼  Custom thumbnail set on YouTube")
            return True
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "forbidden" in msg.lower() or "403" in msg:
                print("ℹ️  YouTube didn't allow a custom thumbnail (channel not verified or not eligible yet). "
                      "Thumbnail is on the Releases page to add by hand.")
                return False
            print(f"   thumbnail not accepted yet (try {i + 1}/{tries}): {msg[:120]}")
    print("ℹ️  Thumbnail not set automatically — it's on the Releases page to add by hand.")
    return False
