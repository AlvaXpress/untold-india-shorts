"""Writes the next @alvax.in story reel by itself, on GitHub, with no AI writer (desmon 26 Dec 2026: "make it in github").

  python tools/facts_reel/autostory.py content/alvaxfacts/queue            -> writes queue/<NNN-slug>/story.json
  python tools/facts_reel/autostory.py --kind funny content/alvaxfacts/queue
  python tools/facts_reel/autostory.py --drop-map content/alvaxfacts/queue/<id>   (geo.py failed: same story, no map)

Wednesday (and any day but Saturday) = product story: a real alvax.in product, facts word for word from its own page,
and, when its fabric/craft is in ORIGINS below (hand-checked, true), a map zoom to where that craft comes from.
Saturday = funny reel: the next unused joke from JOKES (hand-written, each used once), filled with a real product.
Rules kept: the shop's own photos only (pictures without a detected face first), no price anywhere, every product used
once (content/alvaxfacts/used.json), captions = the spoken words (same word count), free voice (edge-tts).
"""
import html
import io
import json
import random
import re
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import requests
from PIL import Image

SHOP = "https://alvax.in"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Referer": "https://alvax.in/"}
VOICE, RATE = "en-IN-NeerjaNeural", "+8%"  # reads Roman Hinglish (the Hindi voices can't read Roman script)
MAP_CREDIT = "Map: DataMeet India (CC BY), Natural Earth, USGS SRTM/GMTED2010, NOAA ETOPO1. Satellite: contains modified Copernicus Sentinel data."

# craft keyword -> (spoken craft, place, state, DataMeet 2011 district, district's state then, [lon, lat], one true line)
ORIGINS = [
    ("kalamkari", "Kalamkari", "Machilipatnam", "Andhra Pradesh", "Krishna", "Andhra Pradesh", [81.135, 16.175], "Kalam yaani pen, aur kaari yaani kaarigari."),
    ("chanderi", "Chanderi", "Chanderi", "Madhya Pradesh", "Ashoknagar", "Madhya Pradesh", [78.13, 24.72], "Chanderi kapde ko GI tag mila hua hai."),
    ("kanchipuram", "Kanchipuram silk", "Kanchipuram", "Tamil Nadu", "Kancheepuram", "Tamil Nadu", [79.70, 12.83], "Kanchipuram silk saree ko GI tag mila hua hai."),
    ("kanjivaram", "Kanjivaram silk", "Kanchipuram", "Tamil Nadu", "Kancheepuram", "Tamil Nadu", [79.70, 12.83], "Kanjivaram silk saree ko GI tag mila hua hai."),
    ("banarasi", "Banarasi", "Varanasi", "Uttar Pradesh", "Varanasi", "Uttar Pradesh", [82.99, 25.32], "Banarasi saree ko GI tag mila hua hai."),
    ("narayanpet", "Narayanpet", "Narayanpet", "Telangana", "Mahbubnagar", "Andhra Pradesh", [77.49, 16.74], "Narayanpet saree ko GI tag mila hua hai."),
    ("pochampally", "Pochampally ikat", "Pochampally", "Telangana", "Nalgonda", "Andhra Pradesh", [78.82, 17.35], "Pochampally ikat ko GI tag mila hua hai."),
    ("gadwal", "Gadwal", "Gadwal", "Telangana", "Mahbubnagar", "Andhra Pradesh", [77.80, 16.23], "Gadwal saree ko GI tag mila hua hai."),
    ("mangalagiri", "Mangalagiri", "Mangalagiri", "Andhra Pradesh", "Guntur", "Andhra Pradesh", [80.56, 16.43], "Mangalagiri saree ko GI tag mila hua hai."),
    ("paithani", "Paithani", "Paithan", "Maharashtra", "Aurangabad", "Maharashtra", [75.38, 19.48], "Paithani saree ko GI tag mila hua hai."),
    ("sambalpuri", "Sambalpuri", "Sambalpur", "Odisha", "Sambalpur", "Odisha", [83.97, 21.47], "Sambalpuri saree ko GI tag mila hua hai."),
    ("chikankari", "Chikankari", "Lucknow", "Uttar Pradesh", "Lucknow", "Uttar Pradesh", [80.95, 26.85], "Lucknow ki chikan kaari ko GI tag mila hua hai."),
    ("kota doria", "Kota Doria", "Kota", "Rajasthan", "Kota", "Rajasthan", [75.86, 25.18], "Kota Doria ko GI tag mila hua hai."),
    ("bhagalpur", "Bhagalpuri silk", "Bhagalpur", "Bihar", "Bhagalpur", "Bihar", [86.98, 25.25], "Bhagalpur ko Silk City bhi kehte hain."),
    ("ajrakh", "Ajrakh", "Kutch", "Gujarat", "Kachchh", "Gujarat", [69.67, 23.25], "Ajrakh print Kutch ki purani kala hai."),
]
KINDS = [("anarkali", "anarkali"), ("lehenga", "lehenga"), ("saree", "saree"), ("sari", "saree"), ("gown", "gown"), ("co-ord", "co-ord set"),
         ("kurta set", "kurta set"), ("kurti set", "kurti set"), ("palazzo", "kurta set"), ("suit", "suit"), ("kurta", "kurta"), ("kurti", "kurti"),
         ("dress", "dress"), ("dupatta", "dupatta")]

