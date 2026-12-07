"""Turn images + narration into a vertical 1080x1920 Short with word-by-word captions."""
import random
import re
from pathlib import Path

from common import media_duration, run

W, H, FPS = 1080, 1920, 30
GRADE = "eq=contrast=1.12:saturation=1.08:brightness=-0.01,colorbalance=rs=0.05:gs=0.01:bs=-0.05:rm=0.03:bm=-0.03,vignette=PI/4.5"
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


def plain(text):
    """Scene text without the *keyword* stars (what the voice reads)."""
    return text.replace("*", "")


def _norm(w):
    return re.sub(r"[^\wऀ-ॿ]", "", w).lower()


def keyword_flags(text):
    """[(word, is_keyword)] for a scene text where *words in stars* are keywords."""
    out, inside = [], False
    for tok in text.split():
        start = tok.startswith("*") or (inside and False)
        if tok.startswith("*"):
            inside = True
        flag = inside
        if tok.rstrip(".,!?;:।\"'").endswith("*"):
            inside = False
        out.append((tok.replace("*", ""), flag or start))
    return out


def respell(words, cap):
    """Show a different spelling of the spoken line (e.g. Hinglish for Hindi speech): the caption's words
    are spread over the spoken words' timing, keywords from the caption's *stars*."""
    flags = keyword_flags(cap)
    if not flags or not words:
        return words
    if len(flags) == len(words):
        return [{"word": w, "start": x["start"], "end": x["end"], "key": k} for (w, k), x in zip(flags, words)]
    # map by position in the line (letter count): caption fraction -> spoken time
    pts, tot = [(0.0, words[0]["start"])], sum(len(x["word"]) + 1 for x in words)
    acc = 0
    for x in words:
        acc += len(x["word"]) + 1
        pts.append((acc / tot, x["end"]))

    def at(f):
        for (f0, t0), (f1, t1) in zip(pts, pts[1:]):
            if f <= f1:
                return t0 + (t1 - t0) * ((f - f0) / (f1 - f0) if f1 > f0 else 0)
        return pts[-1][1]
    ctot = sum(len(w) + 1 for w, _ in flags)
    out, acc = [], 0
    for w, key in flags:
        s0 = at(acc / ctot)
        acc += len(w) + 1
        out.append({"word": w, "start": s0, "end": at(acc / ctot), "key": key})
    return out


def mark_keywords(words, scene_text, extra=()):
    """Tag each timed word with 'key' using the scene's *stars* (or extra words from the hook/thumbnail)."""
    flags = keyword_flags(scene_text)
    keys = {_norm(w) for w, f in flags if f and _norm(w)}
    extra = {_norm(w) for w in extra if len(_norm(w)) > 2}
    if len(flags) == len(words):  # voice words line up with the script words
        for w, (_, f) in zip(words, flags):
            w["key"] = f
    else:
        for w in words:
            w["key"] = _norm(w["word"]) in keys
    if not keys:  # older scripts: highlight words that also appear in the thumbnail/overlay text
        for w in words:
            w["key"] = _norm(w["word"]) in extra
    return words


def build_captions(timed_words, overlay, total, path, font="DejaVu Sans", extra_events=(), overlay_until=None):
    """Story-style captions: 2-3 words at a time near the bottom, popping in, keywords in yellow."""
    from fx import styles
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,7,4,2,70,70,470,1
Style: Top,{font},60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,3,18,0,8,80,80,330,1
{styles(font)}
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = list(extra_events)
    if overlay:  # the hook line only while scene 1 plays
        end = overlay_until or min(total, 4.0)
        lines.append(f"Dialogue: 0,{_ass_time(0.15)},{_ass_time(end)},Top,,0,0,0,,{{\\fad(200,200)}}{_esc(overlay)}")

    # chunks of 2-3 words, breaking after punctuation
    chunks, cur = [], []
    for w in timed_words:
        cur.append(w)
        if len(cur) == 3 or re.search(r"[.,!?;:।]$", w["word"]):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    for ci, chunk in enumerate(chunks):
        start = chunk[0]["start"]
        end = chunk[-1]["end"]
        if ci + 1 < len(chunks) and chunks[ci + 1][0]["start"] - end < 0.45:
            end = chunks[ci + 1][0]["start"]
        parts = []
        for w in chunk:
            word = _esc(w["word"])
            parts.append("{\\c&H0000D5FF&}" + word + "{\\c&H00FFFFFF&}" if w.get("key") else word)
        pop = "{\\fscx86\\fscy86\\t(0,110,\\fscx100\\fscy100)}"
        lines.append(f"Dialogue: 1,{_ass_time(start)},{_ass_time(end)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    Path(path).write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def whoosh(path, seconds=0.45):
    """A soft swoosh for scene changes, made from filtered noise (no sound files needed)."""
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=d={seconds}:c=pink:a=0.6:r=44100",
         "-af", f"highpass=f=500,lowpass=f=5000,afade=t=in:d={seconds * 0.55:.2f},afade=t=out:st={seconds * 0.55:.2f}:d={seconds * 0.45:.2f},volume=0.35",
         "-ac", "2", str(path)])


