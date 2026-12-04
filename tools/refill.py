"""Refills content/queue from content/calendar.json using a free Gemini API key and Wikipedia text.
Run by .github/workflows/refill.yml. Every script must pass pipeline/run.py --check rules before it is kept."""
import json, os, re, sys, time, urllib.parse, urllib.request, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from common import load_config, validate  # noqa
QUEUE = ROOT / "content" / "queue"; CAL = ROOT / "content" / "calendar.json"
TRIGGER = int(os.environ.get("TRIGGER_AT", "4")); BATCH = int(os.environ.get("BATCH", "10"))
UA = {"User-Agent": "untold-india-shorts/1.0 (https://github.com/AlvaXpress/untold-india-shorts)"}

def get(url):
    r = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(r, timeout=30) as f:
        raw = f.read().decode()
    try:
        return json.loads(raw)
    except Exception:
        print("WIKI NOT JSON:", repr(raw[:200])); raise

def wiki(title):
    q = urllib.parse.urlencode({"action": "query", "prop": "extracts|extlinks|langlinks", "explaintext": 1, "exchars": 7000,
        "ellimit": 30, "lllang": "hi", "titles": title, "format": "json", "redirects": 1})
    d = get("https://en.wikipedia.org/w/api.php?" + q)
    page = next(iter(d["query"]["pages"].values()))
    if "missing" in page: return None
    links = [l["*"] for l in page.get("extlinks", [])]
    good = []
    for l in links:
        if l.startswith("//"): l = "https:" + l
        host = urllib.parse.urlparse(l).netloc.lower()
        if not l.startswith("http") or any(b in host for b in ("archive.org", "wikipedia", "wikimedia", "wikidata", "google.", "books.google", "jstor", "doi.org", "worldcat", "web.archive")): continue
        if l not in good: good.append(l)
    hi = (page.get("langlinks") or [{}])[0].get("*")
    return {"title": page["title"], "text": page.get("extract", ""), "links": good, "hi": hi}

RULES = open(ROOT / "CLAUDE_WEEKLY_PROMPT.md", encoding="utf-8").read()
def prompt(entry, w, n):
    return f"""You write a YouTube Shorts script in HINDI (Devanagari, simple conversational Hindustani) for the faceless channel Untold India.
Topic: {entry['topic']} (category: {entry['category']}). Use ONLY facts that appear in the source text below. If a fact is a legend, say "माना जाता है". Do not add numbers, dates or names that are not in the source text. If the source text is too thin or disputed, use cautious wording or leave the fact out.
Rules: 5 to 7 scenes, 100 to 125 Hindi words in total, each scene 1-2 short sentences. Write years and numbers as Hindi WORDS (e.g. 'अठारह सौ तिहत्तर'). Scene 1 is a strong hook (vary the style: question, shocking number, myth vs fact, 'imagine...'). Last scene ends with a short question to the viewer. Neutral wording: no religious conflict, no caste, no politics or politicians, no India-Pakistan, nothing about living people, no medical or financial advice. For festivals, describe customs and food neutrally, no claim that one faith is better.
image_queries: English search phrases for Wikimedia Commons that name the exact place/object (2 per scene), never modern people.
Return ONLY a JSON object with exactly these fields: id (leave as "x"), title (Hindi, under 70 characters, ending with ' | ' + English place or subject name), overlay (3-6 word Hindi on-screen hook), thumb_text (two short Hindi lines separated by \\n, wrap 1-2 key words in *stars*, max about 12 characters per line), hook (same as scene 1 text), scenes (list of {{"text":..., "image_queries":[..,..]}}), description (1-2 Hindi sentences), tags (5-8 mixed Hindi/English), hashtags (2-3).
SOURCE TEXT (Wikipedia: {w['title']}):
{w['text']}"""

def llm(msg):
    """Uses a free Gemini API key (secret GEMINI_API_KEY) when present. Returns a parsed JSON object."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise RuntimeError("NO_KEY")
    last = None
    for model in [os.environ.get("GEMINI_MODEL") or "gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash"]:
        body = json.dumps({"contents": [{"parts": [{"text": msg}]}],
                           "generationConfig": {"temperature": 0.4, "responseMimeType": "application/json"}}).encode()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(3):
            req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(req, timeout=120) as f:
                    d = json.loads(f.read().decode())
                txt = d["candidates"][0]["content"]["parts"][0]["text"]
                m = re.search(r"\{.*\}", txt, re.S)
                return json.loads(m.group(0))
            except urllib.error.HTTPError as e:
                last = f"{model} HTTP {e.code} {e.read().decode()[:200]}"; print("LLM", last)
                if e.code in (429, 500, 503): time.sleep(25 * (attempt + 1)); continue
                break
            except Exception as e:
                last = f"{model} {e!r}"; print("LLM", last); time.sleep(5)
    raise RuntimeError("model unavailable: " + str(last))

sys.stdout.reconfigure(line_buffering=True)
def main():
    have = sorted(p.stem for p in QUEUE.glob("*.json"))
    print("in queue:", len(have))
    if len(have) > TRIGGER and not os.environ.get("FORCE"): print("Queue is fine, nothing to do."); return 0
    cal = json.loads(CAL.read_text(encoding="utf-8")); cfg = load_config(); made = 0; tries = 0
    for i, e in enumerate(cal, 1):
        if made >= BATCH or tries >= BATCH * 2: break
        if e.get("script") or e.get("skipped"): continue
        n = i + 3; tries += 1; print(f"\n== {e['date']} {e['topic']}")
        try:
            w = wiki(e["wiki"])
            if not w or len(w["text"]) < 800: print("source too thin, skipping"); e["skipped"] = "thin source"; continue
            srcs = [f"Wikipedia – {w['title']}: https://en.wikipedia.org/wiki/" + urllib.parse.quote(w["title"].replace(" ", "_"))]
            for l in w["links"][:3]:
                if len(srcs) < 3: srcs.append("Reference cited by Wikipedia: " + l)
            if len(srcs) < 2 and w["hi"]: srcs.append("Hindi Wikipedia – " + w["hi"] + ": https://hi.wikipedia.org/wiki/" + urllib.parse.quote(w["hi"].replace(" ", "_")))
            if len(srcs) < 2: print("no second source, skipping"); e["skipped"] = "no second source"; continue
            s = llm(prompt(e, w, n))
            slug = re.sub(r"[^a-z0-9]+", "-", e["wiki"].lower()).strip("-")[:30]
            s["id"] = f"{n:03d}-{slug}"; s["sources"] = srcs
            s["hook"] = s["scenes"][0]["text"]
            probs = validate(s, cfg)
            if probs: print("rejected:", probs); continue
            (QUEUE / (s["id"] + ".json")).write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
            e["script"] = s["id"]; made += 1; print("OK", s["id"], s["title"])
        except Exception as ex:
            if "NO_KEY" in str(ex): print("No GEMINI_API_KEY secret set - cannot write scripts automatically."); break
            print("failed:", repr(ex)[:300])
    CAL.write_text(json.dumps(cal, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nmade", made); return 0
sys.exit(main())
