"""Boutique reel: one fixed shop scene with the AlvaX logo on the wall; a mannequin changes outfit on the beat behind a line of light.

  python tools/real_reel/boutique.py content/alvaxreal/queue/<id>/shop.json <out folder>      (add stills=0.5,7 for pictures only)
The outfits are the shop's own mannequin photos, cut out with the masks saved next to shop.json (mask<N>.png) and never redrawn: they only
hang and swing a little. The shop itself is our own 3D scene (assets/boutique.jpg, made with shop_scene.py). Writes reel.mp4, cover.jpg, caption.txt.
"""
import functools
import json
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import edit
import gold
from gold import FPS, H, SANS, W, ease, font, pop, pre, put

FLOOR, TALL, BOX_W, BOX_H, LOW = 1625, 1230, 1080, 1420, 130  # where the feet stand (the middle of the round stage), height of an outfit, size of the outfit layer and its room below the feet
YELLOW = (255, 200, 60)
SIGN = 800, 392, 122  # middle and half width of the logo on the wall
GOLD_ON_WALL = (236, 192, 132), .80  # its colour and strength
S, SRC, OUT = {}, None, None


@functools.lru_cache(None)
def shop():
    f = np.array(Image.open(gold.A / "boutique.jpg").convert("RGB").resize((W, H), Image.LANCZOS))
    keep = np.interp(np.arange(H), (1380, 1520), (0, 1))[:, None, None]  # the room behind is a little out of focus, the stage is sharp
    f = (f * keep + cv2.GaussianBlur(f, (0, 0), 2.6) * (1 - keep)).astype(np.uint8)
    # the owner's logo, small and in the wall's own gold: the same drawing without its white disc, slightly raised, lit by the wall lamp
    x, y, r = SIGN
    im = np.array(logo(2 * r)).astype(np.float32)
    line = np.clip((np.abs(np.float32([254, 247, 241]) - im[..., :3]).max(-1) - 10) / 120, 0, 1) ** .8 * im[..., 3] / 255
    lines = np.zeros((H, W), np.float32)
    lines[y - r:y + r, x - r:x + r] = line
    under = cv2.GaussianBlur(np.roll(lines, (3, 2), (0, 1)), (0, 0), 1.8)[..., None]
    f = f * (1 - .45 * under)
    k = GOLD_ON_WALL[1] * lines[..., None]
    return np.clip(f * (1 - k) + np.float32(GOLD_ON_WALL[0]) * k, 0, 255).astype(np.uint8)


