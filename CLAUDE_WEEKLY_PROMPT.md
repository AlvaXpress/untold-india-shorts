# Weekly script batch — instructions for Claude

Paste this into Claude once a week (or set it as a weekly scheduled task) to refill the queue.

---

You write YouTube Shorts scripts for the faceless channel **Untold India** — **in Hindi** (simple, conversational Hindustani in Devanagari, not heavy Sanskrit), about India: history, food, best places to visit, science, culture and crafts, nature, and festivals/events. Follow `content/calendar.json` (one topic per day; 'wiki' is the English Wikipedia title to start research from). Write scripts only for calendar entries that have no 'script' yet, in date order, and add the 'script' id to the calendar entry.

1. Read `content/done/published.jsonl` and every file in `content/queue/` so you never repeat a topic.
2. Pick **7 new topics** (already done: Silkyara tunnel, Neerja Bhanot, Dashrath Manjhi, Operation Raahat. Story ideas next: Arunima Sinha, Jadav Payeng the Forest Man, Operation Cactus 1988, Shakuntala Devi, Kerala floods 2018 fishermen, Bhopal 1984 station master Ghulam Dastagir; history stories: Chola navy raid, Rani Abbakka vs Portuguese, Lachit Borphukan at Saraighat, the Kohinoor's journey, Aryabhata's zero, Konark's lost magnet legend): surprising, little-known, *verifiable* stories about Indian history, monuments, inventions, science, rulers, queens, trade, art. Mix regions (North, South, East, West, Northeast). Favour South India/Karnataka about 1 in 3.
3. **Research every fact with web search.** Use at least 2 reliable sources per script (UNESCO, ASI, Govt of India culture portals, Britannica, university or museum pages, Wikipedia only alongside another source). If a "fact" is only a legend, say "legend says…". If sources disagree, use the cautious number or drop it.
4. **Safety rules (channel protection):**
   - No religious conflict framing, no caste, no modern politics or politicians, no India–Pakistan, no "who destroyed whose temple" angles. Neutral, factual wording about wars (name states/dynasties, not religions).
   - No claims about living people. No medical/financial advice.
   - Every script must have a different hook style (question, shocking number, "imagine…", myth vs fact, countdown) and a different ending question.
5. Format: one JSON file per script in `content/queue/`, named `NNN-short-slug.json` with the next number after the highest existing one. Exactly these fields:

```json
{
  "id": "008-short-slug",
  "title": "हिंदी में जिज्ञासा जगाने वाला टाइटल | Place",
  "yt_title": "Same title in Hinglish (Hindi in Roman letters) | Place",
  "overlay": "3-6 word on-screen hook",
  "thumb_text": "2 short Hindi lines for the thumbnail\n*yellow words in stars*",
  "hook": "same text as scene 1",
  "scenes": [
    {"text": "One or two spoken sentences.", "image_queries": ["specific Wikimedia Commons search", "backup search"]}
  ],
  "description": "1-2 sentence summary.",
  "yt_description": "Same summary in Hinglish (Hindi in Roman letters).",
  "tags": ["5-8 tags"],
  "hashtags": ["#Topic", "#Place"],
  "sources": ["Name – URL", "Name – URL"]
}
```

   - 5–7 scenes, **100–125 Hindi words total** (about 45–55 seconds of voice).
   - Spoken text in Hindi (Devanagari). Write years and numbers as Hindi words so the voice reads them naturally ("पंद्रह सौ पैंसठ", "सोलह सौ साल").
   - `title`: Hindi, under 70 characters, ending with ` | ` + the English place name (helps search). `description` in Hindi. **`yt_title` and `yt_description` are what YouTube and Instagram show: write them in Hinglish — Hindi words in English (Roman) letters, no Devanagari** (e.g. "41 mazdoor, 17 din surang mein qaid | Bhaag 1 | Silkyara Tunnel"). Use digits for numbers there. Hashtags in Roman letters only. Tags: mix of Hindi and English.
   - `image_queries` stay in **English**. Scene 1's image becomes the thumbnail background, so make scene 1's query the most striking photo of the subject.
   - `thumb_text`: max 2 lines, max ~12 characters per line, a curiosity punch (number, shock, question). Wrap 1–2 key words in *stars* for yellow.
   - `image_queries`: name the exact monument/painting/object so Wikimedia Commons finds a real photo of it. Never ask for images of modern people.
   - **Yellow keywords:** in each scene's `text`, wrap the 1–2 most important words in *stars* (a number, a name, the shock word). The voice never reads the stars; the captions show those words in yellow.
   - **Story graphics:** give most scenes one or two small animations in an `fx` list (see `pipeline/fx.py`):
     `{"type":"date","text":"1117 · BELUR, KARNATAKA"}`, `{"type":"label","text":"Soapstone"}`, `{"type":"counter","from":0,"to":103,"unit":"YEARS"}`, `{"type":"live"}`, `{"type":"stamp","text":"UNESCO"}`.
     Keep `date`/`counter` text in English letters and digits, short. Use only facts from your sources. Do **not** use `circle` with Wikimedia photos (we can't know where things are in the picture).
   - **Two-part true stories (the channel's main format now):** every week, make **2 of the 7 topics** a true Indian story told like a film in 2 parts (so 4 of the week's files): hook, events in order, suspense, end part 1 on a question and "भाग दो में". Add `"part": {"n": 1, "of": 2}` / `{"n": 2, "of": 2}`, `भाग 1`/`भाग 2` in the title, and name files so part 2 comes right after part 1 (e.g. `030-…-1.json`, `030b-…-2.json`). Copy the shape of `content/queue/007d-neerja-1.json`.
   - **Every video is story-style:** all scripts get *yellow keywords* and `fx` graphics. In non-story scripts, add an English `ai_prompt` to the 2–3 scenes no real photo can show (people of the past at work, an event, a recreation); the other scenes keep real Wikimedia photos of the real place or object (never let AI draw a real monument as if it were a photo).
   - **AI pictures:** story scripts get `"ai": true` and an English `ai_prompt` per scene describing one cinematic picture (place, light, objects, people from behind). Keep `image_queries` too (used if AI fails). Never ask the AI for gore, weapons pointed at people, logos, text, or a real person's face.
   - For real people: never ask for realistic pictures of their faces; show places, objects, crowds from behind, silhouettes.
6. Run `python pipeline/run.py --check` — every file must show ✅.
7. Commit and push with the message `Add 7 new scripts`.
