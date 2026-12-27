"""Amazing-facts reel, step 2: documentary-style edit.

  python tools/facts_reel/render.py content/facts/<id> out/facts/<id>             -> reel.mp4, cover.jpg
  python tools/facts_reel/render.py content/facts/<id> out/facts/<id> still 3.5 9  -> test frames only
Moving camera (depth parallax), map zoom, split-flap titles, word-by-word captions, synthesised music and effects.
"""
import json
import math
import os
import re
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import sound

W, H, FPS = 1080, 1920, 30
FONTS = Path(os.environ.get("FONT_DIR", str(Path.home() / ".local/share/fonts")))
ORANGE, WHITE, RED = (255, 150, 60), (255, 255, 255), (255, 74, 74)
COLS = {"w": WHITE, "red": RED, "pink": (255, 110, 160), "green": (96, 226, 130)}
MAP_CREDIT = ("Map: DataMeet India (CC BY), Natural Earth, USGS SRTM/GMTED2010, NOAA ETOPO1",
              "Satellite: contains modified Copernicus Sentinel data")
GAP, TR = 0.30, 5  # pause after each scene (s), transition half-length (frames)
cv2.setNumThreads(1)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


@lru_cache(None)
def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


CAP = "Poppins-SemiBold.ttf"
HEAD = "BarlowCondensed-ExtraBold.ttf"
KICK = "BarlowCondensed-SemiBold.ttf"


