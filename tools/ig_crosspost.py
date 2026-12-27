"""Post each new Untold India Short as a Reel to the owner's personal Instagram (desmon_alva).

Runs from .github/workflows/ig-crosspost.yml. Standard library only.

Secrets (the owner adds these himself):
  IG_TOKEN    Instagram Graph API token. A Facebook Page token (from Facebook Login,
              never expires) uses graph.facebook.com. A token that starts with "IG"
              (Instagram Login, 60 days) uses graph.instagram.com.
  IG_USER_ID  the Instagram account id of desmon_alva.

Double-post guard (two layers):
  1. After posting, a small asset "ig-posted.txt" (the media id) is added to the release.
     A release that already has it is skipped.
  2. Before posting, the last 25 Instagram captions are read. If one already starts with
     the Short's title (for example it was posted by hand), the release is marked and skipped.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

MARKER = "ig-posted.txt"
API_VERSION = "v23.0"
SKIP_TAGS = ("alvax-reel-latest", "voice-samples", "video-test", "ai-image-test")
# KIND=short: Untold India Shorts (tags short-*). KIND=jesus: daily Bible story reels (tags jesus-YYYYMMDD-*).
KIND = os.environ.get("KIND", "short")
# KIND=facts: daily true-story reels (tags facts-YYYYMMDD-*). KIND=cartoon: 3D cartoon reels (tags cartoon-YYYYMMDD-*).
# ONLY_TAG: look at this one release only, whatever its age.
ONLY_TAG = os.environ.get("ONLY_TAG", "").strip()
TAG_RE = re.compile(rf"^{KIND}-\d{{8}}-" if KIND in ("jesus", "facts", "cartoon") else r"^short-")


def http(method, url, data=None, headers=None, raw=None):
    body = raw
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        # never print the token
        safe_url = url.split("access_token=")[0]
        raise SystemExit(f"HTTP {e.code} for {method} {safe_url}\n{detail}")


class Graph:
    def __init__(self, token, user_id):
        self.token = token
        self.user_id = user_id
        host = "graph.instagram.com" if token.startswith("IG") else "graph.facebook.com"
        self.base = f"https://{host}/{API_VERSION}"

    def get(self, path, **params):
        params["access_token"] = self.token
        url = f"{self.base}/{path}?{urllib.parse.urlencode(params)}"
        return json.loads(http("GET", url))

    def post(self, path, **params):
        params["access_token"] = self.token
        return json.loads(http("POST", f"{self.base}/{path}", data=params))


class GitHub:
    def __init__(self, token, repo):
        self.repo = repo
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def releases(self):
        if ONLY_TAG:
            url = f"https://api.github.com/repos/{self.repo}/releases/tags/{urllib.parse.quote(ONLY_TAG)}"
            return [json.loads(http("GET", url, headers=self.headers))]
        url = f"https://api.github.com/repos/{self.repo}/releases?per_page=15"
        return json.loads(http("GET", url, headers=self.headers))

    def asset_text(self, asset):
        h = dict(self.headers, Accept="application/octet-stream")
        return http("GET", asset["url"], headers=h).decode("utf-8")

    def add_marker(self, release, text):
        url = (f"https://uploads.github.com/repos/{self.repo}/releases/"
               f"{release['id']}/assets?name={MARKER}")
        h = dict(self.headers, **{"Content-Type": "text/plain"})
        http("POST", url, headers=h, raw=text.encode())


def use_page_token(ig):
    """IG_TOKEN may be a (60-day) Facebook USER token. If a Page linked to this Instagram account is
    reachable, switch to that Page's token: made from a long-lived user token, it never expires."""
    try:
        pages = ig.get("me/accounts", fields="name,access_token,instagram_business_account", limit=100).get("data", [])
    except SystemExit as e:
        print("Could not list Facebook Pages (fine for a Page token):", str(e).splitlines()[0])
        return
    for p in pages:
        if (p.get("instagram_business_account") or {}).get("id") == ig.user_id and p.get("access_token"):
            ig.token = p["access_token"]
            print(f"Using the never-expiring token of Facebook Page '{p.get('name')}'.")
            return
    try:
        info = ig.get("debug_token", input_token=ig.token).get("data", {})
        exp = info.get("expires_at") or info.get("data_access_expires_at")
        if exp:
            left = (datetime.fromtimestamp(exp, timezone.utc) - datetime.now(timezone.utc)).days
            msg = f"IG_TOKEN is a user token that expires in {left} days. Link desmon_alva to a Facebook Page so it never expires."
            print(f"::warning::{msg}" if left < 10 else msg)
    except SystemExit:
        pass


