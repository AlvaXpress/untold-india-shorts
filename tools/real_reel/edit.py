"""Makes one realistic alvax.in reel (30 seconds or more) from a product's own shop photos. Faces and hands are never changed.

  python tools/real_reel/edit.py content/alvaxreal/<id>/reel.json <out folder>
reel.json: photos (links from the product page), lines (vo = spoken Hindi, cap = Hinglish words on screen, "|" between shots),
shots (line, photo number, crop [x, y, width] as fractions of the photo, zoom from/to, at/to = where the camera looks, hd, sway, keep).
A story with "lyrics" has no voice: our own lyric lines appear word by word on the beat of our own music (track.py), 2 bars a line;
each lyric is {"text": words with "," where the second row starts, "shots": names}, "bpm" sets the speed and the last shot is the end card.
Writes reel.mp4 (1080x1920, stereo 44.1 kHz), cover.jpg and caption.txt. Voice: free edge-tts. Music: synthesised here, no copyright.
"""
import io
import json
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import track

W, H, SR = 1080, 1920, 44100
HERE = Path(__file__).parent
FLASH = 5  # frames of soft white on each side of a cut
GAP = .28  # seconds between spoken lines



def fill(im):
    """Cover the 9:16 frame without stretching."""
    h, w = im.shape[:2]
    s = max(W / w, H / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    return im[y:y + H, x:x + W]


def sharpen(im):
    return cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -0.35, 0)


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


def text_layer(lines, size=0, y=1330):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    font = str(next((HERE / "assets").glob("*.ttf")))
    for n, line in enumerate(lines):
        px = size or (92 if n == 0 else 58)
        f = ImageFont.truetype(font, px)
        while f.getlength(line) > 900:  # keeps clear of the screen edges
            px -= 2
            f = ImageFont.truetype(font, px)
        d.text((W / 2, y), line, font=f, anchor="mm", fill="white")
        y += 105
    shade = Image.new("RGBA", (W, H))
    shade.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda a: min(255, a * 2)))
    return Image.alpha_composite(shade, im)


def lyric_layers(text, size=88, y=1375):
    """One layer per sung word: words so far in white, the word being sung in yellow. Rows are centred for the whole line, so nothing jumps."""
    font = str(next((HERE / "assets").glob("*.ttf")))
    rows = [x.split() for x in text.split(",")]
    while max(ImageFont.truetype(font, size).getlength(" ".join(x)) for x in rows) > 900:
        size -= 2
    f, layers = ImageFont.truetype(font, size), []
    for now in range(sum(map(len, rows))):
        im, n = Image.new("RGBA", (W, H)), 0
        d = ImageDraw.Draw(im)
        for k, row in enumerate(rows):
            x = (W - f.getlength(" ".join(row))) / 2
            for w in row:
                if n <= now:
                    d.text((x, y + k * 112), w, font=f, anchor="lm", fill="#FFD84A" if n == now else "white")
                x += f.getlength(w + " ")
                n += 1
        shade = Image.new("RGBA", (W, H))
        shade.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda a: min(255, a * 2)))
        layers.append(np.array(Image.alpha_composite(shade, im)))
    return layers


def lyric_plan(story):
    """Shots, their start times, word times per line and the whole length, all on the beat."""
    beat, named = 60 / story["bpm"], {s["name"]: s for s in story["shots"]}
    shots, starts, hits = [], [], []
    for n, line in enumerate(story["lyrics"]):
        count = len(line["text"].replace(",", " ").split())
        hits.append([(n * 8 + round(k * 12 / count) / 2) * beat for k in range(count)])  # words spread over 6 beats, on half beats
        for k, name in enumerate(line["shots"]):
            shots.append({**named[name], "line": n + 1})
            starts.append((n * 8 + k * 8 / len(line["shots"])) * beat)
    shots.append({**story["shots"][-1], "line": len(story["lyrics"]) + 1})
    starts.append(len(story["lyrics"]) * 8 * beat)
    return shots, starts, hits, starts[-1] + 2.8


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


def voice(story, out):
    """Speaks each line with the free edge-tts voice; files already there are kept."""
    import asyncio
    import time

    import edge_tts
    for n, line in enumerate(story["lines"], 1):
        f = out / f"line{n}.mp3"
        for k in range(8):
            if f.exists() and f.stat().st_size > 2000:
                break
            try:
                asyncio.run(edge_tts.Communicate(line["vo"], story["voice"], rate=story.get("rate", "+0%")).save(str(f)))
            except Exception as e:
                print("voice retry", n, type(e).__name__, flush=True)
                time.sleep(8 * (k + 1))
        else:
            raise SystemExit("the voice service did not answer")