def logo(size):
    return Image.open(gold.A / "alvax-logo-badge.png").convert("RGBA").resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def outfit(k, big=1):
    """The cut-out outfit on its own layer, premultiplied, hem LOW above the last row. "rest" lowers an outfit whose dupatta trails in front, so the feet and not the dupatta touch the stage. big=2 is the sharper copy for close-ups."""
    v = S["looks"][k]
    f = OUT / f"photo{v['photo']}_x4.png"
    im = np.array(Image.open(f if big > 1 and f.exists() else OUT / f"photo{v['photo']}.png").convert("RGB"))
    m = cv2.imread(str(SRC / f"mask{v['photo']}.png"), 0)
    m = cv2.resize(m, (im.shape[1], im.shape[0]))
    m = np.clip((m.astype(np.float32) - 40) * 255 / 190, 0, 255).astype(np.uint8)
    m = cv2.erode(m, np.ones((3, 3), np.uint8))  # leaves the old background outside
    ys, xs = np.where(m > 128)
    q = big * min(TALL / (ys.max() - ys.min()), 1050 / (xs.max() - xs.min()))  # as big as the screen allows
    top = m[ys.min():ys.min() + (ys.max() - ys.min()) // 12]
    cx = np.where(top > 128)[1].mean()
    light = np.percentile(im[m > 200].max(1), 97)
    im = np.clip(im * float(np.clip(238 / light, 1, 1.14)), 0, 255).astype(np.uint8)  # an even, bright light; the colour itself stays the same
    # stands on the middle of the neck, moved only as far as a wide skirt or dupatta needs to stay on the screen
    side = big * BOX_W / 2 / q - big * 12 / q
    middle = min(max(cx, xs.max() - side), xs.min() + side)
    a = np.dstack([edit.sharpen(im), m]).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    small = cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
    move = np.float32([[1, 0, big * BOX_W / 2 - middle * q], [0, 1, big * (BOX_H - LOW + v.get("rest", 0)) - ys.max() * q]])
    return np.clip(cv2.warpAffine(small, move, (big * BOX_W, big * BOX_H), flags=cv2.INTER_LINEAR), 0, 255).astype(np.uint8)


@functools.lru_cache(None)
def field():
    y, x = np.mgrid[0:BOX_H, 0:BOX_W].astype(np.float32)
    low = np.clip((y - 400) / (BOX_H - 400), 0, 1) ** 1.6
    return x, y, low * (1 - np.clip((y - 1080) / 170, 0, 1) ** 2 * (3 - 2 * np.clip((y - 1080) / 170, 0, 1)))  # feet and hem stay still on the stage


def hung(k, t):
    """The cloth moves a little in the middle; shoulders, feet and hem stand still."""
    x, y, low = field()
    turn = .010 * np.sin(t * 1.5) * low
    dx = low * (13 * np.sin(t * 2.6) + 5 * np.sin(t * 4.1 - x / 90)) + (x - BOX_W / 2) * turn
    return cv2.remap(outfit(k), x + dx.astype(np.float32), y + low * 3 * np.sin(t * 5.2 - x / 120).astype(np.float32), cv2.INTER_LINEAR)


@functools.lru_cache(None)
def order_of(kind):
    """When each point of the layer changes, 0 to 1: a slanted line from the top, or a glowing patch that grows from the middle."""
    x, y, _ = field()
    if kind == "burn":
        rng = np.random.default_rng(2)
        rough = sum(cv2.resize(rng.random((n * 2, n * 2)).astype(np.float32), (BOX_W, BOX_H), interpolation=cv2.INTER_CUBIC) * a for n, a in ((5, .5), (12, .3), (30, .2)))
        d = np.hypot((x - BOX_W / 2) / 560, (y - 560) / 640) + .38 * (rough - .5)
    else:
        d = y + (.62 if kind == "down" else -.62) * (x - BOX_W / 2)
    return ((d - d.min()) / (d.max() - d.min())).astype(np.float32)


def look_at(t):
    return min(len(S["looks"]) - 1, int(t / S["each"] + 1e-6))


def layer(t):
    """Current outfit, and while it changes the old one behind the line of light. Returns the layer and the light."""
    k = look_at(t)
    u = (t - k * S["each"]) / .62
    new = hung(k, t)
    if k == 0 or u >= 1:
        return new, None
    old, p = hung(k - 1, t), order_of(("down", "burn", "up")[k % 3])
    edge = -.06 + 1.12 * (u * u * (3 - 2 * u))
    done = np.clip((edge - p) / .004 + .5, 0, 1)[..., None]
    mix = (new * done + old * (1 - done)).astype(np.uint8)
    near = np.abs(p - edge)
    body = cv2.GaussianBlur(np.maximum(new[..., 3], old[..., 3]), (0, 0), 7).astype(np.float32) / 255
    light = (np.exp(-(near / .006) ** 2) * 1.5 + np.exp(-(near / .035) ** 2) * .55) * body
    return mix, light


def shadows(f, a):
    """Darkens the wall behind and, above all, the stage exactly under the feet and the hem, so the outfit stands and never floats."""
    x0, y0 = (W - BOX_W) // 2, FLOOR - (BOX_H - LOW)
    foot = np.zeros((H, W), np.float32)
    solid = a > 90
    cols = np.where(solid.any(0))[0]
    base_y = BOX_H - 1 - np.argmax(solid[::-1], 0)  # lowest point of the outfit in every column
    lift = (BOX_H - LOW) - base_y
    for x in cols:
        if lift[x] < 130:
            y = y0 + base_y[x]
            foot[y - 16:y + 7, x0 + x] = 1 - lift[x] / 150
    small = cv2.resize(foot, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    wide = cv2.resize(cv2.GaussianBlur(small, (0, 0), 9, sigmaY=5), (W, H)) * 1.5
    tight = cv2.GaussianBlur(foot, (0, 0), 6, sigmaY=4)
    low = cols[lift[cols] < 130]
    pool = np.zeros((H // 4, W // 4), np.float32)
    mid, half = (x0 + (low.min() + low.max()) / 2) / 4, (low.max() - low.min()) / 8
    cv2.ellipse(pool, (int(mid) + 4, (FLOOR - 26) // 4), (int(half * 1.02) + 6, int(half * .30) + 4), 0, 0, 360, 1, -1)
    pool = cv2.resize(cv2.GaussianBlur(pool, (0, 0), 7), (W, H))
    dark = 1 - np.clip(.72 * np.clip(tight, 0, 1) + .42 * np.clip(wide, 0, 1) + .38 * pool, 0, .86)
    part = slice(FLOOR - 330, FLOOR + 200)
    f[part] = (f[part] * dark[part][..., None]).astype(np.uint8)
    return f


@functools.lru_cache(4)
def ground(k):
    """The room behind a close-up, with the shadow under this outfit, slightly out of focus."""
    f = shadows(shop().copy(), outfit(k)[..., 3])
    soft = cv2.GaussianBlur(f, (0, 0), 4)
    keep = np.interp(np.arange(H), (1240, 1420), (0, 1))[:, None, None]  # the stage itself stays sharp
    return (f * keep + soft * (1 - keep)).astype(np.uint8)


@functools.lru_cache(16)
def part_of(n, crop):
    """Part of a shop photo that fills the screen: left, top and width as fractions of the photo."""
    f = OUT / f"photo{n}_x4.png"
    im = np.array(Image.open(f if f.exists() else OUT / f"photo{n}.png").convert("RGB"))
    ph, pw = im.shape[:2]
    x, y, w = round(crop[0] * pw), round(crop[1] * ph), round(crop[2] * pw)
    h = round(w * H / W)
    if x + w > pw + 1 or y + h > ph + 1:
        raise SystemExit(f"photo {n}: crop {crop} runs past the photo")
    im = im[y:y + h, x:x + w]
    k = 1.14 * W / im.shape[1]
    return edit.sharpen(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4))


def detail(n, crop, t):
    im = part_of(n, crop)
    h, w = im.shape[:2]
    q = W / w * (1 + .12 * t)
    f = cv2.warpAffine(im, np.float32([[q, 0, (W - w * q) / 2], [0, q, (H - h * q) * .42]]), (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    dark = np.interp(np.arange(H), (1330, 1500, 1640, 1800), (1, .66, .66, .8))[:, None, None]
    return cv2.multiply(f, np.repeat(np.repeat(dark, W, 1), 3, 2).astype(np.float32), dtype=cv2.CV_8U)


def near(k, t):
    """Close-up of the same outfit for the last beats of its turn, with a slow push in. t runs from 0 to 1."""
    v = S["looks"][k]
    if "detail" in v:  # a real detail photo of the same product fills the screen
        return detail(v["detail"]["photo"], tuple(v["detail"]["crop"]), t)
    x, y, w = v.get("close") or S["close"][k % len(S["close"])]  # middle and width of what is shown, as fractions of the outfit layer
    w *= 1 - .10 * t
    o = outfit(k, 2)
    q = W / (w * BOX_W)  # zoom of the whole room, so the floor and the stage stay under the outfit
    top = min(H * .42 - (FLOOR - BOX_H + LOW + y * 1350) * q, 0)
    top = max(top, H - H * q)
    left = min(0, max(W - W * q, W / 2 - x * W * q))
    f = cv2.warpAffine(ground(k), np.float32([[q, 0, left], [0, q, top]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = np.float32([[q / 2, 0, left], [0, q / 2, top + (FLOOR - BOX_H + LOW) * q]])
    lay = cv2.warpAffine(o, m, (W, H), flags=cv2.INTER_CUBIC if q > 2 else cv2.INTER_AREA)
    return cv2.add(cv2.multiply(f, cv2.merge([255 - lay[..., 3]] * 3), scale=1 / 255), lay[..., :3])


def scene(t):
    f = shop().copy()
    lay, light = layer(t)
    x0, y0 = (W - BOX_W) // 2, FLOOR - (BOX_H - LOW)
    a = lay[..., 3]
    shadows(f, a)
    part = f[y0:y0 + BOX_H, x0:x0 + BOX_W]
    keep = cv2.merge([255 - a] * 3)
    part[:] = cv2.add(cv2.multiply(part, keep, scale=1 / 255), lay[..., :3])
    if light is not None:
        part[:] = np.clip(part + light[..., None] * np.float32([255, 226, 150]), 0, 255).astype(np.uint8)
    return f


@functools.lru_cache(None)
def letter(ch, size, fill):
    return gold.text(ch, gold.ITALIC, size, fill, 0, 940, True)


def number(k):
    """The number viewers comment. "n" in a look keeps the same number for a second photo of the same colour."""
    return str(S["looks"][k].get("n", k + 1))


def word(f, k, u, close):
    """Small serif words beside the outfit, never on it: the letters fly in and settle on the left, number above, colour below. In a close-up one line at the bottom."""
    v, size = S["looks"][k], 78
    up = v.get("up", 0)  # lifts the words where a sleeve reaches them
    if close:
        put(f, gold.text(v["colour"], gold.ITALIC, 84, (255, 255, 255), 0, 980, True), W / 2, 1535, 1, 0, 1)
        return
    out = 1 - ease((u - S["each"] + .16) / .16)
    put(f, gold.text(number(k), gold.SERIF, 150, YELLOW, 0, 940, True), 140, 480 - up, .7 + .3 * pop(u / .3), 0, out)
    w, fnt = v["word"], font(gold.ITALIC, size)
    size = round(size * min(1, 255 / fnt.getlength(w)))
    fnt = font(gold.ITALIC, size)
    x, rng = 88, np.random.default_rng(k + 11)
    for i, ch in enumerate(w):
        adv = fnt.getlength(ch)
        a, r, spin, big = rng.random() * 6.28, 420 + 320 * rng.random(), rng.uniform(-220, 220), rng.uniform(.9, 1.5)
        e = ease((u - .06 - .04 * i) / .55)
        go = 1 - e
        put(f, letter(ch, size, YELLOW if rng.random() < .4 * (go > .02) else (255, 255, 255)), x + adv / 2 + np.cos(a) * r * go, 612 - up + np.sin(a) * r * go, 1 + (big - 1) * go, spin * go, out * ease((u - .04) / .12))
        x += adv
    for i, row in enumerate(rows(v["colour"])):
        im = gold.text(row, SANS, 34, YELLOW, 1, 940, True)
        put(f, im, 88 + font(SANS, 34).getlength(row) / 2 + len(row) / 2, 688 - up + 44 * i, 1, 0, ease((u - .5) / .2) * out)


@functools.lru_cache(None)
def rows(words):
    """The colour name in short lines that fit beside the outfit."""
    out, f = [""], font(SANS, 34)
    for w in words.split():
        if out[-1] and f.getlength(out[-1] + " " + w) > 225:
            out.append(w)
        else:
            out[-1] = (out[-1] + " " + w).strip()
    return out


@functools.lru_cache(None)
def label(words, size=56):
    size = int(size * min(1, 880 / font(gold.SERIF, size).getlength(words)))  # long lines keep clear of the edges
    return gold.text(words, gold.SERIF, size, (255, 255, 255), 0, 980, True)


def opening(t):
    """The first four beats: every colour (or, for one colour, the close-ups) goes by on the beat under a question, so the reel starts with movement."""
    beat, n = 60 / S["bpm"], len(S["looks"])
    colours = "rang" in S["label"]
    step = beat / 2 if colours and S["bpm"] < 130 else beat
    i, steps = int(t / step + 1e-6), round(4 * beat / step)
    k, u = (i + 1 - steps) % n, t / step - i
    if colours or i == steps - 1:
        f = still(k).copy()
        put(f, gold.text(number(k), gold.SERIF, 150, YELLOW, 0, 940, True), 140, 480, 1.25 - .25 * ease(u / .5))
    else:
        f = near(k, .3 * u)
    q = 1 + .05 * (1 - ease(u / .8))  # every change lands with a small push
    f = cv2.warpAffine(f, np.float32([[q, 0, W / 2 * (1 - q)], [0, q, 900 * (1 - q)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    put(f, label(S.get("question") or ("Kaunsa rang pehnogi?" if colours else "Zoom karke dekho"), 84), W / 2, 215 if colours or i == steps - 1 else 1535)  # never across the neckline
    return f


@functools.lru_cache(None)
def still(k):
    f = shop().copy()
    lay = outfit(k)
    shadows(f, lay[..., 3])
    x0, y0 = (W - BOX_W) // 2, FLOOR - (BOX_H - LOW)
    part = f[y0:y0 + BOX_H, x0:x0 + BOX_W]
    part[:] = cv2.add(cv2.multiply(part, cv2.merge([255 - lay[..., 3]] * 3), scale=1 / 255), lay[..., :3])
    return f


def draw(i):
    cv2.setNumThreads(1)
    t, last = i / FPS - S["open"], S["each"] * len(S["looks"])
    if t < -1e-6:
        return opening(t + S["open"]).tobytes()
    t = max(t, 0)
    k = look_at(t)
    u, cut = t - k * S["each"], S["each"] - S.get("near", 0) * 60 / S["bpm"]
    if S.get("near") and t < last and u >= cut:
        f = near(k, (u - cut) / (S["each"] - cut))
        if u - cut < .1:
            f = cv2.addWeighted(f, .6 + 4 * (u - cut), np.full_like(f, 255), .4 - 4 * (u - cut), 0)
    else:
        f = scene(t)
    if t < last:
        word(f, k, u, u >= cut and bool(S.get("near")))
        if u < cut or not S.get("near"):
            put(f, label(S["label"]), W / 2, 215, pop(t / .3 + .4))
    else:
        u = t - last
        f = cv2.convertScaleAbs(f, alpha=1 - .45 * ease(u / .4))
        put(f, pre(logo(460)), W / 2, 705, pop(u / .4))
        put(f, gold.text("visit alvax.in", SANS, 104, (255, 255, 255), 0, 940, True), W / 2, 1010, 1, 0, ease((u - .15) / .3))
        put(f, gold.text("follow @alvax.in", SANS, 66, YELLOW, 0, 940, True), W / 2, 1130, 1, 0, ease((u - .3) / .3))
    return f.tobytes()


def main():
    global S, SRC, OUT
    src, OUT = Path(sys.argv[1]), Path(sys.argv[2])
    SRC, S = src.parent, json.loads(src.read_text(encoding="utf-8"))
    story = json.loads((SRC / "reel.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    gold.LOOK.update(text=[255, 255, 255], accent=list(YELLOW), ink=[40, 22, 6])
    gold.GOLD = YELLOW
    S["each"] = 60 / S["bpm"] * S["beats"]
    S["open"] = 60 / S["bpm"] * 4
    for n in sorted({v["photo"] for v in S["looks"]} | {v["detail"]["photo"] for v in S["looks"] if "detail" in v}):
        edit.picture(story, {"photo": n, "crop": [0, 0, 1]}, OUT)
    total = S["open"] + S["each"] * len(S["looks"]) + 3.2
    if sys.argv[-1].startswith("stills="):
        for t in map(float, sys.argv[-1][7:].split(",")):
            Image.frombytes("RGB", (W, H), draw(round(t * FPS))).save(OUT / f"still_{t:05.1f}.jpg", quality=90)
        return
    gold.write(OUT, draw, total, gold.song(SRC / S["song"], total), S["cover"] + S["open"])
    (OUT / "caption.txt").write_text(story["caption"], encoding="utf-8")


if __name__ == "__main__":
    main()
