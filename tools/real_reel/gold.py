"""Maroon and gold design reel: arch-framed shop photos, serif titles, our own lyrics word by word, our own music or a freely licensed song. Photos are only cropped and moved, never changed.

  python tools/real_reel/gold.py content/alvaxreal/queue/<id>/gold.json <out folder>      (run upscale.py first: photoN_x4.png is used for close-ups)
  add stills=0.5,7,12 to write only those seconds as pictures
Every scene lasts 2 bars; "song" + "lyric_at"/"lyric2_at" (beats from the scene's start) time the words to a singer; photo links and the caption come from reel.json next to gold.json. Writes reel.mp4 (1080x1920), cover.jpg, caption.txt.
"""
import functools
import json
import subprocess
import sys
import wave
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import edit
import track

W, H, FPS = 1080, 1920, 30
A = Path(__file__).parent / "assets"
SERIF, ITALIC, SANS = "PlayfairDisplay-wght.ttf", "PlayfairDisplay-Italic-wght.ttf", "Poppins-SemiBold.ttf"
S, OUT, BEAT = {}, None, 0
CREAM, GOLD = (255, 244, 226), (236, 200, 120)  # text and accent; "theme" in the story changes them
LOOK = {"bg": [32, 2, 12], "glow": [120, 10, 38], "text": CREAM, "accent": GOLD, "ink": [58, 6, 20], "shape": "arch", "border": "zari"}
OVER_PHOTO = ("hook", "wipe", "moves", "pair", "grid", "versus", "slices", "shutter")  # scenes that fill the screen with photos, so words get a dark glow


def ease(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    """Lands slightly too big, then settles."""
    x = min(1, max(0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def pre(im):
    a = np.array(im)
    a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:] // 255).astype(np.uint8)
    return a


def put(frame, sprite, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    """Lays a premultiplied sprite on the frame with sub-pixel position, size and tilt."""
    if alpha <= .004 or scale <= .02:
        return
    h, w = sprite.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    m[:, 2] += cx - w / 2, cy - h / 2
    c = m @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]])
    x0, y0 = max(0, int(c[0].min())), max(0, int(c[1].min()))
    x1, y1 = min(W, int(c[0].max()) + 2), min(H, int(c[1].max()) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    m[:, 2] -= x0, y0
    s = cv2.warpAffine(sprite, m, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if scale < .6 else cv2.INTER_LINEAR)
    if alpha < 1:
        s = cv2.convertScaleAbs(s, alpha=alpha)
    keep = cv2.merge([255 - s[..., 3]] * 3)
    box = frame[y0:y1, x0:x1]
    frame[y0:y1, x0:x1] = cv2.add(cv2.multiply(box, keep, scale=1 / 255), s[..., :3])


@functools.lru_cache(None)
def font(name, size, weight=700):
    f = ImageFont.truetype(str(A / name), size)
    if name != SANS:
        f.set_variation_by_axes([weight])
    return f


@functools.lru_cache(None)
def text(words, name, size, fill=None, space=0, limit=940, shade=False):
    """One line as a sprite; accent text gets a soft metal gradient. shade adds a dark glow for text over photos."""
    fill = fill or CREAM
    f = font(name, size)
    while f.getlength(words) + space * len(words) > limit:
        size -= 2
        f = font(name, size)
    w, pad = int(f.getlength(words) + space * len(words)), 60
    m = Image.new("L", (w + 2 * pad, int(size * 1.7) + 2 * pad))
    d, x = ImageDraw.Draw(m), pad
    if space:
        for ch in words:
            d.text((x, m.height / 2), ch, font=f, fill=255, anchor="lm")
            x += f.getlength(ch) + space
    else:
        d.text((pad, m.height / 2), words, font=f, fill=255, anchor="lm")
    if fill == GOLD:
        y = np.clip((np.linspace(0, m.height, m.height) - m.height / 2) / size + .5, 0, 1)
        ramp = np.stack([np.interp(y, (.1, .5, .62, .95), (c + (255 - c) * .62, c + 4, c * .88, c)) for c in GOLD], 1).clip(0, 255)
        im = Image.fromarray(np.repeat(ramp[:, None], m.width, 1).astype(np.uint8))
    else:
        im = Image.new("RGB", m.size, fill)
    im.putalpha(m)
    if shade:
        s = Image.new("RGBA", m.size)
        s.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda a: min(235, a * 2)))
        im = Image.alpha_composite(s, im)
    return pre(im)


@functools.lru_cache(None)
def photo(n, sharp=False):
    sharp = sharp or S.get("hd")  # "hd": true = no faces in any photo, so the sharper copies are used everywhere
    big = OUT / f"photo{n}_x4.png"
    return cv2.cvtColor(cv2.imread(str(big if sharp and big.exists() else OUT / f"photo{n}.png")), cv2.COLOR_BGR2RGB)


