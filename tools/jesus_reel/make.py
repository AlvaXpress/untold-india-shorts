"""Christmas story reel about Jesus (nativity) for the owner's personal Instagram.

  python tools/jesus_reel/make.py images   -> AI pictures into out/jesus/ (needs CF_ACCOUNT_ID, CF_AI_TOKEN)
  python tools/jesus_reel/make.py render   -> out/jesus/jesus_reel.mp4 + cover.jpg
Pictures: Cloudflare Workers AI FLUX.2 [dev] at 1152x2048 (falls back to FLUX.2 klein, then FLUX.1 schnell).
Music: original synthesis of "Silent Night" (public domain), see music.py.
"""
import base64
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).parent
OUT = Path("out/jesus")
W, H, FPS = 1080, 1920, 30
SCENE_S, FADE_S = 4.3, 0.6
FONTS = Path(os.environ.get("FONT_DIR", str(Path.home() / ".local/share/fonts")))
GOLD = (255, 205, 80)

STYLE = ("cinematic biblical epic film still, vertical 9:16, reverent and peaceful, golden warm candlelight and "
         "deep blue night tones, rich vivid colours, ultra sharp focus, highly detailed, 8k, masterpiece, "
         "no text, no watermark, no lettering")

SCENES = [
    {"prompt": "a giant radiant star of Bethlehem shining with long rays of light over the ancient small town of "
               "Bethlehem at night, flat-roof stone houses, palm trees, deep blue starry sky",
     "text": "2000 saal pehle...\nek raat jisne *duniya badal di*", "big": True},
    {"prompt": "Mary in a blue veil riding a donkey led by Joseph in a brown robe on a dusty road towards Bethlehem "
               "at dusk, seen from the side, orange and purple sky, long shadows",
     "text": "Mary aur Joseph\n*Bethlehem* pahunche..."},
    {"prompt": "a humble wooden stable with a glowing oil lantern, straw, an ox and a donkey, a manger, warm golden "
               "light spilling out into the cold blue night",
     "text": "Kahin jagah nahi mili...\nbas ek *chhota sa gaushala*"},
    {"prompt": "the nativity: newborn baby Jesus wrapped in white cloth lying in a straw manger, soft heavenly glow "
               "around the baby, Mary in a blue veil kneeling and gazing with love, Joseph standing behind holding a "
               "lantern, Renaissance painting style lighting",
     "text": "Wahin janme *Yeshu*\nduniya ka *Prakash*"},
    {"prompt": "shepherds with their sheep on a hillside at night looking up in awe at a bright angel of light with "
               "white wings glowing in the sky, beams of golden light",
     "text": "Farishte ne kaha:\n*\"Daro mat, khushkhabri hai!\"*"},
    {"prompt": "three wise men in rich colourful royal robes and crowns riding camels across moonlit desert dunes, "
               "following a bright star, carrying gifts of gold",
     "text": "Gyaani raja *taare ke peeche*\nsona, loban aur gandharas laaye"},
    {"prompt": "Jesus as a grown man in a white robe and red sash standing on a green hill at golden sunrise, seen "
               "from behind with arms open, a crowd of people listening below, divine light rays",
     "text": "Unka sandesh aaj bhi wahi:\n*Pyaar. Maafi. Ummeed.*"},
    {"prompt": "a single glowing candle beside a small wooden nativity scene and a decorated Christmas tree with warm "
               "fairy lights in a cosy Indian home at night, bokeh",
     "text": "*Merry Christmas*\nAap kiske liye dua karoge?", "end": True},
]

MODELS = [("@cf/black-forest-labs/flux-2-dev", (1152, 2048), 28),
          ("@cf/black-forest-labs/flux-2-klein-9b", (1152, 2048), None),
          ("@cf/black-forest-labs/flux-1-schnell", None, 8)]


def gen(prompt, path, seed):
    acc = "".join(c for c in os.environ["CF_ACCOUNT_ID"] if c.isalnum())
    hdr = {"Authorization": f"Bearer {os.environ['CF_AI_TOKEN'].strip()}"}
    full = f"{prompt}. {STYLE}"
    for model, size, steps in MODELS:
        url = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{model}"
        for wait in (0, 6, 20):
            time.sleep(wait)
            try:
                if "flux-2" in model:
                    fields = {"prompt": (None, full), "width": (None, str(size[0])), "height": (None, str(size[1])),
                              "seed": (None, str(seed))}
                    if steps:
                        fields["steps"] = (None, str(steps))
                    r = requests.post(url, headers=hdr, files=fields, timeout=240)
                else:
                    r = requests.post(url, headers=hdr, json={"prompt": full, "steps": steps}, timeout=180)
            except requests.RequestException as e:
                print("   network:", e)
                continue
            if r.status_code == 200:
                res = (r.json() or {}).get("result") or {}
                img = res.get("image")
                if img:
                    path.write_bytes(base64.b64decode(img))
                    im = Image.open(path)
                    print(f"   {path.name}: {model} {im.size}")
                    return True
            print(f"   {model}: {r.status_code} {r.text[:300]}")
            if r.status_code in (400, 401, 403, 404):
                break
    return False


