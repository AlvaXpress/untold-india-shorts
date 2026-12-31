"""Glow, captions, voice, music and effects -> reel.mp4 (and cover.jpg).  python post.py <story dir> <frames dir> <out dir> [--preview]"""
import math
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features
sys.path[:0] = [str(Path(__file__).parent), sys.argv[1]]
import scene as S

HERE, story, frames, out = Path(__file__).parent, Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
SR, W, H = 44100, 1080, 1920
rng = np.random.default_rng(3)


# ------------------------------------------------------------------ captions
def cap_font(size):
    f = ImageFont.truetype(str(HERE / "fonts/Baloo2.ttf"), size)
    f.set_variation_by_axes([800])
    return f


F = cap_font(82)


def groups():
    """2-4 words at a time, broken at commas."""
    g = []
    for k, _, cap in S.LINES:
        cur, words = [], cap.replace("*", "").split()
        for i, wd in enumerate(words):
            cur.append((wd, S.START[k] + S.w(k, i)))
            size = F.getlength(" ".join(x for x, _ in cur))
            nxt = F.getlength(" ".join([x for x, _ in cur] + words[i + 1:i + 2]))
            if i == len(words) - 1 or wd[-1] in ",.!?" or len(cur) == 4 or nxt > 860 or size > 760:
                g.append([cur, S.START[k] + S.w(k, i, True)])
                cur = []
    for a, b in zip(g, g[1:]):                       # hold until the next one, unless there is a pause
        a[1] = min(a[1] + .45, b[0][0][1])
    return g


G = groups()
_c = {}


def caption(t):
    for ws, e in G:
        if ws[0][1] <= t < e:
            act = max(i for i, x in enumerate(ws) if x[1] <= t)
            k = (ws[0][1], act)
            if k not in _c:
                _c.clear()
                im = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                x = (W - F.getlength(" ".join(q for q, _ in ws))) / 2
                pos = []
                for q, _ in ws:
                    pos.append(x)
                    x += F.getlength(q + " ")
                for (q, _), x in zip(ws, pos):
                    d.text((x + 3, 100 + 7), q, font=F, fill=(0, 0, 0, 150), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0, 150))
                for (q, _), x in zip(ws, pos):
                    d.text((x, 100), q, font=F, fill="black", anchor="lm", stroke_width=9, stroke_fill="black")
                for i, ((q, _), x) in enumerate(zip(ws, pos)):
                    d.text((x, 100), q, font=F, fill="#FFE02E" if i == act else "white", anchor="lm")
                a = np.asarray(im).astype(np.float32)
                _c[k] = (a[..., :3], a[..., 3:] / 255)
            return _c[k]
    return None


CAP_Y = 1330


def finish(im, t=None):
    """Soft glow around green and very bright parts, a touch of contrast, then the caption."""
    s = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    r, g, b = s[..., 0], s[..., 1], s[..., 2]
    green = np.clip((g - np.maximum(r, b) * 1.25 - 70) / 70, 0, 1)[..., None] * s
    hot = np.clip((s.min(2) - 246) / 9, 0, 1)[..., None] * s * .22
    fire = np.clip((r - b - 150) / 60, 0, 1)[..., None] * np.clip((g - 170) / 40, 0, 1)[..., None] * np.clip((r - 250) / 5, 0, 1)[..., None] * s * .25
    gl = cv2.GaussianBlur(green, (0, 0), 7) * .75 + cv2.GaussianBlur(green, (0, 0), 20) * .55 + cv2.GaussianBlur(hot + fire, (0, 0), 10)
    gl = np.clip(cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR), 0, 255).astype(np.uint8)
    im = 255 - cv2.multiply(255 - im, 255 - gl, scale=1 / 255)
    c = caption(t) if t is not None else None
    if c is not None:
        rgb, a = c
        y = CAP_Y - 100
        im[y:y + 190] = (im[y:y + 190] * (1 - a) + rgb * a).astype(np.uint8)
    return im


# ------------------------------------------------------------------ sound, all synthesised here
def lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def tt(d):
    return np.arange(int(SR * d)) / SR


