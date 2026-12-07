"""Story-style animated graphics drawn with libass (no cost, no extra software).

A scene may carry an "fx" list. Each item is one small animation shown during that scene:

  {"type": "date",    "text": "12 NOV 2023 · UTTARAKHAND"}   paper tag sliding in, top-left
  {"type": "label",   "text": "INDIAN ARMY"}                 ✦ LABEL ✦ fading in, top centre
  {"type": "counter", "from": 0, "to": 60, "unit": "FT"}     number flipping up, top-right
  {"type": "circle",  "x": 50, "y": 45, "r": 16}             red circle popping on (x, y, r in % of the frame width/height)
  {"type": "live"}                                           red ● LIVE badge, blinking dot
  {"type": "stamp",   "text": "सच्ची घटना"}                   tilted red stamp, centre

Script-level:
  "part": {"n": 1, "of": 2}   -> a "PART 1/2" tag at the start, and on part 1 a big "PART 2 ?" end card.
"""
W, H = 1080, 1920
RED = "&H000C04E0&"      # #E0040C
CREAM = "&H00D8E8F0&"    # #F0E8D8


def _t(x):
    x = max(0.0, x)
    h, rem = divmod(x, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _esc(s):
    return str(s).replace("{", "(").replace("}", ")").replace("\\", "/").replace("\n", " ")


def _latin(s):
    return all(ord(c) < 0x2000 for c in str(s))


STYLES = """Style: FxTag,{font},44,&H00151515,&H00151515,{cream},{cream},-1,0,0,0,100,100,2,0,3,14,0,7,0,0,0,1
Style: FxLabel,{font},42,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,8,0,0,0,1
Style: FxCount,{font},84,&H00FFFFFF,&H00FFFFFF,&H00111111,&H00111111,-1,0,0,0,100,100,2,0,3,16,0,9,0,0,0,1
Style: FxLive,{font},44,&H00FFFFFF,&H00FFFFFF,{red},{red},-1,0,0,0,100,100,1,0,3,14,0,7,0,0,0,1
Style: FxDot,{font},20,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: FxShape,{font},20,&HFF000000,&HFF000000,{red},&H00000000,0,0,0,0,100,100,0,0,1,9,0,5,0,0,0,1
Style: FxStamp,{font},110,{red},{red},{red},&H00000000,-1,0,0,0,100,100,0,0,1,6,0,5,0,0,0,1
Style: FxPart,{font},210,{red},{red},&H00FFFFFF,&HA0000000,-1,0,0,0,100,100,0,0,1,8,10,5,0,0,0,1
Style: FxBrand,{font},34,&H00FFFFFF,&H00FFFFFF,{red},{red},-1,0,0,0,100,100,1,0,3,10,0,9,0,0,0,1
"""


def styles(font):
    return STYLES.format(font=font, red=RED, cream=CREAM)


def _circle(r):
    k = 0.5523 * r
    return (f"m 0 {-r} b {k:.0f} {-r} {r} {-k:.0f} {r} 0 b {r} {k:.0f} {k:.0f} {r} 0 {r} "
            f"b {-k:.0f} {r} {-r} {k:.0f} {-r} 0 b {-r} {-k:.0f} {-k:.0f} {-r} 0 {-r}")


def scene_events(fx_list, start, end):
    """ASS Dialogue lines for one scene's graphics (start/end in seconds of the whole video)."""
    out = []
    dur = end - start
    for fx in fx_list or []:
        kind = fx.get("type")
        a = start + float(fx.get("at", 0.25))
        b = end - 0.05
        if b <= a:
            continue
        if kind == "date":
            out.append(f"Dialogue: 5,{_t(a)},{_t(b)},FxTag,,0,0,0,,{{\\move(-420,430,70,430,0,350)\\fad(0,200)}}{_esc(fx.get('text', ''))}")
        elif kind == "label":
            txt = _esc(fx.get("text", ""))
            if _latin(txt):
                txt = "✦  " + txt.upper() + "  ✦"
                sp = "\\fsp6"
            else:
                txt = "✦  " + txt + "  ✦"
                sp = ""
            out.append(f"Dialogue: 5,{_t(a)},{_t(b)},FxLabel,,0,0,0,,{{\\pos({W // 2},250){sp}\\fad(350,200)}}{txt}")
        elif kind == "counter":
            lo, hi = float(fx.get("from", 0)), float(fx.get("to", 0))
            unit = _esc(fx.get("unit", ""))
            spin = min(1.4, max(0.6, dur * 0.4))
            steps = 18
            for i in range(steps + 1):
                t0 = a + spin * i / steps
                t1 = a + spin * (i + 1) / steps if i < steps else b
                v = lo + (hi - lo) * (1 - (1 - i / steps) ** 2)
                num = f"{v:.0f}" if abs(hi - lo) >= 5 or float(hi).is_integer() else f"{v:.1f}"
                out.append(f"Dialogue: 5,{_t(t0)},{_t(t1)},FxCount,,0,0,0,,{{\\pos(1010,240)}}{num}{{\\fs44}} {unit}")
        elif kind == "circle":
            x, y = W * float(fx.get("x", 50)) / 100, H * float(fx.get("y", 45)) / 100
            r = W * float(fx.get("r", 15)) / 100
            out.append(f"Dialogue: 4,{_t(a + 0.2)},{_t(b)},FxShape,,0,0,0,,"
                       f"{{\\an5\\pos({x:.0f},{y:.0f})\\fscx150\\fscy150\\t(0,260,\\fscx100\\fscy100)\\fad(150,150)\\p1}}{_circle(r)}")
        elif kind == "badge":  # red step badge, upper left (clear of page headings on screenshots)
            out.append(f"Dialogue: 6,{_t(a)},{_t(b)},FxLive,,0,0,0,,{{\\pos(70,560)\\fs54\\move(-500,560,70,560,0,300)\\fad(0,150)}}{_esc(fx.get('text', ''))}")
        elif kind == "live":
            blink = "".join(f"\\t({i * 1000},{i * 1000 + 500},\\1a&HFF&)\\t({i * 1000 + 500},{i * 1000 + 1000},\\1a&H00&)"
                            for i in range(int(dur) + 1))
            out.append(f"Dialogue: 5,{_t(a)},{_t(b)},FxLive,,0,0,0,,{{\\pos(70,230)\\fad(200,150)}}     LIVE")
            out.append(f"Dialogue: 6,{_t(a)},{_t(b)},FxDot,,0,0,0,,{{\\an5\\pos(108,262)\\fad(200,150){blink}\\p1}}{_circle(13)}")
        elif kind == "stamp":
            out.append(f"Dialogue: 5,{_t(a + 0.3)},{_t(b)},FxStamp,,0,0,0,,"
                       f"{{\\pos({W // 2},{H * 0.42:.0f})\\frz8\\fscx180\\fscy180\\t(0,180,\\fscx100\\fscy100)\\1a&H10&\\fad(0,150)}}{_esc(fx.get('text', ''))}")
    return out


def part_events(part, total):
    """'PART 1/2' tag at the start; big 'PART 2 ?' end card on part 1."""
    if not isinstance(part, dict):
        return []
    n, of = int(part.get("n", 1)), int(part.get("of", 2))
    out = [f"Dialogue: 6,{_t(0.2)},{_t(3.2)},FxBrand,,0,0,0,,{{\\pos(1010,150)\\fad(250,250)}}PART {n}/{of}"]
    if n < of:
        q0 = max(0.0, total - 2.2)
        out.append(f"Dialogue: 7,{_t(q0)},{_t(q0 + 0.8)},FxPart,,0,0,0,,{{\\pos({W // 2},{H * 0.45:.0f})\\fscx200\\fscy200\\t(0,200,\\fscx100\\fscy100)}}?")
        out.append(f"Dialogue: 7,{_t(q0 + 0.8)},{_t(total)},FxPart,,0,0,0,,"
                   f"{{\\pos({W // 2},{H * 0.45:.0f})\\fs170\\fscx140\\fscy140\\t(0,180,\\fscx100\\fscy100)}}PART {n + 1}")
    return out


VALID = {"date", "label", "counter", "circle", "live", "stamp", "badge"}


def check(script):
    problems = []
    for i, s in enumerate(script.get("scenes", [])):
        for fx in s.get("fx", []) or []:
            if not isinstance(fx, dict) or fx.get("type") not in VALID:
                problems.append(f"scene {i + 1}: unknown fx {fx!r:.60}")
        if s.get("text", "").count("*") % 2:
            problems.append(f"scene {i + 1}: unmatched * in text")
    p = script.get("part")
    if p is not None and not (isinstance(p, dict) and 1 <= int(p.get("n", 0)) <= int(p.get("of", 0)) <= 5):
        problems.append("part must look like {\"n\": 1, \"of\": 2}")
    return problems
