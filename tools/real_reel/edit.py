"""Joins the moving clips (or, where a clip is missing, the product photo itself) into one reel.

  python tools/real_reel/edit.py content/alvaxreal/<id>/reel.json <folder with clips> <out folder>
reel.json: {"fps": 30, "end": [line, line], "title": [line, line] on the cover, "cover": shot number,
            "shots": [{"photo", "clip" (optional), "from", "dur", "zoom": [a, b], "at": [x, y],
            "sway" and "keep": see sway_field}]}
Writes reel.mp4 (1080x1920, stereo 44.1 kHz) and cover.jpg. The music is synthesised here, so there is no copyright.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, SR = 1080, 1920, 44100
HERE = Path(__file__).parent
FLASH = 5  # frames of soft white on each side of a cut


def fill(im):
    """Cover the 9:16 frame without stretching."""
    h, w = im.shape[:2]
    s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    return im[y:y + H, x:x + W]


def sharpen(im):
    return cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -0.35, 0)


def clip_frames(path, start, dur, fps):
    """Clip at its natural speed, brought to the reel's frame rate."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(path), "-t", str(dur + 0.2), "-vf",
                          f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def zoomed(im, z, at):
    """Sub-pixel zoom, so slow moves stay smooth."""
    x, y = (W - W / z) * at[0], (H - H / z) * at[1]
    return cv2.warpAffine(im, np.float32([[z, 0, -x * z], [0, z, -y * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def sway_field(spots, keep):
    """Soft spots of the photo (hanging fabric, leaves) that move a few pixels; everything in keep (face, hands) stays untouched.
    spots: [centre x, centre y, radius x, radius y, pixels, seconds per swing], keep: [centre x, centre y, radius x, radius y], all as fractions."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    def bump(cx, cy, rx, ry):
        return np.clip(1 - ((xx / W - cx) / rx) ** 2 - ((yy / H - cy) / ry) ** 2, 0, 1) ** 1.5

    hold = np.ones((H, W), np.float32)
    for k in keep:
        hold *= 1 - np.clip(bump(*k) * 4, 0, 1)
    return xx, yy, [(bump(*p[:4]) * hold * p[4], p[5], p[0] * 9, (yy / H - p[1]) / p[3]) for p in spots]


def swayed(im, field, t):
    xx, yy, spots = field
    dx = np.zeros((H, W), np.float32)
    for amount, period, phase, along in spots:  # a slow wave that travels down the cloth
        dx += amount * np.sin(2 * np.pi * t / period + phase - 1.6 * along, dtype=np.float32)
    return cv2.remap(im, xx + dx, yy + dx * .15, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def text_layer(lines):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    font = str(next((HERE / "assets").glob("*.ttf")))
    y = 1330
    for n, line in enumerate(lines):
        f = ImageFont.truetype(font, 92 if n == 0 else 58)
        d.text((W / 2, y), line, font=f, anchor="mm", fill="white")
        y += 105
    shade = Image.new("RGBA", (W, H))
    shade.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda a: min(255, a * 2)))
    return Image.alpha_composite(shade, im)


def lay(frame, layer, a=1.0):
    al = layer[..., 3:].astype(np.float32) / 255 * a
    return (frame * (1 - al) + layer[..., :3] * al).astype(np.uint8)


def music(total, cuts):
    rng, beat = np.random.default_rng(3), 60 / 112
    n = int(SR * total)
    out = np.zeros((n + 3 * SR, 2))

    def add(t, x, g, pan=0.0):
        i = int(t * SR)
        x = x[:len(out) - i]
        out[i:i + len(x), 0] += x * g * (1 - pan)
        out[i:i + len(x), 1] += x * g * (1 + pan)

    def tone(f, d, decay, parts):
        t = np.arange(int(SR * d)) / SR
        return sum(a * np.sin(2 * np.pi * f * k * t) for k, a in parts) * np.exp(-t * decay) * np.minimum(1, t * 200)

    t = np.arange(int(SR * .3)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-t * 32)) / SR) * np.exp(-t * 11)
    clap = rng.normal(size=len(t)) * np.exp(-t * 24)
    clap = clap - np.convolve(clap, np.ones(12) / 12, "same")
    hat = np.diff(rng.normal(size=len(t) + 1)) * np.exp(-t * 80)
    chords = [(146.83, (293.66, 369.99, 440, 554.37)), (123.47, (293.66, 369.99, 493.88, 587.33)),
              (98.0, (293.66, 392, 493.88, 587.33)), (110.0, (277.18, 329.63, 440, 659.26))]
    for b in range(int(total / beat) + 1):
        root, ch = chords[b // 4 % 4]
        add(b * beat, kick, .5)
        if b % 2:
            add(b * beat, clap, .10)
        for k in (.5, .75):
            add((b + k) * beat, hat, .025, .3)
        add((b + .5) * beat, tone(root, .45, 5, ((1, 1), (2, .4))), .22)
        for k in range(2):  # soft plucked pattern
            add((b + k / 2) * beat, tone(ch[(b * 2 + k) % 4] * 2, .8, 6, ((1, 1), (2, .35), (3, .12))), .09, (-1) ** k * .4)
        if b % 4 == 0:
            for f in ch:
                add(b * beat, tone(f, 4 * beat, 1.1, ((1, 1), (2, .2))), .035)
    for c in cuts:  # light swish on each cut
        m = int(SR * .35)
        x = np.diff(rng.normal(size=m + 1)) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2
        add(max(0, c - .17), x, .05)
    out = out[:n]
    f = int(SR * .7)
    out[-f:] *= np.linspace(1, 0, f)[:, None]
    return out / np.abs(out).max() * .8


def main():
    story, clips, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]), Path(sys.argv[3])
    base, fps = Path(sys.argv[1]).parent, story.get("fps", 30)
    out.mkdir(parents=True, exist_ok=True)
    total = sum(s["dur"] for s in story["shots"])
    cuts = list(np.cumsum([s["dur"] for s in story["shots"]])[:-1])
    pcm = (music(total, cuts) * 32767).astype("<i2")
    with wave.open(str(out / "music.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR), w.writeframes(pcm.tobytes())
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-i", str(out / "music.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", str(out / "reel.mp4")], stdin=subprocess.PIPE)
    badge = Image.open(HERE / "assets/alvax-logo-badge.png").convert("RGBA").resize((150, 150), Image.LANCZOS)
    logo = Image.new("RGBA", (W, H))
    logo.paste(badge, (56, 230))
    logo = cv2.cvtColor(np.array(logo), cv2.COLOR_RGBA2BGRA)
    title = cv2.cvtColor(np.array(text_layer(story["title"])), cv2.COLOR_RGBA2BGRA)
    words = cv2.cvtColor(np.array(text_layer(story["end"])), cv2.COLOR_RGBA2BGRA)
    for k, s in enumerate(story["shots"]):
        n = round(s["dur"] * fps)
        path = clips / s["clip"] if s.get("clip") else None
        moving = path is not None and path.exists()
        src = clip_frames(path, s.get("from", 0), s["dur"], fps) if moving else sharpen(fill(cv2.imread(str(base / f"{s['photo']}.jpg"))))
        field = sway_field(s["sway"], s.get("keep", [])) if s.get("sway") and not moving else None
        z0, z1 = s.get("zoom", [1, 1.05])
        for i in range(n):
            e = i / max(1, n - 1)
            still = swayed(src, field, i / fps) if field else src
            f = zoomed(src[min(i, len(src) - 1)] if moving else still, z0 + (z1 - z0) * e, s.get("at", [.5, .5]))
            if k == story.get("cover", 2) and i == n // 2:
                cv2.imwrite(str(out / "cover.jpg"), lay(lay(f, logo), title), [cv2.IMWRITE_JPEG_QUALITY, 95])
            f = lay(f, logo)
            if k == len(story["shots"]) - 1:
                f = lay(f, words, min(1, i / 10))
            edge = min(i if k else 99, n - 1 - i if k < len(story["shots"]) - 1 else 99)
            if edge < FLASH:
                f = cv2.addWeighted(f, 1 - .8 * (1 - edge / FLASH), np.full_like(f, 255), .8 * (1 - edge / FLASH), 0)
            enc.stdin.write(f.tobytes())
        print("shot", s["photo"], "moving" if moving else "photo", n, "frames", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("video could not be written")


if __name__ == "__main__":
    main()
