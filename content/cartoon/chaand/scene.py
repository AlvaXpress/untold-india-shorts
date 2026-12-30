"""The Moon disappears: a beach at night with a friendly Moon, a jungle, a cut-open sea, two extreme lands, and space."""
from pathlib import Path
from props import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"a": .15, "b": .15, "d": .1, "g": .2, "k": .2}, tail=2.6)
C, J, T, D = 1000.0, 1300.0, 1600.0, 1900.0             # beach, jungle, cut-open sea, hot and cold land
SETS, KK = {}, .74
MOON = Vector((C + 1.35, 15, 8.6))
RIGHT = Euler((0, math.pi / 2, 0)).to_quaternion()
FAR = (0, 500, -500)


def on_set(name):
    have = {o for s in SETS.values() for o in s}
    SETS[name] = [o for o in bpy.data.objects if o not in have and o.type not in ("LIGHT", "CAMERA")]


def show(name, lit=1.):
    """lit = moonlight, 1 full, 0 none"""
    for n, objs in SETS.items():
        for o in objs:
            if o.type != "EMPTY":
                o.hide_render = n not in (name, "common")
    s, f = O["sun"].data, O["fill"].data
    bpy.context.scene.world = O["space" if name in ("space", "lands") else "night"]
    if name == "space":
        s.energy, f.energy, s.color = 3.6, .9, (1, .97, .9)
    elif name == "lands":
        s.energy, f.energy, s.color = 2.8, .8, (1, .95, .86)
    else:
        s.energy, f.energy, s.color = lerp(.55, 2.7, lit), lerp(.60, 1.0, lit), (.74, .84, 1)


# ------------------------------------------------------------------ building
def moon():
    m = O["moon"] = empty("moon")
    ball("mb", (1, 1, 1), (0, 0, 0), mat("moonb", "#FFE9A8", .7, emit=.75, bump=(2.5, .3, .03), vary=(1.6, "#F2CF7A", .8)), m)
    cr = mat("crater", "#DDB765", .8, emit=.45)
    for x, z, r in ((-.55, .52, .17), (.62, .38, .13), (.40, -.68, .16), (-.70, -.28, .12), (.08, .80, .10), (.80, -.12, .08), (-.28, -.78, .09)):
        y = -math.sqrt(max(0, 1 - x * x - z * z))
        o = ball("cr", (r, r, .035), (x * .985, y * .985, z * .985), cr, m)
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector((x, y, z)))
    wh, bl, pk = mat("eyew", "#FFFFFF", .3, emit=.6), mat("black", "#0B0B0D", .25, coat=.4), mat("cheek", "#FF9C7A", .7, emit=.5)
    for s in (-1, 1):
        e = O[f"meye{s}"] = empty("meye", m)
        e.location = (s * .27, -.93, .12)
        ball("ew", (.15, .07, .19), (0, 0, 0), wh, e)
        ball("ep", (.075, .04, .10), (-s * .02, -.055, -.01), bl, e)
        ball("eg", (.025, .02, .03), (-s * .02 + .03, -.09, .04), wh, e)
        w_ = O[f"mwink{s}"] = empty("mwink", m)
        w_.location = (s * .27, -.96, .10)
        q = np.linspace(-1, 1, 12)
        tube("wk", np.stack([.14 * q, .02 * q * q, .07 * (1 - q * q)], 1), [.024] * 12, bl, w_, 8)
        ball("chk", (.13, .05, .08), (s * .52, -.82, -.16), pk, m)
    q = np.linspace(-1, 1, 16)
    a = O["msmile"] = empty("msmile", m)
    tube("sm", np.stack([.26 * q, -.965 + .06 * q * q, -.30 + .15 * q * q], 1), [.030] * 16, bl, a, 10)
    b = O["moh"] = empty("moh", m)
    ball("oh", (.09, .04, .12), (0, -.95, -.28), mat("mouth", "#4A0F12", .5), b)


def face(kind="smile", wink=0, blink=0.):
    """Moon's face: smile or oh; wink = -1 or 1 closes one eye."""
    put(O["msmile"], None, None, 1 if kind == "smile" else 1e-4)
    put(O["moh"], None, None, 1 if kind == "oh" else 1e-4)
    for s in (-1, 1):
        shut = s == wink or wink == 2
        put(O[f"meye{s}"], None, None, 1e-4 if shut else (1, 1, 1 - .9 * blink))
        put(O[f"mwink{s}"], None, None, 1 if shut else 1e-4)


def palm(x, y, h, lean, par, s=1):
    q = np.linspace(0, 1, 10)
    tr, lf = mat("trunk", "#6B4423", .9, bump=(12, .6, .03, (1, 1, 4))), mat("palm", "#2E9A5A", .6)
    tube("ptr", np.stack([x + lean * q ** 2, y + 0 * q, h * q], 1), (.17 - .06 * q) * s, tr, par, 12)
    for i in range(8):
        a = i * math.pi / 4 + .2
        tube("frond", np.stack([x + lean + math.cos(a) * 1.9 * s * q, y + math.sin(a) * 1.9 * s * q, h + .55 * np.sin(q * 2.5) - 1.3 * q ** 2], 1), .24 * s * np.sin(q * 2.8 + .25).clip(.05), lf, par, 8, flat=.15, up=(0, 0, 1))
    for i in range(3):
        ball("coco", (.12 * s,) * 3, (x + lean + .14 * math.cos(i * 2.1), y - .12 + .10 * math.sin(i * 2.1), h - .10), mat("coco", "#5A3519", .7), par)


