"""Upload to YouTube with the free YouTube Data API (OAuth refresh token from GitHub Secrets)."""
import os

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


def build_description(script, credits, cfg):
    lines = [script["description"].strip(), ""]
    lines.append("📚 Sources:")
    lines += [f"• {s}" for s in script["sources"]]
    lines += ["", "🖼 Image credits (Wikimedia Commons):"]
    seen = set()
    for c in credits:
        if c["title"] in seen:
            continue
        seen.add(c["title"])
        lines.append(f"• {c['title'].replace('File:', '')} — {c['author']} — {c['licence']} — {c['page']}")
    lines += ["", "🎙 Narration: AI voice. Script researched and fact-checked from the sources above.", ""]
    tags = cfg["base_hashtags"] + [h for h in script.get("hashtags", []) if h not in cfg["base_hashtags"]]
    lines.append(" ".join(tags))
    return "\n".join(lines)[:4900]


def upload(video_path, script, credits, cfg):
    body = {
        "snippet": {
            "title": script["title"][:100],
            "description": build_description(script, credits, cfg),
            "tags": script.get("tags", [])[:15],
            "categoryId": cfg["category_id"],
            "defaultLanguage": cfg["default_language"],
            "defaultAudioLanguage": cfg["default_language"],
        },
        "status": {
            "privacyStatus": cfg["privacy_status"],
            "selfDeclaredMadeForKids": cfg["made_for_kids"],
            "containsSyntheticMedia": cfg["contains_synthetic_media"],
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
    return resp["id"]
