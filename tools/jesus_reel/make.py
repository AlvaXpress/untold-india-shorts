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
SCENE_MIN, FADE_S = 4.3, 0.6
# Voice-over language (owner rule 2026-12-15): one day Hindi, next day Kannada; on-screen text stays Hinglish.
LANG = os.environ.get("JESUS_LANG", "hi").strip() or "hi"
VOICES = {"hi": "hi-IN-MadhurNeural", "kn": "kn-IN-GaganNeural"}  # free Microsoft voices via edge-tts
VOICE = os.environ.get("VOICE") or VOICES.get(LANG, VOICES["hi"])
FONTS = Path(os.environ.get("FONT_DIR", str(Path.home() / ".local/share/fonts")))
GOLD = (255, 205, 80)
SEED = 7000

STYLE = ("cinematic biblical epic film still, vertical 9:16, reverent and peaceful, golden warm candlelight and "
         "deep blue night tones, rich vivid colours, ultra sharp focus, highly detailed, 8k, masterpiece, "
         "no text, no watermark, no lettering")

SCENES = [
    {"prompt": "a giant radiant star of Bethlehem shining with long rays of light over the ancient small town of "
               "Bethlehem at night, flat-roof stone houses, palm trees, deep blue starry sky",
     "vo": "दो हज़ार साल पहले... एक ऐसी रात आई, जिसने पूरी दुनिया बदल दी।",
     "text": "2000 saal pehle...\nek raat jisne *duniya badal di*", "big": True},
    {"prompt": "Mary in a blue veil riding a donkey led by Joseph in a brown robe on a dusty road towards Bethlehem "
               "at dusk, seen from the side, orange and purple sky, long shadows",
     "vo": "मैरी और जोसेफ़, लंबा सफ़र तय करके, बेथलेहेम पहुँचे।",
     "text": "Mary aur Joseph\n*Bethlehem* pahunche..."},
    {"prompt": "a humble wooden stable with a glowing oil lantern, straw, an ox and a donkey, a manger, warm golden "
               "light spilling out into the cold blue night",
     "vo": "पर किसी सराय में जगह नहीं मिली... बस एक छोटी सी गौशाला मिली।",
     "text": "Kahin jagah nahi mili...\nbas ek *chhota sa gaushala*"},
    {"prompt": "the nativity: newborn baby Jesus wrapped in white cloth lying in a straw manger, soft heavenly glow "
               "around the baby, Mary in a blue veil kneeling and gazing with love, Joseph standing behind holding a "
               "lantern, Renaissance painting style lighting",
     "vo": "और वहीं, उस ठंडी रात में, जन्म हुआ यीशु का... दुनिया के प्रकाश का।",
     "text": "Wahin janme *Yeshu*\nduniya ka *Prakash*"},
    {"prompt": "shepherds with their sheep on a hillside at night looking up in awe at a bright angel of light with "
               "white wings glowing in the sky, beams of golden light",
     "vo": "पास के खेतों में चरवाहों के सामने एक फ़रिश्ता आया, और बोला, डरो मत! मैं तुम्हारे लिए बड़ी खुशख़बरी लाया हूँ।",
     "text": "Farishte ne kaha:\n*\"Daro mat, khushkhabri hai!\"*"},
    {"prompt": "three wise men in rich colourful royal robes and crowns riding camels across moonlit desert dunes, "
               "following a bright star, carrying gifts of gold",
     "vo": "दूर देश से ज्ञानी राजा, तारे के पीछे-पीछे चलकर आए, और सोना, लोबान और गंधरस भेंट किया।",
     "text": "Gyaani raja *taare ke peeche*\nsona, loban aur gandharas laaye"},
    {"prompt": "Jesus as a grown man in a white robe and red sash standing on a green hill at golden sunrise, seen "
               "from behind with arms open, a crowd of people listening below, divine light rays",
     "vo": "यीशु का संदेश आज भी वही है... प्यार, माफ़ी, और उम्मीद।",
     "text": "Unka sandesh aaj bhi wahi:\n*Pyaar. Maafi. Ummeed.*"},
    {"prompt": "a single glowing candle beside a small wooden nativity scene and a decorated Christmas tree with warm "
               "fairy lights in a cosy Indian home at night, bokeh",
     "vo": "मेरी क्रिसमस! इस क्रिसमस आप किसके लिए दुआ करेंगे? कमेंट में ज़रूर लिखिए।",
     "text": "*Merry Christmas*\nAap kiske liye dua karoge?", "end": True},
]

# desmon 20 Dec 2026: Cloudflare back to the FREE plan from 19 Jan 2027 (10k Workers AI neurons a day). flux-2-dev at
# 1152x2048/28 steps used ~450k neurons a month; flux-1-schnell is ~100 neurons a picture, well inside the free allowance.
MODELS = [("@cf/black-forest-labs/flux-1-schnell", None, 8)]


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
        ok &= gen(s["prompt"], p, SEED + i)
    sys.exit(0 if ok else 1)


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def voices():
    """One Hindi voice clip per scene (edge-tts); returns their lengths in seconds."""
    import asyncio
    import edge_tts

    lens = []
    for i, s in enumerate(SCENES):
        p = OUT / f"vo_{i:02d}.mp3"
        for k in range(6):
            try:
                asyncio.run(edge_tts.Communicate(s["vo"], VOICE, rate="+4%", pitch="-2Hz").save(str(p)))
                break
            except Exception as e:
                print("   voice retry", k, str(e)[:100])
                time.sleep(10 * (k + 1))
        lens.append(dur(p))
        print(f"   voice {i}: {lens[-1]:.1f}s")
    return lens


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
        t = s.get("tag") or "JOY  •  PEACE  •  HOPE"
        d.text(((W - d.textlength(t, font=tf)) / 2, y + 20), t, font=tf, fill=GOLD, stroke_width=3, stroke_fill=(10, 8, 20))
    return lay


