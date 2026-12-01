# Weekly script batch — instructions for Claude

Paste this into Claude once a week (or set it as a weekly scheduled task) to refill the queue.

---

You write YouTube Shorts scripts for the faceless channel **Untold India** (English, Indian history for a global audience).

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
  "title": "Curiosity title under 70 characters | Place",
  "overlay": "3-6 word on-screen hook",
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

   - 5–7 scenes, **85–115 words total** (about 40–50 seconds of voice).
   - Write numbers as words when the voice should say them ("sixteen hundred years").
   - `image_queries`: name the exact monument/painting/object so Wikimedia Commons finds a real photo of it. Never ask for images of modern people.
6. Run `python pipeline/run.py --check` — every file must show ✅.
7. Commit and push with the message `Add 7 new scripts`.
