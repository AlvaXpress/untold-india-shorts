"""Electric shock: a sunny cut-open kitchen, a big hand that can't let go, a street with a fallen power line."""
from pathlib import Path
from props import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"b": .2, "c": .2, "d": .1, "g": .15, "k": .15}, splits={"i": lambda: w("i", 7) - .06}, tail=2.6)
H, R = 300.0, 600.0                                     # big hand, street
SETS, FAR = {}, (0, 500, -500)
SOCK, BOARD = Vector((.20, 1.86, 1.22)), Vector((1.42, 1.86, 1.62))
BH = Vector((-.62, -.15, 0))                            # where the man with the wire stands
NZ = 6                                                  # lightning bolts


def on_set(name):
    have = {o for s in SETS.values() for o in s}
    SETS[name] = [o for o in bpy.data.objects if o not in have and o.type not in ("LIGHT", "CAMERA")]


def show(name, power=True):
    for n, objs in SETS.items():
        for o in objs:
            if o.type != "EMPTY":
                o.hide_render = n not in (name, "common")
    k = 1. if power else .72
    O["sun"].data.energy, O["fill"].data.energy = 3.1 * k, (1.1 if name == "kitchen" else .7) * k
    O["bulb"].data.energy = 45 * (name == "kitchen") * power
    O["bulbon"].hide_render, O["bulboff"].hide_render = name != "kitchen" or not power, name != "kitchen" or power


# ------------------------------------------------------------------ building
def kitchen():
    wall, trim = mat("kwall", "#F3D27A", .9, bump=(3, .12, .02), vary=(1.1, "#EBC462", .7)), mat("ktrim", "#FFF8E8", .7)
    brick, wood = mat("brick", "#A9573A", .9, bump=(9, .5, .03), vary=(7, "#8A4129", .8)), mat("wood", "#9A5B2C", .6, bump=(12, .2, .005, (1, 8, 8)), vary=(9, "#6F3D1A", .7, (.5, 8, 8)))
    a, b = mat("tileA", "#F4EFE4", .35, coat=.4), mat("tileB", "#5FA8A0", .35, coat=.4)
    box("kfloor", (4.7, 3.9, .14), (0, .15, -.10), brick, None, .01)
    for i in range(9):
        for j in range(7):
            box("tile", (.51, .51, .05), (-2.08 + .52 * i, -1.42 + .52 * j, -.025), (a, b)[(i + j) % 2], None, .008)
    box("kback", (4.7, .16, 3.2), (0, 2.02, 1.6), wall, None, .01)
    for s in (-1, 1):
        box("kside", (.16, 3.7, 3.2), (s * 2.33, .19, 1.6), wall, None, .01)
        box("kcut", (.20, .05, 3.2), (s * 2.33, -1.68, 1.6), brick, None, .01)
    box("kroof", (5.0, 3.9, .18), (0, .17, 3.29), brick, None, .02)
    # splash tiles, counter, cupboards
    for i in range(6):
        for j in range(3):
            box("sp_", (.30, .03, .24), (-2.08 + .315 * i, 1.93, 1.10 + .255 * j), (a, mat("tileC", "#E9785A", .35, coat=.4))[(i + j) % 2], None, .008)
    teal, steel = mat("cup", "#2F8C86", .5, coat=.3), mat("carsteel", "#D5DADF", .30, metal=1)
    box("cnt", (1.95, .72, .88), (-1.27, 1.55, .44), teal, None, .02)
    box("ctop", (2.05, .80, .08), (-1.25, 1.53, .92), mat("stone", "#3C4048", .25, coat=.6), None, .02)
    for i in range(3):
        box("cdr", (.56, .03, .70), (-1.92 + .64 * i, 1.18, .45), mat("cupd", "#3AA39B", .5, coat=.3), None, .02)
        cyl("knob", .025, .05, (-1.72 + .64 * i, 1.14, .62), steel, None, 14, "y")
    box("shelf", (1.5, .30, .06), (-1.35, 1.80, 2.25), wood, None, .015)
    for i, c in enumerate(("#E23A2E", "#F4C22B", "#3E8EDB", "#6FBF4B")):
        cyl("jar", .11, .26, (-1.88 + .35 * i, 1.78, 2.41), mat("jar" + c, c, .3, coat=.5), None, 24, "z", .02)
        cyl("jlid", .115, .06, (-1.88 + .35 * i, 1.78, 2.57), steel, None, 24, "z", .01)
    # mixer with a worn wire
    box("mx", (.34, .30, .26), (-.75, 1.45, 1.09), mat("mxr", "#E23A2E", .3, coat=.7), None, .06)
    cyl("mxj", .13, .36, (-.75, 1.45, 1.42), mat("mxg", "#CFE8F2", .1, coat=1, alpha=.45), None, 28, "z", .01, r2=.16)
    cyl("mxl", .15, .06, (-.75, 1.45, 1.62), mat("dark", "#22252B", .4), None, 28, "z", .02)
    cyl("mxk", .05, .05, (-.75, 1.28, 1.08), steel, None, 20, "y")
    cyl("pot", .20, .20, (-1.75, 1.50, 1.08), steel, None, 30, "z", .02)
    cyl("potl", .205, .03, (-1.75, 1.50, 1.20), steel, None, 30, "z", .01)
    # socket and main switch
    box("sock", (.30, .05, .24), SOCK + Vector((0, .05, 0)), ktr := mat("swh", "#FFFFFF", .4, coat=.4), None, .02)
    for x in (-.05, .05):
        cyl("sh", .018, .02, SOCK + Vector((x, .02, .02)), mat("black", "#0B0B0D", .25, coat=.4), None, 12, "y")
    box("mcb", (.56, .12, .66), BOARD + Vector((0, .02, 0)), mat("mcbg", "#8E98A6", .45, metal=.3, coat=.2), None, .03)
    box("mcbf", (.44, .04, .52), BOARD + Vector((0, -.05, 0)), mat("swh", "#FFFFFF"), None, .02)
    h, _ = text("mt", "MAIN", FONT, .13, mat("ared", RED, .35, emit=.35, coat=.3), None, .006, .001)
    put(h, BOARD + Vector((0, -.08, .17))); ANIM.remove(h)
    box("slot", (.13, .02, .28), BOARD + Vector((0, -.075, -.06)), mat("dark", "#22252B"), None, .01)
    l = O["lever"] = empty("lever")
    l.location = BOARD + Vector((0, -.08, -.06))
    box("lv", (.10, .22, .07), (0, -.08, 0), mat("ared", RED), l, .02)
    # window with a sunny view
    box("wv", (.02, .9, .9), (2.23, .5, 1.75), mat("wview", "#9FDCFF", .5, emit=.9), None, 0)
    for dy, dz, sy, sz in ((-.48, 0, .07, 1.0), (.48, 0, .07, 1.0), (0, .48, 1.0, .07), (0, -.48, 1.0, .07), (0, 0, .04, .95)):
        box("wfr", (.10, sy, sz), (2.22, .5 + dy, 1.75 + dz), ktr, None, .01)
    tube("wire", [(0, .2, 3.2), (0, .2, 2.88)], [.012] * 2, mat("black", "#0B0B0D"), None, 8)
    O["bulbon"] = ball("bulb", (.085, .085, .11), (0, .2, 2.80), mat("lampm", "#FFE9B0", .4, emit=5), None)
    O["bulboff"] = ball("bulb", (.085, .085, .11), (0, .2, 2.80), mat("lampx", "#8D8A80", .2, coat=.6), None)
    on_set("kitchen")
    L = bpy.data.lights.new("bulbl", "POINT")
    L.color, L.shadow_soft_size = (1, .85, .62), .12
    O["bulb"] = add("bulbl", L)
    O["bulb"].location = (0, .1, 2.6)