def sfx(name, d=None):
    if name == "whoosh":
        t = tt(.55); x = rng.normal(size=len(t)); return (lp(x, 8) - lp(x, 70)) * np.sin(np.pi * t / .55) ** 2 * 1.1
    if name == "wind":
        t = tt(max(d, .3)); x = rng.normal(size=len(t)); x = (lp(x, 24) - lp(x, 220)) * (1 + .4 * np.sin(t * 9) * np.sin(t * 5.3))
        e = np.clip(np.minimum(t / .25, (t[-1] - t) / .12), 0, 1); return x * e * (.6 + .7 * t / t[-1]) * 1.3
    if name == "snap":
        t = tt(.9); f = 210 + 500 * np.exp(-t * 26)
        x = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR + m) * np.exp(-t * (7 + 3 * m)) / m for m in (1, 2.76, 5.4, 8.9))
        return x * .55 + rng.normal(size=len(t)) * np.exp(-t * 70) * 1.1
    if name == "boing":
        t = tt(.55); f = 180 + 330 * t / .55 + 40 * np.sin(2 * np.pi * 17 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * .6
    if name == "pop":
        t = tt(.14); f = 420 + 900 * np.exp(-((t - .03) / .03) ** 2) ; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * .7
    if name == "ding":
        t = tt(1.0); return (np.sin(2 * np.pi * 1568 * t) + .5 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 6) * .4
    if name == "bell":
        t = tt(1.7); x = np.zeros(len(t))
        for f, s in ((988, 0), (784, .28)):
            u = np.clip(t - s, 0, None); x += (t >= s) * (np.sin(2 * np.pi * f * u) + .35 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 6)) * np.exp(-u * 3.4)
        return x * .42
    if name == "shine":
        t = tt(1.1); x = np.zeros(len(t))
        for i, f in enumerate((1047, 1319, 1568, 2093)):
            s = i * .06; u = np.clip(t - s, 0, None); x += (t >= s) * np.sin(2 * np.pi * f * u) * np.exp(-u * 5)
        return x * .22
    if name == "clunk":
        t = tt(.4); return np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t * 40)) / SR) * np.exp(-t * 13) + lp(rng.normal(size=len(t)), 5) * np.exp(-t * 60) * .8
    if name == "crash":
        t = tt(2.0); x = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 9)) / SR) * np.exp(-t * 2.6) * 1.4 + lp(rng.normal(size=len(t)), 14) * np.exp(-t * 5) * 3
        return x + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, q in ((311, 5), (523, 7), (847, 9), (1290, 12))) * .22
    if name == "screech":
        t = tt(.8); f = 2300 - 900 * t / .8 + 60 * np.sin(2 * np.pi * 47 * t)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .16 + lp(rng.normal(size=len(t)), 3) * .35
        return lp(x, 4) * np.clip(np.minimum(t / .03, (.8 - t) / .3), 0, 1)
    if name == "drillfx":
        t = tt(d); x = lp(rng.normal(size=len(t)), 6) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 31 * t))) + .35 * np.sign(np.sin(2 * np.pi * 92 * t)) * (1 + .3 * np.sin(2 * np.pi * 7 * t))
        return lp(x, 5) * np.clip(np.minimum(t / .08, (d - t) / .15), 0, 1) * .8
    if name == "sizzle":
        t = tt(d); x = rng.normal(size=len(t)); x = x - lp(x, 4)
        return x * (.5 + .5 * lp(np.abs(rng.normal(size=len(t))), 900) * 1.6) * np.clip(np.minimum(t / .3, (d - t) / .3), 0, 1) * .28
    if name == "zap":
        t = tt(d or .5); x = np.sign(np.sin(2 * np.pi * 100 * t)) * .35 + np.sign(np.sin(2 * np.pi * 237 * t + 3 * np.sin(2 * np.pi * 31 * t))) * .25 + rng.normal(size=len(t)) * .3
        g = lp(np.abs(rng.normal(size=len(t))), 700) * 1.25
        return lp(x, 3) * g ** 3 * np.clip(np.minimum(t / .01, (t[-1] - t) / .05), 0, 1) * .75
    if name == "splash":
        t = tt(1.5); x = rng.normal(size=len(t)); a = lp(x, 5) - lp(x, 90)
        return a * (np.exp(-t * 5) * 1.6 + .5 * np.exp(-t * 1.9) * np.clip(t / .2, 0, 1)) * 1.5 + np.sin(2 * np.pi * np.cumsum(60 + 130 * np.exp(-t * 14)) / SR) * np.exp(-t * 9)
    if name == "birds":
        t = tt(1.2); f = 1900 + 500 * np.sin(2 * np.pi * 5 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * 5 * t) > 0) * np.clip((1.2 - t) * 3, 0, 1) * .3
    raise KeyError(name)


