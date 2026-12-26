"""Shop photos for an @alvax.in product reel: scenes with "photo" (a cdn.shescale.in URL from the alvax.in product page)
get that photo, untouched, scaled to fill the 1072x1904 frame (sides trimmed, the whole height kept), saved as <img or id>.png,
so assets.py uses it instead of making an AI picture.

  python tools/facts_reel/photos.py content/alvaxfacts/queue/<id> out/af/<id>
"""
import io
import json
import sys
from pathlib import Path

import requests
from PIL import Image

W, H = 1072, 1904
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Referer": "https://alvax.in/"}


def main(story_dir, out):
    out.mkdir(parents=True, exist_ok=True)
    story = json.loads((story_dir / "story.json").read_text(encoding="utf-8"))
    for s in story["scenes"]:
        if not s.get("photo"):
            continue
        p = out / f"{s.get('img', s['id'])}.png"
        if p.exists():
            continue
        im = Image.open(io.BytesIO(requests.get(s["photo"], headers=UA, timeout=60).content)).convert("RGB")
        k = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x = int((im.width - W) * s.get("photo_x", 0.5)); y = (im.height - H) // 2
        im.crop((x, y, x + W, y + H)).save(p)
        print("  photo", p.name, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