def bighand():
    box("hb", (14, .3, 14), (H, 4, 0), mat("hback", "#1F2F78", .8, emit=.25, bump=(.8, .5, .1), vary=(.4, "#3A2C86", 1)), None, 0)
    skin = bpy.data.materials["skin"]
    f, o = hand_mesh("fist", -1, skin), hand_mesh("open", -1, skin)
    O["hfist"], O["hopen"] = f, o
    s = tube("slv", [(0, 0, -.20), (0, 0, -.03)], [.058, .050], mat("bshirt", "#7A4FD0", .75, sheen=.3, bump=(26, .28, .012)), None, 28)
    O["slv"] = s
    ANIM.append(s)
    on_set("hand")


def street():
    grass = mat("grass", "#5DAA3C", .95, bump=(30, .8, .05), vary=(1.5, "#3F8A2C", .9))
    box("land", (400, 300, 1), (R, 100, -.62), grass, None, 0)
    box("road", (400, 5.2, .06), (R, 0, -.09), mat("road", "#4B5058", .9, bump=(40, .4, .02)), None, 0)
    for i in range(24):
        box("dash_", (1.0, .12, .02), (R - 28 + 2.4 * i, 0, -.05), mat("twhite2", "#F2F2EC", .7), None, 0)
    pm, st = mat("cement", "#B9B5AA", .9, bump=(14, .4, .02)), mat("poststeel", "#3C444E", .4, metal=.6)
    for x in (-3.6, 9.5):
        tube("pole_", [(R + x, 3.4, 0), (R + x, 3.4, 7.4)], [.20, .13], pm, None, 16)
        box("arm_", (.14, 1.9, .14), (R + x, 3.4, 6.7), st, None, .02)
        for y in (-.8, 0, .8):
            cyl("ins", .07, .22, (R + x, 3.4 + y, 6.88), mat("insu", "#8A3B22", .3, coat=.7), None, 16, "z", .02)
    q = np.linspace(0, 1, 30)
    bl = mat("cable", "#17181B", .5, coat=.3)
    for y in (0, .8):
        tube("line_", np.stack([R - 3.6 + 13.1 * q, 3.4 + y + 0 * q, 7.0 - 3.2 * q * (1 - q)], 1), [.030] * 30, bl, None, 8, up=(0, 1, 0))
    p = np.array([(R - 3.6, 2.6, 7.0), (R - 3.45, 2.3, 5.2), (R - 3.3, 1.5, 2.6), (R - 3.1, .7, .6), (R - 2.8, .1, .05), (R - 2.3, -.35, .03), (R - 1.9, -.75, .05)])
    s = np.linspace(0, 6, 60)
    tube("fallen", np.stack([np.interp(s, range(7), p[:, k]) for k in range(3)], 1), [.036] * 60, bl, None, 10, up=(0, 1, .1))
    leaf, tr = mat("leaf", "#2F8F3E", .6), mat("trunk", "#6B4423", .9)
    rg = np.random.default_rng(6)
    for i in range(14):
        x, y, r = rg.uniform(-22, 22), rg.uniform(7, 20), rg.uniform(1.1, 1.9)
        cyl("trunk", .16, 2.4, (R + x, y, 1.0), tr, None)
        for k in range(3):
            ball("crown", (r * (1 - k * .22),) * 2 + (r * .8,), (R + x + .1 * k, y, 2.7 + k * r * .7), leaf, None)
    for i in range(6):
        ball("hill", (rg.uniform(14, 24), 10, rg.uniform(5, 10)), (R - 50 + i * 18, 70, -1), mat(f"hill{i % 2}", ("#7DBB58", "#5E9F4B")[i % 2], .95), None)
    on_set("street")


def person(shirt, pant, big=1.12):
    """Another original grown-up from the same kit, no glasses or moustache."""
    k = child()
    a, b = mat("p" + shirt, shirt, .75, sheen=.3, bump=(26, .28, .012)), mat("p" + pant, pant, .8, sheen=.3)
    for o in k.root.children_recursive:
        if o.type == "MESH" and o.data.materials:
            nm = o.data.materials[0].name
            if nm in ("kshirt", "kpant"):
                o.data.materials[0] = a if nm == "kshirt" else b
    k.mats = {**k.mats, "shirt": a, "pant": b}
    k.head.scale = (big,) * 3
    return k