def spoken(f):
    """Voice line as numbers, without the silence at both ends."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, "<i2") / 32768
    loud = np.where(np.abs(x) > .01)[0]
    return x[max(0, loud[0] - 900):loud[-1] + 3000]


def picture(story, shot, work):
    """The crop of the shop photo for this shot, 1080x1920. Shots marked hd (never a face) use the sharper x4 photo when upscale.py made one."""
    f, big = work / f"photo{shot['photo']}.png", work / f"photo{shot['photo']}_x4.png"
    if not f.exists():
        req = urllib.request.Request(story["photos"][shot["photo"]], headers={"User-Agent": "Mozilla/5.0", "Referer": "https://alvax.in/"})
        Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read())).convert("RGB").save(f, compress_level=1)
    im = cv2.imread(str(big if shot.get("hd") and big.exists() else f))
    h, w = im.shape[:2]
    x, y, cw = round(shot["crop"][0] * w), round(shot["crop"][1] * h), round(shot["crop"][2] * w)
    return sharpen(fill(im[y:min(h, y + round(cw * H / W)), x:x + cw]))


def spoken_plan(story, out):
    """Shots, start times, length and sound of a reel with voice-over."""
    shots, lines = story["shots"], story["lines"]
    voice(story, out)
    said = [spoken(out / f"line{n + 1}.mp3") for n in range(len(lines))]
    talk, starts, t = np.zeros(SR * 180), [], .15
    for n, x in enumerate(said, 1):  # a line's shots share its time equally
        mine = [s for s in shots if s["line"] == n]
        dur = max(len(x) / SR + (GAP if n < len(lines) else 1.6), 1.5 * len(mine))
        talk[int(t * SR):int(t * SR) + len(x)] += x
        caps = [c for c in lines[n - 1]["cap"].split("|")]
        for k, s in enumerate(mine):
            starts.append(t - .15 if starts else 0)
            s["words"] = caps[min(k, len(caps) - 1)]
            s["fresh"] = k == 0 or len(caps) > k  # new words fade in, repeated words just stay
            t += dur / len(mine)
    total = t
    talk = talk[:int(total * SR)]
    talk *= 10 ** (-16 / 20) / np.sqrt(np.mean(talk[np.abs(talk) > .01] ** 2))
    near = np.convolve(np.abs(talk) > .02, np.ones(SR // 4) / (SR // 4), "same")  # music steps back under the voice
    bed = music(total, starts[1:])[:len(talk)]
    mix = np.tanh((bed * (.62 - .40 * np.clip(near * 3, 0, 1))[:len(bed), None] + talk[:len(bed), None]) * 1.05)
    return shots, starts, total, mix


def main():
    story, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    fps, hits, lyrics = 30, [], []
    if story.get("lyrics"):
        shots, starts, hits, total = lyric_plan(story)
        lyrics = [lyric_layers(x["text"]) for x in story["lyrics"]]
        mix = track.make(story["bpm"], len(hits), [h for x in hits for h in x], total - starts[-1])
    else:
        shots, starts, total, mix = spoken_plan(story, out)
    print(f"{total:.1f} s, {len(shots)} shots", flush=True)
    with wave.open(str(out / "sound.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR), w.writeframes((mix * .92 * 32767).astype("<i2").tobytes())
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-i", str(out / "sound.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", str(out / "reel.mp4")], stdin=subprocess.PIPE)
    badge = Image.open(HERE / "assets/alvax-logo-badge.png").convert("RGBA").resize((150, 150), Image.LANCZOS)
    logo = Image.new("RGBA", (W, H))
    logo.paste(badge, (56, 230))
    logo = np.array(logo)
    frames = [round(x * fps) for x in starts] + [round(total * fps)]
    for k, s in enumerate(shots):
        n, last = frames[k + 1] - frames[k], k == len(shots) - 1
        src = cv2.cvtColor(picture(story, s, out), cv2.COLOR_BGR2RGB)
        if s["name"] == story["cover"]:
            Image.fromarray(lay(lay(src, logo), np.array(text_layer(story["title"])))).save(out / "cover.jpg", quality=95)
        field = sway_field(s["sway"], s.get("keep", [])) if s.get("sway") else None
        words = np.array(text_layer(story["end"])) if last else np.array(text_layer([s["words"]], 62, 1440)) if s.get("words") else None
        (z0, z1), at, to = s["zoom"], s["at"], s.get("to", s["at"])
        for i in range(n):
            e = i / max(1, n - 1)
            e = e * e * (3 - 2 * e) * .5 + e * .5  # eases in and out a little, like a hand-held move
            f = zoomed(swayed(src, field, i / fps) if field else src, z0 + (z1 - z0) * e, [at[0] + (to[0] - at[0]) * e, at[1] + (to[1] - at[1]) * e])
            f = lay(f, logo)
            sung = [h for h in hits[s["line"] - 1] if h <= (frames[k] + i) / fps + .02] if hits and not last else []
            if sung:
                f = lay(f, lyrics[s["line"] - 1][len(sung) - 1])
            if words is not None:
                f = lay(f, words, min(1, i / 8) if last or s.get("fresh") else 1)
            # white flash where a new line starts, a plain cut between shots of the same line
            edge = min(i if k and shots[k - 1]["line"] != s["line"] else 99, n - 1 - i if not last and shots[k + 1]["line"] != s["line"] else 99)
            if edge < FLASH:
                f = cv2.addWeighted(f, 1 - .6 * (1 - edge / FLASH), np.full_like(f, 255), .6 * (1 - edge / FLASH), 0)
            enc.stdin.write(f.tobytes())
        print("shot", s["name"], f"{n / fps:.1f} s", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("video could not be written")
    (out / "caption.txt").write_text(story["caption"], encoding="utf-8")


if __name__ == "__main__":
    main()
