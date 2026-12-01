"""Turn images + narration into a vertical 1080x1920 Short with word-by-word captions."""
import random
import re
from pathlib import Path

from common import media_duration, run

W, H, FPS = 1080, 1920, 30
GRADE = "eq=contrast=1.08:saturation=0.92:brightness=-0.02,vignette=PI/5"
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]

STYLES = ["zoom_in", "zoom_out", "pan_lr", "pan_rl", "blurfit"]


def _motion(style, n):
    if style == "zoom_in":
        return f"z='1+0.13*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2'"
    if style == "zoom_out":
        return f"z='1.13-0.13*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2'"
    if style == "pan_lr":
        return f"z='1.15':x='(iw-iw/zoom)*on/{n}':y='(ih-ih/zoom)/2'"
    if style == "pan_rl":
        return f"z='1.15':x='(iw-iw/zoom)*(1-on/{n})':y='(ih-ih/zoom)/2'"
    return f"z='1+0.06*on/{n}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2'"


def scene_clip(img, seconds, style, out):
    n = max(1, int(round(seconds * FPS)))
    bw, bh = int(W * 1.5), int(H * 1.5)  # work bigger so zoom is smooth
    zp = f"zoompan={_motion(style, n)}:d={n}:s={W}x{H}:fps={FPS}"
    if style == "blurfit":  # whole painting visible on a blurred backdrop
        fc = (f"[0:v]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},"
              f"boxblur=30:2,eq=brightness=-0.18[bg];"
              f"[0:v]scale={bw - 80}:{bh - 500}:force_original_aspect_ratio=decrease[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2,{zp},{GRADE}[v]")
    else:
        fc = (f"[0:v]scale={bw}:{bh}:force_original_aspect_ratio=increase,"
              f"crop={bw}:{bh},{zp},{GRADE}[v]")
    run(["ffmpeg", "-y", "-i", str(img), "-filter_complex", fc, "-map", "[v]",
         "-frames:v", str(n), *ENC, str(out)])


def _ass_time(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _esc(s):
    return s.replace("{", "(").replace("}", ")").replace("\\", "/")


def _fallback_words(text, start, dur):
    """If the voice gave no word timings, spread words by length."""
    words = text.split()
    total = sum(len(w) + 1 for w in words) or 1
    t, out = start, []
    for w in words:
        d = dur * (len(w) + 1) / total
        out.append({"word": w, "start": t, "end": t + d})
        t += d
    return out


def build_captions(timed_words, overlay, total, path, font="DejaVu Sans"):
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,70,70,600,1
Style: Top,{font},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,3,18,0,8,80,80,230,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    if overlay:
        lines.append(f"Dialogue: 0,{_ass_time(0)},{_ass_time(total)},Top,,0,0,0,,{_esc(overlay.upper())}")

    # group into chunks of <=3 words, breaking after punctuation
    chunks, cur = [], []
    for w in timed_words:
        cur.append(w)
        if len(cur) == 3 or re.search(r"[.,!?;:।]$", w["word"]):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    for ci, chunk in enumerate(chunks):
        chunk_end = chunk[-1]["end"]
        if ci + 1 < len(chunks) and chunks[ci + 1][0]["start"] - chunk_end < 0.4:
            chunk_end = chunks[ci + 1][0]["start"]
        for wi, w in enumerate(chunk):
            start = w["start"]
            end = chunk[wi + 1]["start"] if wi + 1 < len(chunk) else chunk_end
            parts = []
            for k, other in enumerate(chunk):
                word = _esc(other["word"].upper())
                parts.append("{\\c&H0033D7FF&}" + word + "{\\c&H00FFFFFF&}" if k == wi else word)
            lines.append(f"Dialogue: 1,{_ass_time(start)},{_ass_time(end)},Cap,,0,0,0,,{' '.join(parts)}")
    Path(path).write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def render(script, scene_audio, images, music, cfg, workdir, final_path):
    """scene_audio: list of (mp3_path, words). images: list of (img_path, credit)."""
    workdir = Path(workdir)
    rnd = random.Random(script["id"])  # same script -> same look, different scripts vary
    styles = STYLES[:]
    rnd.shuffle(styles)

    clip_list, wav_list, timed, t = [], [], [], 0.0
    for i, ((mp3, words), (img, _)) in enumerate(zip(scene_audio, images)):
        speech = media_duration(mp3)
        seconds = speech + 0.25
        wav = workdir / f"a_{i:02d}.wav"
        run(["ffmpeg", "-y", "-i", str(mp3), "-af", f"apad=whole_dur={seconds}",
             "-ar", "44100", "-ac", "2", str(wav)])
        clip = workdir / f"v_{i:02d}.mp4"
        scene_clip(img, seconds, styles[i % len(styles)], clip)
        if not words:
            words = _fallback_words(script["scenes"][i]["text"], 0, speech)
        timed += [{"word": w["word"], "start": w["start"] + t, "end": w["end"] + t} for w in words]
        clip_list.append(clip)
        wav_list.append(wav)
        t += seconds

    (workdir / "v.txt").write_text("".join(f"file '{p.name}'\n" for p in clip_list))
    (workdir / "a.txt").write_text("".join(f"file '{p.name}'\n" for p in wav_list))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(workdir / "v.txt"),
         "-c", "copy", str(workdir / "scenes.mp4")])
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(workdir / "a.txt"),
         "-c", "copy", str(workdir / "narration.wav")])

    build_captions(timed, script.get("overlay", ""), t, workdir / "subs.ass",
                   cfg.get("caption_font", "DejaVu Sans"))

    cmd = ["ffmpeg", "-y", "-i", "scenes.mp4", "-i", "narration.wav"]
    if music is None and cfg.get("auto_music", True):
        from music import make_ambient
        music = make_ambient(t, script["id"], workdir / "pad.mp3")
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(Path(music).resolve())]
        fc = (f"[0:v]ass=subs.ass[v];"
              f"[2:a]loudnorm=I=-20:TP=-2,volume={cfg['music_volume']},afade=t=out:st={max(0, t - 1.5):.2f}:d=1.5[m];"
              f"[1:a][m]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        fc = "[0:v]ass=subs.ass[v];[1:a]anull[a]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{t:.2f}",
            *ENC, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
            str(Path(final_path).resolve())]
    run_in(cmd, workdir)
    return t


def run_in(cmd, cwd):
    import subprocess
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(cwd))
    if p.returncode != 0:
        raise RuntimeError("Final render failed:\n" + p.stderr[-2000:])
