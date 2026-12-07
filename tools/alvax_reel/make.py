"""Makes one AlvaX "Design Yourself" Instagram reel (1080x1920 MP4 + cover + caption).

python tools/alvax_reel/make.py [--concept papa] [--out out/alvax]
Needs CF_ACCOUNT_ID / CF_AI_TOKEN for AI pictures (falls back to the real hoodie mockup if missing).
"""
import argparse, asyncio, datetime as dt, io, json, os, random, shutil, subprocess, sys, time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from concepts import CONCEPTS  # noqa: E402
import ai_images  # noqa: E402

SITE = os.environ.get("SITE", "https://alvaxpress.store")
W, H = 1080, 1920
FONT_DIR = HERE / "fonts"


def font(size, bold=True):
    for f in [FONT_DIR / "Anton-Regular.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]:
        if f.exists():
            return ImageFont.truetype(str(f), size)
    return ImageFont.load_default()


def get(url, **kw):
    for wait in (0, 3, 10):
        time.sleep(wait)
        try:
            r = requests.get(url, timeout=60, headers={"User-Agent": "AlvaXReelBot/1.0"}, **kw)
            if r.ok:
                return r
        except requests.RequestException:
            pass
    raise RuntimeError("could not fetch " + url)


def img_from(url):
    if url.startswith("/"):
        url = SITE + url
    return Image.open(io.BytesIO(get(url).content)).convert("RGBA")


# ---------- the product (real photos + real print areas from the store) ----------
def load_product():
    prods = get(SITE + "/api/products").json()
    want = os.environ.get("PRODUCT_ID", "")
    def isdz(p):
        c = p.get("categories") or [p.get("category")]
        return "gifts" in c and (p.get("design") or {}).get("enabled")
    dz = [p for p in prods if isdz(p)]
    p = next((x for x in dz if x["id"] == want), None) or next((x for x in dz if "alvax" in x.get("name", "").lower()), None) or (dz[0] if dz else None)
    if not p:
        raise SystemExit("No Design Yourself product found in the store.")
    colors = p.get("colors") or []
    colors = colors if isinstance(colors, list) else [c.strip() for c in str(colors).split(",") if c.strip()]
    D = p["design"]
    def area(k):
        a = (D.get("areas") or {}).get(k) or (D.get("areaBack") if k == "back" else D.get("area")) or {}
        return {k2: float(a.get(k2, d)) for k2, d in (("x", 30), ("y", 24), ("w", 40), ("h", 46))}
    def pic(k, c):
        m = (p.get("colorImages") or {}).get(c) or {}
        return m.get(k) or m.get("front") or (p.get("images") or ["", ""])[1 if k == "back" else 0] or p["images"][0]
    print("Product:", p["name"], p["id"], colors)
    return {"p": p, "colors": colors or [""], "hex": p.get("colorHex") or {}, "area": area, "pic": pic}


def light(hexv):
    try:
        n = int(str(hexv).lstrip("#"), 16)
        return ((n >> 16) * .3 + (n >> 8 & 255) * .59 + (n & 255) * .11) > 150
    except Exception:
        return False


def cut_white(im, thr=232):
    """Make the near-white background around an AI emblem transparent."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    seen = set()
    stack = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h):
            continue
        r, g, b, a = px[x, y]
        if a and min(r, g, b) < thr:
            continue
        seen.add((x, y))
        px[x, y] = (r, g, b, 0)
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return im


def design_art(spec, ratio, dark_garment, work, tag):
    """The sample print: optional AI emblem + bold text, sized to the print area's shape."""
    cw = 1000
    ch = int(cw / max(ratio, 0.3))
    art = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ink = (255, 255, 255, 255) if dark_garment else (20, 20, 20, 255)
    y_text = int(ch * 0.08)
    if spec.get("emblem") and ai_images.available():
        p = work / f"emblem_{tag}.jpg"
        if ai_images.generate(spec["emblem"], p, style="flat vector t-shirt graphic, bold clean shapes, isolated on a plain pure white background, centred, absolutely no text, no letters, no words, no watermark"):
            em = cut_white(Image.open(p).resize((700, 700)))
            box = em.getbbox()
            if box:
                em = em.crop(box)
            k = min(cw * 0.86 / em.width, ch * 0.66 / em.height)
            em = em.resize((int(em.width * k), int(em.height * k)))
            art.alpha_composite(em, ((cw - em.width) // 2, int(ch * 0.03)))
            y_text = int(ch * 0.03) + em.height + int(ch * 0.03)
    text = spec.get("text", "")
    if text:
        d = ImageDraw.Draw(art)
        words, lines = text.split(), []
        size = 260
        while size > 40:
            f = font(size)
            lines, cur = [], ""
            for w_ in words:
                t = (cur + " " + w_).strip()
                if d.textlength(t, font=f) <= cw * 0.92 or not cur:
                    cur = t
                else:
                    lines.append(cur)
                    cur = w_
            lines.append(cur)
            lh = int(size * 1.08)
            if lh * len(lines) <= ch - y_text - 10 and all(d.textlength(l, font=f) <= cw * 0.95 for l in lines):
                break
            size -= 10
        f = font(size)
        lh = int(size * 1.08)
        y = y_text + max(0, (ch - y_text - lh * len(lines)) // 2) if y_text > ch * 0.2 else (ch - lh * len(lines)) // 2
        for l in lines:
            tw = d.textlength(l, font=f)
            d.text(((cw - tw) / 2, y), l, font=f, fill=ink)
            y += lh
    return art


def place_print(garment, art, area):
    g = garment.copy()
    ax, ay = g.width * area["x"] / 100, g.height * area["y"] / 100
    aw, ah = g.width * area["w"] / 100, g.height * area["h"] / 100
    k = min(aw / art.width, ah / art.height)
    a = art.resize((max(1, int(art.width * k)), max(1, int(art.height * k))), Image.LANCZOS)
    # fabric feel: print takes a touch of the garment's shading
    g.alpha_composite(a, (int(ax + (aw - a.width) / 2), int(ay + (ah - a.height) / 2)))
    return g


def studio(items, out):
    """1080x1920 studio picture with one or two hoodies standing on a soft backdrop."""
    bg = Image.new("RGB", (W, H))
    top, bot = (246, 244, 240), (214, 210, 204)
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    n = len(items)
    tw = int(W * {1: 0.96, 2: 0.56}.get(n, 0.42))
    for i, g in enumerate(items):
        g = g.copy()
        box = g.getbbox()
        if box:
            g = g.crop(box)
        k = min(tw / g.width, H * 0.62 / g.height)
        g = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS)
        cx = W // 2 if n == 1 else int(W * (0.3 + 0.4 * i)) if n == 2 else int(W * (0.2 + 0.3 * i))
        cy = int(H * 0.47) + (0 if n == 1 else (-60 if i % 2 == 0 else 60))
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).ellipse([cx - g.width * 0.42, cy + g.height * 0.47, cx + g.width * 0.42, cy + g.height * 0.53], fill=120)
        sh = sh.filter(ImageFilter.GaussianBlur(28))
        bg.paste((0, 0, 0), (0, 0), sh)
        bg.paste(g, (cx - g.width // 2, cy - g.height // 2), g)
    bg.save(out, quality=93)
    return out


def mockup(prod, scene, work, i):
    items = []
    for j, it in enumerate(scene.get("pair") or [{"color": scene.get("color", 0), "design": scene["design"]}]):
        c = prod["colors"][(it.get("color", 0) + N) % len(prod["colors"])]  # colours change day by day
        g = img_from(prod["pic"]("back", c))
        a = prod["area"]("back")
        ratio = (a["w"] * g.width) / (a["h"] * g.height)
        art = design_art(it["design"], ratio, not light(prod["hex"].get(c, "#111111")), work, f"{i}_{j}")
        items.append(place_print(g, art, a))
    return studio(items, work / f"mock_{i:02d}.jpg")


# ---------- real screenshots of alvaxpress.store/design ----------
def screens(prod, concept, work):
    steps = {s["step"] for s in concept["scenes"] if s["kind"] == "screen"}
    if not steps:
        return {}
    from playwright.sync_api import sync_playwright
    out = {}
    pid = prod["p"]["id"]
    ms = next((s for s in concept["scenes"] if s["kind"] == "mockup"), {})
    ci = ms.get("color", (ms.get("pair") or [{"color": 0}])[0].get("color", 0))
    c0 = prod["colors"][min(ci, len(prod["colors"]) - 1)]
    mock_spec = next((s.get("design") or (s.get("pair") or [{}])[0].get("design") for s in concept["scenes"] if s["kind"] == "mockup"), {"text": "MY DESIGN"})
    upl = work / "upload.png"
    a = prod["area"]("back")
    design_art(mock_spec, a["w"] / a["h"], True, work, "upl").save(upl)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 432, "height": 768}, device_scale_factor=2.5, is_mobile=True, has_touch=True)
        ctx.add_init_script("try{localStorage.setItem('ck:v1',JSON.stringify({a:0,t:Date.now()}))}catch(e){}")
        pg = ctx.new_page()
        def shot(name):
            pg.wait_for_timeout(900)
            p = work / f"screen_{name}.jpg"
            pg.screenshot(path=str(p), type="jpeg", quality=92)
            out[name] = p
        if "product" in steps:
            pg.goto(f"{SITE}/design#p={pid}", wait_until="load", timeout=90000)
            pg.wait_for_timeout(2500)
            try:
                pg.locator("[data-col]").nth(min(1, pg.locator("[data-col]").count() - 1)).click()
                pg.locator("[data-size]").nth(min(2, pg.locator("[data-size]").count() - 1)).click()
            except Exception:
                pass
            shot("product")
        pg.goto(f"{SITE}/design#p={pid}&c={c0}&s=L", wait_until="load", timeout=90000)
        pg.wait_for_timeout(2500)
        try:
            if pg.locator('[data-side="back"]').count():
                pg.locator('[data-side="back"]').click()
                pg.wait_for_timeout(500)
            pg.set_input_files("#file", str(upl))
            pg.wait_for_timeout(2500)
        except Exception as e:
            print("upload step:", e)
        shot("design")
        if "review" in steps:
            try:
                pg.locator("#rv").click()
                pg.wait_for_timeout(1800)
            except Exception as e:
                print("review step:", e)
            shot("review")
        b.close()
    return out


# ---------- Instagram cover: AI picture, big bold Hinglish words, logo and site ----------
def cover(concept, bg_path, out):
    bg = Image.open(bg_path).convert("RGB")
    k = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * k) + 1, int(bg.height * k) + 1), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    shade = Image.new("L", (W, H))
    sd = ImageDraw.Draw(shade)
    for y in range(H):  # dark at the top (logo) and strongly at the bottom (words)
        a = 150 * max(0, 1 - y / 420) + 235 * max(0, (y - 760) / (H - 760)) ** 0.9
        sd.line([(0, y), (W, y)], fill=int(min(235, 40 + a)))
    bg = Image.composite(Image.new("RGB", (W, H)), bg, shade)
    d = ImageDraw.Draw(bg)
    try:  # logo, inside the 3:4 area the profile grid shows
        logo = img_from("/alvax-logo.png")
        lw = 330
        logo = logo.resize((lw, int(logo.height * lw / logo.width)))
        m = Image.new("L", logo.size, 0)  # round badge instead of a black square
        ImageDraw.Draw(m).ellipse([0, 0, logo.width - 1, logo.height - 1], fill=255)
        logo.putalpha(Image.composite(logo.getchannel("A"), m, m))
        bg.paste(logo, ((W - lw) // 2, 255), logo)
    except Exception:
        d.text((W // 2, 380), "AlvaX", font=font(120), fill="white", anchor="mm")
    # the words: line by line, *starred* lines in yellow, as big as fits
    lines = [(ln.replace("*", ""), "*" in ln) for ln in concept.get("cover", concept["thumb"]).upper().split("\n")]
    sizes = []
    for txt, _ in lines:
        s = 230
        while s > 90 and d.textlength(txt, font=font(s)) > W - 120:
            s -= 6
        sizes.append(s)
    total = sum(int(s * 1.12) for s in sizes)
    y = 1430 - total
    tag = "CUSTOM PRINT  BY  ALVAX"
    tf = font(50)
    tw = d.textlength(tag, font=tf)
    d.rectangle([(W - tw) / 2 - 26, y - 104, (W + tw) / 2 + 26, y - 30], fill=(224, 4, 12))
    d.text((W // 2, y - 67), tag, font=tf, fill="white", anchor="mm")
    for (txt, hot), s in zip(lines, sizes):
        d.text((W // 2, y), txt, font=font(s), fill=(255, 213, 0) if hot else "white", anchor="ma",
               stroke_width=max(6, s // 22), stroke_fill="black")
        y += int(s * 1.12)
    sf = font(64)
    sw = d.textlength("alvax.in", font=sf)
    d.rounded_rectangle([(W - sw) / 2 - 40, 1500, (W + sw) / 2 + 40, 1600], radius=50, fill="white")
    d.text((W // 2, 1550), "alvax.in", font=sf, fill="black", anchor="mm")
    bg.save(out, quality=92)
    return out


# ---------- end card ----------
def cta_card(work):
    bg = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(bg)
    try:
        logo = img_from("/alvax-logo.png")
        k = 560 / logo.width
        logo = logo.resize((560, int(logo.height * k)))
        bg.paste(logo, ((W - 560) // 2, 230), logo)
    except Exception:
        d.text((W // 2, 600), "AlvaX", font=font(200), fill="white", anchor="mm")
    d.rectangle([90, 830, W - 90, 950], fill=(224, 4, 12))
    d.text((W // 2, 890), "alvax.in", font=font(78), fill="white", anchor="mm")
    d.text((W // 2, 1020), "CUSTOM DESIGN?  WHATSAPP US", font=font(60), fill=(255, 213, 0), anchor="mm")
    d.text((W // 2, 1100), "+91 89715 92040", font=font(60), fill=(255, 213, 0), anchor="mm")
    d.text((W // 2, 1180), "UPI PAYMENT  ·  ALL INDIA DELIVERY", font=font(44), fill=(200, 200, 200), anchor="mm")
    p = work / "cta.jpg"
    bg.save(p, quality=93)
    return p


def upbeat(seconds, path):
    beat = 0.25
    notes = [261.63, 329.63, 392.0, 523.25, 392.0, 329.63, 293.66, 349.23, 440.0, 587.33, 440.0, 349.23]
    arp = "+".join(f"(between(mod(t,{beat * len(notes)}),{i * beat},{i * beat + beat})*sin(2*PI*{f}*t)*exp(-6*mod(t,{beat})))" for i, f in enumerate(notes))
    kick = f"0.9*sin(2*PI*55*t)*exp(-18*mod(t,{beat * 2}))"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                    f"aevalsrc='0.10*({arp})+0.14*({kick})':s=44100:d={seconds:.1f}",
                    "-af", "lowpass=f=3800", "-ac", "2", "-b:a", "128k", str(path)], check=True)
    return path


DAY = (dt.date.today() - dt.date(2026, 12, 7)).days
# two reels a day: slot 0 = morning, 1 = evening (SLOT env, or by the UTC hour)
SLOT = int(os.environ.get("SLOT") or (0 if dt.datetime.utcnow().hour < 9 else 1))
N = DAY * 2 + SLOT  # reel number: each new reel gets the next story and the next colour


def pick_concept(name):
    if name:
        return next(c for c in CONCEPTS if c["id"] == name)
    return CONCEPTS[N % len(CONCEPTS)]


def pick_voice():
    """Female and male voice take turns (morning/evening swap every day)."""
    return os.environ.get("REEL_VOICE") or ("hi-IN-SwaraNeural" if (DAY + SLOT) % 2 == 0 else "hi-IN-MadhurNeural")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concept", default=os.environ.get("CONCEPT", ""))
    ap.add_argument("--out", default="out/alvax")
    a = ap.parse_args()
    concept = pick_concept(a.concept)
    out = (ROOT / a.out).resolve()
    work = out / "work"
    shutil.rmtree(out, ignore_errors=True)
    work.mkdir(parents=True)
    print("Concept:", concept["id"], "| voice:", pick_voice(), "| day:", DAY, "| slot:", SLOT)

    from common import load_config
    from tts import synthesize
    from render import render
    from thumbnail import make_thumbnail
    cfg = load_config()
    cfg.update(voice=pick_voice(), voice_rate="+22%", music_volume=0.32,
               channel_name="alvax.in", thumb_ribbon="AlvaX · Custom Print")

    prod = load_product()
    shots = {}
    images, scenes = [], []
    for i, s in enumerate(concept["scenes"]):
        img = None
        if s["kind"] == "ai" and ai_images.available():
            p = work / f"ai_{i:02d}.jpg"
            if ai_images.generate(s["prompt"], p):
                img = (p, {"ai": True, "title": f"AI scene {i + 1}"})
        if s["kind"] == "screen" and s.get("step") in shots:
            img = (shots[s["step"]], {"title": "store screen", "ai": True})
        if s["kind"] == "cta":
            img = (cta_card(work), {"title": "end card", "ai": True})
        if img is None:  # mockups, and the fallback for anything that failed
            spec = s if s["kind"] == "mockup" else next(x for x in concept["scenes"] if x["kind"] == "mockup")
            img = (mockup(prod, spec, work, i), {"title": "AlvaX mockup", "ai": True})
        images.append(img)
        scenes.append({"text": s["text"], "cap": s.get("cap", ""), "fx": s.get("fx", []), "image_queries": ["AlvaX"]})

    script = {"id": f"alvax-{concept['id']}", "title": concept["hook"], "overlay": "", "thumb_text": concept["thumb"],
              "ai": True, "scenes": scenes}
    audio = []
    for i, s in enumerate(scenes):
        mp3 = work / f"v_{i:02d}.mp3"
        audio.append((mp3, synthesize(s["text"].replace("*", ""), cfg, mp3)))
    music = upbeat(70, work / "music.mp3")
    final = out / "reel.mp4"
    seconds = render(script, audio, images, music, cfg, work, final)
    print(f"Reel: {seconds:.1f}s")
    mock_img = next((p for p, c in images if str(c.get("title", "")).startswith("AI scene")), images[0][0])
    try:
        cover(concept, mock_img, out / "cover.jpg")
    except Exception as e:
        print("Cover fallback:", e)
        make_thumbnail(script, mock_img, cfg, out / "cover.jpg", work)
    tags = (concept.get("tags", "") + " #alvax #alvaxin #customhoodie #customised #printondemand #personalisedgifts #customprint #hoodie #giftideas #madeinindia").strip()
    cap = (f"{concept['caption']}\n\n🛍️ Apna favourite chuniye: alvax.in\n🎨 Custom design chahiye? WhatsApp karo: +91 89715 92040\n"
           f"💳 UPI payment · 🚚 Poore India mein delivery\n\nFaith. Fit. Fearless.\n\n{tags}")
    (out / "caption.txt").write_text(cap, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({"date": dt.date.today().isoformat(), "concept": concept["id"], "voice": pick_voice(), "slot": SLOT, "seconds": round(seconds, 1)}), encoding="utf-8")
    print("Done:", out)


if __name__ == "__main__":
    main()
