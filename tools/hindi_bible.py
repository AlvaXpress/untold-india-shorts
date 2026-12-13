"""Exact Hindi Bible words for the Jesus reels (owner rule 2026-12-13: Bible names and Bible words only).

content/jesus/hindi_bible.json.gz holds the whole Hindi Bible (Hindi O.V., public domain;
from github.com/godlytalias/Bible-Database), keyed "book.chapter.verse" (book 1 = Genesis).
Verses are always copied from this file, never typed or written by an AI.

  verse("Matthew 11:28")       -> Hindi text
  verse("Matthew 11:28-29")    -> both verses joined
  label("Matthew 11:28")       -> ("मत्ती 11:28", "Matti 11:28")
  passage("Mark 5:21-43")      -> the whole passage (given to Gemini so it uses the Bible's own words)
"""
import gzip
import json
import re
from functools import lru_cache
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "content" / "jesus" / "hindi_bible.json.gz"

# English name -> (book number, Hindi Bible name, Roman name for on-screen text)
BOOKS = {
    "Genesis": (1, "उत्पत्ति", "Utpatti"), "Exodus": (2, "निर्गमन", "Nirgaman"),
    "Deuteronomy": (5, "व्यवस्थाविवरण", "Vyavasthavivaran"), "Joshua": (6, "यहोशू", "Yahoshu"),
    "Psalm": (19, "भजन संहिता", "Bhajan Sanhita"), "Psalms": (19, "भजन संहिता", "Bhajan Sanhita"),
    "Proverbs": (20, "नीतिवचन", "Neetivachan"), "Isaiah": (23, "यशायाह", "Yashayah"),
    "Jeremiah": (24, "यिर्मयाह", "Yirmayah"), "Lamentations": (25, "विलापगीत", "Vilapgeet"),
    "Micah": (33, "मीका", "Meeka"),
    "Matthew": (40, "मत्ती", "Matti"), "Mark": (41, "मरकुस", "Markus"), "Luke": (42, "लूका", "Luka"),
    "John": (43, "यूहन्ना", "Yuhanna"), "Acts": (44, "प्रेरितों के काम", "Preriton ke Kaam"),
    "Romans": (45, "रोमियों", "Romiyon"), "1 Corinthians": (46, "1 कुरिन्थियों", "1 Kurinthiyon"),
    "2 Corinthians": (47, "2 कुरिन्थियों", "2 Kurinthiyon"), "Galatians": (48, "गलातियों", "Galatiyon"),
    "Ephesians": (49, "इफिसियों", "Iphisiyon"), "Philippians": (50, "फिलिप्पियों", "Philippiyon"),
    "Colossians": (51, "कुलुस्सियों", "Kulussiyon"), "1 Thessalonians": (52, "1 थिस्सलुनीकियों", "1 Thissaluneekiyon"),
    "2 Timothy": (55, "2 तीमुथियुस", "2 Teemuthiyus"), "Hebrews": (58, "इब्रानियों", "Ibraniyon"),
    "James": (59, "याकूब", "Yakoob"), "1 Peter": (60, "1 पतरस", "1 Patras"), "1 John": (62, "1 यूहन्ना", "1 Yuhanna"),
    "Revelation": (66, "प्रकाशितवाक्य", "Prakashitvakya"),
}
REF = re.compile(r"^\s*(\d?\s?[A-Za-z]+)\s+(\d+):(\d+)(?:-(\d+))?\s*$")


@lru_cache(None)
def _bible():
    return json.loads(gzip.decompress(FILE.read_bytes()).decode("utf-8"))


def parse(ref):
    m = REF.match(ref)
    if not m or m.group(1).strip() not in BOOKS:
        raise ValueError(f"unknown Bible reference: {ref!r}")
    book = m.group(1).strip()
    c, a = int(m.group(2)), int(m.group(3))
    return book, c, a, int(m.group(4) or a)


def verse(ref):
    book, c, a, b = parse(ref)
    n = BOOKS[book][0]
    out = []
    for v in range(a, b + 1):
        t = _bible().get(f"{n}.{c}.{v}")
        if not t:
            raise ValueError(f"verse not found: {ref}")
        out.append(t)
    return " ".join(out)


def label(ref):
    book, c, a, b = parse(ref)
    tail = f"{c}:{a}" + (f"-{b}" if b != a else "")
    return f"{BOOKS[book][1]} {tail}", f"{BOOKS[book][2]} {tail}"


def spoken(ref):
    """How the voice-over reads the reference: 'मत्ती, अध्याय 8, पद 26'."""
    book, c, a, b = parse(ref)
    v = f"पद {a}" if a == b else f"पद {a} से {b}"
    return f"{BOOKS[book][1]}, अध्याय {c}, {v}"


def passage(ref, limit=60):
    """Text of a story passage such as 'Mark 5:21-43' (first part only for 'A and B' refs)."""
    try:
        book, c, a, b = parse(ref.split(" and ")[0])
        return verse(f"{book} {c}:{a}-{min(b, a + limit - 1)}")
    except ValueError:
        return ""


if __name__ == "__main__":
    import sys
    for r in sys.argv[1:]:
        print(label(r)[0], "|", verse(r))
