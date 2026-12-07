"""Copyright-safe images from Wikimedia Commons.

Only public-domain / CC0 / CC BY (and optionally CC BY-SA) images are accepted.
Every image used is recorded with author + licence + link for the description.
"""
import html
import re
import time
from pathlib import Path

import requests

API = "https://commons.wikimedia.org/w/api.php"

# Lower number = preferred licence
LICENCE_RANK = [
    (re.compile(r"public domain|^pd\b|^pd-", re.I), 0),
    (re.compile(r"^cc0", re.I), 0),
    (re.compile(r"^cc[ -]by(?![ -]?(sa|nc|nd))", re.I), 1),
    (re.compile(r"^cc[ -]by[ -]?sa", re.I), 2),
]
BAD = re.compile(r"\b(nc|nd|non-?commercial|fair use|all rights reserved)\b", re.I)


def _clean(s):
    s = re.sub(r"<[^>]+>", "", html.unescape(s or "")).strip()
    return re.sub(r"\s+", " ", s)[:120] or "Unknown author"


def _licence_rank(short_name, allow_sa):
    if not short_name or BAD.search(short_name):
        return None
    for pattern, rank in LICENCE_RANK:
        if pattern.search(short_name.strip()):
            if rank == 2 and not allow_sa:
                return None
            return rank
    return None


def search(query, cfg, session):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrnamespace": 6, "gsrlimit": 25,
        "gsrsearch": f"{query} filetype:bitmap",
        "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime",
        "iiurlwidth": 1280,
    }
    r = session.get(API, params=params, timeout=30)
    r.raise_for_status()
    pages = (r.json().get("query") or {}).get("pages", {})
    results = []
    for page in sorted(pages.values(), key=lambda p: p.get("index", 999)):
        info = (page.get("imageinfo") or [{}])[0]
        if info.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if min(info.get("width", 0), info.get("height", 0)) < 700:
            continue
        meta = info.get("extmetadata", {})
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        rank = _licence_rank(lic, cfg["allow_cc_by_sa_images"])
        if rank is None:
            continue
        results.append({
            "rank": rank,
            "title": page["title"],
            "url": info.get("thumburl") or info["url"],
            "page": info.get("descriptionurl", ""),
            "author": _clean((meta.get("Artist") or {}).get("value")),
            "licence": lic,
        })
    # keep search relevance order, but prefer freer licences among the top hits
    top = results[:8]
    return sorted(top, key=lambda x: x["rank"]) + results[8:]


def _download(session, url, path):
    """Polite download with back-off. Returns True on success."""
    url = url.split("?")[0]  # drop tracking parameters
    for wait in (0, 3, 8, 20):
        if wait:
            time.sleep(wait)
        try:
            r = session.get(url, timeout=60)
        except requests.RequestException:
            continue
        if r.status_code == 200 and r.content:
            path.write_bytes(r.content)
            return True
        if r.status_code not in (403, 429, 500, 502, 503, 504):
            return False
    return False


def fetch_images(script, cfg, workdir):
    """One picture per scene: AI pictures for story scripts when switched on, else Wikimedia photos."""
    import ai_images
    if ai_images.enabled(script):
        ai = ai_images.fetch(script, Path(workdir))
        if all(ai):
            return ai
        if sum(1 for x in ai if x) >= len(ai) - 1 and ai[0]:  # one miss: reuse the previous picture
            return [x or next(y for y in ai[i::-1] if y) for i, x in enumerate(ai)]
        print("   AI pictures failed, using Wikimedia photos instead")
        return _wikimedia(script, cfg, workdir)
    # mixed: scenes with an "ai_prompt" get an AI picture (moments no photo can show), the rest real photos
    want = [i for i, sc in enumerate(script["scenes"]) if sc.get("ai_prompt")] if ai_images.available() else []
    ai = {i: ai_images.one(script["scenes"][i], i, Path(workdir)) for i in want}
    rest = [i for i, _ in enumerate(script["scenes"]) if not ai.get(i)]
    if not rest:
        return [ai[i] for i in range(len(script["scenes"]))]
    real = _wikimedia({**script, "scenes": [script["scenes"][i] for i in rest]}, cfg, workdir)
    got = dict(zip(rest, real))
    return [ai.get(i) or got[i] for i in range(len(script["scenes"]))]


def _wikimedia(script, cfg, workdir):
    """Download one image per scene. Returns list of (path, credit)."""
    session = requests.Session()
    ua = (f"{cfg['channel_name'].replace(' ', '')}ShortsBot/1.1 "
          f"({cfg.get('repo_url', '')}; {cfg['contact_email']}) python-requests")
    session.headers.update({"User-Agent": ua, "Api-User-Agent": ua})
    used, picked = set(), []
    workdir = Path(workdir)
    for i, scene in enumerate(script["scenes"]):
        got = None
        for q in scene["image_queries"]:
            for cand in search(q, cfg, session):
                if cand["title"] in used:
                    continue
                ext = ".png" if cand["url"].lower().split("?")[0].endswith(".png") else ".jpg"
                path = workdir / f"img_{i:02d}{ext}"
                time.sleep(1.5)  # be gentle with Wikimedia servers
                if _download(session, cand["url"], path):
                    got = (path, cand)
                    break
                print(f"   skipped {cand['title']} (download refused)")
            if got:
                break
        if got is None and picked:  # reuse previous image rather than fail
            print(f"   scene {i + 1}: reusing previous image")
            picked.append(picked[-1])
            continue
        if got is None:
            raise RuntimeError(f"No licensed image found for scene {i + 1}: {scene['image_queries']}")
        used.add(got[1]["title"])
        picked.append(got)
    return picked
