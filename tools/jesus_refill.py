"""Keeps content/jesus/queue stocked with Bible story reels, with no Claude needed.

Run by .github/workflows/jesus-daily.yml before each reel is made.
  * If the queue has fewer than TRIGGER_AT stories, writes BATCH new ones with the free
    Gemini API (secret GEMINI_API_KEY) from content/jesus/topics.json, in the same JSON
    format as the hand-written stories. Every story is checked before it is kept.
  * If Gemini is not available (no key, quota, outage) and the queue is EMPTY, it puts the
    oldest already-used story back in the queue, so a reel still goes out every day.
State (which topics/stories were used) is kept in content/jesus/used.json.
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jesus_names import fix_story  # noqa: E402
from hindi_bible import passage, verse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
J = ROOT / "content" / "jesus"
QUEUE, DONE, TOPICS, USED = J / "queue", J / "done", J / "topics.json", J / "used.json"
TRIGGER = int(os.environ.get("TRIGGER_AT", "4"))
BATCH = int(os.environ.get("BATCH", "7"))
JESUS = "a Middle Eastern man with shoulder-length dark brown hair and a short beard, kind eyes, white robe with a red sash"
TAGS = "#Jesus #Yeshu #BibleStory #JesusLovesYou #Faith #Christian #Prayer #Hinglish #ReelsIndia #Amen"
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
KANNADA = re.compile(r"[\u0C80-\u0CFF]")


def load_used():
    if USED.exists():
        return json.loads(USED.read_text(encoding="utf-8"))
    return {"topics": [], "recycled": []}


def save_used(u):
    USED.write_text(json.dumps(u, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def all_ids():
    return sorted(p.stem for d in (QUEUE, DONE) for p in d.glob("*.json"))


def next_num():
    nums = [int(m.group(1)) for i in all_ids() if (m := re.match(r"(\d+)", i))]
    return max([110] + [n for n in nums if n >= 100]) + 1


def in_season(t, today):
    s = t.get("season")
    if not s:
        return True
    a, b = s.split("..")
    md = today.strftime("%m-%d")
    return a <= md <= b if a <= b else (md >= a or md <= b)


def pick_topics(used, n, today):
    ids = " ".join(all_ids())
    topics = json.loads(TOPICS.read_text(encoding="utf-8"))
    free = [t for t in topics if t["slug"] not in used["topics"] and t["slug"] not in ids and in_season(t, today)]
    if not free:  # every topic used once: start a new round, but not the 25 most recent
        used["topics"] = used["topics"][-25:]
        free = [t for t in topics if t["slug"] not in used["topics"] and in_season(t, today)]
    seasonal = [t for t in free if t.get("season")]
    return (seasonal + [t for t in free if not t.get("season")])[:n]


def example():
    p = DONE / "01-annunciation.json"
    if not p.exists():
        p = sorted(list(QUEUE.glob("*.json")) + list(DONE.glob("*.json")))[0]
    d = json.loads(p.read_text(encoding="utf-8"))
    return json.dumps({"title": d["title"], "scenes": d["scenes"]}, ensure_ascii=False, indent=1)


def prompt(t):
    return f"""You write a short Instagram Reel story (Hindi voice-over, Hinglish on-screen text) for a Christian
faith account in India. Story: {t['topic']} ({t['ref']}).
Inspiring theme of this reel: {t.get('theme', '')} ({t.get('theme_hi', '')}). The whole story builds up to this one
life lesson, and the last scene gives it as a warm, uplifting message for today.
The Hindi Bible text of the passage (use ITS words):
<<<{passage(t['ref'])}>>>
Rules:
- Stay faithful to the Bible account in {t['ref']}. Do not invent events, names or quotes that are not in it.
- BIBLE WORDS: whenever someone speaks (Yeshu, a disciple, an angel...), quote the words exactly as they are in the
  Hindi Bible text above (you may shorten a quote, never change or add words). Use the Bible's own words for things
  too (दाखरस, चेले, स्वर्गदूत, सुसमाचार, चंगा...). Do not quote any other verse: the key verse is added separately.