def extras():
    navy, r, wh, g = mat("navy", "#111C44", .5, coat=.3), mat("ared", RED), mat("twhite", "#FFFFFF", .4, emit=.5), mat("tickg", "#2FD65B", .35, emit=.4, coat=.3)
    for i in range(3):
        O[f"card{i}"] = box("card", (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    for n in ("cross", "cross1", "cross2", "cross3"):
        x = O[n] = empty(n)
        for m, k, y in ((wh, 1.0, .06), (r, .82, 0)):
            for s in (-1, 1):
                b = box("cr", (1.9 * (k + .06), .10, .42 * k), (0, y, 0), m, x, .06)
                b.rotation_quaternion = Euler((0, s * math.pi / 4, 0)).to_quaternion()
    for n in ("tick0", "tick1"):
        c = O[n] = empty(n)
        for m, k, y in ((wh, .13, .06), (g, 0, 0)):
            for (x, z), L_, a in (((-.36, -.16), .72, math.pi / 4), ((.20, .10), 1.45, -math.pi / 4 - .12)):
                b = box("tk", (L_ + k, .10, .26 + k), (x, y, z), m, c, .05)
                b.rotation_quaternion = Euler((0, a, 0)).to_quaternion()
    p = O["phone"] = empty("phone")
    box("ph", (.085, .016, .17), (0, 0, 0), mat("dark", "#22252B", .4), p, .012)
    box("phs", (.075, .004, .15), (0, -.009, 0), mat("screen", "#7FE0FF", .2, emit=1.2), p, .004)
    wood = bpy.data.materials["wood"]
    s = O["stick"] = empty("stick")
    cyl("stk", .026, 1.55, (0, 0, .25), wood, s, 16, "z", .008)
    t = O["stool"] = empty("stool")
    box("stt", (.62, .50, .06), (0, 0, .21), wood, t, .015)
    for x in (-.25, .25):
        for y in (-.18, .18):
            box("stl", (.06, .06, .20), (x, y, .10), wood, t, .01)
    e = O["plug"] = empty("plug")
    box("plb", (.13, .09, .15), (0, 0, 0), mat("dark", "#22252B"), e, .03)
    for x in (-.03, .03):
        cyl("pin", .012, .07, (x, .07, .0), mat("carsteel", "#D5DADF"), e, 10, "y")
    pu = O["puddle"] = empty("puddle")
    wm = mat("pwater", "#3FB4F0", .06, coat=1, alpha=.75)
    for x, y, a, b in ((0, 0, .62, .36), (.42, .10, .34, .22), (-.45, -.08, .30, .20), (.1, -.24, .34, .18)):
        ball("pud", (a, b, .035), (x, y, 0), wm, pu)
    rod = O["rod"] = empty("rod")
    cyl("rd", .045, 1.25, (0, 0, 0), mat("rodm", "#8B929B", .25, metal=1), rod, 20, "z", .01)
    wrist = O["wet"] = empty("wet")
    wh_ = hand_mesh("open", 1, bpy.data.materials["skin"])
    ANIM.remove(wh_)
    wh_.parent = wrist
    for i in range(12):
        O[f"drop{i}"] = ball("drop", (.03, .03, .046), (0, 0, 0), mat("dropm", "#4FC0FF", .08, coat=1, emit=.25), None, True)
    st = O["steth"] = empty("steth")
    dk = mat("dark", "#22252B")
    q = np.linspace(0, 1, 26)
    tube("sth", np.stack([.13 * np.sin(q * math.pi * 2) * 1.05, -.03 - .22 * np.sin(q * math.pi) ** .6, .53 - .22 * np.sin(q * math.pi)], 1), [.020] * 26, dk, st, 10)
    tube("coat", [(0, .01, .10), (0, .01, -.05), (0, .01, -.30)], [.150, .235, .345], mat("p#FFFFFF", "#FFFFFF", .75), st, 30)
    cyl("stc", .05, .04, (0, -.262, .30), mat("carsteel", "#D5DADF"), st, 20, "y", .008)
    bolt = mat("bolt", "#FFF04A", .4, emit=7)
    O["boltm"] = bolt
    for i in range(NZ):
        zig(i, FAR, FAR, 0, 0)
    set_wire([FAR, (0, 500, -499)])
    hz = O["hazard"] = empty("hazard")
    slab("hz", [(-.52, -.42), (.52, -.42), (0, .50)], .02, .06, mat("dark", "#22252B"), hz, .03)
    slab("hz2", [(-.43, -.37), (.43, -.37), (0, .40)], -.02, .05, mat("ayel", YEL, .35, emit=.35, coat=.3), hz, .02)
    slab("hz3", [(.05, .22), (-.12, -.06), (-.01, -.05), (-.05, -.30), (.12, .02), (.01, .01)], -.06, .04, mat("dark", "#22252B"), hz, .004)


def build():
    fresh()
    bpy.context.scene.world = sky()
    camera(sun_rot=(.92, 0, -.42))
    f = bpy.data.lights.new("fill", "SUN")
    f.angle, f.color = 1.5, (.85, .92, 1)
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.35, 0, .5)).to_quaternion()
    O["man"] = Uncle()
    people = [O["man"]]
    O["bhai"], O["doc"] = person("#7A4FD0", "#3A4A5C"), person("#FFFFFF", "#3E6E8E")
    made = set(bpy.data.objects)
    kitchen()
    SETS["kitchen"] = [o for o in SETS["kitchen"] if o not in made]
    keep = list(made)
    SETS["common"] = [o for o in keep if o.type not in ("LIGHT", "CAMERA")]
    bighand(); street()
    basics()
    follow_button()
    box("pole", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    extras()
    O["steth"].parent = O["doc"].tor
    streaks("sparks", np.zeros((90, 3)), np.ones((90, 3)), np.full(90, 1e-5), mat("spark", "#FFC24A", .5, emit=14))
    c = SETS["common"]
    on_set("rest")
    SETS["common"] = c + SETS.pop("rest")


# ------------------------------------------------------------------ wire and lightning
def set_wire(pts, rad=.020):
    p = np.asarray([tuple(q) for q in pts], float)
    s = np.linspace(0, len(p) - 1, 48)
    c = np.stack([np.interp(s, range(len(p)), p[:, k]) for k in range(3)], 1)
    for _ in range(3):                                   # round the corners
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    v, f = grid(tube_v(c, [rad] * 48, 10, up=(.2, .9, .3)))
    dyn("cord", v, f, mat("cordm", "#17181B", .5, coat=.4))


def zig(i, a, b, t, size=.05):
    """Lightning bolt from a to b, new shape every few frames."""
    rg = np.random.default_rng(int(t * 17) * 31 + i)
    a, b = np.array(tuple(a), float), np.array(tuple(b), float)
    d = b - a
    n = np.cross(d, [0, 1, 0])
    n = n / (np.linalg.norm(n) + 1e-9)
    L = np.linalg.norm(d)
    k = 7
    c = [a + d * j / (k - 1) + n * (0 if j in (0, k - 1) else rg.uniform(.10, .20) * L * (1 if j % 2 else -1)) for j in range(k)]
    V = []
    for j, p in enumerate(c):
        h = size * (1 - .75 * abs(2 * j / (k - 1) - 1)) + size * .1
        V += [p + n * h, p + np.array([0, -h * .6, 0]), p - n * h, p + np.array([0, h * .6, 0])]
    F = [(j * 4 + q, j * 4 + (q + 1) % 4, j * 4 + 4 + (q + 1) % 4, j * 4 + 4 + q) for j in range(k - 1) for q in range(4)]
    dyn(f"zig{i}", V, F, O["boltm"])


def bolts(t, at, r=.75, on=True, size=.05, first=0, n=NZ):
    for i in range(first, first + n):
        if not on:
            zig(i, FAR, FAR + np.array((0, 0, .01)) if False else (0, 500, -500.01), 0, 1e-4)
            continue
        rg = np.random.default_rng(int(t * 9) * 7 + i)
        a = (i - first) * 2 * math.pi / n + rg.uniform(-.3, .3)
        u = np.array((math.cos(a), -.35, math.sin(a) * 1.25))
        zig(i, np.array(tuple(at)) + u * r * .55, np.array(tuple(at)) + u * r * rg.uniform(1.0, 1.35), t, size)


# ------------------------------------------------------------------ helpers
def reset(t):
    hide_basics()
    for k in ["card0", "card1", "card2", "cross", "cross1", "cross2", "cross3", "tick0", "tick1", "phone", "stick", "stool", "puddle", "rod", "wet", "hazard", "hfist", "hopen", "slv", "plug"] + [f"drop{i}" for i in range(12)]:
        put(O[k], FAR, (0, 0, 0), 1e-4)
    put(O["btn_h"], FAR)
    put(O["lever"], None, (-.55, 0, 0))
    bolts(0, (0, 0, 0), on=False)
    set_wire([FAR, (0, 500, -499)])
    for n in ("man", "bhai", "doc"):
        who(n, STAND, FAR)


def who(n, p, loc, rot=0., k=None):
    O[n].pose(p)
    put(O[n].root, loc, rot if isinstance(rot, Quaternion) else ((0, 0, rot) if np.isscalar(rot) else rot), k or (.95 if n != "bhai" else .92))


def world(n, v):
    r = O[n].root
    return r.location + r.rotation_quaternion @ (Vector(v) * r.scale[0])


def local(p, loc, yaw, k=.95):
    """World point as seen by somebody standing at loc."""
    return tuple(Euler((0, 0, -yaw)).to_quaternion() @ (Vector(p) - Vector(loc)) / k)


def card(i, txt, s, loc, size=.42, a=1., wide=None, rot=(0, 0, 0)):
    say(s, txt)
    w_ = wide or (.62 * len(txt) + .7) * size
    put(O[f"card{i}"], loc, rot, (max(w_ * a, 1e-4), 1, max(size * 4.1 * a, 1e-4)))
    put(O[s + "_h"], Vector(loc) + Vector((0, -.10, -.10 * size)), rot, max(size * a, 1e-4))


IDLE = lambda t, **k: P(STAND, **{**dict(ms=.7, mo=.15, mw=.055, brow=.3, blink=blinkt(t, .8, 2.7), head=(0, 0, .12 * math.sin(t * 2))), **k})
GRIP = (.44, -.32, 1.18)


def shocked(t):
    q = t * 62
    a, b = math.sin(q), math.sin(q * 1.37 + 1)
    return P(hip=(.018 * a, 0, .80), lean=(.03 * b, .05 * a, 0), head=(-.12 + .06 * b, .08 * a, 0), hr=(GRIP[0] + .015 * a, GRIP[1], GRIP[2] + .015 * b), hrd=(.2, -1, .1), hrn=(0, 0, -1), sr="fist", er=(.8, .3, -.4),
             hl=(-.50, -.10, 1.50 + .05 * b), hld=(-.4, 0, 1), hln=(0, -1, 0), sl="open", el=(-.8, .3, -.4), fl=(-.17, 0, 0), fr=(.17, 0, 0), blink=-.15, look=(.2 * a, .2 * b), brow=1.2, anger=-.9, mo=.55 + .15 * a, ms=-.5, mw=.064)


def cord_to(p, sag=.75):
    """Wire from the socket over the floor to a point."""
    p = Vector(p)
    m = SOCK.lerp(p, .5)
    put(O["plug"], SOCK + Vector((0, -.05, 0)), (0, 0, 0), 1)
    set_wire([SOCK + Vector((0, -.09, -.03)), SOCK + Vector((-.02, -.28, -.35)), (m.x + .12, m.y + .25, .30 * sag), (m.x, m.y - .15, .06), p + Vector((.22, .05, -.55)), p + Vector((.05, .02, -.10)), p + Vector((-.02, -.03, .12))])


def shock_scene(t, bolt=True):
    who("bhai", shocked(t), BH)
    h = world("bhai", GRIP)
    cord_to(h)
    if bolt:
        bolts(t, BH + Vector((0, -.25, 1.15)), .95, size=.050)
        O["fill"].data.energy *= 1 + .35 * (math.sin(t * 47) > .2)
    return h


SLUMP = P(DAZED, blink=.35)


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    show("kitchen")
    k = w("a", 4) + .02
    if t < k:                                            # he reaches for the wire behind the mixer
        q = ease(t / max(k - .1, .1))
        g = Vector(world_grip())
        who("bhai", mix(IDLE(t, ms=.9, look=(.5, -.5), hr=(.40, -.20, .95)), P(IDLE(t), hr=GRIP, hrd=(.2, -1, .1), hrn=(0, 0, -1), sr="fist", ms=.9, mo=.4, er=(.8, .3, -.4), look=(.6, -.3)), q), BH)
        cord_to(world("bhai", (GRIP[0], GRIP[1], lerp(.93, GRIP[2], q))))
        m = IDLE(t, hl=(-.2, -.36, 1.05), hr=(.2, -.36, 1.05), ms=.8, look=(-.5, 0), head=(0, 0, -.3))
    else:
        shock_scene(t)
        m = P(panic(t * .6), hip=(0, 0, .80), fl=(-.13, 0, 0), fr=(.13, 0, 0), flp=0, frp=0, hl=(-.46, -.18, 1.45), hr=(.46, -.18, 1.45), look=(-.8, 0), head=(0, 0, -.5))
    who("man", m, (.95, -.05, 0), -.35)
    u = t - k
    e = ease(t / d)
    cam((lerp(.8, .0, e), lerp(-6.6, -7.0, e), 1.8), (lerp(-.05, .05, e), 0, 1.5), 38, .05 * math.exp(-max(0, u) * 3) if u > 0 else 0, t)


def world_grip():
    return BH + Vector(GRIP) * .92


def shot_b(t, d):
    show("kitchen")
    shock_scene(t)
    who("man", talk(t, "b", P(IDLE(t), hl=(-.36, -.34, 1.18), hld=(-.3, -.6, .8), hln=(0, -.5, 1), sl="open", hr=(.40, -.30, 1.12), hrd=(.4, -.6, .7), hrn=(0, -.5, 1), sr="open", brow=1, anger=-.6, ms=-.2, look=(0, .1))), (.88, -.75, 0), -.05)
    put(O["q_h"], (.92, -.9, 2.52), (0, .15 * math.sin(t * 6), 0), .95 * pop((t - w("b", 3)) / .3))
    e = ease(t / d)
    cam((lerp(.2, .45, e), lerp(-6.4, -5.6, e), 1.6), (.22, 0, 1.55), 38, 0, t)


def shot_c(t, d):
    show("kitchen")
    k = w("c", 2) + .12
    h = shock_scene(t)
    tp = Vector((-.24, -.42, 1.30))
    base = Vector((.62, -.55, 0))
    yaw = -.75
    a = local(tp, base, yaw)
    if t < k:
        q = ease((t - .25) / max(k - .35, .1))
        p = mix(P(IDLE(t), brow=1, anger=-.7, mo=.5, ms=-.2), P(IDLE(t), lean=(.12, 0, 0), hr=a, sr="open", hrd=(-.2, -1, .1), hrn=(-1, 0, 0), er=(.6, .3, -.6), brow=1, anger=-.7, mo=.6, ms=-.2), q)
    else:
        p = P(shocked(t + .3), hr=a, sr="open", hrd=(-.2, -1, .1), hrn=(-1, 0, 0), er=(.6, .3, -.6))
        bolts(t, base + Vector((.05, -.2, 1.20)), .85, size=.05, first=3, n=3)
        bolts(t, BH + Vector((0, -.25, 1.15)), .95, size=.05, first=0, n=3)
    who("man", p, base, yaw)
    e = ease(t / d)
    u = t - k
    cam((lerp(.4, .05, e), lerp(-6.6, -5.9, e), 1.6), (.0, 0, 1.50), 38, .05 * math.exp(-max(0, u) * 3) if u > 0 else 0, t)
    x = pop((t - w("c", 1)) / .25)
    put(O["cross"], (-.02, -1.25, 1.42), (0, .06 * math.sin(t * 12), 0), .36 * max(x, 1e-3))


def shot_d(t, d):
    show("hand")
    k = w("d", 9)
    sh = .012 * math.sin(t * 66)
    q = ease((t - k) / .12)
    grip = t > .02
    s = 9.5 * (1 - .05 * q)
    loc = (H + sh * 3, 0, -.95 + sh * 2)
    r = Euler((.0, .05 * math.sin(t * 3), -.45 + .10 * math.sin(t * 1.2))).to_quaternion()
    put(O["hfist"], loc, r, s)
    put(O["slv"], loc, r, s)
    c = Vector(loc) + r @ Vector((0, -.040, .118)) * s
    ax = r @ Vector((1, 0, 0))
    set_wire([c - ax * 5 + Vector((0, 0, -.9)), c - ax * 2.2 + Vector((0, 0, -.15)), c, c + ax * 2.2 + Vector((0, 0, .15)), c + ax * 5 + Vector((0, 0, .9))], .14)
    bolts(t, c, 1.75, size=.085)
    for i in range(4):
        a = pop((t - w("d", 12) - .05 * i) / .25)
        v = Vector(((-1, 1, -1, 1)[i] * 1.55, -1.6, (.75, .75, -.55, -.55)[i]))
        put(O[f"ar{i}"], c + v * (1 + .08 * math.sin(t * 12)), Vector((0, 0, 1)).rotation_difference(-Vector((v.x, 0, v.z)).normalized()), .62 * a)
    e = ease(t / d)
    cam((H + lerp(-.8, .5, e), lerp(-9.0, -7.9, e), .8), (H, 0, .25), 38, .01, t)
    a = pop((t - .15) / .3) * (1 - ease((t - w("d", 6)) / .2))
    card(0, "CHHODO!", "sub", (H, -1.8, 2.05), .36, max(a, 1e-3), 1.95)
    card(1, "HAATH JAKAD GAYA", "big", (H, -1.8, 2.05), .27, pop((t - w("d", 11)) / .3), 2.45)


def shot_e(t, d):
    k = w("e", 4) + .02
    on = t < k
    show("kitchen", on)
    yaw, base = 2.35, Vector((1.02, .95, 0))
    q = ease((t - k + .10) / .12)
    put(O["lever"], None, (lerp(-.55, .60, q), 0, 0))
    tip = BOARD + Vector((0, -.26, lerp(.10, -.20, q)))
    a = local(tip, base, yaw)
    if on:
        h = shock_scene(t)
    else:
        u = t - k
        who("bhai", seq(u, (0, P(shocked(0))), (.35, SLUMP)), BH)
        g = world("bhai", GRIP)
        f = ease(u / .3)
        cord_to(Vector((g.x + .15 * f, g.y - .15 * f, max(.12, world_grip().z * (1 - f) + .12 * f))), 1)
        for i in range(6):
            b = t * 4 + i * math.pi / 3
            put(O[f"star{i}"], (BH.x + .36 * math.cos(b), BH.y + .15 + .30 * math.sin(b), 1.30 + .04 * math.sin(b * 2)), (0, t * 5, t * 3), .07 * pop((u - .35) / .3))
    m = P(STAND, hr=a, hrd=(0, -1, .2), hrn=(0, 0, -1), sr="fist", er=(.8, .3, -.5), lean=(.08, 0, 0), head=(-.05, 0, .1), brow=.9, anger=-.3, mo=.4)
    if not on:
        m = seq(t, (k + .25, m), (k + .6, P(IDLE(t), hl=(-.36, -.3, 1.2), sl="thumb", head=(0, 0, -.8), look=(-.6, 0), ms=.8, mo=.4)))
    who("man", m, base, yaw if on or t < k + .25 else lerp(yaw, .15, ease((t - k - .25) / .4)))
    e = ease(t / d)
    cam((lerp(-.6, .1, e), lerp(-6.2, -6.6, e), 1.75), (lerp(.55, .25, e), .4, lerp(1.50, 1.45, e)), 38, 0, t)
    card(0, "1. MAIN SWITCH BAND", "big", (.25, -1.0, 2.66), .20, pop((t - w("e", 2)) / .3), 2.25)


def shot_f(t, d):
    show("kitchen")
    k = w("f", 9) + .05
    u = t - k
    base, yaw = Vector((.98, -.35, .24)), -1.05
    put(O["stool"], (.98, -.35, 0), (0, 0, .1), 1)
    if u < 0:
        g = shock_scene(t)
    else:
        who("bhai", seq(u, (0, P(shocked(0))), (.12, P(shocked(0), hr=(.55, -.1, 1.35), sr="open")), (.50, SLUMP)), BH)
        q = min(u / .5, 1)
        g0 = world_grip()
        g = Vector((g0.x + .10 - .9 * q, g0.y - .55 * q, max(.05, g0.z + 1.0 * q - 2.4 * q * q)))
        cord_to(g, 1)
        bolts(t, g, .32, size=.03, n=3)
    # the stick goes from his hands to the wire
    sw = ease((t - k + .28) / .28)
    tip = world_grip() + Vector((.10, .02, .10)).lerp(Vector((-.10, -.12, .12)), sw) + (Vector((.35, -.1, .15)) * (1 - ease((t - .25) / .5)))
    if u > 0:
        tip += Vector((-.28, -.18, -.05)) * out(u / .2)
        tip = tip.lerp(base + Vector((-.62, -.40, 1.98)), ease((u - .16) / .30))
    ha = base + Vector((-.36, -.18, 1.12))
    dr = (tip - ha).normalized()
    hb = ha - dr * .34
    m = P(STAND, hr=local(ha, base, yaw), hl=local(hb, base, yaw), hrd=(0, -1, .1), hld=(0, -1, .1), hrn=(0, 0, -1), hln=(0, 0, -1), sl="fist", sr="fist", er=(.8, .3, -.5), el=(-.8, .3, -.5), lean=(.08, 0, 0), brow=.3, anger=.6, mo=.35, ms=-.2, mw=.05)
    if u > .55:
        m = P(m, ms=1, mo=.5, anger=0, brow=.8, mw=.064)
    who("man", m, base, yaw)
    L_ = (tip - ha).length
    put(O["stick"], ha + dr * (L_ - 1.02), Vector((0, 0, 1)).rotation_difference(dr), 1)
    e = ease(t / d)
    cam((lerp(.6, .1, e), lerp(-6.9, -6.0, e), 1.75), (.15, 0, lerp(1.55, 1.42, e)), 38, 0, t)
    card(0, "2. SOOKHI LAKDI", "big", (.12, -1.1, 2.62), .23, pop((t - w("f", 4)) / .3), 2.1)
    put(O["tick0"], (1.05, -1.2, 2.28), None, .20 * max(1e-3, pop((t - w("f", 5, True)) / .25)))


def shot_g(t, d):
    show("kitchen")
    no = w("g", 8)
    p = P(IDLE(t), hr=(.36, -.42, 1.40), sr="point", hrd=(.35 * math.sin(t * 12) * (t > no - .1), 0, 1), hrn=(0, -1, 0), er=(.8, .3, -.5), hl=(-.38, -.10, .98), sl="fist", hld=(.6, -.6, 0), el=(-1, .4, 0), brow=.1, anger=.9, mo=.3 + .25 * abs(math.sin(t * 13)), ms=-.4,
          head=(0, 0, .30 * math.sin(t * 11) * (t > no - .1)))
    who("man", p, (0, -.45, 0), 0)
    a, b, c = (pop((t - w("g", n)) / .3) for n in (0, 2, 5))
    put(O["wet"], (-.84, -.9, 2.15 + .03 * math.sin(t * 4)), (0, -.15, .2), 3.6 * max(a, 1e-3))
    for i in range(8):
        q = (t * 1.3 + i / 8) % 1
        put(O[f"drop{i}"], (-1.06 + .065 * i + .02 * math.sin(i * 3), -.92, 2.55 - .12 * (i % 3) - .75 * q * q), None, 1.25 * a * (1 - q) + 1e-3)
    put(O["puddle"], (-.98, -1.05, .02), None, .75 * max(b, 1e-3))
    put(O["rod"], (.98, -.7, 1.55), (0, .5 + .05 * math.sin(t * 5), 0), 1.1 * max(c, 1e-3))
    for n, i, x, z, s in (("cross1", 1, -.62, 2.20, .19), ("cross2", 3, -.98, .12, .19), ("cross3", 7, .82, 1.28, .20)):
        put(O[n], (x, -1.45, z), (0, .05 * math.sin(t * 9), 0), s * max(1e-3, pop((t - max(w("g", i, True) - .05, 0)) / .22)))
    e = ease(t / d)
    cam((lerp(-.4, .3, e), lerp(-6.8, -6.2, e), 1.6), (0, 0, 1.42), 38, 0, t)


def shot_h(t, d):
    show("street")
    sparks((R - 1.9, -.8, .08), t + 1, 2.6, stream=True, up=2.2)
    bolts(t, (R - 1.85, -.85, .25), .55, size=.045)
    k = w("h", 7)
    st = ease((t - .3) / 1.1)
    walk = math.sin(t * 10) * (0 < st < 1)
    x = lerp(.0, 1.75, st)
    stop = P(IDLE(t), hl=(-.40, -.40, 1.35), hld=(-.1, -.2, 1), hln=(0, -1, 0), sl="open", el=(-.8, .3, -.4), hr=(.40, -.40, 1.35), hrd=(.1, -.2, 1), hrn=(0, -1, 0), sr="open", er=(.8, .3, -.4), brow=1, anger=-.7, mo=.5, ms=-.3, look=(-.6, -.2), fl=(-.12, .15 * walk, 0), fr=(.12, -.15 * walk, 0))
    who("man", stop, (R + x, -.9, -.06), -.55)
    who("bhai", P(stop, hl=(-.36, -.1, .9), hr=(.36, -.1, .9), sl="relaxed", sr="relaxed", hld=None, hrd=None, hln=None, hrn=None), (R + x + .72, -.4, -.06), -.55)
    put(O["hazard"], (R - 1.9, -1.0, 1.35), (0, .08 * math.sin(t * 6), 0), .95 * pop((t - w("h", 3)) / .3))
    a = pop((t - k) / .3)
    for i in range(6):                                   # dotted distance line
        put(O[f"ay{i}"], (R - 1.05 + .43 * i, -1.6, 2.02), Euler((0, math.pi / 2, 0)).to_quaternion(), .36 * pop((t - k - .06 * i) / .2))
    card(0, "6 METRE", "big", (R + .15, -2.0, 3.45), .56, pop((t - w("h", 10)) / .3), 2.9)
    e = ease(t / (d * .55))
    cam((R + lerp(-1.2, .15, e), lerp(-9.4, -12.4, e), 2.0), (R + lerp(-.9, .15, e), 0, lerp(1.6, 1.9, e)), 38, 0, t)


FLOOR = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_quaternion()
LYING = P(hip=(0, 0, .80), hl=(-.36, .03, .76), hr=(.36, .03, .76), fl=(-.12, 0, 0), fr=(.12, 0, 0), flp=.4, frp=.4, blink=1, mo=.15, ms=0, mw=.045, head=(-.05, 0, -.35))


def shot_i1(t, d):
    show("kitchen", False)
    put(O["lever"], None, (.60, 0, 0))
    who("bhai", LYING, (.45, .15, .13), FLOOR)
    hp = (.255, -.10, 1.20)
    who("man", P(STAND, hr=hp, hrd=(-.15, 0, 1), hrn=(-1, 0, 0), sr="fist", er=(1, .1, -.5), hl=(-.36, -.30, 1.05), hld=(-.3, -.7, .5), hln=(0, -.4, 1), sl="open", mo=.25 + .25 * abs(math.sin(t * 12)), brow=.9, anger=-.5, mw=.05, head=(.08, -.10, -.15), look=(-.3, -.4), blink=blinkt(t, .9)), (.85, -.55, 0), -.2)
    r = O["man"].root
    v = r.location + r.rotation_quaternion @ Vector((.222, -.10, 1.235))
    put(O["phone"], v, r.rotation_quaternion @ Euler((0, .1, math.pi / 2)).to_quaternion(), 1.25)
    for i, n in enumerate((1, 2, 3)):
        card(i, ("1", "1", "2")[i], ("big", "tag", "sub")[i], (-.52 + .52 * i, -1.0, 2.38), .56, max(pop((t - w("i", n)) / .25), 1e-3), .46)
    e = ease(t / d)
    cam((lerp(.5, -.1, e), lerp(-7.0, -6.2, e), 1.8), (.02, 0, 1.10), 38, 0, t)


def shot_i2(t, d):
    show("kitchen", False)
    put(O["lever"], None, (.60, 0, 0))
    k = w("i", 11) - (SHOTS_AT["i2"] - START["i"])
    who("bhai", LYING, (.70, .15, .13), FLOOR)
    chest = Vector((.70 - 1.18 * .92, .15, .30))
    f = ease((t - k + .15) / .25)
    pr = (.5 + .5 * math.cos((t - k) * 2 * math.pi * 1.9)) * (t > k)      # about 114 a minute
    base = chest + Vector((.02, .52, 0))
    base.z = 0
    dz = -.045 * pr
    a = local(chest + Vector((.03, 0, .06 + dz)), base, 0)
    b = local(chest + Vector((-.03, 0, .10 + dz)), base, 0)
    m = P(hip=(0, .16, .42 + dz * .5), lean=(.62 + .05 * pr, 0, 0), head=(-.15, 0, 0), hl=b, hr=a, hld=(.5, -.5, -.3), hrd=(-.5, -.5, -.3), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open", el=(-.6, .1, .2), er=(.6, .1, .2), fl=(-.20, .30, .06), fr=(.20, .30, .06), flp=1.0, frp=1.0, kl=(-.3, -1, -.3), kr=(.3, -1, -.3),
          brow=.3, anger=.6, mo=.3 + .2 * pr, ms=-.2, look=(0, -.6))
    who("man", m, base, 0)
    e = ease(t / d)
    cam((lerp(-1.6, -.9, e), lerp(-5.0, -4.5, e), 2.0), (-.32, .2, .82), 38, 0, t)
    card(0, "CPR", "big", (-.36, -.5, 1.92), .42, pop((t - k) / .3) * (1 + .06 * pr), 1.4)
    put(O["ar0"], (chest.x + .46, -.35, .74 + .10 * pr), DOWN, .30 * pop((t - k - .1) / .3))


def shot_j(t, d):
    show("kitchen")
    k = w("j", 4)
    q = ease((t - k + .1) / .35)
    flex = P(IDLE(t), hl=(-.42, -.10, 1.50), hr=(.42, -.10, 1.50), hld=(.4, 0, 1), hrd=(-.4, 0, 1), sl="fist", sr="fist", hln=(1, 0, 0), hrn=(-1, 0, 0), el=(-1, .1, -.2), er=(1, .1, -.2), ms=1, mo=.4, mw=.062)
    calm = P(IDLE(t), ms=.6, mo=.3, look=(.7, 0), head=(0, 0, .35))
    who("bhai", mix(flex, calm, q), (-.55, -.45, 0), .15)
    base, yaw = Vector((lerp(2.6, .42, q), -.62, 0)), -.42
    ch = Vector((-.16, -.92, 1.18))
    dp = P(IDLE(t), hr=local(ch, base, yaw), hrd=(-.5, -1, .2), hrn=(0, 0, -1), sr="point", er=(.8, .3, -.5), hl=(-.34, -.10, .95), sl="fist", ms=.5, mo=.25, look=(-.1, -.3), head=(.05, .08, 0), blink=blinkt(t, 1.5))
    who("doc", dp if q > .9 else IDLE(t, ms=.5), base, yaw)
    e = ease(t / d)
    cam((lerp(-.5, .2, e), lerp(-6.0, -5.5, e), 1.6), (0, 0, 1.50), 38, 0, t)
    card(0, "DOCTOR ZAROORI", "big", (.0, -1.1, 2.45), .24, pop((t - w("j", 5)) / .3), 2.1)
    put(O["tick0"], (.95, -1.2, 2.12), None, .20 * max(1e-3, pop((t - w("j", 7)) / .25)))


def shot_k(t, d):
    show("kitchen")
    ok = P(THUMB, blink=blinkt(t, 1.0))
    who("man", talk(t, "k", ok), (-.42, -.45, 0), .05)
    who("bhai", P(THUMB, hl=(-.36, -.36, 1.12), hld=(.35, -1, .1), hln=(1, .3, 0), sl="thumb", hr=(.33, -.06, .80), hrd=None, hrn=None, sr="relaxed", er=(.5, .6, 0), el=(-.7, .6, -.4), blink=blinkt(t, 1.6)), (.52, -.4, 0), -.05)
    for i, (n, tx, s) in enumerate(((2, "1. CHHOONA NAHI", "big"), (4, "2. SWITCH BAND", "sub"), (6, "3. SOOKHI LAKDI", "tag"))):
        card(i, tx, s, (0, -1.0, 2.86 - .34 * i), .215, pop((t - w("k", n)) / .3), 2.0)
    e = ease(t / d)
    cam((lerp(.5, -.1, e), lerp(-6.7, -6.0, e), 1.7), (0, 0, 1.70), 38, 0, t)


def shot_l(t, d):
    """Button in the kitchen; a tiny static zap at the high five."""
    show("kitchen")
    pr = w("l", 8) + .02
    c = pr + 1.15
    put(O["btn_h"], (.74, -.70, 1.42), (0, 0, -.06), 1)
    press_button(t, pr)
    five = Vector((-.42, -.80, 1.62))
    mb, bb = Vector((0, -.70, 0)), Vector((-.84, -.50, 0))
    p = follow_act(t, "l", 7, pr)
    m5 = P(STAND, hl=local(five + Vector((.03, 0, 0)), mb, .10), hld=(-.2, 0, 1), hln=(-1, 0, 0), sl="open", el=(-.7, .3, -.5), hr=(.36, -.05, .82), ms=1, mo=.5, look=(-.6, 0), head=(0, 0, -.35), brow=.7)
    b5 = P(STAND, hr=local(five - Vector((.03, 0, 0)), bb, .2, .92), hrd=(.2, 0, 1), hrn=(1, 0, 0), sr="open", er=(.7, .3, -.5), ms=1, mo=.5, look=(.6, 0), head=(0, 0, .35), brow=.7)
    idle = P(STAND, ms=1, mo=.4, mw=.062, look=(.6, .3), brow=.6, blink=blinkt(t, .7, 2.6), head=(-.05, 0, .30))
    jump = P(panic(t * .5), hip=(0, 0, .80), fl=(-.13, 0, 0), fr=(.13, 0, 0), flp=0, frp=0, hl=(-.46, -.18, 1.42), hr=(.46, -.18, 1.42), look=(0, 0))
    laugh = P(THUMB, ms=1, mo=.7, mw=.066, blink=.3, head=(-.10, .06 * math.sin(t * 14), 0))
    if t > c - .45:
        p = seq(t, (c - .45, p), (c - .05, m5), (c + .04, m5), (c + .16, jump), (c + .60, jump), (c + .85, laugh))
    who("man", p, mb, .10)
    b = idle if t < c - .45 else seq(t, (c - .45, idle), (c - .05, b5), (c + .04, b5), (c + .16, jump), (c + .60, jump), (c + .85, P(laugh, hr=(.33, -.06, .80), hrd=None, hrn=None, sr="relaxed", er=(.5, .6, 0))))
    who("bhai", b, bb + Vector((-.10 * ease((t - c - .04) / .15), 0, 0)), .2)
    if c - .02 < t < c + .32:
        bolts(t, five + Vector((0, -.15, 0)), .42, size=.035)
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .2) / .6)
    c1 = lerp(np.array((-.05, -4.7, 1.45)) * (1 - k) + np.array((.42, -3.6, 1.5)) * k, np.array((-.02, -4.9, 1.6)), e)
    c2 = lerp(np.array((.05, 0, 1.30)) * (1 - k) + np.array((.38, 0, 1.28)) * k, np.array((-.02, 0, 1.35)), e)
    cam((c1[0], -.6 + c1[1], c1[2]), (c2[0], -.6, c2[2]), 38, 0, t)