# Saturday jokes, one per week, never reused. {k} = kind (saree, kurta set...), {n} = product name. Each line short.
# (kicker, flap text, spoken line)
JOKES = {
    "mummy50": None,  # used 27 Dec 2026 (hand-made, 203-narayanpet-mummy)
    "papa-parcel": [("POV: PAPA", "PHIR PARCEL?", "Papa: phir se parcel aaya?"), ("ME", "INVESTMENT!", "Main: papa, yeh toh investment hai!"),
                    ("PLOT TWIST", "PAPA NE DEKHA", "Papa ne dekha, aur bole..."), ("PAPA", "MAT BATANA!", "Achha hai, mummy ko mat batana!"), "papa"],
    "bestie-same": [("POV: BESTIE", "KYA PEHNEGI?", "Bestie: shaadi mein kya pehnegi?"), ("ME", "SECRET!", "Main: wahi jo tu nahi pehnegi!"),
                    ("PLOT TWIST", "USNE DEKHA", "Phir usne bhi yeh dekh liya..."), ("RESULT", "TWINNING!", "Ab hum dono same pehenenge!"), "bestie"],
    "sister-steal": [("POV: BEHEN", "MAT CHURA!", "Behen: mera wala mat churana!"), ("ME", "BAS DEKH RAHI", "Main: main toh bas dekh rahi thi."),
                     ("PLOT TWIST", "AB WOH", "Ab woh mera wala dhoondh rahi hai..."), ("SOLUTION", "DO MANGWAO", "Dono ke liye ek ek mangwa lo!"), "behen"],
    "cart-full": [("BEFORE", "SIRF DEKH RAHI", "Shopping se pehle: sirf dekh rahi hoon."), ("AFTER", "CART FULL", "Shopping ke baad: cart full!"),
                  ("PLOT TWIST", "DELIVERY BHAIYA", "Ab delivery bhaiya bhi pehchaanne lage..."), ("BHAIYA", "AAJ PHIR?", "Didi, aaj phir aapka parcel!"), "shopping partner"],
    "nothing-to-wear": [("POV", "SHAADI KA CARD", "Shaadi ka card aaya."), ("ME", "KUCH NAHI HAI!", "Main: mere paas pehenne ko kuch nahi hai!"),
                        ("MEANWHILE", "ALMIRAH FULL", "Almirah bhari hui hai, phir bhi..."), ("ME", "KUCH NAHI!", "Kuch nahi hai pehenne ko!"), "us dost"],
    "husband-almirah": [("POV: HUSBAND", "KITNE KAPDE?", "Husband: kitne kapde hain tumhare?"), ("ME", "SIRF ZAROORI", "Main: sirf utne, jitne zaroori hain."),
                        ("PLOT TWIST", "ALMIRAH KHOLA", "Phir usne almirah khola..."), ("HUSBAND", "EK AUR ALMIRAH", "Ab ek aur almirah chahiye!"), "husband"],
    "nani-insta": [("POV: NANI", "HUMARE ZAMAANE", "Nani: humare zamaane mein aisa nahi tha."), ("ME", "AAPKE LIYE", "Main: isiliye aapke liye bhi mangwaya."),
                   ("PLOT TWIST", "NANI NE PEHNA", "Nani ne pehen ke dekha..."), ("NANI", "INSTAGRAM?", "Ab Nani ko bhi Instagram chahiye!"), "nani ya dadi"],
    "group-photo": [("POV", "HAR FUNCTION", "Har function ke liye naya outfit?"), ("ME", "REPEAT NAHI", "Main: photo mein repeat nahi chalega!"),
                    ("GROUP PHOTO", "SAB NE POOCHA", "Group photo mein sab ne poocha..."), ("ANSWER", "ALVAX.IN", "Kahan se liya? alvax dot in!"), "group"],
    "cousin-wedding": [("POV", "COUSIN KI SHAADI", "Cousin ki shaadi, sab dulhan ko dekhenge."), ("ME", "PAR MAINE", "Par maine yeh pehna..."),
                       ("PLOT TWIST", "SAB NE DEKHA", "Sab mujhe hi dekhne lage..."), ("DULHAN", "KAHAN SE?", "Dulhan bhi poochne lagi, kahan se liya!"), "cousin"],
    "saas-favourite": [("POV: SAASU MAA", "KYA PEHNOGI?", "Saasu maa: bahu, function mein kya pehnogi?"), ("ME", "AAP BATAO", "Main: mummy ji, aap hi batao."),
                       ("PLOT TWIST", "UNHONE CHUNA", "Unhone yeh chuna..."), ("RESULT", "FAVOURITE BAHU", "Ab main unki favourite bahu hoon!"), "saasu maa"],
    "dost-borrow": [("POV: DOST", "EK DIN KE LIYE", "Dost: bas ek din ke liye de de."), ("ME", "THEEK HAI", "Main: theek hai, ek din."),
                    ("3 MAHINE BAAD", "AB TAK NAHI", "Woh ek din, aaj tak chal raha hai..."), ("LESSON", "DO MANGWAO", "Isiliye ab do mangwati hoon!"), "us dost"],
    "salary-day": [("POV", "SALARY AAYI", "Salary aayi!"), ("ME", "CART READY", "Aur cart pehle se ready tha."),
                   ("1 MINUTE BAAD", "ORDER PLACED", "Ek minute baad..."), ("RESULT", "MOOD BAN GAYA", "Salary gayi, par mood ban gaya!"), "office wale dost"],
    "mummy-steals": [("BACHPAN", "MUMMY KI SAREE", "Bachpan mein: mummy ki saree churati thi."), ("THEN", "DAANT PADTI", "Aur har baar daant padti thi."),
                     ("AB", "APNI KHUD KI", "Ab meri apni hai..."), ("PLOT TWIST", "MUMMY CHURATI", "Aur ab mummy meri wali churati hai!"), "mummy"],
    "rishta-aunty": [("POV: AUNTY", "SHAADI KAB?", "Aunty: beta, shaadi kab karogi?"), ("ME", "PEHLE OUTFIT", "Main: pehle outfit toh ready kar loon!"),
                     ("PLOT TWIST", "AUNTY NE DEKHA", "Aunty ne dekha..."), ("AUNTY", "LINK BHEJO", "Aur apni beti ke liye link maang liya!"), "us aunty"],
    "reel-scroll": [("POV", "BAS EK REEL", "Bas ek reel dekh ke sota hoon."), ("ME", "BAS EK AUR", "Bas ek aur..."),
                    ("2 GHANTE BAAD", "ABHI BHI", "Do ghante baad..."), ("RESULT", "CART MEIN", "Cart mein yeh aa gaya!"), "reel partner"],
    "photographer": [("POV: PHOTOGRAPHER", "SMILE KARO", "Photographer: thoda smile karo."), ("ME", "OUTFIT DEKHO", "Main: pehle outfit dekho!"),
                     ("PHOTO KE BAAD", "USNE DEKHA", "Photo dekh ke..."), ("PHOTOGRAPHER", "KAHAN SE?", "Photographer ne bhi poocha, kahan se liya!"), "photo wali dost"],
    "wedding-season": [("POV", "SHAADI SEASON", "Shaadi season shuru."), ("ME", "HAR WEEKEND", "Har weekend ek function!"),
                       ("WARDROBE", "HAATH KHADE", "Wardrobe ne haath khade kar diye..."), ("SOLUTION", "YEH MANGWAYA", "Toh maine yeh mangwa liya!"), "shaadi wali gang"],
    "trial-room": [("TRIAL ROOM", "PERFECT!", "Trial room mein: ekdum perfect!"), ("GHAR PE", "YEH KYA HAI?", "Ghar aake: yeh kya le liya?"),
                   ("AB", "PHOTO JAISA", "Isiliye ab wahi leti hoon jo photo mein dikhe..."), ("RESULT", "WAHI AAYA", "Aur wahi ghar aaya!"), "shopping partner"],
    "mom-call": [("POV: MUMMY CALL", "KHANA KHAYA?", "Mummy: khana khaya?"), ("ME", "HAAN MUMMY", "Main: haan mummy... cart dekh rahi thi."),
                 ("PLOT TWIST", "MUMMY BOLI", "Mummy boli..."), ("MUMMY", "MERE LIYE BHI", "Mere liye bhi kuch dekh le!"), "mummy"],
}


