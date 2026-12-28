"""Decides the ONE reel desmon_alva gets today (desmon, 27 Dec 2026: 3D cartoon every day; a true story is the backup).

  python tools/facts_reel/pick.py releases.json [story folder asked for by hand]   -> lines for $GITHUB_OUTPUT
releases.json = the repo's releases from the GitHub API. Order of choice:
  0. a timer before 8 AM Dubai (GitHub runs them hours late, so an evening one can land after midnight) -> nothing
  1. a reel already went out today (ig-posted.txt marker, Dubai date)      -> nothing
  2. a finished cartoon, release cartoon-YYYYMMDD-<id>, dated today or before, not posted yet -> post it, make nothing
  3. a true story made today or yesterday that is not posted yet           -> post it, make nothing
  4. otherwise the next true story from content/facts/queue                -> make it, then post it
A finished cartoon has reel.mp4, cover.jpg and caption.txt. Future-dated cartoons wait for their day.
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

DUBAI = timezone(timedelta(hours=4))
MARKER = "ig-posted.txt"
QUEUE = Path("content/facts/queue")


def choose(releases, now, want="", timer=False):
    day = now.astimezone(DUBAI).strftime("%Y%m%d")
    before = (now.astimezone(DUBAI) - timedelta(days=1)).strftime("%Y%m%d")

    def story(i):
        return {"make": "1", "kind": "facts", "id": i, "tag": f"facts-{day}-{i}"}
    if want:  # started by hand for one story: no other rule applies
        return story(want)
    if timer and now.astimezone(DUBAI).hour < 8:
        return {"why": "a late timer before 8 AM Dubai; today's reel waits for the morning"}
    cartoons, facts = [], []
    for r in releases:
        a = {x["name"]: x for x in r["assets"]}
        tag = r["tag_name"]
        m = re.match(r"(cartoon|facts)-(?:(\d{8})-)?", tag)
        if not m or r.get("draft") or tag.startswith("facts-assets-"):
            continue
        if MARKER in a:
            t = datetime.fromisoformat(a[MARKER]["created_at"].replace("Z", "+00:00")).astimezone(DUBAI)
            if t.strftime("%Y%m%d") == day:
                return {"why": f"{tag} already went out today"}
            continue
        if not m[2] or m[2] > day:
            continue
        if m[1] == "cartoon" and {"reel.mp4", "cover.jpg", "caption.txt"} <= set(a):
            cartoons.append(tag)
        elif m[1] == "facts" and m[2] >= before and {"reel.mp4", "caption.txt"} <= set(a):
            facts.append(tag)
    if cartoons:
        return {"kind": "cartoon", "tag": min(cartoons)}
    if facts:
        return {"kind": "facts", "tag": max(facts)}
    nxt = Path("content/facts/next.txt")
    n = nxt.read_text().strip() if nxt.exists() else ""
    if n and (QUEUE / n / "story.json").exists():
        return story(n)
    left = sorted(p.parent.name for p in QUEUE.glob("*/story.json"))
    if not left:
        raise SystemExit("::error::No cartoon is ready and the true-story queue is empty")
    return story(left[0])


if __name__ == "__main__":
    out = choose(json.loads(Path(sys.argv[1]).read_text()), datetime.now(timezone.utc), sys.argv[2] if len(sys.argv) > 2 else "",
                 os.environ.get("GITHUB_EVENT_NAME") == "schedule")
    print("Today's choice:", out, file=sys.stderr)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.writelines(f"{k}={v}\n" for k, v in out.items())