def beach():
    e = O["beachset"] = empty("beachset", anim=False)
    sand = mat("nsand", "#DCC08A", .95, bump=(5, .5, .05), vary=(1.1, "#C6A46C", .7))
    box("sand", (80, 26, 2), (C, -8.4, -1.0), sand, e, .5)
    ball("sandb", (40, 4.5, .55), (C, 3.6, -.45), sand, e)
    box("sea", (400, 300, .5), (C, 154, -.42), mat("nsea", "#1E6CC4", .12, coat=1, bump=(.55, .8, .16), vary=(.2, "#124A98", .9)), e, 0)
    foam = mat("foam", "#F4FBFF", .5, emit=.15)
    for k in range(2):
        q = np.linspace(-30, 30, 160)
        tube("surf", np.stack([C + q, 5.6 + 1.5 * k + .30 * np.sin(q * .8 + k * 2) + .14 * np.sin(q * 2.3), 0 * q - .12], 1), .10 + .05 * np.sin(q * 1.7), foam, e, 8, flat=.5, up=(0, 0, 1))
    palm(C - 3.3, 3.0, 4.6, .9, e)
    palm(C - 4.9, 5.0, 5.4, -.5, e, 1.1)
    palm(C + 4.6, 4.2, 4.4, -.8, e)
    hull, wood = mat("hull", "#C4452F", .6), mat("wood", "#9A5B2C", .6, bump=(12, .2, .005, (1, 8, 8)), vary=(9, "#6F3D1A", .7, (.5, 8, 8)))
    V = [(x * 1.35, y * .45 * (1 - .75 * abs(x) ** 2.2), z * .5 + .22 * abs(x) ** 2.5) for x in np.linspace(-1, 1, 15) for y, z in ((-1, 1), (-.7, .1), (.7, .1), (1, 1))]
    F = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(14) for j in range(3)]
    b = add("boat", mesh("boat", V, F), hull, e)
    b.modifiers.new("s", "SOLIDIFY").thickness = .06
    b.location, b.rotation_quaternion = (C - 2.6, 1.5, .02), Euler((.12, 0, .45)).to_quaternion()
    leaf = mat("nleaf", "#2C7A4C", .6)
    rg = np.random.default_rng(3)
    for sx in (-1, 1):
        for i in range(9):
            r = rg.uniform(.4, .8)
            ball("bush", (r, r * .8, r * .85), (C + sx * rg.uniform(2.6, 4.4), rg.uniform(-.2, 1.6), r * .5), leaf, e)
    for i in range(26):
        s = rg.uniform(.04, .11)
        ball("peb", (s, s, s * .6), (C + rg.uniform(-3.4, 3.4), rg.uniform(-3.6, 2.5), .01), mat("peb" + str(i % 2), ("#F2E8DA", "#B98B73")[i % 2], .6), e)
    on_set("beach")


def eye_pair(name, r=.10):
    e = O[name] = empty(name)
    for s in (-1, 1):
        ball("ge", (r, r * .5, r), (s * r * 1.25, 0, 0), mat("glowe", "#FFE14A", .4, emit=5), e)
        ball("gp", (r * .35, r * .2, r * .6), (s * r * 1.25, -r * .5, 0), mat("black", "#0B0B0D"), e)


def jungle():
    e = O["jungset"] = empty("jungset", anim=False)
    box("jgr", (80, 60, 2), (J, 24, -1.0), mat("ngrass", "#4C8F4A", .95, bump=(30, .8, .05), vary=(1.5, "#2F6B45", .9)), e, 0)
    tr, leaf, leaf2 = mat("trunk", "#6B4423", .9), mat("nleaf", "#2C7A4C", .6), mat("nleaf2", "#3C9A56", .6)
    rg = np.random.default_rng(8)
    for i in range(20):
        x, y, r = rg.uniform(-11, 11), rg.uniform(5, 17), rg.uniform(1.3, 2.2)
        cyl("jt", .22, 4.6, (J + x, y, 2.2), tr, e)
        for q in range(3):
            ball("jc", (r * (1 - q * .2),) * 2 + (r * .75,), (J + x + rg.normal() * .3, y, 4.3 + q * r * .7), (leaf, leaf2)[i % 2], e)
    q = np.linspace(0, 1, 14)
    tube("big", np.stack([J - 2.15 - .12 * np.sin(q * 3), 1.6 + 0 * q, 6.4 * q], 1), .42 - .14 * q, tr, e, 18)
    tube("bra", np.stack([J - 2.1 + 2.0 * q, 1.35 - .2 * q, 2.70 + .42 * q ** .7], 1), .15 - .07 * q, tr, e, 12)
    for i in range(9):
        ball("jc", (rg.uniform(.9, 1.4),) * 2 + (.75,), (J - 2.2 + rg.uniform(-1.6, 1.8), 1.8 + rg.uniform(-.2, 1), 5.8 + rg.uniform(0, 1.2)), (leaf, leaf2)[i % 2], e)
    for i in range(16):
        r = rg.uniform(.3, .6)
        ball("jb", (r, r, r * .8), (J + rg.uniform(-4, 4), rg.uniform(2.4, 4), r * .4), (leaf, leaf2)[i % 2], e)
    # lion
    l = O["lion"] = empty("lion")
    fur, mane, bl, wh = mat("fur", "#E5A23C", .8, sheen=.4), mat("mane", "#8E4A1C", .9, sheen=.5, bump=(22, .8, .03)), mat("black", "#0B0B0D"), mat("eyew", "#FFFFFF")
    ball("lb", (.40, .44, .58), (0, .12, .58), fur, l)
    ball("lch", (.30, .20, .40), (0, -.20, .62), mat("furl", "#F6D594", .85), l)
    for s in (-1, 1):
        tube("lleg", [(s * .22, -.26, .75), (s * .24, -.34, .35), (s * .24, -.38, .06)], [.11, .10, .10], fur, l, 14)
        ball("lpaw", (.13, .17, .09), (s * .24, -.46, .08), fur, l)
        ball("lhip", (.20, .32, .28), (s * .36, .16, .28), fur, l)
        ball("lfoot", (.12, .20, .09), (s * .44, -.14, .08), fur, l)
    tube("ltail", [(.2, .5, .15), (.6, .5, .12), (.85, .4, .35), (.80, .35, .62)], [.05, .045, .04, .04], fur, l, 10)
    ball("ltuft", (.09, .09, .13), (.79, .35, .72), mane, l)
    h = O["lhead"] = empty("lhead", l)
    h.location = (0, -.22, 1.32)
    for i in range(16):
        a = i * math.pi / 8
        ball("lm", (.19, .16, .19), (.36 * math.cos(a), .08, .36 * math.sin(a)), mane, h)
        ball("lm", (.20, .18, .20), (.24 * math.cos(a), .20, .24 * math.sin(a)), mane, h)
    ball("lh", (.31, .28, .30), (0, -.02, 0), fur, h)
    for s in (-1, 1):
        ball("lear", (.09, .05, .09), (s * .27, .0, .28), fur, h)
        ball("lmz", (.11, .10, .085), (s * .075, -.28, -.10), mat("furl", "#F6D594"), h)
        ball("lew", (.070, .04, .080), (s * .115, -.265, .07), wh, h)
        ball("lep", (.032, .02, .042), (s * .115, -.300, .065), bl, h)
    ball("lns", (.06, .04, .04), (0, -.37, -.035), mat("nose", "#5A2A1C", .4, coat=.5), h)
    # owl
    o = O["owl"] = empty("owl")
    br, cr = mat("owlb", "#8A5A34", .85, sheen=.4, bump=(16, .6, .02)), mat("owlc", "#E9CFA0", .85, sheen=.3, bump=(18, .6, .02))
    ball("ob", (.27, .23, .38), (0, 0, .36), br, o)
    ball("obl", (.19, .10, .25), (0, -.155, .30), cr, o)
    for s in (-1, 1):
        w_ = ball("ow", (.08, .18, .28), (s * .26, .02, .36), br, o)
        w_.rotation_quaternion = Euler((0, s * .15, 0)).to_quaternion()
        ball("od", (.125, .05, .125), (s * .11, -.19, .53), cr, o)
        ball("oe", (.088, .04, .088), (s * .11, -.225, .53), mat("owle", "#FFC21F", .3, emit=.9), o)
        ball("op", (.045, .02, .048), (s * .11, -.262, .53), bl, o)
        cyl("ot", .05, .16, (s * .17, -.02, .74), br, o, r2=.004)
        ball("of", (.06, .08, .03), (s * .09, -.14, .0), mat("beak", "#F29A1F", .4), o)
    b = cyl("obk", .045, .11, (0, -.27, .45), mat("beak", "#F29A1F", .4), o, r2=.004)
    b.rotation_quaternion = Euler((2.6, 0, 0)).to_quaternion()
    # mice with party hats
    for i in range(3):
        m = O[f"mouse{i}"] = empty("mouse")
        g, pk = mat(f"mfur{i}", ("#9AA3B2", "#C9B8A6", "#7F8794")[i], .85, sheen=.4), mat("mpink", "#F2A0A8", .6)
        ball("mb", (.17, .15, .22), (0, 0, .24), g, m)
        ball("mbl", (.11, .06, .15), (0, -.105, .22), mat("mbel", "#F1EAE0", .9), m)
        ball("mh", (.15, .15, .135), (0, -.03, .52), g, m)
        ball("ms", (.06, .09, .05), (0, -.17, .49), g, m)
        ball("mn", (.025, .025, .022), (0, -.26, .50), pk, m)
        for s in (-1, 1):
            ball("mear", (.10, .03, .10), (s * .14, .0, .65), g, m)
            ball("meari", (.07, .02, .07), (s * .14, -.025, .65), pk, m)
            ball("me", (.030, .02, .036), (s * .06, -.165, .555), bl, m)
            tube("marm", [(s * .13, -.05, .33), (s * .24, -.08, .42), (s * .27, -.08, .56)], [.035, .03, .032], g, m, 10)
            ball("mft", (.06, .10, .035), (s * .08, -.05, .03), pk, m)
        q = np.linspace(0, 1, 10)
        tube("mt", np.stack([.05 + .35 * q, .12 + .1 * q, .10 + .16 * np.sin(q * 5)], 1), .022 * (1 - .6 * q), pk, m, 8)
        cyl("mhat", .085, .22, (0, -.02, .74), mat(f"hat{i}", (RED, YEL, "#35B6FF")[i], .4, emit=.3), m, r2=.005)
        ball("mpom", (.035,) * 3, (0, -.02, .86), mat("twhite", "#FFFFFF", .4, emit=.5), m)
    on_set("jungle")
    for n in ("lion", "owl", "mouse0", "mouse1", "mouse2"):
        pass


