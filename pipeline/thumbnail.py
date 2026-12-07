"""Eye-catching vertical thumbnail (1080x1920 JPG) for each Short.

HUGE extra-bold Hindi words sized to fill the width (white, with *starred* words in yellow),
thick black outline, a red "अनकहा भारत" ribbon at the top, the best image of the video made
punchier, a dark fade at the bottom so the words pop, and a yellow bar with the channel name.
Text is drawn with libass (same engine as the captions) so Hindi letters join correctly.

In `thumb_text`, use a new line for line 2 and *stars* around words to make them yellow:
    "1600 साल\\n*जंग नहीं!*"
"""
import re
import subprocess
from pathlib import Path

W, H = 1080, 1920
YELLOW = "{\\c&H0000D5FF&}"
WHITE = "{\\c&H00FFFFFF&}"
HEAVY = ["Mukta ExtraBold", "Noto Sans Devanagari Black", "Noto Sans Devanagari ExtraBold"]


def _ass_text(text):
    text = text.replace("{", "(").replace("}", ")")
    text = re.sub(r"\*(.+?)\*", lambda m: YELLOW + m.group(1) + WHITE, text)
    return text.replace("\n", "\\N")


def _font(cfg):
    """The heaviest Hindi font installed (falls back to the caption font)."""
    try:
        names = subprocess.run(["fc-list", ":", "family", "fullname"], capture_output=True, text=True).stdout
    except Exception:
        names = ""
    for f in [cfg.get("thumb_font")] + HEAVY:
        if f and f in names:
            return f
    return cfg.get("caption_font", "DejaVu Sans")


def make_thumbnail(script, img_path, cfg, out_jpg, workdir):
    raw = (script.get("thumb_text") or script.get("overlay") or script["title"].split("|")[0]).strip()
    lines = [l for l in raw.split("\n") if l.strip()][:3]
    font = _font(cfg)
    part = script.get("part") if isinstance(script.get("part"), dict) else None
    ribbon = script.get("thumb_ribbon") or (f"सच्ची घटना · भाग {part.get('n', 1)}" if part else cfg.get("thumb_ribbon", "अनकहा इतिहास"))
    brand = cfg.get("channel_name", "")
    # every line sized on its own to fill the width (heavy Devanagari: about 0.4 em per letter)
    sizes = [int(max(140, min(340 if len(lines) < 3 else 240, 1000 / (max(len(l.replace("*", "")), 3) * 0.36)))) for l in lines]
    events, y = [], H - 330
    for line, sz in reversed(list(zip(lines, sizes))):
        o, sh = max(12, sz // 12), max(7, sz // 20)
        events.append(f"Dialogue: 1,0:00:00.00,0:00:05.00,Big,,0,0,0,,{{\\an2\\pos({W // 2},{y})\\fs{sz}\\bord{o}\\shad{sh}}}{_ass_text(line)}")
        y -= int(sz * 0.98)

    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,{font},200,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,0,1,14,8,2,30,30,300,1
Style: Ribbon,{font},84,&H00FFFFFF,&H00FFFFFF,&H001010E0,&H001010E0,-1,0,0,0,100,100,0,0,3,26,0,8,60,60,150,1
Style: Brand,{font},64,&H00000000,&H00000000,&H0000D5FF,&H0000D5FF,-1,0,0,0,100,100,0,0,3,22,0,2,60,60,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,Ribbon,,0,0,0,,{_ass_text(ribbon)}
""" + "\n".join(events) + "\n"
    if brand:
        ass += f"Dialogue: 0,0:00:00.00,0:00:05.00,Brand,,0,0,0,,{_ass_text(brand)}\n"
    workdir = Path(workdir)
    (workdir / "thumb.ass").write_text(ass, encoding="utf-8")
    fc = (f"[0:v]scale={int(W * 1.06)}:{int(H * 1.06)}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"eq=contrast=1.18:saturation=1.4:brightness=0.01,unsharp=5:5:0.8,format=rgba[bg];"
          f"color=black:s={W}x{H}:d=1,format=rgba,"
          f"geq=r=0:g=0:b=0:a='255*(0.92*clip((Y-{H}*0.42)/({H}*0.36)\\,0\\,1)+0.45*clip(({H}*0.16-Y)/({H}*0.16)\\,0\\,1))'[shade];"
          f"[bg][shade]overlay=0:0,vignette=PI/5,ass=thumb.ass,drawbox=x=0:y=0:w=iw:h=ih:color=0xFFD500@1:t=14,format=yuvj420p[out]")
    p = subprocess.run(["ffmpeg", "-y", "-i", str(Path(img_path).resolve()), "-filter_complex", fc,
                        "-map", "[out]", "-frames:v", "1", "-q:v", "2", str(Path(out_jpg).resolve())],
                       capture_output=True, text=True, cwd=str(workdir))
    if p.returncode != 0:
        raise RuntimeError("Thumbnail failed:\n" + p.stderr[-1500:])
    return out_jpg
