"""Eye-catching vertical thumbnail (1080x1920 JPG) for each Short.

Big bold Hindi text with a yellow highlight word, a red "अनकहा इतिहास" ribbon,
and the best image of the video, darkened at the bottom so the text pops.
Text is drawn with libass (same engine as the captions) so Hindi letters join correctly.

In `thumb_text`, use a new line for line 2 and *stars* around words to make them yellow:
    "1600 साल\\n*जंग नहीं!*"
"""
import re
import subprocess
from pathlib import Path

W, H = 1080, 1920
YELLOW = "{\\c&H0033D7FF&}"
WHITE = "{\\c&H00FFFFFF&}"


def _ass_text(text):
    text = text.replace("{", "(").replace("}", ")")
    text = re.sub(r"\*(.+?)\*", lambda m: YELLOW + m.group(1) + WHITE, text)
    return text.replace("\n", "\\N")


def make_thumbnail(script, img_path, cfg, out_jpg, workdir):
    raw = script.get("thumb_text") or script.get("overlay") or script["title"].split("|")[0]
    longest = max(len(line.replace("*", "")) for line in raw.split("\n"))
    size = 172 if longest <= 9 else 140 if longest <= 13 else 112
    font = cfg.get("caption_font", "DejaVu Sans")
    ribbon = cfg.get("thumb_ribbon", "अनकहा इतिहास")

    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,11,6,2,60,60,520,1
Style: Ribbon,{font},64,&H00FFFFFF,&H00FFFFFF,&H001C1CD0,&H001C1CD0,-1,0,0,0,100,100,0,0,3,22,0,8,60,60,190,1
Style: Brand,{font},44,&H00D0D0D0,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,60,60,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,Ribbon,,0,0,0,,{_ass_text(ribbon)}
Dialogue: 1,0:00:00.00,0:00:05.00,Big,,0,0,0,,{_ass_text(raw)}
Dialogue: 0,0:00:00.00,0:00:05.00,Brand,,0,0,0,,{_ass_text(cfg.get('channel_name', ''))}
"""
    workdir = Path(workdir)
    (workdir / "thumb.ass").write_text(ass, encoding="utf-8")
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"eq=contrast=1.12:saturation=1.25:brightness=-0.02,format=rgba[bg];"
          f"color=black:s={W}x{H}:d=1,format=rgba,"
          f"geq=r=0:g=0:b=0:a='255*0.9*clip((Y-{H}*0.38)/({H}*0.42)\\,0\\,1)'[shade];"
          f"[bg][shade]overlay=0:0,vignette=PI/4,ass=thumb.ass,format=yuvj420p[out]")
    p = subprocess.run(["ffmpeg", "-y", "-i", str(Path(img_path).resolve()), "-filter_complex", fc,
                        "-map", "[out]", "-frames:v", "1", "-q:v", "3", str(Path(out_jpg).resolve())],
                       capture_output=True, text=True, cwd=str(workdir))
    if p.returncode != 0:
        raise RuntimeError("Thumbnail failed:\n" + p.stderr[-1500:])
    return out_jpg