@functools.lru_cache(None)
def frame_mask(w, h, k=2):
    """Photo window in the theme's shape (pointed arch, round arch, soft card, plain card); returns the photo mask and the accent edge."""
    m = Image.new("L", (w * k, h * k))
    u = np.linspace(-1, 1, w * k)
    r, shape = 26 * k, LOOK["shape"]
    if shape == "arch":
        top = min(.34 * w, .3 * h) * k * (.3 * np.abs(u) + .7 * np.abs(u) ** 3.2)
    elif shape == "round":
        top = min(.5 * w, .34 * h) * k * (1 - np.sqrt(1 - np.abs(u) ** 2.2))
    else:
        c = {"soft": 60, "card": 8}[shape] * k
        over = np.clip(np.abs(u) * w * k / 2 - (w * k / 2 - c), 0, c)
        top, r = c - np.sqrt(c * c - over * over), c if shape == "soft" else 4
    ImageDraw.Draw(m).polygon([*zip(np.arange(w * k), top)] + [
        (w * k - r + r * np.cos(a), h * k - r + r * np.sin(a)) for a in np.linspace(0, np.pi / 2, 12)] + [
        (r - r * np.sin(a), h * k - r + r * np.cos(a)) for a in np.linspace(0, np.pi / 2, 12)], fill=255)
    small = m.resize((w, h), Image.LANCZOS)
    inner = m.filter(ImageFilter.MinFilter(9)).resize((w, h), Image.LANCZOS)
    return small, Image.fromarray(np.clip(np.array(small).astype(int) - np.array(inner), 0, 255).astype(np.uint8))