def tide():
    e = O["tideset"] = empty("tideset", anim=False)
    sand = mat("nsand", "#DCC08A")
    pr = [(-6, -4), (-6, 3.1), (-2.2, 2.9), (-1.2, 1.9), (-.2, .6), (1.2, -.3), (8, -.8), (8, -4)]
    slab("tsand", [(T + x, z) for x, z in pr], 3.0, 9.6, sand, e, .03)
    O["twater"] = empty("twater", e)
    box("tw", (12, 9.4, 1), (T + 2.0, 3.0, -.5), mat("tsea", "#1C7ED0", .10, coat=1, alpha=.78, bump=(.8, .5, .06)), O["twater"], 0)
    st = mat("carsteel", "#D5DADF", .30, metal=1)
    cyl("tpole", .07, 4.9, (T + 1.35, -2.3, 1.7), st, e)
    for i in range(9):
        box("tband", (.18, .18, .25), (T + 1.35, -2.3, -.45 + .5 * i), mat("ared", RED, .35, emit=.35, coat=.3) if i % 2 else mat("twhite", "#FFFFFF", .4, emit=.5), e, .02)
    b = O["raft"] = empty("raft")
    wood = bpy.data.materials["wood"]
    for i in range(5):
        cyl("log", .13, 1.5, (0, -.52 + .26 * i, 0), wood, b, 16, "x", .02)
    palm(T - 3.0, 4.6, 3.6, .6, e, .9)
    palm(T - 1.8, 5.4, 4.6, -.4, e, .9)
    on_set("tide")


def lands():
    e = O["landset"] = empty("landset", anim=False)
    hot = mat("hotb", "#F08A2C", .9, emit=.45, vary=(.5, "#F6B544", .9))
    cold = mat("coldb", "#7FC4EC", .9, emit=.35, vary=(.5, "#B9E4FA", .9))
    for s, m in ((-1, hot), (1, cold)):
        box("bk", (6, .3, 16), (D + s * 3.0, 4.2, 4), m, e, 0)
    box("lsand", (6, 9, 1.2), (D - 3.02, -.2, -.6), mat("dsand", "#EDBE6A", .95, bump=(3, .6, .06)), e, .02)
    box("lice", (6, 9, 1.2), (D + 3.02, -.2, -.6), mat("ice", "#EAF7FF", .35, coat=.6, bump=(3, .5, .05), sss=.1), e, .02)
    gr = mat("cact", "#3E8F4A", .7, bump=(20, .5, .02))
    for x, y, h in ((-2.25, 1.6, 2.0), (-.42, 2.6, 1.3)):
        tube("ca", [(D + x, y, 0), (D + x, y, h * .6), (D + x, y, h)], [.22, .23, .16], gr, e, 16)
        ball("cat", (.17, .17, .15), (D + x, y, h), gr, e)
        for s in (-1, 1):
            z = h * (.42 if s < 0 else .55)
            tube("caa", [(D + x, y, z), (D + x + s * .36, y, z), (D + x + s * .42, y, z + .12), (D + x + s * .42, y, z + .5)], [.11] * 4, gr, e, 12)
            ball("cat", (.11,) * 3, (D + x + s * .42, y, z + .5), gr, e)
    s = O["star"] = empty("star")
    ball("sunb", (.72,) * 3, (0, 0, 0), mat("sunm", "#FFB31F", .5, emit=1.7), s)
    for i in range(12):
        a = i * math.pi / 6
        o = cyl("ray", .12, .34, (math.cos(a) * 1.06, 0, math.sin(a) * 1.06), mat("raym", "#FFC93C", .4, emit=1.4), s, r2=.01, seg=12)
        o.rotation_quaternion = Euler((0, math.pi / 2 - a, 0)).to_quaternion()
    sn, bl = mat("snow", "#FFFFFF", .8, sss=.2), mat("black", "#0B0B0D")
    for z, r in ((.38, .46), (1.02, .33), (1.50, .23)):
        ball("snm", (r,) * 3, (D + 2.15, 1.5, z), sn, e)
    for q in (-1, 1):
        ball("sne", (.03,) * 3, (D + 2.15 + q * .08, 1.28, 1.56), bl, e)
    c = cyl("snn", .045, .24, (D + 2.13, 1.20, 1.49), mat("orange", "#FF7A1A", .4, coat=.5), e, r2=.004)
    c.rotation_quaternion = Euler((math.pi / 2, 0, 0)).to_quaternion()
    rg = np.random.default_rng(5)
    for i in range(7):
        x, y, h = rg.uniform(.4, 4.5), rg.uniform(2.4, 3.6), rg.uniform(.7, 2.0)
        cyl("berg", .5, h, (D + x, y, h / 2), mat("berg", "#CFEDFF", .2, coat=.8, sss=.1), e, 5, r2=.06)
    on_set("lands")


