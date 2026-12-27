"""Car in water: a cut-open lake with a road beside it, one hatchback, the man and a child."""
from pathlib import Path
from kit import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"b": .1, "f": .25, "k": .2}, tail=2.0)
BX = -9.0                                               # where they stand on the bank
FRONT = -1.7                                            # the water is cut open here
CABIN = [(-1.75, .36), (.95, .36), (.95, 1.0), (.50, 1.84), (-1.15, 1.84), (-1.75, 1.04)]
G = {}                                                  # groups that shots switch on and off
FORWARD = Euler((-math.pi / 2, 0, 0)).to_quaternion()


# ------------------------------------------------------------------ building
def slab(name, poly, y, th, m, parent=None, bev=.02, anim=False):
    n = len(poly)
    V = [(x, y + q, z) for q in (-th / 2, th / 2) for x, z in poly]
    F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]
    o = add(name, mesh(name, V, F), m, parent, anim, smooth=False)
    return bevel(o, bev, 2) if bev else o


def strip(name, line, w_, th, m, parent=None):
    """Sheet that follows a side-view line, w_ wide across the car."""
    V = [(x, y, z - q) for x, z in line for y in (-w_ / 2, w_ / 2) for q in (0, th)]
    F = []
    for i in range(len(line) - 1):
        a, b = i * 4, i * 4 + 4
        F += [(a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1), (a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3)]
    k = 4 * len(line) - 4
    F += [(0, 2, 3, 1), (k, k + 1, k + 3, k + 2)]
    return bevel(add(name, mesh(name, V, F), m, parent, smooth=False), .025, 2)


def car():
    c = O["car"] = empty("car")
    red = mat("paint", "#E23A2E", .25, coat=1)
    dark, grey = mat("dark", "#22252B", .4), mat("bumper", "#3A3F47", .5)
    glass = mat("glass", "#BFE6F5", .05, coat=1, alpha=.12)
    seat, trim = mat("seat", "#6D7683", .8, bump=(40, .2, .01)), mat("trim", "#2C3038", .7)
    low = [(-1.95, .35), (-1.98, .75), (-1.80, 1.02), (1.0, 1.0), (1.85, .88), (2.02, .66), (2.0, .35)]
    slab("far", low, .80, .06, red, c)
    slab("fender", [(.97, .35), (.97, 1.0), (1.85, .88), (2.02, .66), (2.0, .35)], -.80, .06, red, c)
    slab("quarter", [(-1.95, .35), (-1.98, .75), (-1.80, 1.02), (-1.22, 1.01), (-1.22, .35)], -.80, .06, red, c)
    strip("hood", [(.97, 1.01), (1.5, .97), (1.88, .88), (2.03, .68), (2.01, .33)], 1.60, .05, red, c)
    strip("boot", [(-1.78, 1.04), (-1.99, .76), (-1.96, .33)], 1.60, .05, red, c)
    strip("roof", [(.52, 1.84), (.30, 1.90), (-.3, 1.935), (-.9, 1.92), (-1.18, 1.85)], 1.58, .05, red, c)
    strip("wind", [(1.0, 1.0), (.52, 1.84)], 1.48, .015, glass, c)
    strip("rearg", [(-1.18, 1.85), (-1.78, 1.04)], 1.48, .015, glass, c)
    for y in (-.77, .77):
        for a, b in (((1.0, 1.0), (.52, 1.86)), ((-1.18, 1.86), (-1.80, 1.02))):
            tube("pillar", [(a[0], y, a[1]), (b[0], y, b[1])], [.035] * 2, red, c, 10)
        tube("rail", [(.52, y, 1.86), (.30, y, 1.915), (-.3, y, 1.945), (-.9, y, 1.93), (-1.18, y, 1.86)], [.035] * 5, red, c, 10)
    tube("pillar", [(-.29, .77, 1.0), (-.29, .77, 1.93)], [.035] * 2, red, c, 10)
    slab("farglass", [(-1.74, 1.03), (.96, 1.01), (.50, 1.84), (-1.15, 1.84)], .78, .01, glass, c, 0)
    box("floor", (2.95, 1.55, .06), (-.45, 0, .33), trim, c, .01)
    box("fire", (.06, 1.52, .66), (.99, 0, .66), trim, c, .01)
    box("dash", (.30, 1.50, .20), (.86, 0, .93), dark, c, .06)
    for y in (-.38, .38):
        for x in (.12, -.98):
            box("cush", (.56, .56, .20), (x, y, .50), seat, c, .07)
            b = box("back", (.17, .54, .74), (x - .32, y, .90), seat, c, .07)
            b.rotation_quaternion = Euler((0, -.16, 0)).to_quaternion()
            box("rest", (.11, .28, .20), (x - .42, y, 1.38), seat, c, .05)
    s = torus("steer", .185, .022, (.66, -.38, 1.08), dark, c, axis="z")
    s.rotation_quaternion = Euler((0, -1.05, 0)).to_quaternion()
    tube("column", [(.66, -.38, 1.08), (.86, -.38, .97)], [.025] * 2, dark, c, 10)
    ty, rim = mat("tyre", "#17181B", .8, bump=(30, .3, .01)), mat("carsteel", "#D5DADF", .30, metal=1)
    for x in (-1.25, 1.32):
        for y in (-.80, .80):
            cyl("tyre", .37, .24, (x, y, .37), ty, c, 40, "y", .05)
            cyl("rim", .22, .26, (x, y, .37), rim, c, 24, "y", .02)
            for q in range(5):
                a = q * 2 * math.pi / 5
                ball("hole", (.045, .02, .045), (x + .13 * math.cos(a), y + (.13 if y > 0 else -.13), .37 + .13 * math.sin(a)), dark, c)
    for y in (-.56, .56):
        ball("lamp", (.07, .17, .11), (1.96, y, .72), mat("lampw", "#FFF7DC", .15, coat=1, emit=1.2), c)
        ball("tail", (.05, .15, .11), (-1.97, y, .82), mat("lampr", "#C3101C", .2, coat=1, emit=.5), c)
    box("bumpf", (.16, 1.66, .18), (2.0, 0, .40), grey, c, .05)
    box("bumpb", (.16, 1.66, .18), (-1.98, 0, .40), grey, c, .05)
    # the side towards us: cut away in most shots
    d = []
    d.append(slab("doorf", [(-.28, .35), (.955, .35), (.955, 1.0), (-.28, 1.005)], -.80, .06, red, c))
    d.append(slab("doorr", [(-1.205, .35), (-.295, .35), (-.295, 1.005), (-1.205, 1.01)], -.80, .06, red, c))
    d.append(tube("pillarn", [(-.29, -.77, 1.0), (-.29, -.77, 1.93)], [.035] * 2, red, c, 10))
    d.append(slab("quarterg", [(-1.74, 1.03), (-1.22, 1.03), (-1.22, 1.84)], -.78, .01, glass, c, 0))
    for x in (.0, -.95):
        d.append(box("handle", (.18, .05, .04), (x - .10, -.85, .88), rim, c, .015))
    G["doors"] = d
    m = [box("mirror", (.10, .16, .13), (.92, -.90, 1.08), red, c, .04)]
    G["doors"] += m
    O["panef"] = slab("panef", [(-.27, 1.0), (.96, 1.0), (.51, 1.83), (-.27, 1.89)], -.765, .012, glass, c, 0, True)
    O["paner"] = slab("paner", [(-1.20, 1.0), (-.31, 1.0), (-.31, 1.89), (-1.17, 1.85)], -.765, .012, glass, c, 0, True)
    G["panes"] = [O["panef"], O["paner"]]


