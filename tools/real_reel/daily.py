"""Two music-only reels a day for @alvax.in (desmon, 27 Dec 2026): "am" posts at 11 AM India, "pm" at 5 PM India. Run by .github/workflows/alvax-reels.yml.

Queue: content/alvaxreal/queue/<NNN-id>/ with reel.json + gold.json (design reel) or shop.json (boutique reel); a hold.txt keeps a folder waiting.
1. ready: every queued reel that has no "alvaxready-<id>" release yet is made and checked, so spare reels wait ahead of time (done last in a run).
2. load: today's am and pm slot each get the next ready reel as release alvaxfacts-<India date>-<slot>-<id>; the folder moves to done/.
   Evening = the ALVAX boutique (shop.json: one product in all its colours, desmon 28 Dec 2026), morning = the changing formats (gold.json);
   if one kind has run out, the other kind fills the slot. swap.txt ("<India date> <slot> <id>") changes a loaded reel before it is posted.
3. start: near a slot, the poster in alvaxpress-autopost is started for it (it waits for the slot and never posts a reel twice).
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("content/alvaxreal")
SLOTS = {"am": (11 * 60, 12 * 60 + 30), "pm": (17 * 60, 19 * 60 + 30)}  # India time, the poster's own windows
LOOK = "-stage"  # part of the ready tag of boutique reels: change it when the shop itself changes, and all waiting ones are made again
ASSETS = ("reel.mp4", "cover.jpg", "caption.txt")


def sh(*a, **k):
    return subprocess.run(a, check=True, text=True, **k)


def gh(*a, **k):
    return sh("gh", *a, stdout=subprocess.PIPE, **k).stdout


def releases():
    return [r["tagName"] for r in json.loads(gh("release", "list", "-L", "200", "--json", "tagName"))]


def ready(d):
    return f"alvaxready-{d.name}" + (LOOK if (d / "shop.json").exists() else "")


def new_music(d):
    """Every reel has its own track (desmon, 28 Dec 2026: "change music everytime"): stops when another reel already uses it."""
    track = lambda x: next((w for w in json.loads((x / "reel.json").read_text(encoding="utf-8"))["caption"].splitlines() if w.startswith("🎵")), x.name)
    same = [x.name for x in [*(ROOT / "queue").iterdir(), *(ROOT / "done").iterdir()] if x.name != d.name and (x / "reel.json").exists() and track(x) == track(d)]
    if same:
        raise SystemExit(f"::error::{d.name} uses the same track as {', '.join(same)}: {track(d)}")


def waiting():
    return [d for d in sorted((ROOT / "queue").iterdir()) if ((d / "gold.json").exists() or (d / "shop.json").exists()) and not (d / "hold.txt").exists()]


def check(out):
    p = json.loads(sh("ffprobe", "-v", "error", "-show_entries", "stream=width,height,channels:format=duration,size", "-of", "json", str(out / "reel.mp4"), stdout=subprocess.PIPE).stdout)
    v, a = p["streams"][0], p["streams"][1]
    ok = {"30 seconds or more": float(p["format"]["duration"]) >= 30, "under 14.4 MB": int(p["format"]["size"]) < 14.4e6, "1080x1920": (v["width"], v["height"]) == (1080, 1920), "stereo": a["channels"] == 2}
    bad = [k for k, x in ok.items() if not x]
    if bad:
        raise SystemExit(f"::error::{out.name} failed: {', '.join(bad)}")


def make(d):
    if ready(d) in releases():
        return
    print("making", d.name, flush=True)
    new_music(d)
    out = Path("out") / d.name
    if json.loads((d / "reel.json").read_text(encoding="utf-8")).get("hd") or "shots" in (d / "reel.json").read_text(encoding="utf-8"):
        sh(sys.executable, "tools/real_reel/upscale.py", str(d / "reel.json"), str(out))
    shop = d / "shop.json"
    sh(sys.executable, f"tools/real_reel/{'boutique' if shop.exists() else 'gold'}.py", str(shop if shop.exists() else d / "gold.json"), str(out))
    check(out)
    gh("release", "create", ready(d), *[str(out / a) for a in ASSETS], "--prerelease", "--title", f"@alvax.in reel ready: {d.name}", "--notes", "Checked and waiting for its slot.")


def swap():
    """Puts another queued reel into a slot that is already loaded; the reel that was there goes back to the queue."""
    f = ROOT / "swap.txt"
    if not f.exists():
        return
    day, slot, new = f.read_text().split()
    make(ROOT / "queue" / new)
    for t in releases():
        if t.startswith(f"alvaxfacts-{day}-{slot}-"):
            old = t.split("-", 3)[3]
            gh("release", "delete", t, "--yes", "--cleanup-tag")
            if old != new and (ROOT / "done" / old).exists():
                sh("git", "mv", str(ROOT / "done" / old), str(ROOT / "queue"))
    if day == time.strftime("%Y%m%d", time.gmtime(time.time() + 19800)):
        load(day, slot, ROOT / "queue" / new)
    sh("git", "rm", "-q", str(f))
    save(f"@alvax.in {slot} reel {day} is now {new}")


def save(words):
    sh("git", "commit", "-qm", words)
    sh("git", "pull", "--rebase", "-q")
    sh("git", "push", "-q")


def small_cover(f):
    """The store takes covers up to about 1 MB."""
    from PIL import Image
    im = Image.open(f).convert("RGB")
    for q in (92, 88, 84, 80, 75, 70):
        if f.stat().st_size <= 900_000:
            return
        im.save(f, quality=q, optimize=True)


def load(day, slot, d):
    tag, tmp = f"alvaxfacts-{day}-{slot}-{d.name}", Path("load") / d.name
    make(d)
    gh("release", "download", ready(d), "-D", str(tmp))
    small_cover(tmp / "cover.jpg")
    gh("release", "create", tag, *[str(tmp / a) for a in ASSETS], "--prerelease", "--title", f"@alvax.in {slot} reel {day}: {d.name}", "--notes", "Posted by alvaxpress-autopost alvax-facts-post.yml")
    (ROOT / "done").mkdir(exist_ok=True)
    sh("git", "mv", str(d), str(ROOT / "done"))
    print("loaded", tag, flush=True)
    return tag


def spares():
    tags = releases()
    for d in [d for d in waiting() if ready(d) not in tags][:8]:
        make(d)


def main():
    if os.environ.get("LIVE") != "1":
        return spares()
    swap()
    india = time.gmtime(time.time() + 19800)
    day, now, tags = time.strftime("%Y%m%d", india), india.tm_hour * 60 + india.tm_min, releases()
    empty = []
    for slot, (start, end) in SLOTS.items():
        if now >= end:
            continue
        tag = next((t for t in tags if t.startswith(f"alvaxfacts-{day}-{slot}-")), None)
        if not tag:
            kind = "shop.json" if slot == "pm" else "gold.json"
            d = next(iter(sorted(waiting(), key=lambda d: (not (d / kind).exists(), d.name))), None)
            if not d:
                empty.append(slot)
                continue
            tag = load(day, slot, d)
            save(f"@alvax.in {slot} reel {day}: {d.name}")
        if start - now <= 180:
            gh("api", "-X", "POST", "repos/AlvaXpress/alvaxpress-autopost/actions/workflows/alvax-facts-post.yml/dispatches", "-f", "ref=main", "-f", f"inputs[tag]={tag}",
               env={**os.environ, "GH_TOKEN": os.environ["AUTOPOST_TOKEN"]})
            print("poster started for", tag, flush=True)
    spares()  # after today's slots, so making spare reels never delays a post
    for kind in ("shop.json", "gold.json"):
        left = sum((d / kind).exists() for d in waiting())
        if left < 3:
            print(f"::warning::only {left} spare {kind} reels left in {ROOT}/queue")
    if empty:
        raise SystemExit(f"::error::no reel left for today's {' and '.join(empty)} slot")


if __name__ == "__main__":
    main()