def space():
    g = O["globe"] = empty("globe")
    shell("ball", 4, 0, 2 * np.pi, globe_mat("globe"), g)
    cyl("axis", .10, 11.2, (0, 0, 0), mat("axis", YEL, .35, emit=.5, coat=.3), g, 20, "z", .03)
    for s in (-1, 1):
        ball("axt", (.24,) * 3, (0, 0, s * 5.6), mat("axis", YEL), g)
    O["stage"] = empty("stage", anim=False)
    for i in range(12):
        O[f"bead{i}"] = ball("bead", (.10,) * 3, (0, 0, 0), mat("bead", "#7FE0FF", .3, emit=1.6), None, True)
    on_set("space")


def turtle(i):
    t = O[f"tur{i}"] = empty("tur")
    sh, sk = mat("tsh", "#3F7D3A", .5, coat=.4, bump=(9, .7, .02), vary=(8, "#7FA53F", .9)), mat("tsk", "#8CC26A", .6)
    ball("ts", (.17, .21, .13), (0, 0, .07), sh, t, zmin=-.1)
    ball("tb", (.16, .20, .05), (0, 0, .06), sk, t)
    ball("th", (.075, .085, .07), (0, -.265, .13), sk, t)
    for s in (-1, 1):
        ball("te", (.026, .02, .032), (s * .042, -.325, .155), mat("eyew", "#FFFFFF", .3, emit=.6), t)
        ball("tp", (.013, .012, .018), (s * .040, -.345, .155), mat("black", "#0B0B0D"), t)
        for y, L_, a in ((-.13, .16, .5), (.13, .11, -.4)):
            f = O[f"fl{i}{s}{y > 0}"] = empty("fl", t)
            f.location = (s * .13, y, .05)
            o = ball("tf", (L_, .055, .022), (s * L_ * .8, 0, 0), sk, f)


def turtles(t, spots):
    """spots: (x, y, heading), heading 0 = towards the camera"""
    for i, (x, y, h) in enumerate(spots):
        q = math.sin(t * 11 + i * 1.3)
        put(O[f"tur{i}"], (x, y, .02 + .02 * abs(q)), (0, .10 * q, h + .10 * q), 1.25)
        for s in (-1, 1):
            put(O[f"fl{i}{s}False"], None, (0, .25 * s * q, s * (.45 + .5 * q * s)))
            put(O[f"fl{i}{s}True"], None, (0, 0, -s * (.35 + .4 * q * s)))