def lake_top(hole):
    """Lake surface with an opening where the cabin cuts through it, so the lake does not run through the people."""
    a, b = hole or (0, .001)
    y1, y2 = (-.76, .76) if hole else (0, .001)
    V = [(-5, FRONT, 0), (300, FRONT, 0), (300, 300, 0), (-5, 300, 0), (a, y1, 0), (b, y1, 0), (b, y2, 0), (a, y2, 0)]
    dyn("seatop", V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bpy.data.materials["sea"])


def world():
    top = mat("sea", "#1B8FD0", .10, coat=1, bump=(.9, .7, .12), vary=(.25, "#0F6DB0", .8), alpha=.80)
    front = mat("seaf", "#1C86D6", .15, alpha=.24)
    e = O["lake"] = empty("lake", anim=False)
    lake_top(None)
    add("seafront", mesh("seafront", [(-5, FRONT, -9), (300, FRONT, -9), (300, FRONT, 0), (-5, FRONT, 0)], [(0, 1, 2, 3)]), front, e)
    tube("line", [(-5, FRONT, 0), (60, FRONT, 0)], [.014] * 2, mat("foam", "#F4FBFF", .5, emit=.3), e, 8)
    box("deep", (300, .2, 9), (145, 7.5, -4.6), mat("deepm", "#0B4F92", .9, emit=.35, vary=(.4, "#0E69B5", .8)), e, 0)
    box("bed", (300, 12, .6), (145, 3, -5.3), mat("sandb", "#5C93A6", .95, bump=(3, .8, .1)), e, 0)
    rg = np.random.default_rng(4)
    weed = mat("weed", "#1F8A5B", .6)
    for i in range(26):
        x, y, h = rg.uniform(-4, 14), rg.uniform(.5, 5), rg.uniform(.6, 1.7)
        q = np.linspace(0, 1, 8)
        tube("weed", np.stack([x + .14 * np.sin(q * 5 + i), y + 0 * q, -5 + h * q], 1), .06 * (1 - q * .8), weed, e, 8, flat=.4)
    # bank with a road that ends at the water
    grass = mat("grass", "#5DAA3C", .95, bump=(30, .8, .05), vary=(1.5, "#3F8A2C", .9))
    soil = mat("soil", "#7A4E2B", .95, bump=(4, .8, .08), vary=(2, "#5A351B", .9))
    box("bank", (200, 200, 8), (-105, 100 + FRONT, -3.35), soil, None, .12)
    box("turf", (200, 200, .12), (-105.06, 100 + FRONT + .05, .68), grass, None, .04)
    box("road", (200, 4.6, .06), (-105.0, .2, .73), mat("road", "#4B5058", .9, bump=(40, .4, .02)), None, .01)
    for i in range(26):
        box("dash_", (1.1, .12, .02), (-6.5 - 2.4 * i, .2, .765), mat("twhite2", "#F2F2EC", .7), None, 0)
    for i in range(16):
        x, y, r = rg.uniform(-34, -7), rg.uniform(9, 26), rg.uniform(1.1, 2.0)
        cyl("trunk", .16, 2.4, (x, y, 1.8), mat("trunk", "#6B4423", .9), None)
        for q in range(3):
            ball("crown", (r * (1 - q * .22),) * 2 + (r * .8,), (x + rg.normal() * .2, y, 3.5 + q * r * .7), mat("leaf", "#2F8F3E", .6), None)
    for i in range(12):
        ball("hill", (rg.uniform(16, 26), 10, rg.uniform(6, 13)), (-90 + i * 18, 150, 0), mat(f"hill{i % 2}", ("#7DBB58", "#5E9F4B")[i % 2], .95), None)
    st = mat("warn", "#FFD21F", .45, coat=.4)
    for y in (3.1, 4.6):
        cyl("wpost", .05, 1.1, (-5.5, y, 1.25), mat("carsteel", "#D5DADF"), None)
    box("wboard", (.06, 1.9, .42), (-5.45, 3.85, 1.55), st, None, .03)