@functools.lru_cache(64)
def arch(n, crop, w, h, sharp=False, zoom=1.0):
    im = photo(n, sharp)
    ph, pw = im.shape[:2]
    cw = crop[2] / zoom
    x, y = crop[0] + (crop[2] - cw) / 2, crop[1] + (crop[2] - cw) * pw / ph * h / w / 2
    x, cw = x * pw, cw * pw
    y, ch = y * ph, cw * h / w
    k = w / cw
    im = cv2.warpAffine(im, np.float32([[k, 0, -x * k], [0, k, -y * k]]), (w, h), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    im = Image.fromarray(edit.sharpen(im))
    mask, edge = frame_mask(w, h)
    pad = 50
    full = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
    sh = Image.new("L", full.size)
    sh.paste(mask, (pad, pad + 16))
    full.putalpha(sh.filter(ImageFilter.GaussianBlur(20)).point(lambda a: int(a * .6)))
    full.paste(im, (pad, pad), mask)
    full.paste(Image.new("RGB", (w, h), GOLD), (pad, pad), edge)
    a = np.array(full.getchannel("A"))
    a[pad:pad + h, pad:pad + w] = np.maximum(a[pad:pad + h, pad:pad + w], np.array(mask))
    full.putalpha(Image.fromarray(a))
    return pre(full)


def model(k, w, h, wide=.68):
    m = S["models"][k % len(S["models"])]
    wide = m.get("wide", wide)
    return arch(m["photo"], (max(0, m["x"] - wide / 2), max(0, m["top"] - .05), wide), w, h)


@functools.lru_cache(None)
def pill(words, on=True, tick=False, size=30):
    f, t = font(SANS, size), words
    w, h, pad = int(f.getlength(t)) + 56 + (34 if tick else 0), int(size * 1.95), 12
    im = Image.new("RGBA", ((w + 2 * pad) * 2, (h + 2 * pad) * 2))
    d, box = ImageDraw.Draw(im), [pad * 2, pad * 2, (w + pad) * 2, (h + pad) * 2]
    d.rounded_rectangle(box, h, fill=(*GOLD, 255) if on else (*[int(c * 1.2) for c in LOOK["bg"]], 235), outline=(*GOLD, 255), width=3)
    ink, x = tuple(LOOK["ink"]) if on else GOLD, (pad + 28) * 2
    if tick:
        c = (pad + h / 2) * 2
        d.line([(x, c), (x + 14, c + 14), (x + 38, c - 16)], fill=ink, width=8, joint="curve")
        x += 68
    d.text((x, (pad + h / 2) * 2), t, font=font(SANS, size * 2), fill=ink, anchor="lm")
    return pre(im.resize((im.width // 2, im.height // 2), Image.LANCZOS))


@functools.lru_cache(None)
def dot(hexa, r):
    c = tuple(int(hexa[i:i + 2], 16) for i in (1, 3, 5))
    im = Image.new("RGBA", (r * 4 + 40, r * 4 + 40))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, r * 4 + 30, r * 4 + 30], fill=(*GOLD, 255))
    d.ellipse([18, 18, r * 4 + 22, r * 4 + 22], fill=(*c, 255))
    return pre(im.resize((im.width // 2, im.height // 2), Image.LANCZOS))


@functools.lru_cache(None)
def backdrop():
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    x, y = x / (W / 4), y / (H / 4)
    glow = np.exp(-(((x - .5) / .62) ** 2 + ((y - .36) / .36) ** 2))[..., None]
    im = np.array(LOOK["bg"]) + glow * (np.array(LOOK["glow"]) - np.array(LOOK["bg"]))
    im = cv2.resize(im.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    im += np.random.default_rng(1).normal(0, 1.1, (H, W, 1))  # hides colour bands
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    if LOOK["border"] == "rings":  # large thin circles behind the photos
        for q in range(4):
            d.ellipse([W / 2 - 420 - q * 95, 930 - 420 - q * 95, W / 2 + 420 + q * 95, 930 + 420 + q * 95], outline=(*GOLD, 60 - q * 12), width=2)
    elif LOOK["border"] == "frame":  # a double thin frame
        for q, a in ((46, 110), (60, 60)):
            d.rectangle([q, q, W - q, H - q], outline=(*GOLD, a), width=2)
    elif LOOK["border"] == "rays":
        for q in range(40):
            a = np.pi * 2 * q / 40
            d.line([(W / 2 + 380 * np.cos(a), 900 + 380 * np.sin(a)), (W / 2 + 1500 * np.cos(a), 900 + 1500 * np.sin(a))], fill=(*GOLD, 26), width=5)
    for y0, s in ((70, 1), (H - 70, -1)) if LOOK["border"] == "zari" else ():  # a thin zari border top and bottom
        d.line([(60, y0), (W - 60, y0)], fill=(*GOLD, 80), width=2)
        for i in range(17):
            cx = 60 + (W - 120) * (i + .5) / 17
            d.polygon([(cx, y0 + s * 10), (cx + 7, y0 + s * 20), (cx, y0 + s * 30), (cx - 7, y0 + s * 20)], fill=(*GOLD, 70))
    return np.array(im)


@functools.lru_cache(None)
def spark():
    y, x = np.mgrid[-20:21, -20:21] / 20
    a = np.clip(np.exp(-(x ** 2 + y ** 2) * 26) + .55 * np.exp(-(x ** 2 * 220 + y ** 2 * 7)) + .55 * np.exp(-(y ** 2 * 220 + x ** 2 * 7)) - .04, 0, 1)
    return np.dstack([a * 255, a * 226, a * 165, a * 255]).astype(np.uint8)


def base(t):
    f = backdrop().copy()
    rng = np.random.default_rng(5)
    for x, y, v, p, s in rng.random((46, 5)):
        put(f, spark(), x * W, ((y - t * (.006 + .016 * v)) % 1) * H, .25 + .6 * s, 0, (.5 + .5 * np.sin(t * (1 + 2 * v) + p * 6.3)) ** 2 * .8)
    return f


def head(f, sc, t):
    a = ease(t / .25)
    if "label" in sc:
        put(f, text(sc["label"], SANS, 27, GOLD, 9), W / 2, 215, 1, 0, a)
    if "title" in sc:
        put(f, text(sc["title"][0], SERIF, 82), W / 2, 300 + 26 * (1 - a), 1, 0, a)
        b = ease((t - .16) / .3)
        put(f, text(sc["title"][1], ITALIC, 108, GOLD), W / 2, 408 + 26 * (1 - b), 1, 0, b)


def lyric(f, words, times, t, shade=False):
    """The whole line is on screen, the word on the beat is gold."""
    rows, n, fnt = [x.split() for x in words.split(",")], 0, font(SANS, 62)
    now = sum(t >= x for x in times) - 1
    for k, row in enumerate(rows):
        x = (W - fnt.getlength(" ".join(row))) / 2
        for w in row:
            size = fnt.getlength(w)
            g = n == now
            put(f, text(w, SANS, 62, GOLD if g else CREAM, 0, 940, shade), x + size / 2, 1452 + k * 84, 1 + .10 * max(0, 1 - (t - times[n]) / .18) if g else 1, 0, 1 if n <= now else 0 if shade else .45)
            x += size + fnt.getlength(" ")
            n += 1


def hook(f, sc, t):
    k = min(7, int(t / BEAT))
    m = S["models"][k % len(S["models"])]
    im, u = photo(m["photo"]), t / BEAT - k
    z = 1.5 * (1.06 - .05 * ease(u)) if k < 6 else 1.5 * (1 + .02 * (t / BEAT - 6))
    ph, pw = im.shape[:2]
    z *= max(W / pw, H / ph) / 1.5
    f[:] = edit.sharpen(cv2.warpAffine(im, np.float32([[z, 0, W / 2 - pw * z / 2], [0, z, H * .42 - ph * z * .42]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    shade = np.interp(np.arange(H), (900, 1250, H), (1, .42, .25))[:, None, None]
    f[900:] = (f[900:] * shade[900:]).astype(np.uint8)
    a, b = sc["title"] if k < 6 else sc["last"]
    s = 1 if k < 6 else pop((t / BEAT - 6) / .5 + .3)
    put(f, text(a, SERIF, 112, CREAM, 0, 940, True), W / 2, 1245, s)
    put(f, text(b, ITALIC, 150, GOLD, 0, 940, True), W / 2, 1400, s)
    if k < 6:
        put(f, pill(m["name"].upper(), True, False, 36), W / 2, 1565, .8 + .2 * pop(u / .3))
    if k and u < .22:  # a short warm flash on each colour
        f[:] = cv2.addWeighted(f, 1 - .35 * (1 - u / .22), np.full_like(f, (255, 236, 205)), .35 * (1 - u / .22), 0)


def cards(f, t, cy, size=1.0, alpha=1.0, order=None):
    order = order or S.get("order") or (0, 1, 5, 4, 3, 2)
    for i, k in enumerate(order):
        a = pop((t - i * .09) / .5)
        ang = ((len(order) - 1) / 2 - i) * 66 / len(order) * min(1, max(0, a)) + 1.2 * np.sin(t * 1.3 + i)
        r = np.radians(ang)
        R = 1150 * size
        put(f, model(k, 330, 580), W / 2 - np.sin(r) * R, cy + R - np.cos(r) * R + 500 * (1 - ease((t - i * .09) / .4)), size, ang, alpha * ease((t - i * .09) / .2))


def fan(f, sc, t):
    head(f, sc, t)
    cards(f, t, 900, .84)


@functools.lru_cache(48)
def wide(n, crop):
    """Photo part that fills the screen, kept a little larger than the screen for smooth zooms."""
    im = photo(n)
    ph, pw = im.shape[:2]
    x, y, w = round(crop[0] * pw), round(crop[1] * ph), round(crop[2] * pw)
    h = min(ph - y, round(w * H / W))
    im = im[y:y + h, x:x + w]
    k = max(W * 1.12 / w, H * 1.12 / h)
    return edit.sharpen(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4))


def full(n, crop, z=1.0, at=(.5, .4)):
    im = wide(n, tuple(crop))
    h, w = im.shape[:2]
    k = max(W / w, H / h) * z
    return cv2.warpAffine(im, np.float32([[k, 0, (W - w * k) * at[0]], [0, k, (H - h * k) * at[1]]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


@functools.lru_cache(None)
def gloom(top=False):
    """Darkens the bottom (and top) of a photo so the words are easy to read."""
    y = np.arange(H)
    g = np.interp(y, (980, 1300, H), (1, .45, .28))
    if top:
        g = np.minimum(g, np.interp(y, (0, 420, 620), (.45, .6, 1)))
    return np.repeat(np.repeat(g[:, None, None], W, 1), 3, 2).astype(np.float32)


def shaded(f, top=False):
    f[:] = cv2.multiply(f, gloom(top), dtype=cv2.CV_8U)


def frame_of(m):
    return m.get("crop") or (max(0, min(.25, m["x"] - .375)), 0, .75)


def wipe(f, sc, t):
    """Same pose in every colour: a bright line sweeps across on each beat and the colour changes behind it."""
    k = min(7, int(t / BEAT))
    m, u, z = S["models"][k % len(S["models"])], t / BEAT - k, 1.0 + .012 * t / BEAT
    f[:] = full(m["photo"], frame_of(m), z)
    if k and u < .5:
        old = full(S["models"][(k - 1) % len(S["models"])]["photo"], frame_of(S["models"][(k - 1) % len(S["models"])]), z)
        slant, way = 220, 1 if k % 2 else -1
        x = ease(u / .5) * (W + slant)
        x = x if way > 0 else W + slant - x
        poly = np.array([[x, 0], [W + slant, 0], [W + slant, H], [x - slant, H]] if way > 0 else [[-slant, 0], [x, 0], [x - slant, H], [-slant, H]], np.int32)
        mask = cv2.fillPoly(np.zeros((H, W), np.uint8), [poly], 255)
        f[mask > 0] = old[mask > 0]
        cv2.line(f, (int(x), 0), (int(x - slant), H), GOLD, 10, cv2.LINE_AA)
    shaded(f)
    last = k >= 6 and "last" in sc
    a, b = sc["last"] if last else sc["title"]
    p = pop((t / BEAT - 6) / .5 + .3) if last else 1
    put(f, text(a, SERIF, 108, None, 0, 940, True), W / 2, 1235, p)
    put(f, text(b, ITALIC, 142, GOLD, 0, 940, True), W / 2, 1385, p)
    if not last:
        put(f, pill(m["name"].upper(), True, False, 36), W / 2, 1545, .8 + .2 * pop(u / .3))


def words_low(f, sc, t, last):
    a, b = sc["last"] if last else sc["title"]
    p = pop((t / BEAT - 6) / .5 + .3) if last else 1
    put(f, text(a, SERIF, 108, None, 0, 940, True), W / 2, 1235, p)
    put(f, text(b, ITALIC, 142, GOLD, 0, 940, True), W / 2, 1385, p)


def versus(f, sc, t):
    """This or that: one photo above, one below, a new pair every 2 beats, the question between them."""
    k = min(len(sc["pairs"]) - 1, int(t / BEAT / 2))
    u = t - k * 2 * BEAT
    for i, v in enumerate(sc["pairs"][k]):
        im = half(v[0], tuple(v[1:]))
        z = 1 + .035 * u
        im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 4 * (1 - z)]]), (W, H // 2), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        off = int((1 - ease(u / .22)) * W * (1 if i else -1)) if t > .25 else 0
        if off > 0:
            f[H // 2:, off:] = im[:, :W - off]
        else:
            f[i * H // 2:(i + 1) * H // 2, :W + off] = im[:, -off:]
        if off and k:
            old = half(sc["pairs"][k - 1][i][0], tuple(sc["pairs"][k - 1][i][1:]))
            if off > 0:
                f[H // 2:, :off] = old[:, :off]
            else:
                f[:H // 2, W + off:] = old[:, W + off:]
    y = np.abs(np.arange(H) - H / 2)
    f[:] = cv2.multiply(f, np.repeat(np.repeat(np.interp(y, (90, 250), (.30, 1))[:, None, None], W, 1), 3, 2).astype(np.float32), dtype=cv2.CV_8U)
    put(f, text(sc["title"], ITALIC, 150, GOLD, 0, 1000, True), W / 2, H / 2 - 10, 1 + .05 * max(0, 1 - u / .2))
    for i, w in enumerate(sc["tags"]):
        put(f, pill(w, True, False, 44), W / 2, 796 if i == 0 else 1108)


@functools.lru_cache(16)
def half(n, crop):
    im = photo(n)
    ph, pw = im.shape[:2]
    x, y, w = round(crop[0] * pw), round(crop[1] * ph), round(crop[2] * pw)
    return edit.sharpen(cv2.resize(im[y:y + round(w * H / 2 / W), x:x + w], (W, H // 2), interpolation=cv2.INTER_LANCZOS4 if w < W else cv2.INTER_AREA))


def slices(f, sc, t):
    """Same pose in every colour: upright slices, each in its own colour, change one after another; the last beats show one colour whole."""
    c, k, z = len(S["models"]), int(t / BEAT * 2), 1.0 + .012 * t / BEAT
    whole = t / BEAT >= 6
    for i in range(4):
        n = sc.get("end", 0) if whole else (i + (k + 3 - i) // 4 + k // 4) % c
        m = S["models"][n]
        f[:, i * W // 4:(i + 1) * W // 4] = full(m["photo"], frame_of(m), z)[:, i * W // 4:(i + 1) * W // 4]
        if i and not whole:
            f[:, i * W // 4 - 2:i * W // 4 + 2] = CREAM
    u = t - 6 * BEAT
    if 0 <= u < .16:
        f[:] = cv2.addWeighted(f, .6 + .4 * u / .16, np.full_like(f, 255), .4 * (1 - u / .16), 0)
    shaded(f)
    words_low(f, sc, t, whole)


def shutter(f, sc, t):
    """Close fabric: the picture turns over in level bands, a new colour on every beat."""
    k = min(7, int(t / BEAT))
    c, u, z = len(S["models"]), t / BEAT - k, 1.0 + .012 * t / BEAT
    m, o = S["models"][k % c], S["models"][(k - 1) % c]
    f[:] = full(m["photo"], frame_of(m), z)
    if k and u < .6:
        old = full(o["photo"], frame_of(o), z)
        for i in range(8):
            y0, h = i * H // 8, H // 8
            cut = round(h * ease((u - i * .035) / .3))
            f[y0 + cut:y0 + h] = old[y0 + cut:y0 + h]
            if 0 < cut < h:
                f[max(0, y0 + cut - 3):y0 + cut + 3] = GOLD
    shaded(f)
    words_low(f, sc, t, k >= 6)
    if k < 6:
        put(f, pill(m["name"].upper(), True, False, 36), W / 2, 1545, .8 + .2 * pop(u / .3))


def moves(f, sc, t):
    """Full-screen close-ups with a slow camera move, one tag each."""
    n = len(sc["moves"])
    each = 8 / n
    k = min(n - 1, int(t / BEAT / each))
    v, u = sc["moves"][k], t - k * each * BEAT
    e = min(1, u / (each * BEAT))
    a, b = v["from"], v.get("to", v["from"])
    w = max(a[2], b[2])
    im = photo(v["photo"], True)
    ph, pw = im.shape[:2]
    c = [a[i] + (b[i] - a[i]) * (e * .6 + ease(e) * .4) for i in range(3)]
    q = W / (c[2] * pw)
    if q < 1:  # shrinks once with good filtering, then moves
        im = small(v["photo"], round(W * 1.02 / w))
        q = W / (c[2] * im.shape[1])
        ph, pw = im.shape[:2]
    f[:] = edit.sharpen(cv2.warpAffine(im, np.float32([[q, 0, -c[0] * pw * q], [0, q, -c[1] * ph * q]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    if u < .13 and t > .2:
        f[:] = cv2.addWeighted(f, .55 + .45 * u / .13, np.full_like(f, 255), .45 * (1 - u / .13), 0)
    shaded(f)
    put(f, text(v["tag"][0], SERIF, 84, None, 0, 940, True), W / 2, 1240 + 30 * (1 - ease(u / .25)), 1, 0, ease(u / .15))
    put(f, text(v["tag"][1], ITALIC, 112, GOLD, 0, 940, True), W / 2, 1355 + 30 * (1 - ease((u - .1) / .25)), 1, 0, ease((u - .1) / .15))


@functools.lru_cache(8)
def small(n, width):
    im = photo(n, True)
    return cv2.resize(im, (width, round(im.shape[0] * width / im.shape[1])), interpolation=cv2.INTER_AREA)


def pair(f, sc, t):
    """This or that: two colours side by side, a new pair every 4 beats."""
    k = min(len(sc["pairs"]) - 1, int(t / BEAT / (8 / len(sc["pairs"]))))
    u = t - k * 8 / len(sc["pairs"]) * BEAT
    for i, n in enumerate(sc["pairs"][k]):
        m = S["models"][n]
        c = frame_of(m)
        im = full(m["photo"], (c[0], c[1], c[2]), 1.0 + .03 * u, (.5, .3))
        off = int((1 - ease(u / .3)) * H * (1 if i else -1))
        part = im[:, W // 4:W // 4 * 3] if not sc.get("shift") else im[:, sc["shift"]:sc["shift"] + W // 2]
        f[:, i * W // 2:(i + 1) * W // 2] = np.roll(part, off, 0)
    cv2.line(f, (W // 2, 0), (W // 2, H), GOLD, 8)
    shaded(f, True)
    put(f, text(sc["title"][0], SERIF, 92, None, 0, 940, True), W / 2, 260)
    put(f, text(f"{2 * k + 1} ya {2 * k + 2}?", ITALIC, 150, GOLD, 0, 940, True), W / 2, 395, .8 + .2 * pop(u / .3))
    for i, n in enumerate(sc["pairs"][k]):
        x, g = W * (1 + 2 * i) / 4, pop((u - .15 - i * .2) / .35)
        put(f, text(str(2 * k + i + 1), SERIF, 230, GOLD, 0, 940, True), x, 1190, g)
        put(f, pill(S["models"][n]["name"].upper(), True, False, 34), x, 1350, g)


def grid(f, sc, t):
    """Six tiles land on the beat and fill the screen, then the title comes over them."""
    order, w, h = sc.get("order", range(6)), W // 2, H // 3
    f[:] = np.array(LOOK["bg"], np.uint8)
    for i, n in enumerate(order):
        a = pop((t / BEAT - i * .75) / .5)
        if t / BEAT < i * .75:
            continue
        put(f, tile(n, w - 12, h - 12), (i % 2 + .5) * w, (i // 2 + .5) * h, min(1.02, a) * (1 + .01 * np.sin(t * 2 + i)))
    d = ease((t / BEAT - 5) / .5)
    if d > 0:
        f[:] = cv2.convertScaleAbs(f, alpha=1 - .5 * d)
        put(f, text(sc["title"][0], SERIF, 120, None, 0, 940, True), W / 2, 860, .8 + .2 * pop(d), 0, d)
        put(f, text(sc["title"][1], ITALIC, 150, GOLD, 0, 940, True), W / 2, 1010, .8 + .2 * pop(d), 0, d)


@functools.lru_cache(None)
def tile(n, w, h):
    m = S["models"][n % len(S["models"])]
    c = m.get("tile") or (max(0, m["x"] - .3), m["top"], .6)
    im = photo(m["photo"])
    ph, pw = im.shape[:2]
    x, y, cw = round(c[0] * pw), round(c[1] * ph), round(c[2] * pw)
    im = im[y:y + round(cw * h / w), x:x + cw]
    im = edit.sharpen(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_LANCZOS4))
    return np.dstack([im, np.full((h, w), 255, np.uint8)])


def strip(f, sc, t):
    """Every colour glides past in one line; the one in the middle grows and shows its name."""
    head(f, sc, t)
    c = len(S["models"])
    pos = (t / BEAT) * (c - 1) / 7
    pos = min(c - 1, int(pos) + ease((pos % 1) / .7))
    for k in sorted(range(c), key=lambda k: -abs(k - pos)):
        d = k - pos
        if abs(d) < 2.2:
            put(f, model(k, 560, 860), W / 2 + d * 500, 960, 1 - .22 * min(1, abs(d)), d * 3, ease(t / .2))
    k = round(pos)
    put(f, pill(S["models"][k]["name"].upper(), True, False, 42), W / 2, 1330, 1 - abs(pos - k) * .8)


def views(f, sc, t):
    head(f, sc, t)
    on = min(2, int(t / BEAT / 2.5))
    for k in sorted(range(3), key=lambda k: k == on):
        v, a = sc["views"][k], ease((t - k * .1) / .4)
        g = ease((t - on * 2.5 * BEAT) / .3) if k == on else 0
        x = W / 2 + (k - 1) * 335
        put(f, arch(v["photo"], tuple(v["crop"]), 420, 760), x, 925 + 200 * (1 - a), .74 + .20 * g, 0, a)
        if k == on:
            put(f, pill(v["tag"], True, False, 34), x, 1325, pop(g))


def details(f, sc, t):
    head(f, sc, t)
    d, k = sc["details"], min(3, int(t / BEAT / 2))
    u = t - k * 2 * BEAT
    zoom = round(1 + .10 * u / (2 * BEAT), 3)
    put(f, arch(d[k]["photo"], tuple(d[k]["crop"]), 800, 740, True, zoom), W / 2, 985, .92 + .08 * pop(u / .3), 0, 1 if k else ease(u / .15 + .2))
    w = [pill(x["tag"], True, True).shape[1] * 1.12 for x in d]
    x = (W - sum(w)) / 2
    for i, v in enumerate(d):
        put(f, pill(v["tag"], i <= k, True), x + w[i] / 2, 535, 1.12 * (.85 + .15 * pop(u / .3) if i == k else 1))
        x += w[i]


def ready(f, sc, t):
    head(f, sc, t)
    a = ease(t / .4)
    put(f, arch(sc["photo"], tuple(sc["crop"]), 470, 830), 300 - 120 * (1 - a), 945, 1 + .02 * t / 4, 0, a)
    for k, (big, small) in enumerate(sc["points"]):
        u = t - (.5 + k * 2) * BEAT
        a, y = ease(u / .3), 690 + k * 235
        x = 640 + 60 * (1 - a)
        for s, dy, name, size, col in ((big, 0, ITALIC, 82, GOLD), (small, 74, SANS, 40, CREAM)):
            sp = text(s, name, size, col, 0, 400)
            put(f, sp, x + sp.shape[1] / 2 - 60, y + dy, 1, 0, a)
        if k < 2:
            cv2.line(f, (640, y + 138), (int(640 + 360 * a), y + 138), (150, 104, 62), 2) if a > .05 else None


def colours(f, sc, t):
    head(f, {"label": sc["label"]}, t)
    c = len(S["models"])
    times = [0, 1, 2, 3, 4, 5.5] if c == 6 else [i * 7 / c for i in range(c)]
    k = sum(t / BEAT >= x for x in times) - 1
    u, m = t - times[k] * BEAT, S["models"][k]
    if k and u < .2:
        put(f, model(k - 1, 560, 900), W / 2, 890, 1, 0, 1)
    put(f, model(k, 560, 900), W / 2, 890, .94 + .06 * pop(u / .3), 0, ease(u / .16))
    put(f, text(m["name"], ITALIC, 120, GOLD), W / 2, 325, .85 + .15 * pop(u / .3), 0, ease(u / .15))
    for i, v in enumerate(S["models"]):
        left = i < (c + 1) // 2
        row, rows = (i, (c + 1) // 2) if left else (i - (c + 1) // 2, c // 2)
        put(f, dot(v["hex"], 46), 130 if left else W - 130, 880 + (row - (rows - 1) / 2) * (190 if c < 7 else 160), (1.0 + .35 * pop(u / .3)) if i == k else .85, 0, ease((t - i * .05) / .2))


def where(f, sc, t):
    head(f, sc, t)
    for k, v in enumerate(sc["where"]):
        u = t - (0, 2, 5)[k] * BEAT * .8
        a = ease(u / .35)
        x, y = W / 2 + (k - 1) * 325, 960 + (k % 2) * -40
        put(f, model(v["model"], 330, 660, .60), x, y + 160 * (1 - a), .92 + .08 * pop(u / .35), (1 - k) * 2, a)
        put(f, pill(v["tag"], True, False, 32), x, y + 335, pop(u / .3), 0, a)


def comment(f, sc, t):
    if t < 8 * BEAT:
        cards(f, t + 1, 1080, .82)
        head(f, sc, t)
        a = ease(t / .3)
        box = Image.new("RGBA", (820, 130))
        ImageDraw.Draw(box).rounded_rectangle([4, 4, 815, 125], 60, fill=(*[int(c * .9) for c in LOOK["bg"]], 255), outline=(*GOLD, 255), width=3)
        put(f, pre(box), W / 2, 585, 1, 0, a)
        put(f, dot(sc.get("hex", "#b8124a"), 28), 205, 585, 1, 0, a)
        n = int(max(0, t - BEAT) / .11)
        s = sc["typed"][:n] + ("|" if int(t * 3) % 2 == 0 else "")
        if s.strip():
            sp = text(s, SANS, 48)
            put(f, sp, 265 + sp.shape[1] / 2 - 60, 585)
    else:
        u = t - 8 * BEAT
        cards(f, 9, 1290, .8)
        logo = Image.open(A / "alvax-logo-badge.png").convert("RGBA").resize((300, 300), Image.LANCZOS)
        put(f, pre(logo), W / 2, 430, pop(u / .4))
        put(f, text("visit alvax.in", SERIF, 118), W / 2, 700, 1, 0, ease((u - .15) / .3))
        put(f, text("follow @alvax.in", ITALIC, 82, GOLD), W / 2, 830, 1, 0, ease((u - .3) / .3))


def lines():
    """(scene, words, start of every word in seconds of the song)"""
    out = []
    for n, sc in enumerate(S["scenes"]):
        for key, start, span in (("lyric", 0, 4 if "lyric2" in sc else 6), ("lyric2", 4, 3.5)):
            if key in sc:
                c = len(sc[key].replace(",", " ").split())
                at = sc.get(key + "_at") or [start + round(i * span * 2 / c) / 2 for i in range(c)]
                out.append((n, sc[key], [(n * 8 + b) * BEAT for b in at]))
    return out


def draw(i):
    cv2.setNumThreads(1)
    t = i / FPS
    n = min(len(S["scenes"]) - 1, int(t / (8 * BEAT) + 1e-6))
    sc, u = S["scenes"][n], t - n * 8 * BEAT
    f = np.zeros((H, W, 3), np.uint8) if sc["type"] in OVER_PHOTO else base(t)
    globals()[sc["type"]](f, sc, u)
    mine = [x for x in lines() if x[0] == n and t >= x[2][0] - .02]
    if mine and u < 8 * BEAT:
        lyric(f, mine[-1][1], mine[-1][2], t + .02, sc["type"] in OVER_PHOTO)
    left = 8 * BEAT - u
    if n < len(S["scenes"]) - 1 and left < .14:  # the page slides up and dims before the next one
        k = 1 - left / .14
        f = cv2.warpAffine(f, np.float32([[1, 0, 0], [0, 1, -70 * k * k]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        f = cv2.convertScaleAbs(f, alpha=1 - .55 * k)
    return f.tobytes()


def song(path, total):
    """A real song (free licence), already cut to start on the first beat, with a short fade at both ends."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-t", str(total), "-f", "f32le", "-ac", "2", "-ar", str(track.SR), "-"], check=True, capture_output=True).stdout
    sound = np.frombuffer(raw, "<f4").reshape(-1, 2).copy()
    fade = int(track.SR * .9)
    sound[-fade:] *= np.linspace(1, 0, fade)[:, None]
    sound[:882] *= np.linspace(0, 1, 882)[:, None]
    return np.clip(sound, -.98, .98)


def write(out, draw, total, sound, cover):
    """Renders every frame and writes cover.jpg and reel.mp4."""
    with wave.open(str(out / "sound.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(track.SR), w.writeframes((sound * 32767).astype("<i2").tobytes())
    Image.frombytes("RGB", (W, H), draw(round(cover * FPS))).save(out / "cover.jpg", quality=95)
    colour = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", *colour, str(out / "master.mkv")], stdin=subprocess.PIPE)
    with Pool() as pool:
        for n, f in enumerate(pool.imap(draw, range(round(total * FPS)), chunksize=6)):
            enc.stdin.write(f)
            if n % 150 == 0:
                print(n, "frames", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("video could not be written")
    # two slow passes to just under the size the poster sends on untouched (14.5 MB), so nothing squeezes the picture a second time before Instagram
    rate = int(min(9e6, 13.7e6 * 8 / total - 200e3))
    for n in (1, 2):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out / "master.mkv"), *(["-an"] if n == 1 else ["-i", str(out / "sound.wav"), "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest"]),
                        "-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-b:v", str(rate), "-maxrate", str(rate * 3), "-bufsize", str(rate * 4), "-g", "60", "-pix_fmt", "yuv420p", *colour,
                        "-pass", str(n), "-passlogfile", str(out / "x264"), *(["-f", "null", "-"] if n == 1 else ["-movflags", "+faststart", str(out / "reel.mp4")])], check=True)
    (out / "master.mkv").unlink()


def main():
    global S, OUT, BEAT, CREAM, GOLD
    src, OUT = Path(sys.argv[1]), Path(sys.argv[2])
    S, story = json.loads(src.read_text(encoding="utf-8")), json.loads((src.parent / "reel.json").read_text(encoding="utf-8"))
    BEAT = 60 / S["bpm"]
    LOOK.update(S.get("theme", {}))
    CREAM, GOLD = tuple(LOOK["text"]), tuple(LOOK["accent"])
    OUT.mkdir(parents=True, exist_ok=True)
    for n in range(len(story["photos"])):  # downloads each photo once
        edit.picture(story, {"photo": n, "crop": [0, 0, 1]}, OUT)
    ready_at, total = len(S["scenes"]) * 8 * BEAT, len(S["scenes"]) * 8 * BEAT + 2.8
    show = lambda t: Image.frombytes("RGB", (W, H), draw(round(t * FPS)))
    if sys.argv[-1].startswith("stills="):
        for t in map(float, sys.argv[-1][7:].split(",")):
            show(t).save(OUT / f"still_{t:05.1f}.jpg", quality=90)
        return
    sound = song(src.parent / S["song"], total) if "song" in S else track.make(S["bpm"], len(S["scenes"]), [x for y in lines() for x in y[2]], total - ready_at, S.get("shift", 0))
    write(OUT, draw, total, sound, S.get("cover", 1.5) * BEAT)
    (OUT / "caption.txt").write_text(story["caption"], encoding="utf-8")


if __name__ == "__main__":
    main()