def extras():
    navy, r, wh = mat("navy", "#111C44", .5, coat=.3), mat("ared", RED, .35, emit=.35, coat=.3), mat("twhite", "#FFFFFF", .4, emit=.5)
    for i in range(3):
        O[f"card{i}"] = box("card", (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    l = O["lamp"] = empty("lamp")
    dk = mat("iron", "#3B3E45", .5, metal=.5)
    cyl("lbase", .085, .05, (0, 0, -.30), dk, l)
    cyl("lglass", .07, .15, (0, 0, -.20), mat("lampg", "#FFC766", .3, emit=5), l, r2=.055)
    cyl("ltop", .08, .06, (0, 0, -.10), dk, l, r2=.03)
    a = np.linspace(0, math.pi, 12)
    tube("lh", np.stack([.075 * np.cos(a), 0 * a, -.11 + .11 * np.sin(a)], 1), [.008] * 12, dk, l, 8)
    L = bpy.data.lights.new("lampl", "POINT")
    L.color, L.shadow_soft_size = (1, .66, .30), .08
    O["lampl"] = add("lampl", L, None, l)
    O["lampl"].location = (0, -.16, -.10)
    for i in range(6):
        eye_pair(f"gl{i}", .085)
    for i in range(5):
        turtle(i)
    for i in range(10):
        O[f"drop{i}"] = ball("drop", (.022, .022, .034), (0, 0, 0), mat("dropm", "#7FD4FF", .1, coat=1), None, True)
    for i in range(26):
        O[f"sn{i}"] = ball("sn", (.035,) * 3, (0, 0, 0), mat("twhite", "#FFFFFF"), None, True)


def build():
    fresh()
    O["night"], O["space"] = sky("#1B2A66", "#070B22", .9, False, stars=1.3), sky("#0B1030", "#05060F", .8, False, stars=1.4)
    camera(sun_rot=(.80, 0, .5))
    f = bpy.data.lights.new("fill", "SUN")
    f.angle, f.color = 1.5, (.75, .85, 1)
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.2, 0, -.4)).to_quaternion()
    beach(); jungle(); tide(); lands(); space()
    basics()
    follow_button()
    box("pole", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    moon(); extras()
    streaks("sparks", np.zeros((90, 3)), np.ones((90, 3)), np.full(90, 1e-5), mat("spark", "#FFC24A", .5, emit=14))
    O["man"], O["kid"] = Uncle(), child()
    on_set("common")


# ------------------------------------------------------------------ helpers
def reset(t):
    hide_basics()
    for k in O:
        if (k[:4] in ("bead", "drop") and k[4:].isdigit()) or (k[:2] in ("gl", "sn") and k[2:].isdigit()) or k[:5] == "mouse" or (k[:3] == "tur") or k in ("card0", "card1", "card2", "moon", "lamp", "lion", "owl", "star", "raft", "globe"):
            put(O[k], FAR, (0, 0, 0), 1e-4)
    put(O["btn_h"], FAR)
    put(O["lhead"], None, (0, 0, 0))
    O["lampl"].data.energy = 0
    face()
    for n in ("man", "kid"):
        who(n, STAND, FAR)


def who(n, p, loc, rot=(0, 0, 0), k=None):
    O[n].pose(p)
    put(O[n].root, loc, rot if np.ndim(rot) else (0, 0, rot), k or (.95 if n == "man" else KK))


def card(i, txt, s, loc, size=.42, a=1., wide=None, rot=(0, 0, 0)):
    say(s, txt)
    w_ = wide or (.62 * len(txt) + .7) * size
    put(O[f"card{i}"], loc, rot, (max(w_ * a, 1e-4), 1, max(size * 4.1 * a, 1e-4)))
    put(O[s + "_h"], Vector(loc) + Vector((0, -.10, -.10 * size)), rot, max(size * a, 1e-4))


def lamp(t, hand=(.40, -.34, 1.16), on=1.):
    """Lantern hanging from the man's right fist."""
    r = O["man"].root
    v = r.location + r.rotation_quaternion @ (Vector(hand) * r.scale[0])
    put(O["lamp"], v + Vector((0, -.05, -.03)), (0, .10 * math.sin(t * 4), 0), 1.15 * max(on, 1e-3))
    O["lampl"].data.energy = 75 * on * (1 + .05 * math.sin(t * 17))


HOLD = dict(hr=(.40, -.34, 1.16), hrd=(.1, -1, .1), hrn=(0, 0, -1), sr="fist", er=(.8, .4, -.4))
IDLE = lambda t, **k: P(STAND, **{**dict(ms=.7, mo=.15, mw=.055, brow=.3, blink=blinkt(t, .8, 2.7), head=(0, 0, .12 * math.sin(t * 2))), **k})
AWE = lambda t, **k: P(STAND, **{**dict(head=(-.28, 0, .08 * math.sin(t * 2)), hl=(-.34, -.10, .86), hr=(.34, -.10, .86), ms=.9, mo=.4, look=(0, .5)), **k})
CHEER = lambda t, s=0.: P(hl=(-.42, -.12, 1.50 + .10 * math.sin(t * 9 + s)), hr=(.42, -.12, 1.50 + .10 * math.sin(t * 9 + s)), hld=(-.2, 0, 1), hrd=(.2, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open", el=(-.8, .3, -.3), er=(.8, .3, -.3),
                          ms=1, mo=.6, mw=.066, brow=.8, head=(-.05, .05 * math.sin(t * 5), 0), blink=blinkt(t, 1.6))


def poof(at, a, r, first=0, n=14):
    for i in range(n):
        x, y, z, s = PV[i]
        if 0 < a < .9:
            put(O[f"puff{first + i}"], (at[0] + x * r * (.7 + 1.1 * out(a / .5)), at[1] + y * r * .5, at[2] + z * r * (.7 + 1.1 * out(a / .5))), None, r * (.22 + .16 * abs(s)) * pop(a / .12) * (1 - ease((a - .25) / .6)) + 1e-4)


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    g = w("a", 5) + .05                                  # the Moon goes
    u = t - g
    show("beach", 1 - ease(u / .12))
    k = pop(t / .01) * (1 + .03 * math.sin(t * 2)) if u < 0 else max(1e-4, 1 + .35 * ease(u / .06) - 1.6 * ease((u - .04) / .10))
    put(O["moon"], MOON, (0, 0, .10 * math.sin(t * 1.5)), 2.7 * k)
    face("oh" if u > -.10 else "smile", blink=blinkt(t, .7))
    poof(MOON - Vector((0, 3, 0)), u, 2.2)
    trn = ease((u - .22) / .35)
    fright = P(panic(t * .6), hip=(0, 0, .80), fl=(-.13, 0, 0), fr=(.13, 0, 0), flp=0, frp=0, hl=(-.46, -.18, 1.45), hr=(.46, -.18, 1.45))
    who("man", seq(t, (g + .25, AWE(t)), (g + .55, fright)), (C - .55, -.6, 0), 2.75 * (1 - trn) + .05 * trn)
    who("kid", seq(t, (g + .32, AWE(t, hl=(-.4, -.3, 1.6), sl="point", hld=(0, -.3, 1))), (g + .62, fright)), (C + .55, -.7, 0), 3.35 * (1 - trn) - .05 * trn + 0)
    e = ease(t / d)
    cam((C + lerp(-.8, .0, e), lerp(-9.4, -8.2, e), lerp(1.3, 1.7, e)), (C + .1, 0, lerp(2.55, 1.95, e)), 36, .02 * math.exp(-max(0, u) * 5) if u > 0 else 0, t)


def shot_b(t, d):
    show("beach", .12)
    on = ease((t - .12) / .15)
    p = talk(t, "b", P(IDLE(t), **HOLD, hl=(-.40, -.26, 1.22), hld=(-.5, -.5, .6), hln=(0, -.4, 1), sl="open", el=(-.8, .5, -.2), brow=1.0, anger=-.7, ms=-.3, look=(.4 * math.sin(t * 4), .3), head=(-.05, 0, .25 * math.sin(t * 3))))
    who("man", p, (C - .45, -.8, 0), .1)
    lamp(t, on=on)
    who("kid", IDLE(t, brow=1, anger=-.8, ms=-.4, mo=.3, look=(-.5, .4), hl=(-.12, -.28, 1.12), hr=(.12, -.28, 1.12), hld=(.3, 0, 1), hrd=(-.3, 0, 1), sl="fist", sr="fist"), (C + .62, -.75, 0), -.2)
    put(O["q_h"], (C + .15, -1.0, 2.62), (0, .15 * math.sin(t * 6), 0), 1.0 * pop((t - w("b", 3)) / .3))
    e = ease(t / d)
    cam((C + lerp(.6, .0, e), lerp(-6.2, -5.6, e), 1.6), (C + .05, 0, 1.55), 38, 0, t)


def shot_c(t, d):
    show("beach", 0)
    q = t * 1.1
    walk = math.sin(t * 7)
    p = P(IDLE(t), **{**HOLD, "hr": (.36, -.44, 1.26)}, hl=(-.36, -.30, 1.10), sl="open", hld=(-.3, -.7, .5), fl=(-.12, -.14 * walk, .06 * max(0, math.cos(t * 7))), fr=(.12, .14 * walk, .06 * max(0, -math.cos(t * 7))), brow=1.0, anger=-.7, mo=.3, ms=-.3, look=(.8 * math.sin(q * 2.2), .1), head=(0, 0, .5 * math.sin(q * 2.2)))
    x = -1.0 + .55 * t
    who("man", p, (C + x, -.9, 0), .45)
    lamp(t, (.36, -.44, 1.26))
    who("kid", P(IDLE(t), hl=(.10, -.35, 1.25), hr=(.25, -.30, 1.15), sl="fist", sr="fist", brow=1, anger=-.8, ms=-.5, mo=.25, look=(.8 * math.sin(t * 5), 0), fl=(-.12, .12 * walk, 0), fr=(.12, -.12 * walk, 0)), (C + x - .72, -.55, 0), .5)
    for i, (gx, gy, gz) in enumerate(((-2.5, -.55, .75), (2.55, -.6, .60), (3.0, -.4, 1.25), (-3.0, -.3, 1.30), (2.0, .1, 1.5), (-1.9, .2, 1.55))):
        a = pop((t - w("c", 3) - .09 * i) / .2)
        put(O[f"gl{i}"], (C + gx * .78, gy, gz), (0, .1 * math.sin(t * 3 + i), 0), (1, 1, max(.05, 1 - blinkt(t, .9 + .33 * i, 2.1 + .2 * i))) if a > .01 else 1e-4)
    card(0, "GHUPP ANDHERA", "big", (C, -1.5, 2.95), .27, pop((t - w("c", 3)) / .3), 2.35)
    e = ease(t / d)
    cam((C + lerp(.3, -.1, e), lerp(-7.0, -7.6, e), 1.7), (C, 0, lerp(1.7, 1.8, e)), 38, 0, t)


def shot_d(t, d):
    show("jungle", .30)
    L = O["lampl"]
    k = w("d", 8) - .1
    q = math.sin(t * 2.6)
    put(O["lion"], (J + .95, 1.1, 0), (0, 0, -.25), 1.15)
    put(O["lhead"], None, (.05, .22 * math.sin(t * 3), .75 * q))
    put(O["owl"], (J - .95, 1.12, 3.02), (0, .08 * math.sin(t * 5), -.2 + .8 * math.sin(t * 2.2 + 1)), 1.25)
    a = pop((t - w("d", 3)) / .3)
    put(O["q_h"], (J + .95, .4, 2.55), (0, .15 * math.sin(t * 6), 0), .75 * a)
    say("tag2", "?")
    put(O["tag2_h"], (J - .95, .6, 4.45), (0, .15 * math.sin(t * 6 + 2), 0), .75 * a)
    for i in range(3):
        u = t - k - .12 * i
        h = abs(math.sin(t * 9 + i * .9))
        put(O[f"mouse{i}"], (J - .78 + .78 * i, -2.3, (.26 * h if u > 0 else -.9)) if u > 0 else FAR, (0, .28 * math.sin(t * 9 + i * .9), .9 * math.sin(t * 4.5 + i)), 1.05 * pop(u / .25))
    e = ease((t - k + .35) / .6)
    f = ease(t / d)
    cam((J + lerp(.4, -.1, f), lerp(-8.0, -7.2, e), lerp(1.9, 1.25, e)), (J, 0, lerp(2.15, 1.50, e)), 38, 0, t)
    card(0, "PARTY!", "big", (J + .62, -1.0, 3.12), .30, pop((t - w("d", 9)) / .3), 1.45)
    if t > k:
        for i in range(8):
            z = 1.5 + PV[i][2] * .4 - .9 * ((t - k) % 1.2) + .8
            put(O[f"star{i}"] if i < 6 else O["star0"], (J + PV[i][0] * 1.1, -2.2 + PV[i][1] * .3, z), (0, t * 5 + i, t * 3), .07)


def shot_e(t, d):
    show("tide", .95)
    k = w("e", 3)
    q = ease((t - k) / .9)
    z = lerp(2.25 + .12 * math.sin(t * 3), .55 + .05 * math.sin(t * 3), q)
    put(O["twater"], (0, 0, z), (0, 0, 0), (1, 1, 6))
    put(O["raft"], (T + lerp(.25, .95, q), -.9, z + .10), (0, .05 * math.sin(t * 2.6), .1), 1)
    p = IDLE(t, hl=(-.45, -.1, 1.2), hr=(.45, -.1, 1.2), ms=.8) if t < k else P(panic(t * .7), hip=(0, 0, .80), fl=(-.15, 0, 0), fr=(.15, 0, 0), flp=0, frp=0)
    who("man", seq(t, (k, p), (k + .2, p)), (T + lerp(.25, .95, q), -.95, z + .22), (0, .05 * math.sin(t * 2.6), .1))
    put(O["ar0"], (T + 2.15, -2.35, lerp(2.3, 1.1, q)), DOWN, .8 * pop((t - k) / .25) * (1 - .0))
    a = pop((t - .15) / .3) * (1 - ease((t - w("e", 5) + .2) / .2))
    card(0, "JWAAR", "sub", (T + .1, -2.6, 4.75), .36, max(a, 1e-3), 1.75)
    card(1, "1/3", "big", (T + .1, -2.6, 4.72), .62, pop((t - w("e", 5)) / .3), 1.8)
    e = ease(t / d)
    cam((T + lerp(.8, .2, e), -11.2, 2.8), (T + .15, 0, lerp(2.2, 2.0, e)), 38, 0, t)


def shot_f(t, d):
    g = w("f", 10) - .15
    u = t - g
    show("beach", 1 - .85 * ease(u / .2))
    ps = []
    for i in range(5):
        x0, y0 = (-1.05, -.45, .15, .75, 1.25)[i], (-2.0, -2.6, -1.7, -2.5, -1.9)[i]
        v = .50
        if u < 0:
            ps.append((C + x0, y0 + v * t, math.pi + .1 * math.sin(t * 2 + i)))
        else:
            a = (1, -1, 1, -1, 1)[i] * u * (2.0 + .3 * i)
            r = .30
            ps.append((C + x0 + r * (1 - math.cos(a)) * (1, -1, 1, -1, 1)[i], y0 + v * g + r * abs(math.sin(a)), math.pi - a))
    turtles(t, ps)
    if u < .2:
        put(O["moon"], (C + .9, 15, 5.4), (0, 0, 0), 1.9 * (1 if u < 0 else max(1e-4, 1 - ease(u / .12))))
    face("smile", blink=blinkt(t, 1.0))
    poof((C + .9, 12, 5.4), u, 1.5)
    for i, n in enumerate(("q_h", "tag2_h", "tag_h")):
        if u > 0:
            say(("q", "tag2", "tag")[i], "?")
            x, y, _ = ps[(0, 2, 4)[i]]
            put(O[n], (x, y, .75 + .05 * math.sin(t * 6 + i)), (0, .2 * math.sin(t * 5 + i), 0), .55 * pop((u - .15 * i - .1) / .25))
    e = ease(t / d)
    cam((C + lerp(-.5, .2, e), lerp(-6.4, -5.4, e), lerp(1.35, 1.75, e)), (C + .1, 0, lerp(1.05, .20, ease((u + .4) / .8))), 36, 0, t)


def shot_g(t, d):
    show("space")
    k = w("g", 7) + .05
    u = max(0, t - k)
    wob = .85 * ease(u / 1.2)
    ax = .41 + wob * math.sin(u * 4.2) * .9
    ay = wob * .6 * math.sin(u * 3.1 + .6) * ease(u / .5)
    q = Euler((ay, ax, 0)).to_quaternion() @ Euler((0, 0, t * .8 - 1.0)).to_quaternion()
    put(O["globe"], (-.35, 0, -.6), q, .66)
    mp = Vector((2.75, -1.0, 4.4))
    s = 1.0 * (1 if t < k else max(1e-4, 1 - ease(u / .12)))
    put(O["moon"], mp + Vector((0, 0, .08 * math.sin(t * 2))), (0, 0, -.25), 1.15 * s)
    face("smile", blink=blinkt(t, 1.1))
    poof(mp, t - k, 1.0)
    tip = Vector((-.35, 0, -.6)) + q @ Vector((0, 0, 5.6 * .66))
    for i in range(12):
        f = (i + .5 + (t * 3) % 1) / 12.5
        if t < k:
            p = tip.lerp(mp, f * .80 + .05)
            put(O[f"bead{i}"], p, None, .95 * pop((t - .15) / .3))
    n = q @ Vector((0, 0, 1))
    side = Vector((-.35, 0, -.6)) + (q @ Euler((0, 0, -(t * .8 - 1.0))).to_quaternion()) @ (Vector((-.45, -.50, .74)).normalized() * 2.62)
    up = (side - Vector((-.35, 0, -.6))).normalized()
    hold = IDLE(t, ms=.9, look=(.6, .6)) if t < k else panic(t)
    who("man", hold, side, Vector((0, 0, 1)).rotation_difference(up) @ Euler((0, 0, .2)).to_quaternion(), 1.05)
    e = ease(t / d)
    cam((lerp(1.0, -.4, e), -18.5, 1.6), (.15, 0, lerp(1.1, .8, e)), 38, .03 * ease(u / .5), t)
    card(0, "23.5°", "big", (-1.9, -4.0, 4.1), .62, pop((t - w("g", 3)) / .3) * (1 - ease((t - k) / .2)) + 1e-3, 2.4)




def shot_h(t, d):
    show("lands")
    k = w("h", 6) - .15
    q = ease((t - k) / .5)
    put(O["star"], (D - 1.25, 2.6, 4.35), (0, t * .7, 0), 1 + .05 * math.sin(t * 7))
    hot = P(STAND, hr=(.10, -.30, 1.62 + .03 * math.sin(t * 9)), hrd=(-1, .1, .3), hrn=(0, 1, .3), sr="relaxed", er=(.9, .2, -.2), hl=(-.38, -.16, .95), lean=(.12, .08 * math.sin(t * 3), 0), blink=.5, brow=.2, anger=-.6, mo=.6, ms=-.5, mw=.05, head=(-.05, .1 * math.sin(t * 3), .1))
    who("man", hot, (D - 1.15, -.5, 0), .1)
    sh = .012 * math.sin(t * 65)
    who("kid", P(STAND, hl=(.12, -.26, 1.12), hr=(-.12, -.28, 1.18), el=(-1, 0, -.4), er=(1, 0, -.4), sl="fist", sr="fist", blink=.25, brow=.8, anger=-.9, ms=-.6, mo=.25, hip=(sh, 0, .78), fl=(-.08, 0, 0), fr=(.08, 0, 0), head=(0, sh * 4, -.1)), (D + 1.05, -.5, 0), -.1, .92)
    for i in range(10):
        a = (t * 1.5 + i / 10) % 1
        s = -1 if i % 2 else 1
        put(O[f"drop{i}"], (D - 1.15 + s * (.22 + .35 * a), -.75, 1.75 + .1 * (i % 3) + .3 * a - .9 * a * a), (0, s * .8, 0), 1.6 * (1 - a) + 1e-3)
    for i in range(26):
        x, y, z, s = PV[i]
        a = (t * .55 + i * .37) % 1
        put(O[f"sn{i}"], (D + .15 + 1.25 * (x + 1) + .1 * math.sin(t * 3 + i), -1.4 + 1.6 * abs(y), 4.6 - 4.6 * a), None, .8 + .5 * abs(s))
    card(0, "GARMI", "sub", (D - 1.15, -1.2, 2.72), .30, pop((t - w("h", 5)) / .3), 1.4)
    card(1, "BARF", "big", (D + 1.05, -1.2, 2.72), .30, pop((t - w("h", 7)) / .3), 1.25)
    fin = ease((t - w("h", 8)) / .5)
    cx = lerp(lerp(-1.15, 1.1, q), 0, fin)
    cam((D + cx, lerp(-6.0, -8.6, fin), 1.8), (D + cx, 0, 1.75), 38, 0, t)


def shot_i(t, d):
    show("space")
    q = Euler((0, .41, 0)).to_quaternion() @ Euler((0, 0, t * .5 - .8)).to_quaternion()
    put(O["globe"], (-.35, 0, -.6), q, .66)
    a = pop((t - .15) / .35)
    mp = Vector((2.35, -2.0, 3.9))
    put(O["moon"], mp, (0, .10 * math.sin(t * 5) * (w("i", 5) < t), -.2 + .35 * math.sin(t * 9) * (w("i", 6) < t + .1)), 1.45 * a)
    face("smile", blink=blinkt(t, 1.3), wink=1 if t > w("i", 7) else 0)
    poof(mp, t - .1, 1.2)
    up = Vector((-.40, -.45, .80)).normalized()
    who("man", P(RELIEF, ms=.9, mo=.4), Vector((-.35, 0, -.6)) + up * 2.62, Vector((0, 0, 1)).rotation_difference(up) @ Euler((0, 0, .3)).to_quaternion(), 1.15)
    card(0, "DARO MAT!", "big", (-.9, -5.2, 5.2), .62, pop((t - w("i", 1)) / .3), 3.9)
    e = ease(t / d)
    cam((lerp(-1.0, .3, e), lerp(-19, -17.8, e), 1.6), (.15, 0, .95), 38, 0, t)


def shot_j(t, d):
    show("space")
    q = Euler((0, .41, 0)).to_quaternion() @ Euler((0, 0, t * .5 + .2)).to_quaternion()
    G_ = Vector((-2.0, 0, -1.4))
    put(O["globe"], G_, q, .48)
    k = w("j", 1)
    n = max(0, (t - k) * 2.2)
    st = math.floor(n) + ease((n % 1) / .45)             # little sideways steps
    x = Vector((1.0, -1.0, 1.7)) + Vector((.20, 0, .20)) * min(st, 8)
    hop = .12 * math.sin(math.pi * min(1, (n % 1) / .45))
    put(O["moon"], x + Vector((0, 0, hop)), (0, .10 * math.sin(n * math.pi), .3), 1.15)
    face("smile", blink=blinkt(t, 1.6), wink=2 if t > w("j", 9) else 0)
    a0, a1 = G_ + Vector((.72, -.3, .72)).normalized() * 2.2, x - Vector((.72, 0, .72)).normalized() * 1.45
    v = a1 - a0
    for i in range(8):
        put(O[f"bead{i}"], a0 + v * (i + .5) / 8 + Vector((0, -1, 0)), None, .8 * pop((t - .1) / .3))
    card(0, "4 CM", "big", (.0, -4.6, 5.0), .72, pop((t - w("j", 4)) / .3), 2.6)
    card(1, "HAR SAAL", "tag2", (.0, -4.6, 4.05), .46, pop((t - w("j", 4) - .15) / .3), 2.8)
    e = ease(t / d)
    cam((lerp(-.6, .4, e), -18.5, 1.4), (.1, 0, 1.0), 38, 0, t)


def shot_k(t, d):
    show("beach", 1)
    put(O["moon"], MOON - Vector((1.3, 0, .6)), (0, .08 * math.sin(t * 3), 0), 2.9)
    face("smile", blink=blinkt(t, .6), wink=1 if t > w("k", 6) + .25 else 0)
    wv = .16 * math.sin(t * 11)
    p = P(AWE(t), hr=(.48 + wv, -.14, 1.72), hrd=(.2 + wv, 0, 1), hrn=(0, -1, 0), sr="open", er=(.9, .3, -.2))
    who("man", p, (C - .60, -.6, 0), 2.85)
    who("kid", P(p, hl=(-.48 + wv, -.14, 1.70), hld=(-.2, 0, 1), hln=(0, -1, 0), sl="open", hip=(0, 0, .80)), (C + .60, -.7, .10 * abs(math.sin(t * 7))), 3.4)
    card(0, "THANK YOU!", "big", (C, -1.0, 2.62), .30, pop((t - w("k", 5)) / .3), 2.15)
    e = ease(t / d)
    cam((C + lerp(.7, .0, e), lerp(-7.6, -8.6, e), lerp(1.3, 1.5, e)), (C, 0, lerp(2.4, 2.65, e)), 36, 0, t)


def shot_l(t, d):
    """Button on the beach; the Moon plays a last trick: gone, and back again laughing."""
    pr = w("l", 8) + .02
    g, b = pr + .95, pr + 1.75
    off = ease((t - g) / .10) * (1 - ease((t - b) / .10))
    show("beach", 1 - off)
    put(O["btn_h"], (C + .74, -.70, 1.42), (0, 0, -.06), 1)
    press_button(t, pr)
    s = 1 if t < g else (max(1e-4, 1 - ease((t - g) / .10)) if t < b else pop((t - b) / .3))
    mp = Vector((C - .9, 15, 8.0))
    put(O["moon"], mp, (0, (.14 * math.sin(t * 16) if t > b else 0), 0), 2.0 * s)
    face("smile", wink=2 if t > b else 0, blink=blinkt(t, .9))
    poof(mp - Vector((0, 3, 0)), t - g, 1.5)
    poof(mp - Vector((0, 3, 0)), t - b, 1.5, 14)
    p = follow_act(t, "l", 7, pr)
    fr = P(panic(t * .7), hip=(0, 0, .80), fl=(-.13, 0, 0), fr=(.13, 0, 0), flp=0, frp=0, hl=(-.46, -.18, 1.45), hr=(.46, -.18, 1.45))
    if t > g:
        p = seq(t, (g, p), (g + .18, fr), (b + .1, fr), (b + .35, P(RELIEF, ms=.8, mo=.5, look=(-.4, .6), head=(-.15, 0, -.2))))
    who("man", p, (C, -.70, 0), .10)
    kp = P(STAND, ms=1, mo=.45, mw=.062, look=(.6, .3), brow=.6, blink=blinkt(t, .7, 2.6), head=(-.05, 0, .30))
    who("kid", seq(t, (g + .05, kp), (g + .25, fr), (b + .1, fr), (b + .35, CHEER(t))) if t > g else kp, (C - .84, -.40, 0), .2)
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .2) / .6)
    c1 = lerp(np.array((-.05, -5.2, 1.45)) * (1 - k) + np.array((.42, -3.6, 1.5)) * k, np.array((.0, -6.2, 1.5)), e)
    c2 = lerp(np.array((.05, 0, 1.40)) * (1 - k) + np.array((.38, 0, 1.28)) * k, np.array((.0, 0, 1.85)), e)
    cam((C + c1[0], -.6 + c1[1], c1[2]), (C + c2[0], -.6, c2[2]), 38, 0, t)