def extras():
    r, wh, navy = mat("ared", RED, .35, emit=.35, coat=.3), mat("twhite", "#FFFFFF", .4, emit=.5), mat("navy", "#111C44", .5, coat=.3)
    x = O["cross"] = empty("cross")
    for m, k, y in ((wh, 1.0, .06), (r, .82, 0)):
        for s in (-1, 1):
            b = box("cr", (1.9 * (k + .06), .10, .42 * k), (0, y, 0), m, x, .06)
            b.rotation_quaternion = Euler((0, s * math.pi / 4, 0)).to_quaternion()
    for i in range(4):
        O[f"card{i}"] = box("card", (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    h = O["watch"] = empty("watch")
    cyl("wring", .62, .16, (0, .05, 0), r, h, 48, "y", .04)
    cyl("wface", .52, .10, (0, -.03, 0), wh, h, 48, "y", .01)
    cyl("wbtn", .09, .20, (0, .05, .72), mat("carsteel", "#D5DADF"), h, 20, "z", .02)
    for i in range(12):
        a = i * math.pi / 6
        b = box("tick", (.03, .02, .09), (.43 * math.sin(a), -.09, .43 * math.cos(a)), navy, h, 0)
        b.rotation_quaternion = Euler((0, a, 0)).to_quaternion()
    k = O["hand"] = empty("hand", h)
    box("wh", (.05, .03, .40), (0, 0, .17), r, k, .01)
    p = O["phone"] = empty("phone")
    box("ph", (.085, .016, .17), (0, 0, 0), mat("dark", "#22252B", .4), p, .012)
    box("phs", (.075, .004, .15), (0, -.009, 0), mat("screen", "#7FE0FF", .2, emit=1.2), p, .004)
    t = O["tool"] = empty("tool")
    cyl("grip", .028, .20, (0, 0, 0), mat("orange", "#FF7A1A", .4, coat=.5), t, 20, "z", .008)
    cyl("tip", .022, .06, (0, 0, .125), mat("steelb", "#C3C9CF", .25, metal=1), t, 16, "z", 0, r2=.004)
    O["ring"] = torus("ring", .13, .022, (0, 0, 0), mat("ayel", YEL, .35, emit=.35, coat=.3), None, True)
    rg = np.random.default_rng(3)
    gl = mat("shard", "#D8F4FF", .05, coat=1, emit=.25)
    for i in range(40):
        v = rg.normal(size=(3, 2)) * .055
        O[f"sh{i}"] = slab("shard", [tuple(q) for q in v], 0, .012, gl, None, 0, True)
    for i in range(46):
        O[f"sp{i}"] = ball("sp", (1, 1, 1.25), (0, 0, 0), mat("spd", "#BFEAFF", .08, coat=1, emit=.1) if i % 2 else mat("foam", "#F4FBFF"), None, True)
    for i in range(24):
        O[f"bu{i}"] = ball("bu", (1, 1, 1), (0, 0, 0), mat("bub", "#E6F8FF", .05, coat=1, emit=.25, alpha=.55), None, True)
    f = O["fish"] = empty("fish")
    fm = mat("fishm", "#4FB7E8", .25, coat=.8, vary=(6, "#2C86C4", .8))
    ball("fb", (.30, .10, .15), (0, 0, 0), fm, f)
    add("ft", mesh("ft", [(-.24, 0, 0), (-.46, .02, .17), (-.40, 0, 0), (-.46, .02, -.17)], [(0, 1, 2, 3)]), fm, f, smooth=False).modifiers.new("s", "SOLIDIFY").thickness = .03
    for s in (-1, 1):
        ball("fe", (.035, .02, .035), (.18, s * .085, .04), wh, f)
        ball("fp", (.018, .012, .018), (.185, s * .102, .04), mat("black", "#0B0B0D"), f)


def child():
    """The same body without tie, glasses and moustache, in a red T-shirt, with a bigger head."""
    k = Uncle()
    for o in list(k.root.children_recursive):
        n = o.name.split(".")[0]
        if n in ("moustache", "tie", "pen", "pocket", "rim", "temple", "bridge", "collar"):
            bpy.data.objects.remove(o)
    ts, sh = mat("kshirt", "#25B8A5", .75, sheen=.3, bump=(26, .28, .012)), mat("kpant", "#D9483B", .8, sheen=.3)
    for o in k.root.children_recursive:
        if o.type == "MESH" and o.data.materials:
            nm = o.data.materials[0].name
            if nm in ("shirt", "pant"):
                o.data.materials[0] = ts if nm == "shirt" else sh
    k.mats = {**k.mats, "shirt": ts, "pant": sh}
    k.head.scale = (1.28,) * 3
    return k


def build():
    fresh()
    O["day"] = sky()
    camera(sun=3.2, sun_rot=(.80, 0, -.5))
    bpy.context.scene.world = O["day"]
    world(); car()
    basics()
    follow_button()
    box("pole", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    extras()
    streaks("sparks", np.zeros((90, 3)), np.ones((90, 3)), np.full(90, 1e-5), mat("spark", "#FFC24A", .5, emit=14))
    O["man"], O["kid"] = Uncle(), child()
    b = O["belt"] = empty("belt", O["man"].tor)
    b.location = (-.12, -.06, .52)
    q = np.linspace(0, 1, 14)
    strap = np.stack([.27 * q, -.045 - .115 * np.sin(q * 2.35) ** .8, -.44 * q], 1)
    tube("strap", strap, [.034] * 14, mat("strapm", "#2B2F38", .6), b, 10, flat=.22, up=(0, -1, .3))
    G["belt"] = b.children_recursive
    G["buckle"] = [box("bk", (.07, .05, .10), (.17, -.13, .06), mat("bkm", "#D8232A", .3, coat=.6), O["man"].tor, .015)]


# ------------------------------------------------------------------ placing things in the car
CAR = [Vector((0, 0, 0)), Quaternion()]
SEAT, YAW = Vector((.17, -.38, .30)), [.9]


def place(x, z, tilt=0., roll=0., inside=None, doors=False, y=0.):
    """Car at x, wheel height z, nose down by tilt; inside = height of the water in the cabin (world z)."""
    q = Euler((roll, tilt, 0)).to_quaternion()
    CAR[0], CAR[1] = Vector((x, y, z)), q
    put(O["car"], CAR[0], q, 1)
    for o in G["doors"]:
        o.hide_render = not doors
    for o in G["panes"]:
        o.hide_render = not doors
        put(o, (0, 0, 0), (0, 0, 0), 1)
    P2 = [(CAR[0] + q @ Vector((a, 0, b))) for a, b in CABIN]
    poly = [(p.x, p.z) for p in P2]
    cut = [a[0] + (0 - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if a[1] * b[1] < 0]
    lake_top((min(cut), max(cut)) if inside is not None and len(cut) > 1 else None)
    inside = -99 if inside is None else inside
    out_ = []
    for a, b in zip(poly, poly[1:] + poly[:1]):          # keep what is under the level
        if a[1] <= inside:
            out_.append(a)
        if (a[1] - inside) * (b[1] - inside) < 0:
            u = (inside - a[1]) / (b[1] - a[1])
            out_.append((a[0] + u * (b[0] - a[0]), inside))
    if len(out_) < 3:
        out_ = [(0, -300), (.01, -300), (0, -300.01)]
    v = np.array(out_ + out_[:1])
    L = np.append(0, np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=1)))
    s = np.unique(np.concatenate([L[:-1], np.linspace(0, L[-1], 64)[:-1]]))
    s = s[np.linspace(0, len(s) - 1, 60).astype(int)]
    X, Z = np.interp(s, L, v[:, 0]), np.interp(s, L, v[:, 1])
    V = [(a, y + c, b) for c in (-.76, .74) for a, b in zip(X, Z)]
    dyn("inwater", V, [tuple(range(60)), tuple(range(60, 120))[::-1]] + [(i + 60, (i + 1) % 60 + 60, (i + 1) % 60, i) for i in range(60)], mat("inw", "#2F9FE0", .08, coat=1, alpha=.42))


def at(p):
    return CAR[0] + CAR[1] @ Vector(p)


def sit(who, p, seat=SEAT, yaw=.9, k=1., dz=0.):
    q = CAR[1] @ Euler((0, 0, yaw)).to_quaternion()
    YAW[0] = yaw
    O[who].pose(p)
    put(O[who].root, at((seat[0], seat[1], seat[2] + dz)), q, k)


def reach(p, seat=SEAT, yaw=.9, k=1.):
    """A point in the car, as the sitting man sees it."""
    v = Euler((0, 0, -yaw)).to_quaternion() @ (Vector(p) - Vector(seat))
    return tuple(v / k)


SITTING = P(hip=(0, .02, .40), lean=(-.06, 0, 0), fl=(-.13, -.56, .10), fr=(.13, -.56, .10), flp=-.25, frp=-.25, kl=(-.1, -.3, 1), kr=(.1, -.3, 1), hl=(-.24, -.42, .74), hr=(.24, -.42, .74))


def driving(t, yaw=.9, **k):
    a = reach((.62, -.55, 1.12), yaw=yaw)
    b = reach((.62, -.21, 1.12), yaw=yaw)
    return P(SITTING, hl=b, hr=a, sl="fist", sr="fist", **k)


def scared(t, base=SITTING, **k):
    q = t * 17
    return P(base, **{**dict(hl=(-.40, -.22, 1.42 + .08 * math.sin(q)), hr=(.36, -.24, 1.42 + .08 * math.sin(q + 2)), hld=(-.2, 0, 1), hrd=(.2, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open",
             el=(-.8, .3, -.4), er=(.8, .3, -.4), blink=-.1, brow=1.1, anger=-.7, mw=.058, mo=.75 + .12 * math.sin(t * 21), ms=-.25, look=(.5 * math.sin(t * 6), 0), head=(-.05, .06 * math.sin(t * 9), -.35 + .2 * math.sin(t * 5))), **k})


KS, KK = Vector((-.92, -.38, .42)), .74


def kid(p, yaw=.55):
    sit("kid", p, KS, yaw, KK)


KSCARED = lambda t: scared(t + 1.7, SITTING, head=(0, .05 * math.sin(t * 8), 0), look=(.3 * math.sin(t * 4), 0))


def reset(t):
    hide_basics()
    for k in O:
        if (k[:2] in ("sp", "sh", "bu") and k[2:].isdigit()) or k in ("card0", "card1", "card2", "card3", "cross", "watch", "phone", "tool", "ring", "fish"):
            put(O[k], (0, 500, -500), None, 1e-4)
    put(O["btn_h"], (0, 500, -500))
    put(O["belt"], None, None, 1)
    for n in ("man", "kid"):
        O[n].pose(STAND)
        put(O[n].root, (0, 500, -500), (0, 0, 0), 1)


def card(i, txt, s, loc, size=.42, a=1., wide=None, rot=(0, 0, 0)):
    """Navy card with one line of text, i = card number, s = which text object."""
    say(s, txt)
    w_ = wide or (.62 * len(txt) + .7) * size
    put(O[f"card{i}"], loc, rot, (max(w_ * a, 1e-4), 1, max(size * 4.1 * a, 1e-4)))
    put(O[s + "_h"], Vector(loc) + Vector((0, -.10, -.10 * size)), rot, max(size * a, 1e-4))


SPV = np.random.default_rng(5)
SPV = np.stack([SPV.normal(size=46) * 2.0, SPV.uniform(-1, .6, 46), SPV.uniform(1.5, 6.5, 46), SPV.uniform(.04, .13, 46)], 1)


def splash(x, a, k=1.):
    for i, (vx, vy, vz, s) in enumerate(SPV):
        z = vz * k * a - 6.5 * a * a
        put(O[f"sp{i}"], (x + vx * a * k * 1.1 + np.sign(vx) * 1.0, -.8 + vy * a * .5, z), None, s * k * pop(a / .1) if a > 0 and z > -.15 else 1e-4)


def bubbles(t, x, z, k=1., wide=1.6):
    for i in range(24):
        a = (t * .55 + i / 24 * 1.0 + .37 * i) % 1
        y = lerp(z, -.05, a)
        put(O[f"bu{i}"], (x + wide * math.sin(i * 2.4) + .08 * math.sin(t * 7 + i), -1.15 + .25 * math.cos(i * 1.7), y), None, k * (.025 + .045 * ((i * 7) % 5) / 5) * (1 if y < -.06 else 1e-3))


def bob(t, a=.04):
    return a * math.sin(t * 2.6)


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    go = d * .50
    v = 11.5
    if t < go:
        x, z, tl = -8.1 - v * (go - t), .76 + .02 * math.sin(t * 40), 0
    else:
        u = t - go
        x = -8.1 + v * u - 3.2 * u * u
        z = .76 + (0 if x < -4.2 else 0)
        f = max(0, u - .26)
        z = .76 + 1.0 * f - 7.5 * f * f
        tl = min(.30, 1.0 * f)
    land = go + .26 + .565
    if t > land:
        u = t - land
        xl = -8.1 + v * (.825) - 3.2 * .825 ** 2
        x, z, tl = xl + .8 * out(u / .8), -.92 - .45 * math.sin(min(u, .9) * 3.4) * math.exp(-u), .30 * math.exp(-u * 2)
    place(x, z, tl, doors=True, inside=-.45 if t > land else None)
    sit("man", driving(t, brow=.6, mo=.3, ms=.9) if t < go else scared(t))
    kid(KSCARED(t) if t > go else P(SITTING, ms=1, mo=.4, mw=.06))
    splash(-.1, t - land, 1.35)
    cx = lerp(max(x - .2, -9.5) if t < go else x - .2, .0, ease((t - go) / .8))
    q = ease((t - go) / .8)
    cam((cx + 1.6, -13.5, lerp(3.2, 2.4, q)), (cx + .3, 0, lerp(2.0, .9, q)), 38, .07 * math.exp(-max(0, t - land) * 4) if t > land else 0, t)


def shot_b(t, d):
    k = t / d
    place(0, -.88 + bob(t), .05, .03 * math.sin(t * 3), inside=-.40)
    sit("man", scared(t))
    kid(KSCARED(t))
    e = ease(t / d)
    cam((lerp(.9, .5, e), lerp(-6.6, -5.2, e), lerp(1.3, 1.0, e)), (.0, 0, lerp(.55, .62, e)), 38, .01, t)
    q = pop((t - w("b", 3)) / .3)
    put(O["q_h"], (.95, -1.0, 1.62), (0, .15 * math.sin(t * 6), 0), .95 * q)
    bubbles(t, 0, -1.2, .7)


def shot_c(t, d):
    k = ease(t / d)
    place(0, lerp(-.90, -1.18, k) + bob(t), lerp(.05, .15, k), inside=lerp(-.42, -.30, k))
    sit("man", scared(t, look=(0, .3)) if t > w("c", 4) else P(driving(t), look=(-.5, 0), head=(0, 0, -.6), brow=.6, mo=.3, mw=.045, ms=-.3, blink=blinkt(t, .5)))
    kid(KSCARED(t))
    e = ease((t - .2) / 2.0)
    cam((lerp(2.6, .4, e), lerp(-9.5, -11.0, e), lerp(1.2, 1.7, e)), (.05, 0, lerp(.1, .75, e)), 38, 0, t)
    bubbles(t, 0, -1.6)
    a = pop((t - w("c", 6)) / .3)
    put(O["watch"], (-1.25, -1.0, 2.75), (0, .06 * math.sin(t * 30) * (t > w("c", 8)), 0), 1.05 * a)
    put(O["hand"], (0, -.11, 0), (0, t * 2.2, 0))
    b = pop((t - w("c", 7)) / .3)
    card(0, "1 MINUTE", "big", (.75, -1.0, 2.75), .56, b, 2.7)


def shot_d(t, d):
    sh = .015 * math.sin(t * 50) * (t < w("d", 4, True))
    place(0, -1.16 + bob(t, .02), .10, sh, inside=-.42, doors=True)
    push = .5 + .5 * math.sin(t * 9)
    a, b = reach((.42, -.70, 1.14 + .03 * push), yaw=.35), reach((.02, -.70, 1.20 + .03 * push), yaw=.35)
    sit("man", P(SITTING, hip=(0, .10 - .04 * push, .42), lean=(.02 + .08 * push, 0, 0), hl=b, hr=a, sl="open", sr="open", hld=(0, 0, 1), hrd=(0, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), blink=.55, brow=-.2, anger=1, mo=.3, ms=-.7, mw=.055, head=(-.05, .05 * math.sin(t * 9), 0)), yaw=.35)
    kid(KSCARED(t))
    e = ease(t / d)
    cam((lerp(1.2, 5.0, e), lerp(-6.2, -5.9, e), lerp(1.3, 2.3, e)), (lerp(.25, -.10, e), -.9, lerp(.12, .20, e)), 38, .006, t)
    for i in range(3):
        a = pop((t - w("d", 4) - .08 * i) / .25)
        put(O[f"ar{i}"], (-.62 + .78 * i, -1.95 + .12 * math.sin(t * 10), -.52), FORWARD @ Euler((0, 0, .75)).to_quaternion(), .72 * a)
    b = pop((t - w("d", 8)) / .3)
    card(0, "SAIKDON KILO!", "big", (.25, -.9, 1.40), .34, b, 2.55, (0, 0, .60))
    x = pop((t - w("d", 2)) / .2) * (1 - ease((t - w("d", 4)) / .2))
    put(O["cross"], (.35, -1.80, -.42), (0, 0, .3), .48 * max(x, 1e-3))


def shot_e(t, d):
    k = t / d
    place(0, -1.12 + bob(t, .02), .11, inside=lerp(-.42, -.18, k))
    hp = (.255, -.10, 1.20)
    no = w("e", 3) + .1
    sit("man", P(SITTING, hr=hp, hrd=(-.15, .0, 1), hrn=(-1, 0, 0), sr="fist", er=(1, .1, -.5), hl=(-.34, -.36, .98), hld=(-.3, -.6, .6), hln=(0, -.4, 1), sl="open", mo=.25 + .25 * abs(math.sin(t * 12)), ms=-.4, brow=1, anger=-.8, mw=.05,
                 look=(.3 * math.sin(t * 3), .1), head=(0, -.10, -.30)), yaw=.55)
    r = O["man"].root
    v = r.location + r.rotation_quaternion @ Vector((.222, -.10, 1.235))
    put(O["phone"], v, r.rotation_quaternion @ Euler((0, .1, math.pi / 2)).to_quaternion(), 1.25)
    kid(KSCARED(t))
    e = ease(t / d)
    cam((lerp(.7, .4, e), lerp(-5.0, -6.0, e), lerp(.9, .8, e)), (lerp(.2, .0, e), 0, lerp(.40, .32, e)), 38, .005, t)
    a = pop((t - w("e", 1)) / .22)
    put(O["cross"], (.72, -1.2, 1.28), (0, .06 * math.sin(t * 12), 0), .42 * a)
    put(O["watch"], (-.62, -1.2, 1.30), (0, .10 * math.sin(t * 30), 0), .52 * pop((t - no) / .3))
    put(O["hand"], (0, -.11, 0), (0, t * 7, 0))
    bubbles(t, 0, -1.5, .7)


def shot_f(t, d):
    c = w("f", 4, True) + .02
    place(0, -.98 + bob(t, .02), .07, inside=-.55)
    look = P(SITTING, hr=(.20, -.24, .52), hrd=(-.3, .3, -1), hrn=(0, .4, .5), sr="fist", hl=(-.30, -.36, .66), head=(.32, 0, .05), look=(.2, -.8), brow=.2, anger=.4, mo=.05, ms=.2)
    free = P(SITTING, hr=(.46, -.30, 1.20), hl=(-.46, -.30, 1.20), hld=(-.5, 0, 1), hrd=(.5, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open", ms=1, mo=.6, mw=.065, brow=.8, head=(-.05, 0, 0))
    sit("man", seq(t, (0, P(look, hr=(.34, -.30, .80), hrd=None)), (.45, look), (c, look), (c + .28, free)), yaw=.25)
    kid(P(SITTING, ms=.3, mo=.2, look=(.5, 0), blink=blinkt(t, .8)))
    r = ease((t - c) / .28)
    put(O["belt"], None, None, max(1 - r, 1e-3))
    e = ease(t / d)
    cam((.55, lerp(-3.9, -4.5, ease((t - c) / .4)), .85), (.22, 0, lerp(.28, .36, e)), 38, 0, t)
    card(0, "1. BELT", "big", (.22, -1.0, .98), .21, pop((t - w("f", 2)) / .3), 1.05)


def shot_g(t, d):
    op = w("g", 2)
    place(0, -.98 + bob(t, .02), .07, inside=-.38, doors=True)
    k = ease((t - op) / 1.1)
    put(O["panef"], (0, 0, -.86 * k))
    b = reach((.70, -.66, .98), yaw=.45)
    p = P(SITTING, hip=(0, -.02, .44), hr=b, sr="point", hl=(-.34, -.30, .80), look=(.4, -.5), head=(.12, 0, .1), brow=.3, mo=.15, ms=.2)
    h = P(SITTING, hip=(0, -.06, .46), lean=(.10, 0, 0), hr=(.44, -.42, 1.22), hrd=(.2, -.5, 1), hrn=(0, -1, 0), sr="thumb", hl=(-.34, -.30, .80), ms=1, mo=.55, mw=.066, brow=.8, look=(0, 0), blink=blinkt(t, op + 2.2))
    sit("man", seq(t, (0, p), (op + .9, p), (op + 1.25, h)), yaw=.40)
    kid(P(SITTING, ms=1, mo=.4, mw=.06, hl=(-.36, -.2, 1.35), hr=(.36, -.2, 1.35), hld=(0, 0, 1), hrd=(0, 0, 1), sl="open", sr="open") if t > op + .8 else KSCARED(t))
    e = ease(t / d)
    cam((lerp(1.2, .3, e), lerp(-5.4, -4.9, e), lerp(1.1, .95, e)), (.12, 0, lerp(.30, .42, e)), 38, 0, t)
    card(0, "2. KHIDKI", "big", (.15, -1.0, 1.32), .28, pop((t - w("g", 2)) / .3), 1.85)
    a = pop((t - op) / .25) * (1 - ease((t - op - 1.3) / .25))
    put(O["ay0"], (.62, -1.1, .28 + .08 * math.sin(t * 11)), DOWN, .42 * max(a, 1e-3))


def shot_h(t, d):
    hit = w("h", 7) + .05
    nx = w("h", 8)
    place(0, -1.06 + bob(t, .015), .08, inside=-.36, doors=True)
    C = (.05, -.79, 1.13)                                # rear lower corner of the driver's window
    u = t - hit
    O["panef"].hide_render = u > 0
    tip = reach((C[0], C[1] + .22, C[2]), yaw=.30)
    back = reach((C[0] + .05, C[1] + .50, C[2] + .16), yaw=.30)
    base = P(SITTING, hip=(0, -.02, .46), sr="fist", hrd=(0, -.35, 1), hrn=(-1, 0, 0), hl=(-.36, -.24, .90), er=(1, .3, -.3), look=(-.1, -.3), anger=.9, brow=.0, mo=.2, ms=-.2, mw=.05)
    ready, strike = P(base, hr=back), P(base, hr=tip, mo=.6)
    glad = P(base, hr=(.42, -.30, 1.25), hl=(-.42, -.30, 1.25), hld=(-.2, 0, 1), hln=(0, -1, 0), sl="open", ms=1, mo=.6, mw=.066, anger=0, brow=.9, look=(0, 0))
    p = seq(t, (0, ready), (hit - .16, ready), (hit, strike), (hit + .25, strike), (hit + .55, glad))
    if nx < t:
        p = P(p, look=(.9, .1), head=(0, 0, .45))
    sit("man", p, yaw=.30)
    r = O["man"].root
    hv = r.location + r.rotation_quaternion @ Vector(p["hr"])
    dr = (at(C) - hv).normalized() if t < hit + .3 else Vector((0, -.4, 1)).normalized()
    put(O["tool"], hv + dr * .06, Vector((0, 0, 1)).rotation_difference(dr), 1.1)
    kid(KSCARED(t) if u < 0 else P(SITTING, ms=1, mo=.4, mw=.06))
    g = pop((t - w("h", 3)) / .3) * (1 - ease(u / .15))
    put(O["ring"], at((C[0], -.84, C[2])), None, max(g, 1e-3) * (1.05 + .15 * math.sin(t * 12)))
    rg = np.random.default_rng(11)
    for i in range(40):
        x, z = rg.uniform(-.2, .8), rg.uniform(1.05, 1.75)
        vx, vy, vz, w1 = rg.normal() * .6, -rg.uniform(.2, 1.0), rg.uniform(0, 1.6), rg.normal() * 9
        if 0 < u < 1.3:
            q = at((x, -.78, z))
            put(O[f"sh{i}"], (q.x + vx * u, max(q.y + vy * u, -1.6), q.z + vz * u - 4.0 * u * u), (w1 * u, w1 * .7 * u, w1 * u), 1.5 * (1 - ease((u - .9) / .4)) + 1e-3)
    e = ease((t - nx + .25) / .6)
    cam((lerp(1.3, 4.4, e), lerp(-4.9, -5.6, e), lerp(1.0, 1.9, e)), (lerp(.18, .35, e), lerp(0, -.1, e), lerp(.32, .38, e)), 38, .03 * max(0, 1 - abs(u) / .2), t)
    put(O["cross"], at((.92, -.05, 1.52)), (0, 0, .70), .48 * max(1e-3, pop((t - nx) / .25)))
    a = pop((t - .1) / .3) * (1 - e)
    card(0, "KONA TODO", "big", (.30, -1.0, 1.26), .25, max(a, 1e-3), 1.7)


def swim(t, s=0.):
    q = t * 7 + s
    return P(hip=(0, 0, .84), hl=(-.50, -.18 + .08 * math.sin(q), 1.36 + .06 * math.sin(q)), hr=(.50, -.18 + .08 * math.cos(q), 1.36 + .06 * math.cos(q)), hld=(-1, -.2, .1), hrd=(1, -.2, .1), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open",
             fl=(-.16, .10, .10 + .08 * math.sin(q)), fr=(.16, .10, .10 - .08 * math.sin(q)), flp=.7, frp=.7, ms=1, mo=.55, mw=.062, brow=.7, head=(-.10, .06 * math.sin(q * .5), 0), blink=blinkt(t, 1.4))


def shot_i(t, d):
    place(0, -1.10 + bob(t, .015), .10, inside=-.30, doors=True)
    for o in G["panes"]:
        put(o, (0, 0, -.86))
    k0, m0 = w("i", 1) - .1, w("i", 4)
    def go(who, s, a, hole, end, scale, yaw):
        p0, p1, p2 = at(s), at(hole), Vector(end)
        if a < .45:
            q = ease(a / .45)
            p = p0.lerp(p1, q)
        else:
            q = ease((a - .45) / .55)
            p = p1.lerp(p2, q)
            p.z += .30 * math.sin(q * math.pi)
        return p
    a = min(1, max(0, (t - k0) / 1.1))
    fly = P(swim(t), hl=(-.18, -.30, 1.75), hr=(.18, -.30, 1.75), hld=(0, -.3, 1), hrd=(0, -.3, 1), fl=(-.1, .25, .15), fr=(.1, .25, .15))
    if a <= 0:
        kid(P(SITTING, ms=.8, mo=.4, mw=.06, look=(.2, 0)), .3)
    else:
        v = go("kid", (-.80, -.38, .55), a, (-.72, -.85, .85), (-.95, -1.25, -.86 + bob(t + .5)), KK, 0)
        O["kid"].pose(mix(P(fly), swim(t, 1), ease((a - .6) / .4)))
        put(O["kid"].root, v, (.75 * math.sin(a * math.pi), 0, 0), KK)
    b = min(1, max(0, (t - m0) / 1.1))
    if b <= 0:
        h = P(SITTING, hip=(0, .0, .44), hl=(-.62, -.22, .95), hld=(-1, -.2, .2), sl="open", hln=(0, -.3, 1), hr=(.36, -.3, .8), ms=.6, mo=.5, mw=.06, look=(-.8, 0), head=(0, 0, -.55), brow=.7)
        sit("man", h, yaw=.3)
    else:
        v = go("man", (.22, -.38, .40), b, (.32, -.85, .70), (.62, -1.25, -1.16 + bob(t)), .95, 0)
        O["man"].pose(mix(P(fly), swim(t), ease((b - .6) / .4)))
        put(O["man"].root, v, (.75 * math.sin(b * math.pi), 0, 0), .95)
    for c, x in ((t - k0 - .95, -.95), (t - m0 - .95, .62)):
        if 0 < c < .9:
            splash(x, c, .5)
    e = ease(t / d)
    cam((lerp(-.9, .5, e), lerp(-6.8, -7.4, e), lerp(1.2, 1.5, e)), (lerp(-.35, .0, e), 0, lerp(.35, .55, e)), 38, 0, t)
    card(0, "3. PEHLE BACHCHE", "big", (lerp(-.35, 0, e), -1.0, 2.12), .24, pop((t - w("i", 1)) / .3), 2.6)


def shot_j(t, d):
    k = ease(t / d)
    lv = lerp(-.35, -.02, k)
    place(0, lerp(-1.40, -1.62, k) + bob(t, .015), .12, inside=lv)
    idle = P(SITTING, hl=(-.10, -.24, .70), hr=(.10, -.27, .74), hld=(1, 0, .1), hrd=(-1, 0, .1), hln=(0, 1, 0), hrn=(0, 1, 0), el=(-1, .1, -.3), er=(1, .1, -.3), blink=.42, brow=.2, ms=.3, look=(0, .6), head=(-.15, 0, 0))
    b = w("j", 6)
    sit("man", seq(t, (b, idle), (b + .3, scared(t, look=(0, -.5)))), yaw=.5)
    e = ease(t / d)
    cam((lerp(1.0, .4, e), lerp(-5.6, -6.8, e), lerp(.8, 1.0, e)), (.0, 0, lerp(.0, .35, e)), 38, 0, t)
    bubbles(t, 0, -1.7, 1.1)
    x = pop((t - w("j", 4)) / .25)
    card(0, "FILMY IDEA", "big", (0, -1.2, 1.55), .32, pop((t - w("j", 7)) / .3), 2.35)
    put(O["cross"], (-.62, -1.85, .02), (0, .05 * math.sin(t * 9), 0), .50 * max(x, 1e-3))


CHEER = lambda t, s=0.: P(hl=(-.42, -.12, 1.50 + .10 * math.sin(t * 9 + s)), hr=(.42, -.12, 1.50 + .10 * math.sin(t * 9 + s)), hld=(-.2, 0, 1), hrd=(.2, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="fist", sr="fist", el=(-.8, .3, -.3), er=(.8, .3, -.3),
                          ms=1, mo=.6, mw=.066, brow=.8, head=(-.05, .05 * math.sin(t * 5), 0), blink=blinkt(t, 1.6))


def shot_k(t, d):
    place(3, -2.6, .1)
    H = .78
    O["man"].pose(talk(t, "k", CHEER(t)))
    put(O["man"].root, (BX - .42, -.6, H), (0, 0, .1), .95)
    O["kid"].pose(CHEER(t, 1.5))
    put(O["kid"].root, (BX + .48, -.75, H + .16 * abs(math.sin(t * 6))), (0, 0, -.1), KK)
    for i, (s, tx, n) in enumerate((("big", "1. BELT", 2), ("tag", "2. KHIDKI", 3), ("tag2", "3. BACHCHE", 4), ("sub", "4. BAHAR!", 5))):
        a = pop((t - w("k", n)) / .3)
        card(i, tx, s, (BX, -.9, H + 3.62 - .43 * i), .27, max(a, 1e-3), 2.2)
    e = ease(t / d)
    cam((BX + lerp(.7, -.1, e), lerp(-7.4, -6.9, e), 2.3), (BX, 0, H + 1.72), 38, 0, t)


def shot_l(t, d):
    """Button on the bank; a fish lands on his head at the end."""
    place(3, -2.6, .1)
    H, X = .78, BX
    pr = w("l", 9) + .02
    fall = pr + 1.15
    put(O["btn_h"], (X + .74, -.70, H + 1.42), (0, 0, -.06), 1)
    press_button(t, pr)
    p = follow_act(t, "l", 7, pr)
    u = t - fall
    if u > -.05:
        p = seq(t, (fall - .05, p), (fall + .08, P(DAZED, hip=(0, 0, .74), hl=(-.40, -.2, 1.0), hr=(.40, -.2, 1.0), hld=(-1, 0, .3), hrd=(1, 0, .3), fl=(-.13, 0, 0), fr=(.13, 0, 0), flp=0, frp=0, kl=None or (-.12, -1, 0), kr=(.12, -1, 0), lean=(0, 0, 0), head=(.12, 0, 0), look=(0, .9))))
    O["man"].pose(p)
    put(O["man"].root, (X, -.70, H), (0, 0, .10), .95)
    O["kid"].pose(P(STAND, ms=1, mo=.4 + .3 * (u > .1), mw=.062, look=(.7, .5), brow=.8 * (u > 0), blink=blinkt(t, .7, 2.6), head=(-.05, 0, .35)))
    put(O["kid"].root, (X - .80, -.35, H), (0, 0, .2), KK)
    top = H + 1.86
    if t > fall - .5:
        z = top + (max(0, -u) * 6.0 if u < 0 else .12 * abs(math.sin(u * 9)) * math.exp(-u * 3))
        put(O["fish"], (X + .02, -.72, z), (0, .25 * math.sin(t * 22), .2), 1.15)
    if u > 0:
        splash(X, u, .22)
        for i in range(46):
            o = O[f"sp{i}"]
            put(o, (X + (o.location.x - X - math.copysign(1.0, SPV[i][0])) * 1.6, -.8, o.location.z + top - .05), None, .035 * (1 - ease(u / .6)) + 1e-4)
    k = ease((t - w("l", 7)) / .7)
    e = ease((t - pr - .2) / .6)
    c1 = lerp(np.array(lerp((-.05, -4.1, 1.45), (.42, -3.4, 1.5), k)) if False else np.array((-.05, -4.4, 1.45)) * (1 - k) + np.array((.42, -3.6, 1.5)) * k, np.array((.15, -4.9, 1.6)), e)
    c2 = lerp(np.array((.20, 0, 1.20)) * (1 - k) + np.array((.38, 0, 1.28)) * k, np.array((.15, 0, 1.25)), e)
    cam((X + c1[0], -.6 + c1[1], H + c1[2]), (X + c2[0], -.6, H + c2[2]), 38, 0, t)


def shot_cover(t, d):
    place(0, -1.02, .16, inside=-.35, doors=True)
    for o in G["panes"]:
        put(o, (0, 0, -.86))
    sit("man", scared(.33, mo=1.0, hip=(0, -.10, .48), lean=(.12, 0, 0)), yaw=.25)
    kid(P(KSCARED(.4), hip=(0, -.05, .48)), .1)
    bubbles(.6, 0, -1.6, 1.3)
    cam((1.6, -8.4, 1.3), (.05, 0, .72), 38)


def COVER(f, font):
    return [("GAADI PAANI", 300, "white", font(150)), ("MEIN GIR JAYE?", 460, YEL, font(138))]


def state(name, t, d):
    reset(t)
    for b in G["belt"] + G["buckle"]:                    # he has opened it from shot g on
        b.hide_render = name in "ghijkl"
    globals()["shot_" + name](t, d)


def events():
    S = START
    d = S["b"]
    e = [(.0, "wind", .5, d * .5), (d * .5, "screech", .35), (d * .5 + .30, "whoosh", .7), (d * .5 + .825, "splash", 1)]
    e += [(S["b"] + w("b", 3), "pop", .7), (S["c"] + w("c", 6), "pop", .6), (S["c"] + w("c", 7), "ding", .6), (S["c"] + .1, "splash", .25)]
    e += [(S["d"] + .2 * i + .1, "clunk", .35) for i in range(4)] + [(S["d"] + w("d", 2), "pop", .6), (S["d"] + w("d", 4), "whoosh", .6), (S["d"] + w("d", 8), "clunk", .5)]
    e += [(S["e"] + w("e", 1), "pop", .7), (S["e"] + w("e", 3) + .1, "ding", .4)]
    e += [(S["f"] + w("f", 2), "pop", .5), (S["f"] + w("f", 4, True), "snap", .6)]
    e += [(S["g"] + w("g", 2), "drillfx", .25, 1.1), (S["g"] + w("g", 2), "pop", .5), (S["g"] + w("g", 2) + 1.3, "shine", .5)]
    e += [(S["h"] + w("h", 3), "pop", .5), (S["h"] + w("h", 7) + .05, "crash", .7), (S["h"] + w("h", 8), "pop", .7)]
    e += [(S["i"] + w("i", 1), "whoosh", .6), (S["i"] + w("i", 1) + .85, "splash", .5), (S["i"] + w("i", 4), "whoosh", .6), (S["i"] + w("i", 4) + .95, "splash", .5)]
    e += [(S["j"] + w("j", 4), "pop", .7), (S["j"] + w("j", 7), "clunk", .4)]
    e += [(S["k"] + w("k", n), "pop", .7) for n in (2, 3, 4, 5)] + [(S["k"], "birds", .25)]
    pr = S["l"] + w("l", 9)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + .75, "whoosh", .5), (pr + 1.15, "boing", .7), (pr + 1.15, "splash", .3)]
    return e
