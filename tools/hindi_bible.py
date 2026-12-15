"""Exact Bible words for the Jesus reels (owner rule 2026-12-13: Bible names and Bible words only).
Hindi days use the Hindi Bible, Kannada days (owner rule 2026-12-15) the Kannada Bible
(content/jesus/kannada_bible.json.gz, Kannada BSI old version, same source and key format).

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

J = Path(__file__).resolve().parent.parent / "content" / "jesus"
FILES = {"hi": J / "hindi_bible.json.gz", "kn": J / "kannada_bible.json.gz"}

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


# Kannada names of the books (as the Kannada Bible titles them)
KN_BOOKS = {
    1: "ಆದಿಕಾಂಡ", 2: "ವಿಮೋಚನಕಾಂಡ", 5: "ಧರ್ಮೋಪದೇಶಕಾಂಡ", 6: "ಯೆಹೋಶುವ", 19: "ಕೀರ್ತನೆಗಳು", 20: "ಜ್ಞಾನೋಕ್ತಿಗಳು",
    23: "ಯೆಶಾಯ", 24: "ಯೆರೆಮಿಯ", 25: "ಪ್ರಲಾಪಗಳು", 33: "ಮೀಕ", 40: "ಮತ್ತಾಯ", 41: "ಮಾರ್ಕ", 42: "ಲೂಕ",
    43: "ಯೋಹಾನ", 44: "ಅಪೊಸ್ತಲರ ಕೃತ್ಯಗಳು", 45: "ರೋಮಾಪುರದವರಿಗೆ", 46: "1 ಕೊರಿಂಥದವರಿಗೆ", 47: "2 ಕೊರಿಂಥದವರಿಗೆ",
    48: "ಗಲಾತ್ಯದವರಿಗೆ", 49: "ಎಫೆಸದವರಿಗೆ", 50: "ಫಿಲಿಪ್ಪಿಯವರಿಗೆ", 51: "ಕೊಲೊಸ್ಸೆಯವರಿಗೆ", 52: "1 ಥೆಸಲೊನೀಕದವರಿಗೆ",
    55: "2 ತಿಮೊಥೆಯನಿಗೆ", 58: "ಇಬ್ರಿಯರಿಗೆ", 59: "ಯಾಕೋಬ", 60: "1 ಪೇತ್ರ", 62: "1 ಯೋಹಾನ", 66: "ಪ್ರಕಟನೆ",
}
# The Kannada file has typing slips: "--" for quote dashes and words split by a stray space.
# Only spacing/punctuation is fixed here, never the words.
KN_FIX = [
    ("ಭಯಪಡಬೇಡಿರಿಅಂದನು", "ಭಯಪಡಬೇಡಿರಿ ಅಂದನು"), ("ಒಳ್ಳೇಸಮಾಚಾರ ವನ್ನು", "ಒಳ್ಳೇಸಮಾಚಾರವನ್ನು"),
    ("ನಿತ್ಯಜೀವ ವನ್ನು", "ನಿತ್ಯಜೀವವನ್ನು"), ("ಗೋದ ಲಿಯಲ್ಲಿ", "ಗೋದಲಿಯಲ್ಲಿ"), ("ಯೇಸು ವನ್ನು", "ಯೇಸುವನ್ನು"),
    ("ಕಂಡು ಕೊಂಡೆನು", "ಕಂಡುಕೊಂಡೆನು"), ("ಬಲಪಡಿ ಸುತ್ತೇನೆ", "ಬಲಪಡಿಸುತ್ತೇನೆ"), ("ಬೆಳವಣಿಗೆ ಯಲ್ಲಿಯೂ", "ಬೆಳವಣಿಗೆಯಲ್ಲಿಯೂ"),
    ("ಅಪರಾಧ ಗಳನ್ನು", "ಅಪರಾಧಗಳನ್ನು"), ("ಸಂಬಂಧ ಪಟ್ಟವುಗಳಿಗಾಗಿ", "ಸಂಬಂಧಪಟ್ಟವುಗಳಿಗಾಗಿ"),
    ("ಫಲಫಲಿ ಸುವವನಾಗಿ", "ಫಲಫಲಿಸುವವನಾಗಿ"), ("ವಿಧೇಯ ವಾಗುವದು", "ವಿಧೇಯವಾಗುವದು"),
    ("ನಂಬಿಗಸ್ತ ನಾದದ್ದರಿಂದ", "ನಂಬಿಗಸ್ತನಾದದ್ದರಿಂದ"), ("ನಿರ್ಣಯಿಸಲ್ಪಟ್ಟ ವನಾಗಿ", "ನಿರ್ಣಯಿಸಲ್ಪಟ್ಟವನಾಗಿ"),
    ("ದಿನ ವನ್ನಾಗಲೀ", "ದಿನವನ್ನಾಗಲೀ"), ("ಅರಿಯದವರಾ ಗಿದ್ದೀರಿ", "ಅರಿಯದವರಾಗಿದ್ದೀರಿ"), ("ಬಲ ವಂತಮಾಡು", "ಬಲವಂತಮಾಡು"),
    ("ಆರಿಸಿ ಕೊಂಡಿದ್ದಾಳೆ", "ಆರಿಸಿಕೊಂಡಿದ್ದಾಳೆ"), ("ಅಡ್ಡಿಮಾಡ ಬೇಡಿರಿ", "ಅಡ್ಡಿಮಾಡಬೇಡಿರಿ"), ("ನೆನಪಿ ಗಾಗಿ", "ನೆನಪಿಗಾಗಿ"),
    ("ಪಾತ್ರೆ ಯನ್ನು", "ಪಾತ್ರೆಯನ್ನು"), ("ಪ್ರಾರ್ಥಿಸಿ ದನು", "ಪ್ರಾರ್ಥಿಸಿದನು"), ("ನಾಶವಾಗ ಲಿಲ್ಲ", "ನಾಶವಾಗಲಿಲ್ಲ"),
    ("ಯೂದಾಯದ ಲ್ಲಿಯೂ", "ಯೂದಾಯದಲ್ಲಿಯೂ"), ("ಹೆಚ್ಚಿಸಿಕೊಳ್ಳು ತ್ತಾನೋ", "ಹೆಚ್ಚಿಸಿಕೊಳ್ಳುತ್ತಾನೋ"),
    ("ಮನುಷ್ಯ ನಿದ್ದನು", "ಮನುಷ್ಯನಿದ್ದನು"), ("ಬೀಜ ವನ್ನು", "ಬೀಜವನ್ನು"), ("ಸಂತೋ ಷಿಸಿ", "ಸಂತೋಷಿಸಿ"), ("ಯೂದಾ ಯದಲ್ಲಿ", "ಯೂದಾಯದಲ್ಲಿ"),
]


@lru_cache(None)
def _kn_counts():
    import collections
    return collections.Counter(w for v in _bible("kn").values() for w in _KN_WORD.findall(v))


_KN_WORD = re.compile(r"[\u0C80-\u0CFF\u200c\u200d]+")
_KN_SIGN = "\u0CBE\u0CBF\u0CC0\u0CC1\u0CC2\u0CC3\u0CC6\u0CC7\u0CC8\u0CCA\u0CCB\u0CCC\u0CCD\u0C82\u0C83"


def _join_split_words(t):
    """Join 'ಪ್ರಿಯ ನಾಗಿರುವ' -> 'ಪ್ರಿಯನಾಗಿರುವ' when the joined word is used elsewhere in the same Bible."""
    cnt = _kn_counts()
    out = []
    for w in t.split(" "):
        if out:
            ta, tb = _KN_WORD.findall(out[-1]), _KN_WORD.findall(w)
            if ta and tb and out[-1].endswith(ta[-1]) and w.startswith(tb[0]):
                j = ta[-1] + tb[0]
                if w[0] in _KN_SIGN or (cnt[j] >= 1 and (cnt[tb[0]] <= cnt[j] * 8 or re.match(".\u0CCD.", tb[0]))):
                    out[-1] += w
                    continue
        out.append(w)
    return " ".join(out)


def clean_kn(t):
    t = t.replace("--", ", ")
    t = _join_split_words(t)
    t = re.sub(r" (?=([\u0C95-\u0CB9])\u0CCD\1)", "", t)  # no Kannada word starts with a doubled consonant
    for a, b in KN_FIX:
        t = t.replace(a, b)
    t = re.sub(r"\s*,\s*,", ",", t)
    t = re.sub(r"\s+,", ",", t)
    t = re.sub(r";(?=\S)", "; ", t)
    t = re.sub(r",(?=\S)", ", ", t)
    return re.sub(r"\s{2,}", " ", t).strip(" ,")


@lru_cache(None)
def _bible(lang="hi"):
    return json.loads(gzip.decompress(FILES[lang].read_bytes()).decode("utf-8"))


def parse(ref):
    m = REF.match(ref)
    if not m or m.group(1).strip() not in BOOKS:
        raise ValueError(f"unknown Bible reference: {ref!r}")
    book = m.group(1).strip()
    c, a = int(m.group(2)), int(m.group(3))
    return book, c, a, int(m.group(4) or a)


def verse(ref, lang="hi"):
    book, c, a, b = parse(ref)
    n = BOOKS[book][0]
    out = []
    for v in range(a, b + 1):
        t = _bible(lang).get(f"{n}.{c}.{v}")
        if not t:
            raise ValueError(f"verse not found: {ref}")
        out.append(t)
    t = " ".join(out)
    return clean_kn(t) if lang == "kn" else t


def label(ref, lang="hi"):
    """(native-script label, Roman label for the screen)."""
    book, c, a, b = parse(ref)
    tail = f"{c}:{a}" + (f"-{b}" if b != a else "")
    native = KN_BOOKS[BOOKS[book][0]] if lang == "kn" else BOOKS[book][1]
    return f"{native} {tail}", f"{BOOKS[book][2]} {tail}"


def spoken(ref, lang="hi"):
    """How the voice-over reads the reference: 'मत्ती, अध्याय 8, पद 26' / 'ಮತ್ತಾಯ, ಅಧ್ಯಾಯ 8, ವಚನ 26'."""
    book, c, a, b = parse(ref)
    if lang == "kn":
        v = f"ವಚನ {a}" if a == b else f"ವಚನ {a} ರಿಂದ {b}"
        return f"{KN_BOOKS[BOOKS[book][0]]}, ಅಧ್ಯಾಯ {c}, {v}"
    v = f"पद {a}" if a == b else f"पद {a} से {b}"
    return f"{BOOKS[book][1]}, अध्याय {c}, {v}"


def passage(ref, limit=60, lang="hi"):
    """Text of a story passage such as 'Mark 5:21-43' (first part only for 'A and B' refs)."""
    try:
        book, c, a, b = parse(ref.split(" and ")[0])
        return verse(f"{book} {c}:{a}-{min(b, a + limit - 1)}", lang)
    except ValueError:
        return ""


if __name__ == "__main__":
    import sys
    lang = "kn" if "--kn" in sys.argv else "hi"
    for r in [a for a in sys.argv[1:] if a != "--kn"]:
        print(spoken(r, lang), "|", verse(r, lang))