def render(script, scene_audio, images, music, cfg, workdir, final_path):
    """scene_audio: list of (mp3_path, words). images: list of (img_path, credit)."""
    workdir = Path(workdir)
    rnd = random.Random(script["id"])  # same script -> same look, different scripts vary
    styles = STYLES[:]
    if script.get("ai"):  # AI pictures are made for the frame: always full screen, never boxed
        styles = [x for x in styles if x != "blurfit"]
    rnd.shuffle(styles)

    from fx import part_events, scene_events
    clip_list, wav_list, timed, t = [], [], [], 0.0
    fx_events, starts = [], []
    for i, ((mp3, words), (img, credit)) in enumerate(zip(scene_audio, images)):
        speech = media_duration(mp3)
        seconds = speech + 0.25
        wav = workdir / f"a_{i:02d}.wav"
        run(["ffmpeg", "-y", "-i", str(mp3), "-af", f"apad=whole_dur={seconds}",
             "-ar", "44100", "-ac", "2", str(wav)])
        clip = workdir / f"v_{i:02d}.mp4"
        style = styles[i % len(styles)]
        if style == "blurfit" and (credit or {}).get("ai"):  # AI pictures always fill the screen
            style = "zoom_in"
        scene_clip(img, seconds, style, clip)
        scene = script["scenes"][i]
        if not words:
            words = _fallback_words(plain(scene["text"]), 0, speech)
        extra = (script.get("thumb_text", "") + " " + script.get("overlay", "")).replace("*", "").split()
        words = mark_keywords([dict(w) for w in words], scene["text"], extra)
        if scene.get("cap"):
            words = respell(words, scene["cap"])
        timed += [{"word": w["word"], "start": w["start"] + t, "end": w["end"] + t, "key": w.get("key")} for w in words]
        fx_events += scene_events(scene.get("fx"), t, t + seconds)
        starts.append(t)
        clip_list.append(clip)
        wav_list.append(wav)
        t += seconds

    (workdir / "v.txt").write_text("".join(f"file '{p.name}'\n" for p in clip_list))
    (workdir / "a.txt").write_text("".join(f"file '{p.name}'\n" for p in wav_list))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(workdir / "v.txt"),
         "-c", "copy", str(workdir / "scenes.mp4")])
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(workdir / "a.txt"),
         "-c", "copy", str(workdir / "narration.wav")])

    fx_events += part_events(script.get("part"), t)
    build_captions(timed, script.get("overlay", ""), t, workdir / "subs.ass",
                   cfg.get("caption_font", "DejaVu Sans"), fx_events,
                   overlay_until=starts[1] if len(starts) > 1 else None)
    # swooshes on every scene change, mixed into the narration
    whoosh(workdir / "sw.wav")
    cuts = [x for x in starts[1:]]
    if cuts:
        ins, fl = ["-i", "narration.wav"], []
        for k, c in enumerate(cuts):
            ins += ["-i", "sw.wav"]
            d = int(max(0, c - 0.25) * 1000)
            fl.append(f"[{k + 1}:a]adelay={d}|{d}[s{k}]")
        mix = "[0:a]" + "".join(f"[s{k}]" for k in range(len(cuts)))
        fl.append(f"{mix}amix=inputs={len(cuts) + 1}:duration=first:normalize=0[o]")
        run_in(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "narration_fx.wav"], workdir)
        (workdir / "narration_fx.wav").replace(workdir / "narration.wav")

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