def shot_cover(t, d):
    show("kitchen")
    t = .52
    shock_scene(t)
    base, yaw = Vector((.72, -.70, 0)), -.55
    who("man", P(IDLE(t), hr=local((-.02, -.75, 1.38), base, yaw), sr="open", hrd=(-.3, -1, .3), hrn=(-1, 0, 0), er=(.6, .3, -.6), hl=(-.46, -.18, 1.45), sl="open", hld=(-.2, 0, 1), hln=(0, -1, 0), brow=1.1, anger=-.8, mo=.9, ms=-.2, mw=.06, look=(-.5, 0)), base, yaw)
    put(O["cross"], (.06, -1.35, 1.35), None, .34)
    cam((.1, -5.9, 1.5), (.05, 0, 1.78), 38)


def COVER(f, font):
    return [("CURRENT LAGE", 280, "white", font(146)), ("TO CHHUNA NAHI!", 440, YEL, font(126))]


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def events():
    S = START
    k = w("a", 4)
    e = [(k, "zap", .9, S["c"] + w("c", 2) - k), (k + .05, "boing", .3), (S["b"] + w("b", 3), "pop", .7), (S["c"] + w("c", 1), "pop", .7)]
    e += [(S["c"] + w("c", 2) + .12, "zap", 1.2, S["d"] - S["c"] - w("c", 2) - .12), (S["c"] + w("c", 2) + .12, "crash", .3)]
    e += [(S["d"], "zap", .6, S["e"] - S["d"]), (S["d"] + .15, "pop", .5), (S["d"] + w("d", 9), "clunk", .8), (S["d"] + w("d", 11), "pop", .6)]
    e += [(S["e"], "zap", .7, w("e", 4) + .02), (S["e"] + w("e", 2), "pop", .5), (S["e"] + w("e", 4), "clunk", 1), (S["e"] + w("e", 4) + .4, "shine", .5)]
    e += [(S["f"], "zap", .7, w("f", 9) + .05), (S["f"] + w("f", 4), "pop", .5), (S["f"] + w("f", 5, True), "ding", .4), (S["f"] + w("f", 9) - .15, "whoosh", .8), (S["f"] + w("f", 9) + .5, "clunk", .5)]
    e += [(S["g"] + w("g", n), "pop", .5) for n in (0, 2, 5)] + [(S["g"] + w("g", n, True), "clunk", .4) for n in (1, 3, 7)]
    e += [(S["h"], "zap", .8, S["i"] - S["h"]), (S["h"] + w("h", 3), "pop", .6), (S["h"] + w("h", 10), "ding", .7)]
    e += [(S["i"] + w("i", n), "ding", .4) for n in (1, 2, 3)] + [(S["i"] + w("i", 11) + i / 1.9, "clunk", .35) for i in range(3)] + [(S["i"] + w("i", 11), "pop", .5)]
    e += [(S["j"] + w("j", 4) - .1, "whoosh", .5), (S["j"] + w("j", 5), "pop", .5), (S["j"] + w("j", 7), "ding", .5)]
    e += [(S["k"] + w("k", n), "pop", .6) for n in (2, 4, 6)]
    pr = S["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + 1.17, "zap", 1.2, .34), (pr + 1.25, "boing", .5), (pr + 2.0, "shine", .5)]
    return e