def music(total):
    """Cheeky plucked groove, 112 bpm: bass, marimba, shaker and claps."""
    n = int(SR * total); o = np.zeros(n + SR * 2); b = 60 / 112

    def note(at, f, d, g, k=1):
        t = tt(d); i = int(at * SR)
        if i >= n:
            return
        x = (np.sin(2 * np.pi * f * t) + .4 * k * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)) * np.exp(-t * 5 / d) * np.clip(t / .004, 0, 1) * g
        o[i:i + len(x)] += x[:len(o) - i]
    roots = [(110, (440, 523, 659)), (110, (440, 523, 659)), (146.8, (440, 587, 698)), (82.4 * 2, (415, 494, 659))]
    pat = [0, None, 1, 2, None, 1, 2, None, 0, 2, None, 1, None, 2, 1, None]
    for bar in range(int(total / (4 * b)) + 1):
        r, ch = roots[bar % 4]
        for q, m in ((0, 1), (.75, 1), (1.5, 1.5), (2, 1), (2.75, .75), (3.5, 1.335)):
            note((bar * 4 + q) * b, r * m / 1, .32, .30, .3)
        for i, p in enumerate(pat):
            if p is not None:
                note((bar * 4 + i / 4) * b, ch[p], .28, .11)
        for i in range(8):
            t = tt(.05); x = rng.normal(size=len(t)); x = (x - lp(x, 5)) * np.exp(-t * 90) * (.10 if i % 2 else .05)
            j = int((bar * 4 + i / 2) * b * SR)
            if j < n:
                o[j:j + len(x)] += x
        for q in (1, 3):
            t = tt(.13); x = rng.normal(size=len(t)); x = (lp(x, 3) - lp(x, 20)) * np.exp(-t * 34) * .30
            j = int((bar * 4 + q) * b * SR)
            if j < n:
                o[j:j + len(x)] += x
    return o[:n]


def audio(path):
    total = S.TOTAL
    n = int(SR * total)
    voice, fx = np.zeros(n + SR * 3), np.zeros(n + SR * 3)
    for k, *_ in S.LINES:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(story / f"voice/{k}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32)
        i = int(S.START[k] * SR)
        voice[i:i + len(x)] += x
    voice /= np.abs(voice).max()
    for ev in S.events():
        x = sfx(ev[1], ev[3] if len(ev) > 3 else None) * ev[2]
        i = int(max(ev[0], 0) * SR)
        fx[i:i + len(x)] += x[:len(fx) - i]
    m = music(total + 3)[:len(voice)]
    m = np.pad(m, (0, len(voice) - len(m)))
    env = lp(np.abs(voice), 6000)
    duck = 1 - .45 * np.clip(env / .08, 0, 1)
    x = (voice * .95 + fx * .30 * (.6 + .4 * duck) + m * .42 * duck)[:n]
    f = int(.5 * SR)
    x[-f:] *= np.linspace(1, 0, f)
    x = np.tanh(x * 1.05) * .92
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ac", "2", "-ar", "44100", str(path)], input=x.astype(np.float32).tobytes(), check=True)


def load(p):
    im = cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB)
    return im if im.shape[:2] == (H, W) else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)


def cover(src):
    im = Image.fromarray(finish(load(src)))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(str(HERE / "fonts/LilitaOne-Regular.ttf"), 168)
    for tx, y, col, f in S.COVER(f1, lambda s: ImageFont.truetype(str(HERE / "fonts/LilitaOne-Regular.ttf"), s)):
        d.text((W / 2 + 6, y + 10), tx, font=f, fill="black", anchor="mm", stroke_width=20, stroke_fill="black")
        d.text((W / 2, y), tx, font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill="black")
    im.save(out / "cover.jpg", quality=93)


if __name__ == "__main__":
    if "--audio" in sys.argv:
        audio(out / "audio.wav"); raise SystemExit
    if (frames / "cover.png").exists():
        cover(frames / "cover.png")
    if "--stills" in sys.argv:                       # quick check: finished stills of whatever frames exist
        for p in sorted(frames.glob("0*.png")):
            Image.fromarray(finish(load(p), int(p.stem) / S.FPS)).save(out / f"{p.stem}.png", compress_level=1)
        raise SystemExit
    audio(out / "audio.wav")
    n = round(S.TOTAL * S.FPS)
    miss = [i for i in range(n) if not (frames / f"{i:05d}.png").exists()]
    if miss:
        raise SystemExit(f"{len(miss)} frames missing, first {miss[:5]}")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(S.FPS), "-i", "-", "-i", str(out / "audio.wav"),
                           "-vf", "unsharp=5:5:0.35", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out / "reel.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(finish(load(frames / f"{i:05d}.png"), i / S.FPS).tobytes())
    ff.stdin.close()
    assert ff.wait() == 0
    print("done", n, "frames")
