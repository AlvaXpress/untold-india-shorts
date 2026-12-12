"""Bible names for the Jesus reels: always the names as the Hindi Bible writes them.

Voice-over (Devanagari) uses the Hindi Bible spelling; on-screen text, titles and captions use
the same name in Roman letters. fix() turns common English / other spellings into these.
Image prompts (English, never shown) are left alone.
"""
import re

# Roman (on-screen, title, caption)
ROMAN = {
    r"\bJesus\b": "Yeshu", r"\bYesu\b": "Yeshu", r"\bIsa\b": "Yeshu",
    r"\bMary\b": "Mariyam", r"\bMaria\b": "Mariyam", r"\bMariam\b": "Mariyam",
    r"\bJoseph\b": "Yusuf", r"\bYusuff?\b": "Yusuf",
    r"\bElizabeth\b": "Ilishiba", r"\bElisabeth\b": "Ilishiba",
    r"\bZechariah\b": "Zakaryah", r"\bZacharias\b": "Zakaryah",
    r"\bJohn\b": "Yuhanna",
    r"\bPeter\b": "Patras", r"\bSimon\b": "Shamaun",
    r"\bZacchaeus\b": "Zakkai", r"\bBartimaeus\b": "Bartimai",
    r"\bLazarus\b": "Lazar", r"\bMartha\b": "Marta", r"\bThomas\b": "Thoma",
    r"\bPaul\b": "Paulus", r"\bSaul\b": "Shaul", r"\bNicodemus\b": "Nikudemus",
    r"\bJairus\b": "Yairus", r"\bSimeon\b": "Shamaun", r"\bGabriel\b": "Jibrail",
    r"\bBethlehem\b": "Baitlaham", r"\bNazareth\b": "Nasrat", r"\bJericho\b": "Yariho",
    r"\bJerusalem\b": "Yerushalem", r"\bGalilee\b": "Galil", r"\bJordan\b": "Yardan",
    r"\bEgypt\b": "Misr", r"\bHerod\b": "Hairodes",
}
# Devanagari (voice-over)
HINDI = {
    "जीसस": "यीशु", "मैरी": "मरियम", "जोसेफ़": "यूसुफ़", "जोसेफ": "यूसुफ़",
    "एलिज़ाबेथ": "इलीशिबा", "एलिजाबेथ": "इलीशिबा", "ज़कर्याह": "जकरयाह", "ज़कर्या": "जकरयाह",
    "पीटर": "पतरस", "ज़क्कई": "जक्कई", "बेतलेहम": "बैतलहम", "बेथलेहेम": "बैतलहम",
    "नाज़रेथ": "नासरत", "नाज़रथ": "नासरत", "जेरूसलम": "यरूशलेम", "जॉन": "यूहन्ना",
    "लाज़रस": "लाज़र", "पॉल": "पौलुस", "गेब्रियल": "जिब्राईल",
}


def fix_roman(s):
    for a, b in ROMAN.items():
        s = re.sub(a, b, s)
    return s


def fix_hindi(s):
    for a, b in HINDI.items():
        s = s.replace(a, b)
    return s


def fix_story(d):
    d["title"] = fix_roman(d["title"])
    # names in the caption text change; hashtag lines (#Jesus etc.) stay as they are for reach
    d["caption"] = "\n".join(l if l.lstrip().startswith("#") else fix_roman(l) for l in d["caption"].split("\n"))
    for s in d["scenes"]:
        s["vo"] = fix_hindi(s["vo"])
        s["text"] = fix_roman(s["text"])
    return d