def get(u):
    for k in range(4):
        try:
            r = requests.get(u, headers=UA, timeout=60)
            r.raise_for_status()
            return r
        except Exception:
            if k == 3:
                raise
            time.sleep(5)


def product(slug):
    t = get(f"{SHOP}/product/{slug}").text
    for m in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
        try:
            data = json.loads(m)
        except Exception:
            continue
        for d in data if isinstance(data, list) else [data]:
            if isinstance(d, dict) and d.get("@type") == "Product":
                off = d.get("offers") or {}
                off = off[0] if isinstance(off, list) and off else off
                if "OutOfStock" in str(off.get("availability", "")):
                    return None
                imgs = d.get("image") or []
                imgs = [imgs] if isinstance(imgs, str) else imgs
                desc = html.unescape(re.sub(r"<[^>]+>", " ", d.get("description") or ""))
                u = t.replace('\\"', '"')
                cols = []
                for c in re.finditer(r'"productId":"([^"]+)","size":"[^"]*","color":"([^"]+)","colorHex":"#[0-9a-fA-F]{6}"(.{0,400}?)"markedUnavailable":(true|false)', u):
                    if c.group(1) == (d.get("sku") or "") and '"isActive":true' in c.group(3) and c.group(4) == "false" and c.group(2).strip() not in cols:
                        cols.append(c.group(2).strip())
                return {"slug": slug, "name": html.unescape(d.get("name") or slug).split("|")[0].strip(), "images": [x for x in imgs if str(x).startswith("https://")],
                        "desc": desc, "colors": cols}
    return None