def frame_at(im, t, i, SCENE_S=5.0):
    """Ken Burns: slow zoom (alternating in/out) + gentle drift, sampled at full resolution."""
    p = min(1.0, t / (SCENE_S + FADE_S))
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
    vl = voices()
    lens = [max(SCENE_MIN, v + 0.9) for v in vl]
    starts = [sum(lens[:k]) for k in range(n)]
    total = sum(lens) + FADE_S + 0.6
    subprocess.run([sys.executable, str(HERE / "music.py"), str(OUT / "music.wav"), f"{total + 0.3:.2f}"], check=True)
    # voice track: each clip starts 0.35 s into its scene; music sits quietly underneath
    inp, fl = [], []
    for k in range(n):
        inp += ["-i", str(OUT / f"vo_{k:02d}.mp3")]
        ms = int((starts[k] + 0.35) * 1000)
        fl.append(f"[{k + 1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{k}]")
    fl.append(f"[0:a]volume=0.30[m]")
    fl.append("".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,volume=1.6,"
              "acompressor=threshold=0.2:ratio=3:attack=5:release=120[vo]")
    fl.append("[m][vo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT / "music.wav"), *inp, "-filter_complex", ";".join(fl),
                    "-map", "[out]", "-ar", "44100", "-t", f"{total:.2f}", str(OUT / "mix.wav")], check=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(OUT / "mix.wav"),
                           "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           str(OUT / "jesus_reel.mp4")], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        t = k / FPS
        i = max(k2 for k2 in range(n) if starts[k2] <= t + 1e-9)
        lt = t - starts[i]
        SCENE_S = lens[i]
        fr = frame_at(imgs[i], lt, i, SCENE_S).convert("RGBA")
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
            nxt = frame_at(imgs[i + 1], 0, i + 1, lens[i + 1]).convert("RGBA")
            fr = Image.blend(fr, nxt, b)
        if t < 0.4:
            fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, t / 0.4)
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    cover = frame_at(imgs[3], 1.5, 3, lens[3]).convert("RGBA")
    cover.alpha_composite(texts[3])
    cover.convert("RGB").save(OUT / "cover.jpg", quality=95)
    print("done", OUT / "jesus_reel.mp4")


def add_verse(st):
    """Owner rule 2026-12-13: every reel carries an inspiring theme and one Bible verse, quoted word for word
    from the Hindi Bible file (tools/hindi_bible.py), never written by AI. The verse is read aloud on a
    "Aaj ka vachan" scene just before the end scene, and is added to the caption."""
    global SCENES
    ref = st.get("verse")
    if not ref:
        return
    from hindi_bible import verse, label, spoken
    text = verse(ref, LANG)
    hi, roman = label(ref, LANG)
    theme, theme_hi = st.get("theme", ""), st.get("theme_hi", "")
    scene = {
        "prompt": "an old open Bible book on a wooden table, soft golden morning light through a window, "
                  "warm glowing rays, peaceful and reverent, shallow depth of field, no readable text",
        "vo": f"{spoken(ref, LANG)}{'.' if LANG == 'kn' else '।'} {text}",
        "text": f"Aaj ka vachan\n*{roman}*",
        "verse": True,
    }
    if not any(s.get("verse") for s in SCENES):
        SCENES.insert(len(SCENES) - 1, scene)
    for s in SCENES:
        if s.get("end") and theme:
            s["tag"] = theme.upper()
    cap = st["caption"]
    if "📖" not in cap:
        head, _, rest = cap.partition("\n\n")
        extra = f"📖 \"{text}\"\n— {hi}"
        if theme:
            extra = f"✨ Aaj ka sandesh: {theme}{'' if LANG == 'kn' else f' ({theme_hi})'}\n\n" + extra
        if LANG == "kn":
            rest = rest.replace("#Hinglish", "#Kannada #KannadaChristian #Hinglish")
        st["caption"] = f"{head}\n\n{extra}\n\n{rest}"[:2200]


def use_language(st):
    """Kannada day: speak each scene's "vo_kn" (Kannada, Bible names as the Kannada Bible spells them).
    A story without a full Kannada voice-over stays Hindi, so a reel always goes out."""
    global LANG, VOICE
    if LANG == "hi":
        return
    key = f"vo_{LANG}"
    if all(s.get(key, "").strip() for s in SCENES):
        for s in SCENES:
            s["vo"] = s[key]
        print(f"Voice-over language: {LANG} ({VOICE})")
    else:
        print(f"::notice::{st['id']} has no {key} voice-over, so this reel is in Hindi.")
        LANG, VOICE = "hi", os.environ.get("VOICE") or VOICES["hi"]


def load_story(path):
    """Use a story file from content/jesus/queue instead of the built-in Christmas story."""
    global SCENES, OUT, SEED
    import json
    st = json.loads(Path(path).read_text(encoding="utf-8"))
    sys.path.insert(0, str(HERE.parent))
    from jesus_names import fix_story  # Bible names only, Hindi Bible spelling (owner rule)
    st = fix_story(st)
    SCENES = st["scenes"]
    use_language(st)
    add_verse(st)
    OUT = Path("out/jesus") / st["id"]
    SEED = 9000 + sum(map(ord, st["id"])) * 10
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "caption.txt").write_text(st["caption"], encoding="utf-8")
    (OUT / "title.txt").write_text(st["title"], encoding="utf-8")
    (OUT / "lang.txt").write_text(LANG, encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        load_story(sys.argv[2])
    {"images": images, "render": render}[sys.argv[1]]()