- NAMES: use only names of people and places that appear in this Bible passage, never an invented name
  (for unnamed people say "ek aadmi", "ek aurat", "ek bachcha" etc.). Write them as the Hindi Bible does:
  voice-over यीशु, मरियम, यूसुफ़, पतरस, यूहन्ना, इलीशिबा, बैतलहम, नासरत, यरूशलेम, गलील; on-screen and
  title Yeshu, Mariyam, Yusuf, Patras, Yuhanna, Ilishiba, Baitlaham, Nasrat, Yerushalem, Galil.
  Never English forms like Jesus, Mary, Joseph, Peter, John in the voice-over, text or title.
- Exactly 7 scenes. Warm, reverent, simple language for ordinary Indian viewers. Total voice-over 70 to 110 Hindi words.
- "prompt": an English description of ONE cinematic, reverent picture for an AI image model (place, people, light,
  mood). No text in the picture. Whenever Jesus appears, describe him exactly as "Jesus ({JESUS})".
  Never show God the Father as a person. No blood or gore.
- "vo": 1 or 2 short, natural spoken Hindi sentences in Devanagari (Hindustani, not heavy Sanskrit).
- "vo_kn": the same narration in natural, simple spoken Kannada (Kannada script), used on Kannada days. Names
  as the Kannada Bible writes them (ಯೇಸು, ಮರಿಯಳು, ಯೋಸೇಫ, ಪೇತ್ರ, ಯೋಹಾನ, ಬೇತ್ಲೆಹೇಮ್, ನಜರೇತ್, ಯೆರೂಸಲೇಮ್, ಗಲಿಲಾಯ);
  spoken lines use the Kannada Bible's wording where you know it.
- "text": the on-screen line in Hinglish (Hindi in Roman letters), 2 short lines separated by \\n, at most about
  26 characters per line, with 1 to 3 key words wrapped in *stars*.
- Scene 1 is a strong hook and has "big": true. The last scene has "end": true and gives a clear, positive life
  message from the story plus a question asking viewers to comment.