try:  # OpenCV 4 ships the face finder; OpenCV 5 moved it out (then every picture counts as "no face seen")
    FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
except Exception:
    FACE = None


def photos(p, need):
    """The shop's photos, big enough, pictures without a visible face first (flat-lays, mannequins, phone-covered)."""
    ok, faced = [], []
    for u in p["images"][:14]:
        try:
            im = Image.open(io.BytesIO(get(u).content)).convert("RGB")
        except Exception:
            continue
        if min(im.size) < 800 or im.height < im.width * 0.9:
            continue
        g = cv2.cvtColor(np.array(im.resize((im.width * 600 // im.height, 600))), cv2.COLOR_RGB2GRAY)
        (faced if FACE is not None and len(FACE.detectMultiScale(g, 1.1, 6, minSize=(40, 40))) else ok).append(u)
    out = ok + faced
    return out[:need] if len(out) >= 4 else None


def bullets(p):
    out = []
    for b in re.split(r"(?:^|\n|\s)[-•]\s+", p["desc"])[1:]:
        b = re.sub(r"\s+", " ", b.replace("&", " and ").replace("approx.", "about").replace("approx", "about")).strip(" .")
        if 3 <= len(b.split()) <= 14 and not re.search(r"price|₹|rs\.?\s*\d|seller|cod|cash on|return|discount|offer|refund", b, re.I):
            out.append(b)
    return out


def kind_of(p):
    low = p["name"].lower()
    return next((k for w, k in KINDS if w in low), next((k for w, k in KINDS if w in p["desc"].lower()), "outfit"))


def words(vo):
    return [w for w in vo.split() if w.strip(".,!?:;\"'()…")]


def cap_of(vo):
    return " ".join(w.strip(".,!?:;\"'()…") for w in words(vo))


def scene(sid, photo, vo, title, cam, **k):
    vo = " ".join(words(vo))
    d = {"id": sid, "vo": vo, "cap": cap_of(vo), "prompt": "alvax.in shop photo (not AI)", "photo": photo, "cam": cam, "title": title}
    d.update(k)
    return d


STOP = {"with", "and", "of", "in", "for", "on", "the", "a", "an", "to", "at", "by"}


def short(t, n):
    """Cut a title at a word boundary, n characters at most, never ending on a small word."""
    out = []
    for w in t.upper().split():
        if len(" ".join(out + [w])) > n:
            break
        out.append(w)
    while len(out) > 1 and out[-1].lower().strip(",.") in STOP:
        out.pop()
    return " ".join(out).strip(",.") or t.upper()[:n]


def flap(t):
    return short(t, 16)


def end_scene(photo, send):
    vo = f"Yeh reel {send} ko bhejo, aur follow karo alvax dot in."
    return scene("end", photo, vo, {"kicker": "SHOP AT", "flap": ["ALVAX.IN"], "center": 1, "sub": short(f"SEND TO {send}", 26)}, "pull", end=1)


def caption(p, lead, bl, extra=""):
    tags = {"saree": "#saree #sareelove", "lehenga": "#lehenga #lehengacholi", "anarkali": "#anarkali #anarkalisuit", "gown": "#ethnicgown #partywear"}.get(kind_of(p), "#ethnicwear #kurtaset")
    lines = [lead, "", f"{p['name']} 👗", *[f"• {b}" for b in bl[:4]]]
    if p["colors"]:
        lines.append("🎨 Colours: " + ", ".join(p["colors"][:8]))
    lines += ["", "👇 Comment karo, kaisa laga?", "💌 Us friend ko bhejo jise yeh pasand aayega", f"🛍️ Shop: alvax.in/product/{p['slug']}", "Follow @alvax.in 🔔"]
    if extra:
        lines += ["", extra]
    lines += ["", f"{tags} #alvax #indianwear #ethnicfashion"]
    return "\n".join(lines)


def make(q, kind):
    root = q.parent
    usedf = root / "used.json"
    used = json.loads(usedf.read_text()) if usedf.exists() else {"slugs": [], "jokes": []}
    for d in list(q.glob("*/story.json")) + list((root / "done").glob("*/story.json")):
        s = json.loads(d.read_text(encoding="utf-8"))
        if s.get("slug"):
            used["slugs"].append(s["slug"])
    sm = get(SHOP + "/sitemap.xml").text
    slugs = sorted(set(re.findall(r"<loc>https://alvax\.in/product/([^<]+)</loc>", sm)) - set(used["slugs"]))
    random.Random(int(time.time() // 86400)).shuffle(slugs)
    if kind == "product":  # crafts with a true origin first (map), then anything
        slugs.sort(key=lambda s: not any(o[0].replace(" ", "-") in s for o in ORIGINS))
    joke = next((k for k, v in JOKES.items() if v and k not in used["jokes"]), None) if kind == "funny" else None
    if kind == "funny" and not joke:
        used["jokes"] = []  # every joke used once: start the list again (by then the products are all different)
        joke = next(k for k, v in JOKES.items() if v)
    for slug in slugs[:60]:
        try:
            p = product(slug)
        except Exception:
            continue
        if not p or len(p["images"]) < 4:
            continue
        bl = bullets(p)
        if len(bl) < 2:
            continue
        ph = photos(p, 9)
        if not ph:
            continue
        break
    else:
        raise SystemExit("no usable product found")
    k = kind_of(p)
    cams = ["push", "left", "pull", "right", "up", "push", "left", "pull", "right"]
    S, story = [], {}
    if kind == "funny":
        J = JOKES[joke]
        (k1, f1, v1), (k2, f2, v2), (k3, f3, v3), (k4, f4, v4), send = J
        S.append(scene("hook", ph[0], v1, {"kicker": k1, "flap": [flap(f1)], "big": 1}, "push"))
        S.append(scene("me", ph[1 % len(ph)], v2, {"kicker": k2, "flap": [flap(f2)]}, "left"))
        v = f"Phir mujhe mila yeh {p['name']}."
        S.append(scene("found", ph[2 % len(ph)], v, {"kicker": "THEN I FOUND", "text": short(p["name"], 24), "at": 3}, "pull"))
        for j, b in enumerate(bl[:2]):
            S.append(scene(f"fact{j}", ph[(3 + j) % len(ph)], b + ".", {"kicker": "DETAIL", "text": short(" ".join(b.split()[:4]), 22), "at": 0}, cams[3 + j]))
        S.append(scene("twist", ph[5 % len(ph)], v3, {"kicker": k3, "flap": [flap(f3)]}, "push"))
        S.append(scene("punch", ph[6 % len(ph)], v4, {"kicker": k4, "flap": [flap(f4)], "big": 1}, "pull"))
        S.append(end_scene(ph[0], send))
        story = {"cover": {"photo": "hook", "kicker": k1, "lines": [[flap(f1), "w"], [short(f4, 12), "red"]], "sub": short(p["name"], 26)},
                 "caption": caption(p, f"{v1} 😤\n{v2} 🙈\n...aur end mein twist 😂", bl), "joke": joke}
        used["jokes"].append(joke)
    else:
        low = (p["name"] + " " + p["desc"]).lower()
        o = next((o for o in ORIGINS if o[0] in low), None)
        if o:
            v = f"Yeh hai {o[1]} ki khaas kala, ek {k} mein!"
            S.append(scene("hook", ph[0], v, {"kicker": "NEW AT ALVAX.IN", "flap": [flap(o[1].split()[0])], "big": 1}, "push"))
            S.append(scene("fact", ph[1 % len(ph)], o[7], {"kicker": "DID YOU KNOW", "text": flap(o[1]), "at": 0}, "pull"))
            vm = f"{o[1]} ka ghar hai, {o[3]} ka {o[2]}."
            w = words(vm)
            ist = len(o[1].split()) + 3
            ipl = len(w) - 1
            S.append({"id": "map", "vo": " ".join(w), "cap": cap_of(vm), "hold": 1.0})
            story["map"] = {"steps": [["india", "INDIA", "COUNTRY", 0], ["state", o[3].upper(), "STATE", ist], ["district", o[4].upper(), "DISTRICT", max(ist + 1, ipl - 1)],
                                      ["place", o[2].upper(), f"{o[1].split()[0].upper()} TOWN", ipl]],
                            "state": o[3], "district": o[4], "district_state": o[5], "pin": o[6], "place_width": 40000, "scenes": {"place": "2024-02"}, "district_months": ["2024-02"]}
        else:
            v = f"Aaj ka naya {k}: {p['name']}!"
            S.append(scene("hook", ph[0], v, {"kicker": "NEW AT ALVAX.IN", "text": short(p["name"], 24), "at": 2, "big": 1}, "push"))
        for j, b in enumerate(bl[:3]):
            S.append(scene(f"fact{j}", ph[(2 + j) % len(ph)], b + ".", {"kicker": "DETAIL" if j else "WHAT YOU GET", "text": short(" ".join(b.split()[:4]), 22), "at": 0}, cams[2 + j]))
        if len(p["colors"]) > 1:
            cs = p["colors"][:4]
            v = f"Yeh {len(p['colors'])} rangon mein hai, jaise {', '.join(cs[:-1])} aur {cs[-1]}. Aapko kaunsa pasand hai?"
            S.append(scene("colours", ph[5 % len(ph)], v, {"kicker": "COLOURS", "flap": [f"{len(p['colors'])} COLOURS"]}, "left"))
        S.append(end_scene(ph[0], "us dost"))
        lead = f"Yeh hai {o[1]} ki khaas kala, ek {k} mein! 🎨\n{o[7]}" if o else f"Aaj ka naya {k}: {p['name']} ✨"
        story.update({"cover": {"photo": "hook", "kicker": "NEW AT ALVAX.IN", "lines": [[flap(o[1].split()[0] if o else k), "w"], [k.upper()[:12], "red"]],
                                "sub": (f"FROM {o[2].upper()}" if o else f"{len(p['colors']) or 1} COLOURS")[:26]},
                      "caption": caption(p, lead, bl, MAP_CREDIT if o else "")})
    for d in S:
        assert len(d["vo"].split()) == len(d["cap"].split()), d["id"]
    n = 300 + len(list((root / "done").glob("*"))) + len(list(q.glob("*")))
    sid = f"{n}-{p['slug'][:40]}"
    story = {"id": sid, "slug": p["slug"], "title": p["name"], "voice": VOICE, "rate": RATE, "handle": "@alvax.in", "kind": kind,
             "disclaimer": "Product photos: alvax.in." + (" Map: DataMeet India (CC BY), Natural Earth, USGS, NOAA." if "map" in story else ""), "scenes": S, **story}
    (q / sid).mkdir(parents=True, exist_ok=True)
    (q / sid / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1), encoding="utf-8")
    used["slugs"] = sorted(set(used["slugs"]) | {p["slug"]})
    usedf.write_text(json.dumps(used, indent=1))
    print(sid, kind, joke or "", p["name"])
    return sid


def drop_map(sdir):
    f = sdir / "story.json"
    s = json.loads(f.read_text(encoding="utf-8"))
    s.pop("map", None)
    s["scenes"] = [x for x in s["scenes"] if x["id"] != "map"]
    s["caption"] = s["caption"].replace("\n\n" + MAP_CREDIT, "")
    s["disclaimer"] = "Product photos: alvax.in."
    f.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    print("map dropped:", s["id"])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--drop-map":
        drop_map(Path(a[1]))
    else:
        kind = None
        if a and a[0] == "--kind":
            kind, a = a[1], a[2:]
        if not kind:  # India weekday: Saturday = funny, other days = product story
            kind = "funny" if time.gmtime(time.time() + 19800).tm_wday == 5 else "product"
        make(Path(a[0]), kind)
