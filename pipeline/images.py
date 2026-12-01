"""Copyright-safe images from Wikimedia Commons.

Only public-domain / CC0 / CC BY (and optionally CC BY-SA) images are accepted.
Every image used is recorded with author + licence + link for the description.
"""
import html
import re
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
        "iiurlwidth": 2000,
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


def fetch_images(script, cfg, workdir):
    """Download one image per scene. Returns list of (path, credit)."""
    session = requests.Session()
    session.headers["User-Agent"] = (
        f"{cfg['channel_name'].replace(' ', '')}ShortsBot/1.0 ({cfg['contact_email']})"
    )
    used, picked = set(), []
    workdir = Path(workdir)
    for i, scene in enumerate(script["scenes"]):
        choice = None
        for q in scene["image_queries"]:
            for cand in search(q, cfg, session):
                if cand["title"] not in used:
                    choice = cand
                    break
            if choice:
                break
        if choice is None and picked:  # reuse previous image rather than fail
            picked.append(picked[-1])
            continue
        if choice is None:
            raise RuntimeError(f"No licensed image found for scene {i + 1}: {scene['image_queries']}")
        used.add(choice["title"])
        ext = ".png" if choice["url"].lower().endswith(".png") else ".jpg"
        path = workdir / f"img_{i:02d}{ext}"
        data = session.get(choice["url"], timeout=60)
        data.raise_for_status()
        path.write_bytes(data.content)
        picked.append((path, choice))
    return picked