def images():
    OUT.mkdir(parents=True, exist_ok=True)
    ok = True
    for i, s in enumerate(SCENES):
        p = OUT / f"img_{i:02d}.png"
        if p.exists():
            continue
        ok &= gen(s["prompt"], p, 7000 + i)
    sys.exit(0 if ok else 1)


def prep(path):
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    tw = min(sw, int(sh * 9 / 16))  # crop to 9:16
    th = int(tw * 16 / 9)
    im = im.crop(((sw - tw) // 2, (sh - th) // 2, (sw - tw) // 2 + tw, (sh - th) // 2 + th))
    if tw < 1188:
        im = im.resize((1188, 2112), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.12)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def text_layer(s):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # soft dark gradient behind the text for contrast
    g = np.zeros((H, W, 4), np.uint8)
    y0 = 1080
    ramp = np.clip((np.arange(H) - y0) / 380, 0, 1) * 0.62
    ramp[1620:] = np.linspace(ramp[1619], 0.25, H - 1620)
    g[..., 3] = (ramp[:, None] * 255).astype(np.uint8)
    lay.alpha_composite(Image.fromarray(g, "RGBA"))
    d = ImageDraw.Draw(lay)
    size = 82 if s.get("big") else 70
    f = font("Poppins-ExtraBold.ttf", size)
    lines = s["text"].split("\n")
    # shrink to fit 940px
    while max(d.textlength(l.replace("*", ""), font=f) for l in lines) > 940:
        size -= 3
        f = font("Poppins-ExtraBold.ttf", size)
    lh = int(size * 1.28)
    y = 1400 - lh * len(lines) // 2
    for line in lines:
        parts = line.split("*")
        x = (W - d.textlength(line.replace("*", ""), font=f)) / 2
        for k, part in enumerate(parts):
            col = GOLD if k % 2 else (255, 255, 255)
            d.text((x, y), part, font=f, fill=col, stroke_width=6, stroke_fill=(10, 8, 20))
            x += d.textlength(part, font=f)
        y += lh
    if s.get("end"):
        tf = font("Cinzel.ttf", 48)
        try:
            tf.set_variation_by_name("Bold")
        except Exception:
            pass
        t = "JOY  •  PEACE  •  HOPE"
        d.text(((W - d.textlength(t, font=tf)) / 2, y + 20), t, font=tf, fill=GOLD, stroke_width=3, stroke_fill=(10, 8, 20))
    return lay


def frame_at(im, t, i):
    """Ken Burns: slow zoom (alternating in/out) + gentle drift, sampled at full resolution."""
    p = t / (SCENE_S + FADE_S)
    p = p * p * (3 - 2 * p)
    z = 1.0 + 0.09 * (p if i % 2 == 0 else 1 - p)
    sw, sh = im.size
    cw, ch = sw / z, sh / z
    dx = (sw - cw) * (0.5 + 0.25 * (p - 0.5) * (1 if i % 3 else -1))
    dy = (sh - ch) * 0.5
    return im.transform((W, H), Image.EXTENT, (dx, dy, dx + cw, dy + ch), Image.BICUBIC)


def render():
    imgs = [prep(OUT / f"img_{i:02d}.png") for i in range(len(SCENES))]
    texts = [text_layer(s) for s in SCENES]
    n = len(SCENES)
    total = n * SCENE_S + FADE_S
    subprocess.run([sys.executable, str(HERE / "music.py"), str(OUT / "music.wav"), f"{total + 0.3:.2f}"], check=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(OUT / "music.wav"),
                           "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           str(OUT / "jesus_reel.mp4")], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        t = k / FPS
        i = min(int(t // SCENE_S), n - 1)
        lt = t - i * SCENE_S
        fr = frame_at(imgs[i], lt, i).convert("RGBA")
        # text: fade + rise in after 0.25 s
        a = np.clip((lt - 0.25) / 0.45, 0, 1)
        if a > 0:
            tl = texts[i]
            if a < 1:
                tl = tl.copy()
                tl.putalpha(tl.getchannel("A").point(lambda v: int(v * a)))
            off = int((1 - a) * 30)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            layer.alpha_composite(tl, (0, off))
            fr.alpha_composite(layer)
        # crossfade into next scene
        if i + 1 < n and lt > SCENE_S - FADE_S:
            b = (lt - (SCENE_S - FADE_S)) / FADE_S
            nxt = frame_at(imgs[i + 1], 0, i + 1).convert("RGBA")
            fr = Image.blend(fr, nxt, b)
        if t < 0.4:
            fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, t / 0.4)
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    cover = frame_at(imgs[3], 1.5, 3).convert("RGBA")
    cover.alpha_composite(texts[3])
    cover.convert("RGB").save(OUT / "cover.jpg", quality=95)
    print("done", OUT / "jesus_reel.mp4")


if __name__ == "__main__":
    {"images": images, "render": render}[sys.argv[1]]()
