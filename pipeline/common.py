"""Shared helpers: paths, config, script loading and validation."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "content" / "queue"
DONE = ROOT / "content" / "done"
OUT = ROOT / "out"
ASSETS = ROOT / "assets"


def load_config():
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def load_script(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def word_count(script):
    return sum(len(s["text"].split()) for s in script["scenes"])


def validate(script, cfg):
    """Return a list of problems. Empty list = safe to publish."""
    problems = []
    for key in ("id", "title", "hook", "scenes", "sources", "description"):
        if not script.get(key):
            problems.append(f"missing '{key}'")
    if problems:
        return problems

    for key in ("yt_title", "yt_description"):
        if not script.get(key):
            problems.append(f"missing '{key}' (Hinglish, Roman letters)")
        elif re.search(r"[\u0900-\u097F]", script[key]):
            problems.append(f"'{key}' must be Hinglish in Roman letters, not Devanagari")
    if len(script.get("yt_title", "")) > 95:
        problems.append("yt_title longer than 95 characters")
    if len(script["title"]) > 95:
        problems.append("title longer than 95 characters")
    if not (3 <= len(script["scenes"]) <= 10):
        problems.append("need 3-10 scenes")
    for i, s in enumerate(script["scenes"]):
        if not s.get("text") or not s.get("image_queries"):
            problems.append(f"scene {i + 1} needs 'text' and 'image_queries'")

    words = word_count(script)
    if words < cfg["min_words"] or words > cfg["max_words"]:
        problems.append(f"{words} words (allowed {cfg['min_words']}-{cfg['max_words']})")

    if len(script["sources"]) < 2:
        problems.append("need at least 2 sources for fact-checking")

    all_text = " ".join(
        [script["title"], script["hook"], script["description"]]
        + [s["text"] for s in script["scenes"]]
    ).lower()
    for bad in cfg["blocked_words"]:
        if re.search(r"\b" + re.escape(bad.lower()) + r"\b", all_text):
            problems.append(f"blocked sensitive word: '{bad}'")
    from fx import check
    problems += check(script)
    return problems


def run(cmd):
    """Run a command, raise with stderr tail on failure."""
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(map(str, cmd[:6]))}...\n{p.stderr[-2000:]}")
    return p.stdout


def media_duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip())