def blend(fr, rgba, x, y, a=1.0):
    """Alpha-blend a small RGBA picture on the frame in place."""
    h, w = rgba.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1 or a <= 0:
        return
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al = (s[..., 3:].astype(np.uint16) * int(a * 256)) >> 8
    roi = fr[y0:y1, x0:x1]
    roi[:] = ((roi * (255 - al) + s[..., :3] * al) // 255).astype(np.uint8)


def text_img(txt, f, col, spacing=0, shadow=6, stroke=0):
    pad = 24
    w = int(sum(f.getlength(c) + spacing for c in txt) if spacing else f.getlength(txt)) + pad * 2
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (w, asc + desc + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def draw(dr, c):
        if spacing:
            x = pad
            for ch in txt:
                dr.text((x, pad), ch, font=f, fill=c)
                x += f.getlength(ch) + spacing
        else:
            dr.text((pad, pad), txt, font=f, fill=c)
    if shadow:
        draw(d, (0, 0, 0, 235))
        a = np.array(im)
        a[..., 3] = np.clip(cv2.GaussianBlur(a[..., 3], (0, 0), shadow).astype(np.float32) * 1.5, 0, 255)
        im = Image.fromarray(a)
        top = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw(ImageDraw.Draw(top), col + (255,))
        im.alpha_composite(top)
    else:
        draw(d, col + (255,))
    return np.array(im)


# ---------- split-flap board ----------
GLYPHS = "ABCDEFGHIJKLMNOPRSTUVWY0123456789"


@lru_cache(None)
def cell(ch, col, ch_h):
    cw = int(ch_h * 0.62)
    S = 2
    im = Image.new("RGBA", (cw * S, ch_h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = 3 * S
    d.rounded_rectangle((g, g, cw * S - g, ch_h * S - g), 7 * S, fill=(27, 30, 38, 246))
    d.rounded_rectangle((g, g, cw * S - g, ch_h * S // 2), 7 * S, fill=(39, 43, 53, 246))
    f = font(HEAD, int(ch_h * 0.86) * S)
    d.text((cw * S / 2, ch_h * S * 0.5), ch, font=f, fill=col + (255,), anchor="mm")
    d.rectangle((g, ch_h * S // 2 - S, cw * S - g, ch_h * S // 2 + S), fill=(10, 11, 15, 255))
    return np.array(im.resize((cw, ch_h), Image.LANCZOS))


def flap_state(states, t):
    """Characters shown at time t. states = [(start, text, colour)]; every cell spins, then lands left to right."""
    prev, cur = None, None
    for s in states:
        if t >= s[0]:
            prev, cur = cur, s
    if cur is None:
        return None
    n = max(len(cur[1]), len(prev[1]) if prev else 0)
    out = []
    for i in range(n):
        ch = cur[1][i] if i < len(cur[1]) else " "
        old = prev[1][i] if prev and i < len(prev[1]) else " "
        land = cur[0] + 0.16 + i * 0.055
        if t < cur[0] + i * 0.03:
            out.append((old, prev[2] if prev else WHITE, 1.0))
        elif t < land and not (ch == " " and old == " "):
            k = int(t * 20)
            out.append((GLYPHS[(k * 7 + i * 11) % len(GLYPHS)], cur[2], (t * 20) % 1))
        else:
            out.append((ch, cur[2], 1.0))
    while len(out) > len(cur[1]) and all(c[0] == " " for c in out[-1:]) and t > cur[0] + 0.3 + n * 0.055:
        out.pop()
    return out


def draw_flap(fr, chars, x, y, ch_h, a=1.0):
    cw = int(ch_h * 0.62)
    m = 9
    w = cw * len(chars) + m * 2
    back = np.zeros((ch_h + m * 2, w, 4), np.uint8)
    back[:] = (13, 14, 19, 235)
    blend(fr, back, x, y, a)
    for i, (c, col, k) in enumerate(chars):
        im = cell(c, col, ch_h)
        if k < 1:  # flap falling: squash the top half
            im = im.copy()
            hh = ch_h // 2
            q = max(2, int(hh * (1 - k)))
            top = cv2.resize(im[:hh], (cw, q), interpolation=cv2.INTER_AREA)
            im[:hh] = cell(" ", WHITE, ch_h)[:hh]
            im[hh - q:hh] = top
        blend(fr, im, x + m + i * cw, y + m, a)
    return w


# ---------- project ----------
class Reel:
    def __init__(self, sdir, out):
        self.sdir, self.out = Path(sdir), Path(out)
        self.story = json.loads((self.sdir / "story.json").read_text(encoding="utf-8"))
        self.scenes = self.story["scenes"]
        t = 0.0
        for s in self.scenes:
            words = json.loads((self.out / f"{s['id']}.words.json").read_text(encoding="utf-8"))
            s["t0"] = t
            s["w"] = self.align(s, words)
            s["len"] = s["w"][-1][1] + GAP + (1.5 if s.get("end") else s.get("hold", 0))
            t += s["len"]
            s["chunks"] = self.chunk(s)
        self.total = t
        self.nf = int(t * FPS)
        self.map = None

    @staticmethod
    def align(s, words):
        """Give every caption word the time of the spoken word it matches."""
        toks = s["vo"].split()
        if len(words) == len(toks):
            return [[w["start"], w["end"]] for w in words]
        L = [len(re.sub(r"\W", "", x)) + 1 for x in toks]
        V = [len(re.sub(r"\W", "", w["word"])) + 1 for w in words]
        cv = np.concatenate([[0], np.cumsum(V)]) / sum(V)
        tv = np.array([words[0]["start"]] + [w["end"] for w in words])
        cl = np.concatenate([[0], np.cumsum(L)]) / sum(L)
        ts = np.interp(cl, cv, tv)
        return [[ts[i], ts[i + 1]] for i in range(len(toks))]

    @staticmethod
    def chunk(s):
        cap, vo = s["cap"].split(), s["vo"].split()
        out, cur = [], []
        for i, c in enumerate(cap):
            cur.append(i)
            stop = vo[i][-1] in "।,?!"
            left = 0
            for j in range(i + 1, len(cap)):
                left += 1
                if vo[j][-1] in "।,?!":
                    break
            if stop or (len(cur) >= 3 and left != 1) or len(cur) == 4 or sum(len(cap[k]) + 1 for k in cur) > 22:
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        return out

    def wt(self, s, i):
        return s["w"][min(i, len(s["w"]) - 1)][0]

    # ----- pictures -----
    @lru_cache(None)
    def pic(self, name):
        im = Image.open(self.out / f"{name}.png").convert("RGB")
        a = np.array(im)
        a = cv2.resize(a, (1242, 2208), interpolation=cv2.INTER_LANCZOS4)
        b = cv2.GaussianBlur(a, (0, 0), 1.6)
        return cv2.addWeighted(a, 1.45, b, -0.45, 0)

    @lru_cache(None)
    def dep(self, name):
        d = cv2.imread(str(self.out / f"{name}_depth.png"), 0)
        d = cv2.resize(d, (270, 480), interpolation=cv2.INTER_AREA)
        d = cv2.dilate(d, np.ones((5, 5)))
        d = cv2.GaussianBlur(d, (0, 0), 3).astype(np.float32)
        return (d - d.min()) / max(1, d.max() - d.min())

    def shot(self, s, name, p, t):
        """One frame of a still picture with a moving camera; near things move more than far things."""
        cam = s.get("cam", "push")
        e = 0.35 * p + 0.65 * ease(p)
        z, dx, dy, par = 1.06, 0.0, 0.0, 0.0
        if cam in ("push", "shake"):
            z, par = 1.03 + 0.10 * e, 0.07 * e
        elif cam == "pull":
            z, par = 1.14 - 0.10 * e, 0.07 * (1 - e)
        elif cam in ("left", "right"):
            sg = 1 if cam == "right" else -1
            z, dx, par = 1.08, sg * (e - 0.5) * 60, 0.03 * e
        elif cam == "up":
            z, dy, par = 1.08, (0.5 - e) * 90, 0.03 * e
        if s.get("photo"):  # alvax.in shop photo (desmon 26 Dec: no stretching): no depth warp, only a slow gentle zoom or drift
            z, dx, dy, par = {"pull": (1.05 - 0.04 * e, 0, 0), "left": (1.035, -(e - 0.5) * 24, 0), "right": (1.035, (e - 0.5) * 24, 0),
                              "up": (1.035, 0, (0.5 - e) * 24)}.get(cam, (1.01 + 0.04 * e, 0, 0)) + (0.0,)
        if cam == "shake":
            k = 26 * math.exp(-t * 1.5)
            dx += k * math.sin(t * 61)
            dy += k * math.cos(t * 53)
        im = self.pic(name)
        d = self.dep(s.get("img", s["id"]))
        ih, iw = im.shape[:2]
        gx, gy = np.meshgrid(np.linspace(-0.5, 0.5, 270, dtype=np.float32), np.linspace(-0.5, 0.5, 480, dtype=np.float32))
        zz = z * (1 + par * (d - 0.35))
        side = 1 if s.get("photo") else 1 + 1.3 * (d - 0.35)
        mx = (gx / zz + 0.5) * iw + dx * side
        my = (gy / zz + 0.5) * ih + dy * side
        mx = cv2.resize(mx.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(my.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    # ----- map -----
    def load_map(self):
        if self.map:
            return self.map
        m = json.loads((self.sdir / "map/map.json").read_text())
        lv = {k: (cv2.cvtColor(cv2.imread(str(self.sdir / f"map/{k}.jpg")), cv2.COLOR_BGR2RGB), b)
              for k, b in m["bounds"].items()}
        im, b = lv["district"]
        lv["district"] = (np.clip(im * 1.18, 0, 255).astype(np.uint8), b)
        states = [(n, np.array(p, np.float32)) for n, p in m["states"]]
        self.map = {"lv": lv, "states": states, "district": [np.array(p, np.float32) for _, p in m["district"]]}
        return self.map

    def sat(self, name, cx, cy, width):
        """Satellite or map picture framed on (cx, cy), 'width' metres across."""
        key = f"_sat_{name}"
        if not hasattr(self, key):
            im = cv2.cvtColor(cv2.imread(str(self.sdir / f"map/{name}.jpg")), cv2.COLOR_BGR2RGB)
            k = 3
            im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
            bl = cv2.GaussianBlur(im, (0, 0), 3.2)
            im = cv2.addWeighted(im, 1.9, bl, -0.9, 6)
            b = self.load_map()["lv"]["place"][1]
            setattr(self, key, (im, b))
        return self.frame_map(*getattr(self, key), cx, cy, width)

    @staticmethod
    def frame_map(im, b, cx, cy, width):
        h, w = im.shape[:2]
        k = (b[2] - b[0]) / w
        s = width / W / k
        x0 = (cx - width / 2 - b[0]) / k
        y0 = (b[3] - cy - width / 2 * H / W) / k
        M = np.array([[s, 0, x0], [0, s, y0]], np.float32)
        if s > 1.5:
            q = 1 / s
            sm = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)
            M = np.array([[1, 0, x0 * q], [0, 1, y0 * q]], np.float32)
            im = sm
        return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)

    def map_frame(self, s, t):
        m, cfg = self.load_map(), self.story["map"]
        R = 6378137.0
        pin = (R * math.radians(cfg["pin"][0]), R * math.log(math.tan(math.pi / 4 + math.radians(cfg["pin"][1]) / 2)))
        st = max((p for n, p in m["states"] if n == cfg["state"]), key=cv2.contourArea)
        di = max(m["district"], key=len)
        mid = lambda p: ((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2)
        ind = (R * math.radians(81.5), R * math.log(math.tan(math.pi / 4 + math.radians(22.0) / 2)))
        # whole state / district fits the frame; big outlines get a wider view
        fit = lambda p: max(np.ptp(p[:, 0]) / 0.86, np.ptp(p[:, 1]) / 0.60 * W / H)
        vs, vd = max(fit(st), 3.0e5), min(max(fit(di), 6.0e4), 4.0e5)
        views = [(*ind, 3.95e6), (*mid(st), vs), (*mid(di), vd), (*pin, cfg.get("place_width", 7.0e3))]
        times = [self.wt(s, x[3]) for x in cfg["steps"]]
        cx, cy, lw = views[0][0], views[0][1], math.log(views[0][2])
        for k in range(1, 4):
            dur = 0.95 if k < 3 else 1.15
            p = ease((t - times[k] + 0.35) / dur)
            if p > 0:
                a, b = views[k - 1], views[k]
                w = math.exp(math.log(a[2]) * (1 - p) + math.log(b[2]) * p)
                f = (a[2] - w) / (a[2] - b[2])  # keeps the target steady while zooming
                cx, cy, lw = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, math.log(w)
        width = math.exp(lw) * (1 - 0.012 * t)
        pb = m["lv"]["place"][1]
        order = [("india", 1e12), ("state", 1.75 * vs), ("district", 1.17 * vd), ("place", 0.92 * (pb[2] - pb[0]))]
        fr = None
        for name, lim in order:
            a = min(1, max(0, (math.log(lim) - math.log(width)) / 0.35)) if lim < 1e12 else 1
            if a <= 0 or (name == "india" and width < 1.1 * vs) or (name == "state" and width < 0.74 * vd):
                continue
            im = self.sat("place", cx, cy, width) if name == "place" else self.frame_map(*m["lv"][name], cx, cy, width)
            fr = im if fr is None or a >= 1 else cv2.addWeighted(fr, 1 - a, im, a, 0)
        sc = W / width

        def scr(p):
            q = np.empty_like(p)
            q[:, 0] = (p[:, 0] - cx) * sc + W / 2
            q[:, 1] = H / 2 - (p[:, 1] - cy) * sc
            return np.clip(q * 8, -3e6, 3e6).astype(np.int32)
        dim = 0.0
        if width > max(0.36 * vs, 1.3 * vd):
            ov, mask = fr.copy(), np.zeros((H, W), np.uint8)
            sel = ease((t - times[1] + 0.3) / 0.5)
            pal = [(222, 184, 70), (112, 176, 110), (205, 110, 110), (104, 160, 196), (164, 124, 190), (222, 150, 84)]
            for i, (n, p) in enumerate(m["states"]):
                q = scr(p)
                hit = n == cfg["state"]
                cv2.fillPoly(ov, [q], pal[sum(map(ord, n)) % 6] if not hit else (255, 190, 90), cv2.LINE_AA, 3)
                if hit:
                    cv2.fillPoly(mask, [q], 255, cv2.LINE_AA, 3)
            k = 0.42 * (1 - 0.75 * sel)
            fr = cv2.addWeighted(fr, 1 - k, ov, k, 0)
            if sel > 0:  # darken everything except the state
                dark = (fr * 0.42).astype(np.uint8)
                mm = mask[..., None].astype(np.uint16)
                lit = ((fr * mm + dark * (255 - mm)) // 255).astype(np.uint8)
                fr = cv2.addWeighted(fr, 1 - sel, lit, sel, 0)
            for n, p in m["states"]:
                cv2.polylines(fr, [scr(p)], True, (245, 245, 235), 1 if n != cfg["state"] else 1 + int(4 * sel), cv2.LINE_AA, 3)
        if width < 1.45 * vs and width > 0.09 * vd:
            a = ease((t - times[2] + 0.6) / 0.4)
            if a > 0:
                ov = fr.copy()
                for p in m["district"]:
                    cv2.polylines(ov, [scr(p)], True, (150, 30, 30), 11, cv2.LINE_AA, 3)
                    cv2.polylines(ov, [scr(p)], True, (255, 96, 86), 5, cv2.LINE_AA, 3)
                fr = cv2.addWeighted(fr, 1 - a, ov, a, 0)
        a = ease((t - times[2] - 0.35) / 0.25)
        if a > 0 and width > 1.7 * views[3][2]:
            x, y = int((pin[0] - cx) * sc + W / 2), int(H / 2 - (pin[1] - cy) * sc)
            y0 = y - int((1 - a) * 160)
            cv2.ellipse(fr, (x, y), (26, 9), 0, 0, 360, (20, 20, 20), -1, cv2.LINE_AA)
            cv2.fillPoly(fr, [np.array([[x - 32, y0 - 72], [x + 32, y0 - 72], [x, y0]], np.int32)], (226, 42, 48), cv2.LINE_AA)
            cv2.circle(fr, (x, y0 - 84), 36, (226, 42, 48), -1, cv2.LINE_AA)
            cv2.circle(fr, (x, y0 - 84), 14, WHITE, -1, cv2.LINE_AA)
        return np.ascontiguousarray(fr)

    def flap_plan(self, s):
        """Split-flap states with their start times: [(t, text, colour)]"""
        if s["id"] == "map":
            return [(max(0.05, self.wt(s, x[3]) - 0.1), x[1], WHITE) for x in self.story["map"]["steps"]]
        ti = s.get("title", {})
        if "flap" not in ti:
            return []
        t0 = self.wt(s, ti["at"]) - 0.05 if ti.get("at") else 0.12
        out = [(t0, ti["flap"][0], WHITE)]
        for tx, col, w in ti["flap"][1:]:
            out.append((self.wt(s, w) - 0.05, tx, COLS[col]))
        return out

    # ----- overlays -----
    def title(self, fr, s, t):
        ti = s.get("title", {})
        plan = self.flap_plan(s)
        if s["id"] == "map":
            steps = self.story["map"]["steps"]
            k = max([i for i, x in enumerate(plan) if t >= x[0]], default=0)
            ti = {"kicker": steps[k][2]}
        if not ti:
            return
        t0 = plan[0][0] if plan else (self.wt(s, ti["at"]) if ti.get("at") else 0.1)
        a = ease((t - t0 + 0.05) / 0.2)
        if a <= 0:
            return
        kick, x, y = ti["kicker"], 64, 196
        n = len(kick) if s["id"] == "map" else int(max(0, t - t0) * 32)
        ctr = ti.get("center")
        kf = font(KICK, 38)
        kw = sum(kf.getlength(c) + 5 for c in kick)
        if ctr:
            x = int((W - kw - 26) / 2)
        cv2.circle(fr, (x + 7, y + 26), 7, RED, -1, cv2.LINE_AA)
        if n > 0:
            blend(fr, cached_text(kick[:n], KICK, 38, WHITE, 5), x + 2, y - 24)
        y += 62
        if plan:
            chars = flap_state(plan, t)
            if chars:
                big = 168 if ti.get("big") else 118
                longest = max(len(p[1]) for p in plan)
                suf = ti.get("suffix")
                big = min(big, int((W - 128 - 18 - (150 if suf else 0)) / longest / 0.62))
                fx = int((W - int(big * 0.62) * len(chars) - 18) / 2) if ctr else 58
                w = draw_flap(fr, chars, fx, y, big, a)
                if suf and t > plan[0][0] + 0.3:
                    f = int(big * 0.92)
                    asc, desc = font(HEAD, f).getmetrics()
                    blend(fr, cached_text(suf, HEAD, f, WHITE, 0), fx + w - 4, y + 9 + (big - asc - desc) // 2 - 24)
                y += big + 40
        elif "text" in ti:
            f = 112
            while font(HEAD, f).getlength(ti["text"]) > W - 130:
                f -= 4
            im = cached_text(ti["text"], HEAD, f, WHITE, 0)
            blend(fr, im, 40, y - 40 + int((1 - a) * 30), a)
            y += f + 6
            w = int(font(HEAD, f).getlength(ti["text"]) * ease((t - t0 - 0.15) / 0.6))
            if w > 4:
                cv2.rectangle(fr, (64, y), (64 + w, y + 5), RED, -1)
        if ti.get("sub") and t > t0 + 0.9:
            im = cached_text(ti["sub"], KICK, 46, WHITE, 6)
            blend(fr, im, (W - im.shape[1]) // 2, y - 14, ease((t - t0 - 0.9) / 0.3))

    def caption(self, fr, s, t):
        for k, ch in enumerate(s["chunks"]):
            a, b = s["w"][ch[0]][0], s["w"][ch[-1]][1]
            nxt = s["w"][s["chunks"][k + 1][0]][0] if k + 1 < len(s["chunks"]) else b + 0.25
            if a - 0.06 <= t < max(b, nxt - 0.06):
                act = max([i for i in ch if s["w"][i][0] - 0.03 <= t], default=ch[0])
                cap = s["cap"].split()
                im = cached_caption(tuple(cap[i] for i in ch), act - ch[0])
                e = ease((t - a + 0.06) / 0.12)
                blend(fr, im, (W - im.shape[1]) // 2, 1392 + int((1 - e) * 14), e)

    def fx(self, fr, s, t):
        L = s["len"]
        for name in s.get("fx", []):
            if name in ("embers", "motes"):
                rng = np.random.default_rng(7)
                n = 60
                P = rng.random((n, 5))
                lay = np.zeros((H // 2, W // 2, 3), np.uint8)
                col = (255, 150, 60) if name == "embers" else (255, 190, 220)
                sp = 330 if name == "embers" else 60
                for px, py, v, r, ph in P:
                    x = (px * W + 60 * math.sin(t * (1 + v) + ph * 6)) / 2
                    y = ((py * H - t * sp * (0.5 + v)) % H) / 2
                    br = 0.5 + 0.5 * math.sin(t * 5 * (0.5 + v) + ph * 9)
                    cv2.circle(lay, (int(x * 8), int(y * 8)), int((1 + 2.2 * r) * 8), tuple(int(c * br) for c in col), -1, cv2.LINE_AA, 3)
                lay = cv2.add(lay, cv2.GaussianBlur(lay, (0, 0), 5))
                cv2.add(fr, cv2.resize(lay, (W, H)), dst=fr)
            elif name == "flash":
                a = math.exp(-t * 5)
                if a > 0.02:
                    cv2.addWeighted(fr, 1 - a, np.full_like(fr, 255), a, 0, dst=fr)
            elif name == "rain":
                rng = np.random.default_rng(int(t * FPS))
                lay = np.zeros((H, W, 3), np.uint8)
                for px, py, v in rng.random((130, 3)):
                    x, y, l = int(px * (W + 100)), int(py * H), int(50 + 90 * v)
                    c = int(60 + 70 * v)
                    cv2.line(lay, (x, y), (x - l // 7, y + l), (c, c, c), 1 + int(v > 0.75), cv2.LINE_AA)
                cv2.add(fr, lay, dst=fr)
            elif name == "measure":
                p = ease((t - self.wt(s, 3)) / 0.7)
                if p > 0:
                    y, x0, x1 = 1010, 90, W - 90
                    m = (x0 + x1) // 2
                    a, b = int(m - (m - x0) * p), int(m + (x1 - m) * p)
                    cv2.line(fr, (a, y), (b, y), (0, 0, 0), 11, cv2.LINE_AA)
                    cv2.line(fr, (a, y), (b, y), WHITE, 5, cv2.LINE_AA)
                    for q in (a, b):
                        cv2.line(fr, (q, y - 30), (q, y + 30), WHITE, 6, cv2.LINE_AA)
            elif name == "target":
                p = ease((t - self.wt(s, 1)) / 0.4)
                if p > 0:
                    x0, y0, x1, y1 = s.get("box", [300, 620, 800, 1240])
                    g = int((1 - p) * 90)
                    for x, y, sx, sy in ((x0 - g, y0 - g, 1, 1), (x1 + g, y0 - g, -1, 1), (x0 - g, y1 + g, 1, -1), (x1 + g, y1 + g, -1, -1)):
                        cv2.line(fr, (x, y), (x + 60 * sx, y), RED, 7, cv2.LINE_AA)
                        cv2.line(fr, (x, y), (x, y + 60 * sy), RED, 7, cv2.LINE_AA)
        if "bars" in s:
            y = 470
            for lab, a, b, w in s["bars"]:
                tw = self.wt(s, w)
                ap = ease((t - 0.35) / 0.3)
                if ap > 0:
                    v = a + (b - a) * ease((t - tw) / 0.8)
                    v += 0.0
                    x0, x1 = 330, W - 90
                    fr[y:y + 34, x0:x1] = (fr[y:y + 34, x0:x1] * 0.35).astype(np.uint8)
                    col = {"WATER": (90, 170, 255), "SALT": (240, 240, 240)}.get(lab, (255, 105, 160))
                    cv2.rectangle(fr, (x0, y), (int(x0 + (x1 - x0) * v * ap), y + 34), col, -1)
                    blend(fr, cached_text(lab, HEAD, 52, WHITE, 1), 40, y - 40, ap)
                    if t > tw:
                        up, q = b > a, ease((t - tw) / 0.25)
                        cx, cy = x1 + 38, y + 17
                        d = int(18 * q)
                        pts = [[cx - d, cy + (d if up else -d) // 1], [cx + d, cy + (d if up else -d) // 1], [cx, cy - d if up else cy + d]]
                        cv2.fillPoly(fr, [np.array(pts, np.int32)], (96, 226, 130) if up else RED, cv2.LINE_AA)
                y += 84
        if "inset" in s:
            nm, w, lab = s["inset"]
            p = ease((t - self.wt(s, w)) / 0.35)
            if p > 0:
                im = inset_card(self, nm, lab)
                blend(fr, im, (W - im.shape[1]) // 2, 560 + int((1 - p) * 220), p)

    # ----- one frame of one scene -----
    def scene(self, i, t):
        s = self.scenes[i]
        p = t / (s["len"] + 0.35)
        if s["id"] == "map":
            fr = self.map_frame(s, t)
        elif "shots" in s:
            pin = self.story["map"]["pin"]
            R = 6378137.0
            cx, cy = R * math.radians(pin[0]), R * math.log(math.tan(math.pi / 4 + math.radians(pin[1]) / 2))
            wd = s.get("width", 4300) * (1 - 0.21 * (0.4 * p + 0.6 * ease(p)))
            fr = self.sat(s["shots"][0][0], cx, cy, wd)
            for nm, w in s["shots"][1:]:
                a = ease((t - self.wt(s, w) + 0.1) / 0.45)
                if a > 0:
                    nx = self.sat(nm, cx, cy, wd)
                    yy = int(H * a)
                    if a < 1:  # scanner line wipes the new picture in
                        fr = fr.copy()
                        fr[:yy] = nx[:yy]
                        cv2.line(fr, (0, yy), (W, yy), (255, 255, 255), 5)
                    else:
                        fr = nx
        else:
            fr = self.shot(s, s.get("img", s["id"]), p, t)
            if "reveal" in s:
                a = ease((t - self.wt(s, s["reveal"]) + 0.15) / 0.9)
                if a > 0:
                    pk = self.shot(s, s.get("img", s["id"]) + "_edit", p, t)
                    if a >= 1:
                        fr = pk
                    else:
                        m = np.zeros((H // 4, W // 4), np.uint8)
                        cv2.circle(m, (W // 8, H // 8), int(290 * a), 255, -1)
                        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 16), (W, H))[..., None].astype(np.uint16)
                        fr = ((fr * (255 - m) + pk * m) // 255).astype(np.uint8)
        fr = np.ascontiguousarray(fr)
        fr[:] = (fr.astype(np.uint16) * shade() >> 8).astype(np.uint8)
        self.fx(fr, s, t)
        self.title(fr, s, t)
        if s["id"] == "map" or "shots" in s:  # credits the map licences ask for
            for k, ln in enumerate(MAP_CREDIT if s["id"] == "map" else MAP_CREDIT[-1:]):
                im = cached_text(ln, KICK, 26, (235, 235, 235), 1)
                blend(fr, im, (W - im.shape[1]) // 2, 1500 + k * 32, 0.85)
        if s.get("end"):
            a = ease((t - 0.5) / 0.4)
            for k, ln in enumerate(wrap(self.story["disclaimer"], 62)):
                im = cached_text(ln, "Poppins-SemiBold.ttf", 25, (225, 225, 225), 0)
                blend(fr, im, (W - im.shape[1]) // 2, 1535 + k * 36, a * 0.9)
        return fr

    def frame(self, n):
        t = n / FPS
        i = max(k for k, s in enumerate(self.scenes) if s["t0"] <= t + 1e-6)
        s = self.scenes[i]
        lt = t - s["t0"]
        fr = self.scene(i, lt)
        left = (s["t0"] + s["len"] - t) * FPS
        # quick blur-slide between scenes; the crash scene cuts hard on its white flash
        if i + 1 < len(self.scenes) and left <= TR and "flash" not in self.scenes[i + 1].get("fx", []):
            k = 1 - left / TR
            fr = smear(fr, k, i)
        elif i and lt * FPS < TR and "flash" not in s.get("fx", []):
            fr = smear(fr, 1 - lt * FPS / TR, i - 1)
        fr = np.ascontiguousarray(fr)
        self.caption(fr, s, lt)
        hd = cached_text(self.story["handle"], KICK, 32, (255, 255, 255), 3)
        blend(fr, hd, W - hd.shape[1] - 30, 110, 0.6)
        if self.story.get("ai_label") and "prompt" in s and not s.get("end"):  # real incidents: say on the picture itself that it is not footage (the end card says it in its sources line)
            im = cached_text(self.story["ai_label"], KICK, 30, (255, 255, 255), 2)
            blend(fr, im, W - im.shape[1] - 30, 152, 0.85)
        return fr

    # ----- sound -----
    def audio(self):
        SR = sound.SR
        N = int(self.total * SR) + SR // 5
        voice, sfx = np.zeros(N), np.zeros(N)

        def put(buf, x, t, g=1.0):
            i = max(0, int(t * SR))
            m = min(len(x), N - i)
            if m > 0:
                buf[i:i + m] += x[:m] * g
        for i, s in enumerate(self.scenes):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.out / f"{s['id']}.mp3"), "-ac", "1", "-ar", str(SR),
                                  "-f", "f32le", "-"], capture_output=True, check=True).stdout
            put(voice, np.frombuffer(raw, np.float32), s["t0"])
            fx = s.get("fx", [])
            if i:
                put(sfx, sound.whoosh(), s["t0"] - 0.25, 0.30)
            if "flash" in fx:
                put(sfx, sound.boom(), s["t0"], 0.75)
            if "rain" in fx:
                put(sfx, sound.rain(s["len"]), s["t0"], 0.5)
            for t, tx, _ in self.flap_plan(s):
                for k in range(min(len(tx), 9)):
                    put(sfx, sound.clack(), s["t0"] + t + 0.12 + k * 0.055, 0.22)
            if "target" in fx or "inset" in s:
                put(sfx, sound.ping(), s["t0"] + self.wt(s, s["inset"][1] if "inset" in s else 1), 0.35)
        voice /= np.abs(voice).max()
        env = cv2.GaussianBlur(np.abs(voice[::441]).astype(np.float32)[None], (0, 0), 14)[0]
        duck = 1 - 0.55 * np.clip(np.interp(np.arange(N) / 441, np.arange(len(env)), env) * 9, 0, 1)
        mus = sound.music(N / SR + 0.1)[:N] * (0 if os.environ.get("NO_MUSIC") == "yes" else 1)  # NO_MUSIC=yes: voice + effects only, so a trending song can be added in the Instagram app
        mix = (voice * 0.95 + sfx)[:, None] + mus * (0.34 * duck)[:, None]
        mix = np.tanh(mix * 0.9)
        with wave.open(str(self.out / "mix.wav"), "wb") as w:
            w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
            w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())


def wrap(tx, n):
    out, cur = [], ""
    for w in tx.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


@lru_cache(None)
def shade():
    """Soft darkening at the top (titles) and behind the captions."""
    y = np.arange(H, dtype=np.float32)
    g = 1 - 0.60 * np.clip(1 - y / 560, 0, 1) - 0.30 * np.exp(-((y - 1445) / 120) ** 2)
    return (np.clip(g, 0, 1) * 256).astype(np.uint16)[:, None, None]


@lru_cache(None)
def cached_text(tx, f, size, col, spacing):
    return text_img(tx, font(f, size), col, spacing)


@lru_cache(None)
def cached_caption(words, act):
    size = 60
    f = font(CAP, size)
    sp = f.getlength(" ")
    while sum(f.getlength(w) for w in words) + sp * (len(words) - 1) > 940:
        size -= 2
        f = font(CAP, size)
        sp = f.getlength(" ")
    tot = int(sum(f.getlength(w) for w in words) + sp * (len(words) - 1)) + 60
    im = Image.new("RGBA", (tot, 130), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((30, 20), " ".join(words), font=f, fill=(0, 0, 0, 255))
    a = np.array(im)
    a[..., 3] = np.clip(cv2.GaussianBlur(a[..., 3], (0, 0), 7).astype(np.float32) * 2.0, 0, 255)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    x = 30
    for i, w in enumerate(words):
        d.text((x, 20), w, font=f, fill=(ORANGE if i == act else WHITE if i < act else (214, 214, 214)) + (255,))
        x += f.getlength(w) + sp
    return np.array(im)


_cards = {}


def inset_card(reel, nm, lab):
    if nm not in _cards:
        R = 6378137.0
        pin = reel.story["map"]["pin"]
        cx, cy = R * math.radians(pin[0]), R * math.log(math.tan(math.pi / 4 + math.radians(pin[1]) / 2))
        im = reel.sat(nm, cx, cy, reel.story["map"].get("inset_width", 3900))[420:1500]
        im = Image.fromarray(im).resize((620, 620), Image.LANCZOS)
        c = Image.new("RGBA", (660, 740), (250, 250, 247, 255))
        c.paste(im, (20, 20))
        f = font(KICK, 46)
        ImageDraw.Draw(c).text((330, 690), lab, font=f, fill=(25, 25, 30, 255), anchor="mm")
        _cards[nm] = np.array(c.rotate(3, expand=True, resample=Image.BICUBIC))
    return _cards[nm]


def smear(fr, k, i):
    """Motion blur with a slide, used on both sides of a cut."""
    k = max(0.0, min(1.0, k))
    if k < 0.05:
        return fr
    sm = cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    if i % 3 == 2:  # punch-in
        z = 1 + 0.25 * k
        acc = np.zeros(sm.shape, np.float32)
        for q in range(6):
            M = cv2.getRotationMatrix2D((W / 4, H / 4), 0, 1 + (z - 1) * (0.5 + q / 10))
            acc += cv2.warpAffine(sm, M, (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT)
        sm = (acc / 6).astype(np.uint8)
    else:
        n = int(130 * k) | 1
        sm = cv2.blur(sm, (1, n) if i % 3 == 0 else (n, 1), borderType=cv2.BORDER_REFLECT)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)


def part(a):
    sdir, out, k, n0, n1 = a
    r = Reel(sdir, out)
    p = r.out / f"part{k}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-threads", "2", str(p)], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        ff.stdin.write(r.frame(n).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("encode failed")
    return p


def make_cover(r):
    """A proper thumbnail (desmon, 26 Dec 2026): the hook photo, clean, with the title boards inside the 3:4 profile-grid
    crop (y 240-1680), so it reads both full screen and in the grid. story["cover"] = {"photo": scene id, "kicker": str,
    "lines": [[text, colour], ...], "sub": str}."""
    cv = r.story["cover"]
    im = Image.open(r.out / f"{cv.get('photo') or r.scenes[0]['id']}.png").convert("RGB")
    sc = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    fr = np.array(im.crop((x0, y0, x0 + W, y0 + H)))
    y = np.arange(H, dtype=np.float32)
    g = 1 - 0.62 * np.clip(1 - (y - 240) / 520, 0, 1) - 0.55 * np.clip((y - 1360) / 320, 0, 1)
    fr = (fr.astype(np.float32) * np.clip(g, 0.25, 1)[:, None, None]).astype(np.uint8)
    yk = 292
    kick = cv.get("kicker", "")
    if kick:
        kw = sum(font(KICK, 44).getlength(c) + 6 for c in kick)
        kx = int((W - kw - 30) / 2)
        cv2.circle(fr, (kx + 8, yk + 30), 8, RED, -1, cv2.LINE_AA)
        blend(fr, cached_text(kick, KICK, 44, WHITE, 6), kx + 6, yk - 24)
    yb = yk + 80
    for i, (tx, col) in enumerate(cv.get("lines", [])):
        ch = 200 if i == 0 else 128
        ch = min(ch, int((W - 90) / max(1, len(tx)) / 0.62))
        chars = [(c, COLS.get(col, WHITE), 1.0) for c in tx.upper()]
        draw_flap(fr, chars, int((W - int(ch * 0.62) * len(chars) - 18) / 2), yb, ch)
        yb += ch + 34
    sub = cv.get("sub")
    if sub:
        f = font(HEAD, 64)
        tw = int(f.getlength(sub))
        pill = Image.new("RGBA", (tw + 80, 104), (0, 0, 0, 0))
        d = ImageDraw.Draw(pill)
        d.rounded_rectangle((0, 0, tw + 79, 103), 52, fill=RED + (255,))
        d.text(((tw + 80) / 2, 52), sub, font=f, fill=WHITE + (255,), anchor="mm")
        blend(fr, np.array(pill), (W - tw - 80) // 2, 1520)
    hd = cached_text(r.story.get("handle", ""), KICK, 34, WHITE, 3)
    blend(fr, hd, min(W - 250, W - hd.shape[1] - 40), 1640)
    Image.fromarray(fr).save(r.out / "cover.jpg", quality=93)


def main():
    sdir, out = sys.argv[1], sys.argv[2]
    r = Reel(sdir, out)
    if len(sys.argv) > 3:
        for x in sys.argv[4:]:
            Image.fromarray(r.frame(int(float(x) * FPS))).save(r.out / f"still_{float(x):05.1f}.jpg", quality=90)
        return
    for s in r.scenes:
        print(f"{s['t0']:6.2f}  {s['len']:5.2f}  {s['id']}")
    r.audio()
    n = os.cpu_count() or 2
    step = math.ceil(r.nf / (n * 3))
    jobs = [(sdir, out, k, a, min(r.nf, a + step)) for k, a in enumerate(range(0, r.nf, step))]
    with Pool(n) as p:
        parts = p.map(part, jobs, chunksize=1)
    (r.out / "parts.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", str(r.out / "parts.txt"), "-i", str(r.out / "mix.wav"),
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(r.out / "reel.mp4")], check=True)
    for p in parts:
        p.unlink()
    h = r.scenes[0]
    if r.story.get("cover"):
        make_cover(r)
    else:
        Image.fromarray(r.frame(int((h["t0"] + h["len"] - 0.4) * FPS))).save(r.out / "cover.jpg", quality=95)
    print(f"done {r.total:.1f}s")


if __name__ == "__main__":
    main()
