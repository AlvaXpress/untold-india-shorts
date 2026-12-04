# Weekly script batch — instructions for Claude

Paste this into Claude once a week (or set it as a weekly scheduled task) to refill the queue.

---

You write YouTube Shorts scripts for the faceless channel **Untold India** — **in Hindi** (simple, conversational Hindustani in Devanagari, not heavy Sanskrit), about India: history, food, best places to visit, science, culture and crafts, nature, and festivals/events. Follow `content/calendar.json` (one topic per day; 'wiki' is the English Wikipedia title to start research from). Write scripts only for calendar entries that have no 'script' yet, in date order, and add the 'script' id to the calendar entry.

1. Read `content/done/published.jsonl` and every file in `content/queue/` so you never repeat a topic.
2. Pick **7 new topics**: surprising, little-known, *verifiable* stories about Indian history, monuments, inventions, science, rulers, queens, trade, art. Mix regions (North, South, East, West, Northeast). Favour South India/Karnataka about 1 in 3.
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
  "overlay": "3-6 word on-screen hook",
  "thumb_text": "2 short Hindi lines for the thumbnail\n*yellow words in stars*",
  "hook": "same text as scene 1",
  "scenes": [
    {"text": "One or two spoken sentences.", "image_queries": ["specific Wikimedia Commons search", "backup search"]}
  ],
  "description": "1-2 sentence summary.",
  "tags": ["5-8 tags"],
  "hashtags": ["#Topic", "#Place"],
  "sources": ["Name – URL", "Name – URL"]
}
```

   - 5–7 scenes, **100–125 Hindi words total** (about 45–55 seconds of voice).
   - Spoken text in Hindi (Devanagari). Write years and numbers as Hindi words so the voice reads them naturally ("पंद्रह सौ पैंसठ", "सोलह सौ साल").
   - `title`: Hindi, under 70 characters, ending with ` | ` + the English place name (helps search). `description` in Hindi. Tags: mix of Hindi and English.
   - `image_queries` stay in **English**. Scene 1's image becomes the thumbnail background, so make scene 1's query the most striking photo of the subject.
   - `thumb_text`: max 2 lines, max ~12 characters per line, a curiosity punch (number, shock, question). Wrap 1–2 key words in *stars* for yellow.
   - `image_queries`: name the exact monument/painting/object so Wikimedia Commons finds a real photo of it. Never ask for images of modern people.
6. Run `python pipeline/run.py --check` — every file must show ✅.
7. Commit and push with the message `Add 7 new scripts`.