def make_caption(txt):
    if KIND in ("jesus", "facts", "cartoon"):
        return txt.strip()[:2200]
    lines = txt.strip().splitlines()
    lines = [l.replace("#Shorts", "#Reels") for l in lines]
    for i in range(len(lines) - 1, -1, -1):
        if "#" in lines[i]:
            if "#UntoldIndia" not in lines[i]:
                lines[i] = lines[i].rstrip() + " #UntoldIndia"
            break
    caption = "\n".join(lines)
    # Instagram allows 2200 characters. Trim image-credit lines first, never the sources.
    while len(caption) > 2200:
        credit_idx = None
        in_credits = False
        for i, l in enumerate(lines):
            if "Image credits" in l:
                in_credits = True
                continue
            if in_credits and l.startswith("•"):
                credit_idx = i
        if credit_idx is None:
            caption = caption[:2200]
            break
        del lines[credit_idx]
        caption = "\n".join(lines)
    return caption


def main():
    token = os.environ.get("IG_TOKEN", "").strip()
    user_id = os.environ.get("IG_USER_ID", "").strip()
    dry = os.environ.get("DRY", "no") == "yes"
    max_age = float(os.environ.get("MAX_AGE_HOURS", "30"))
    max_posts = int(os.environ.get("MAX_POSTS", "5"))

    if not token or not user_id:
        print("::notice::IG_TOKEN or IG_USER_ID secret is not set yet, so nothing was posted.")
        return

    ig = Graph(token, user_id)
    if not token.startswith("IG"):
        use_page_token(ig)
    gh = GitHub(os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"])

    me = ig.get(user_id, fields="username")
    print(f"Instagram account: @{me.get('username')}")

    recent = ig.get(f"{user_id}/media", fields="caption,timestamp", limit=25).get("data", [])
    recent_caps = [(m.get("caption") or "").strip() for m in recent]

    now = datetime.now(timezone.utc)
    todo = []
    for rel in gh.releases():
        tag = rel["tag_name"]
        if not TAG_RE.match(tag) or tag in SKIP_TAGS or rel.get("draft"):
            continue
        published = datetime.fromisoformat(rel["published_at"].replace("Z", "+00:00"))
        if not ONLY_TAG and now - published > timedelta(hours=max_age):
            continue
        names = {a["name"]: a for a in rel["assets"]}
        if MARKER in names:
            print(f"{tag}: already posted to Instagram (marker found), skipping.")
            continue
        todo.append(rel)

    if not todo:
        print("Nothing new to post.")
        return

    posted = 0
    for rel in sorted(todo, key=lambda r: r["published_at"]):
        if posted >= max_posts:
            print(f"Posted {posted} already this run; the rest wait for the next run.")
            break
        tag = rel["tag_name"]
        names = {a["name"]: a for a in rel["assets"]}
        mp4 = next((a for n, a in names.items() if n.endswith(".mp4")), None)
        txt = next((a for n, a in names.items() if n.endswith(".txt")), None)
        thumb = next((a for n, a in names.items() if n.endswith("-thumbnail.jpg") or n == "cover.jpg"), None)
        if not mp4 or not txt:
            print(f"{tag}: missing .mp4 or .txt, skipping.")
            continue
        raw = gh.asset_text(txt)
        title = raw.strip().splitlines()[0].strip()
        if any(c.startswith(title) for c in recent_caps):
            print(f"{tag}: a post with this title is already on Instagram, marking and skipping.")
            if not dry:
                gh.add_marker(rel, "already-posted\n")
            continue
        caption = make_caption(raw)
        print(f"{tag}: will post \"{title}\" ({len(caption)} chars)")
        if dry:
            print("Dry run: nothing posted.")
            continue

        params = dict(media_type="REELS", video_url=mp4["browser_download_url"],
                      caption=caption, share_to_feed="true")
        if thumb:
            params["cover_url"] = thumb["browser_download_url"]
        container = ig.post(f"{user_id}/media", **params)["id"]
        print(f"Container {container} created, waiting for Instagram to process the video...")

        status = ""
        for _ in range(60):  # up to 10 minutes
            time.sleep(10)
            info = ig.get(container, fields="status_code,status")
            status = info.get("status_code", "")
            if status == "FINISHED":
                break
            if status in ("ERROR", "EXPIRED"):
                raise SystemExit(f"Instagram could not process the video: {info}")
        if status != "FINISHED":
            raise SystemExit("Instagram did not finish processing the video in 10 minutes.")

        media_id = ig.post(f"{user_id}/media_publish", creation_id=container)["id"]
        gh.add_marker(rel, f"{media_id}\n")
        posted += 1
        print(f"::notice::Posted {tag} to @{me.get('username')} as media {media_id}")


if __name__ == "__main__":
    main()
    sys.exit(0)
