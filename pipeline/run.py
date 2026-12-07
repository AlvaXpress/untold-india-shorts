"""Daily job: take the next script from content/queue, make the Short, upload it.

Usage:
  python pipeline/run.py            # make + upload next script
  python pipeline/run.py --no-upload  # only make the video (for testing)
  python pipeline/run.py --check      # only validate every queued script
"""
import json
import os
import random
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from common import ASSETS, DONE, OUT, QUEUE, load_config, load_script, validate  # noqa: E402


def check_all(cfg):
    bad = 0
    for f in sorted(QUEUE.glob("*.json")):
        problems = validate(load_script(f), cfg)
        print(("❌ " if problems else "✅ ") + f.name + (": " + "; ".join(problems) if problems else ""))
        bad += bool(problems)
    return bad


def make_one(path, cfg, do_upload):
    from images import fetch_images
    from render import render
    from tts import synthesize

    script = load_script(path)
    problems = validate(script, cfg)
    if problems:
        raise SystemExit(f"Refusing to publish {path.name}: {problems}")

    work = OUT / script["id"]
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)

    print(f"🎙  Voice for {script['id']}")
    scene_audio = []
    for i, scene in enumerate(script["scenes"]):
        mp3 = work / f"s_{i:02d}.mp3"
        scene_audio.append((mp3, synthesize(scene["text"].replace("*", ""), cfg, mp3)))

    print("🖼  Licensed images")
    picked = fetch_images(script, cfg, work)

    music_files = sorted((ASSETS / "music").glob("*.mp3"))
    music = random.Random(script["id"]).choice(music_files) if music_files else None

    print("🎬 Rendering")
    final = OUT / f"{script['id']}.mp4"
    seconds = render(script, scene_audio, picked, music, cfg, work, final)
    if seconds > cfg["max_seconds"]:
        raise SystemExit(f"Video is {seconds:.1f}s, over the {cfg['max_seconds']}s limit — shorten the script.")
    credits = [c for _, c in picked]
    print(f"✅ Made {final.name} ({seconds:.1f}s)")

    from thumbnail import make_thumbnail
    thumb = OUT / f"{script['id']}-thumbnail.jpg"
    make_thumbnail(script, _punchiest([p for p, _ in picked], script), cfg, thumb, work)
    print(f"🖼  Thumbnail {thumb.name}")

    from upload import build_description, yt_title
    record = {"id": script["id"], "title": yt_title(script), "seconds": round(seconds, 1),
              "made_at": datetime.now(timezone.utc).isoformat(), "image_credits": credits}

    # Title + description ready to copy-paste into the YouTube app
    (OUT / f"{script['id']}.txt").write_text(
        yt_title(script) + "\n\n" + build_description(script, credits, cfg) + "\n", encoding="utf-8")

    if do_upload:
        if cfg.get("youtube_api_upload"):
            from upload import upload
            record["youtube_id"] = upload(final, script, credits, cfg, thumb)
            print(f"📤 Uploaded: https://youtube.com/shorts/{record['youtube_id']} ({cfg['privacy_status']})")
        else:
            print("📦 Ready to post: video + title/description will be published as a GitHub Release")
        DONE.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), DONE / path.name)
        log = DONE / "published.jsonl"
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    return record


def _punchiest(paths, script):
    """The brightest, most colourful scene picture makes the thumbnail (a script can force one with "thumb_scene")."""
    if isinstance(script.get("thumb_scene"), int) and 0 <= script["thumb_scene"] < len(paths):
        return paths[script["thumb_scene"]]
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return paths[0]
    best, score = paths[0], -1
    for i, p in enumerate(paths[:-1] or paths):  # skip the closing scene
        try:
            im = Image.open(p).convert("HSV").resize((160, 160))
            h, sat, val = ImageStat.Stat(im).mean
            sc = sat * 0.6 + min(val, 190) * 0.8 - (40 if val < 70 else 0) + (25 if i == 0 else 0)
        except Exception:
            continue
        if sc > score:
            best, score = p, sc
    return best


def main():
    cfg = load_config()
    if "--check" in sys.argv:
        sys.exit(1 if check_all(cfg) else 0)
    queue = sorted(QUEUE.glob("*.json"))
    only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
    if only:  # test one chosen script (never with upload)
        queue = [q for q in queue if q.stem == only[0]]
    if not queue:
        print("⚠️  Queue is empty — ask Claude to write the next batch of scripts.")
        return
    do_upload = "--no-upload" not in sys.argv and not only
    if do_upload and cfg.get("youtube_api_upload") and not os.environ.get("YT_REFRESH_TOKEN"):
        print("ℹ️  No YouTube keys saved yet — making the video only (no upload).")
        do_upload = False
    for path in queue[: cfg["max_uploads_per_run"]]:
        make_one(path, cfg, do_upload)


if __name__ == "__main__":
    main()