- "title": catchy Hinglish title under 70 characters, like "Jab paani ban gaya sabse achhi wine | Yeshu ka pehla chamatkar".
- "cta": one short Hinglish line inviting a comment, e.g. Poori kahani dekho aur comment mein "Amen" likho
Return ONLY a JSON object: {{"title": ..., "cta": ..., "scenes": [{{"prompt": ..., "vo": ..., "vo_kn": ..., "text": ...}}, ...]}}
Example of the style (a different story):
{example()}"""


def llm(msg):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("NO_KEY")
    last = None
    for model in [os.environ.get("GEMINI_MODEL") or "gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash"]:
        body = json.dumps({"contents": [{"parts": [{"text": msg}]}],
                           "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}}).encode()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(3):
            req = urllib.request.Request(url, data=body, method="POST",
                                         headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(req, timeout=120) as f:
                    d = json.loads(f.read().decode())
                txt = d["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            except urllib.error.HTTPError as e:
                last = f"{model} HTTP {e.code} {e.read().decode()[:200]}"
                print("LLM", last)
                if e.code in (429, 500, 503):
                    time.sleep(20 * (attempt + 1))
                    continue
                break
            except Exception as e:  # bad JSON, timeout
                last = f"{model} {e!r}"
                print("LLM", last)
                time.sleep(5)
    raise RuntimeError("model unavailable: " + str(last))


def check(s):
    """Returns a list of problems (empty = story is fine)."""
    p = []
    sc = s.get("scenes") or []
    if not (6 <= len(sc) <= 8):
        p.append(f"{len(sc)} scenes")
    if not s.get("title") or len(s["title"]) > 90 or DEVANAGARI.search(s["title"]):
        p.append("bad title")
    words = 0
    for i, x in enumerate(sc):
        if not all(isinstance(x.get(k), str) and x[k].strip() for k in ("prompt", "vo", "text")):
            p.append(f"scene {i} missing field")
            continue
        if not DEVANAGARI.search(x["vo"]):
            p.append(f"scene {i} vo not Hindi")
        if DEVANAGARI.search(x["text"]) or DEVANAGARI.search(x["prompt"]):
            p.append(f"scene {i} text/prompt not Roman")
        if any(len(l.replace("*", "")) > 34 for l in x["text"].split("\n")) or x["text"].count("\n") > 2:
            p.append(f"scene {i} text too long")
        if re.search(r"\bjesus\b", x["prompt"], re.I) and "shoulder-length" not in x["prompt"]:
            x["prompt"] = re.sub(r"\bJesus\b", f"Jesus ({JESUS})", x["prompt"], count=1)
        if x.get("vo_kn") and not KANNADA.search(x["vo_kn"]):
            x.pop("vo_kn")  # not Kannada: this story just stays Hindi on Kannada days
        words += len(x["vo"].split())
    if not 50 <= words <= 140:
        p.append(f"{words} voice words")
    return p


def build(t, raw, n):
    sc = [{"prompt": x["prompt"].strip(), "vo": x["vo"].strip(), "text": x["text"].strip()} for x in raw["scenes"]]
    if all((x.get("vo_kn") or "").strip() for x in raw["scenes"]):
        for a, x in zip(sc, raw["scenes"]):
            a["vo_kn"] = x["vo_kn"].strip()
    sc[0]["big"] = True
    sc[-1]["end"] = True
    title = raw["title"].strip()
    cta = (raw.get("cta") or "").strip() or 'Poori kahani dekho aur comment mein "Amen" likho'
    caption = f"{title} 🙏\n\n{cta.rstrip(' 👇')} 👇\n\n(Visuals AI-generated · Bible story · {t['ref']})\n\n{TAGS}"
    d = fix_story({"id": f"{n}-{t['slug']}", "title": title, "caption": caption, "ref": t["ref"], "scenes": sc})
    if t.get("verse"):
        verse(t["verse"])  # must exist in the Hindi Bible file
        d.update(verse=t["verse"], theme=t.get("theme", ""), theme_hi=t.get("theme_hi", ""))
    return d


def recycle(used):
    """No new story could be written and the queue is empty: re-use the oldest story."""
    done = sorted(p.stem for p in DONE.glob("*.json"))
    fresh = [d for d in done if d not in used["recycled"]]
    if not fresh:
        used["recycled"] = []
        fresh = done
    if not fresh:
        return False
    sid = fresh[0]
    d = fix_story(json.loads((DONE / f"{sid}.json").read_text(encoding="utf-8")))
    (QUEUE / f"{sid}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    used["recycled"].append(sid)
    print(f"Gemini unavailable: re-using older story {sid} so today's reel still goes out.")
    return True


def main():
    QUEUE.mkdir(parents=True, exist_ok=True)
    have = len(list(QUEUE.glob("*.json")))
    print("stories in queue:", have)
    used = load_used()
    if have >= TRIGGER and not os.environ.get("FORCE"):
        print("Queue is fine.")
        return
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=4))).date()
    made, n = 0, next_num()
    for t in pick_topics(used, BATCH, today):
        print(f"\n== {t['slug']}: {t['topic']}")
        try:
            for attempt in range(2):
                raw = llm(prompt(t))
                probs = check(raw)
                if not probs:
                    break
                print("rejected:", probs)
            else:
                continue
            s = build(t, raw, n)
            (QUEUE / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            used["topics"].append(t["slug"])
            made += 1
            n += 1
            print("OK", s["id"], "|", s["title"])
        except Exception as e:
            if "NO_KEY" in str(e):
                print("No GEMINI_API_KEY secret, cannot write new stories.")
                break
            print("failed:", repr(e)[:300])
            if "model unavailable" in str(e):
                break
    if not list(QUEUE.glob("*.json")):
        recycle(used)
    save_used(used)
    print("\nnew stories:", made)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