def shot_cover(t, d):
    show("beach", .9)
    put(O["moon"], (C + .35, 9, 4.35), (0, 0, 0), 1.95)
    face("oh")
    fr = P(panic(.33), hip=(0, 0, .80), fl=(-.13, 0, 0), fr=(.13, 0, 0), flp=0, frp=0, mo=1.0)
    who("man", fr, (C - .55, -1.4, 0), .12, 1.02)
    who("kid", P(fr, mo=.8), (C + .72, -1.5, 0), -.15, .82)
    cam((C, -7.2, 1.5), (C, 0, 2.05), 38)


def COVER(f, font):
    return [("CHAAND GAYAB", 270, "white", font(140)), ("HO JAYE TO?", 430, YEL, font(156))]


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def events():
    S = START
    g = w("a", 5) + .05
    e = [(.0, "wind", .2, g), (.3, "shine", .4), (g, "pop", 1), (g + .02, "whoosh", .7), (g + .25, "boing", .5)]
    e += [(S["b"] + .12, "clunk", .3), (S["b"] + w("b", 3), "pop", .7)]
    e += [(S["c"] + w("c", 3) + .09 * i, "pop", .35) for i in range(5)] + [(S["c"], "wind", .3, S["d"] - S["c"])]
    e += [(S["d"] + w("d", 3), "pop", .6), (S["d"] + w("d", 8) - .1, "boing", .5), (S["d"] + w("d", 9), "bell", .5)]
    e += [(S["e"] + .1, "splash", .4), (S["e"] + w("e", 3), "whoosh", .7), (S["e"] + w("e", 3) + .4, "splash", .5), (S["e"] + w("e", 5), "ding", .6)]
    e += [(S["f"] + .3, "splash", .2), (S["f"] + w("f", 10) - .15, "pop", .8), (S["f"] + w("f", 10) + .1, "boing", .4)]
    e += [(S["g"] + w("g", 3), "ding", .5), (S["g"] + w("g", 7) + .05, "pop", .9), (S["g"] + w("g", 7) + .3, "wind", .6, S["h"] - S["g"] - w("g", 7) - .3)]
    e += [(S["h"] + w("h", 4), "sizzle", .4, 1.1), (S["h"] + w("h", 5), "pop", .6), (S["h"] + w("h", 6), "whoosh", .6), (S["h"] + w("h", 7), "pop", .6), (S["h"] + w("h", 7), "wind", .5, 1.2)]
    e += [(S["i"] + .15, "pop", .7), (S["i"] + .2, "shine", .6), (S["i"] + w("i", 1), "ding", .4)]
    e += [(S["j"] + w("j", 1) + i / 2.2, "pop", .3) for i in range(6)] + [(S["j"] + w("j", 4), "ding", .6)]
    e += [(S["k"] + w("k", 5), "bell", .5), (S["k"] + w("k", 6) + .25, "shine", .5)]
    pr = S["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + .95, "pop", .9), (pr + 1.0, "screech", .25), (pr + 1.75, "pop", .8), (pr + 1.8, "shine", .6), (pr + 1.95, "boing", .5)]
    return e
