"""Quicksand on a beach: the ground is cut open in front, so the legs in the wet sand can be seen."""
from pathlib import Path
from props import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"a": .15, "b": .15, "e": .1, "g": .15, "j": .15}, splits={"d": lambda: w("d", 8) - .06}, tail=2.8)
FC, PX, PY, PZ = -.95, 1.80, 2.4, 2.25                  # cut, size of the pit
B, S = 60.0, 120.0                                      # scales, strong man
WAIST = -.84                                            # how low he floats
MP = Vector((0, .05, 0))
SIDE = Euler((0, 0, math.pi / 2)).to_quaternion()       # looking to the right


# ------------------------------------------------------------------ building
def beach():
    dry, cut = mat("dry", "#EBCB8B", .95, bump=(26, .5, .03), vary=(1.3, "#DDB56C", .8)), mat("cut", "#C89A55", .95, bump=(14, .5, .03), vary=(3, "#B5843F", .9))
    wet = mat("wet", "#8F6B3E", .62, coat=.12, bump=(5, .35, .03), vary=(2.2, "#785630", .9))
    wall = mat("pitw", "#9C7443", .9, emit=.22, bump=(9, .5, .03), vary=(3, "#80592F", .9))
    add("sandtop", mesh("sandtop", [(-300, FC, 0), (300, FC, 0), (300, 13, 0), (-300, 13, 0)], [(0, 1, 2, 3)]), dry)
    a = np.linspace(math.pi, 2 * math.pi, 40)
    bowl = [(PX * math.cos(q), PZ * math.sin(q)) for q in a]
    poly = [(-300, 0)] + bowl + [(300, 0), (300, -30), (-300, -30)]
    slab("front", poly, FC + .05, .1, cut, None, 0)
    for z, c in ((-.10, "#E3BE7C"), (-2.75, "#8C5F35")):        # layers in the cut
        box("layer", (600, .02, .10 if z > -1 else .5), (0, FC - .005, z - (.0 if z > -1 else .2)), mat("lay" + c, c, .95), None, 0) if z < -1 else None
    u, v = np.meshgrid(np.linspace(0, math.pi, 36), np.linspace(0, math.pi / 2, 16))
    V = np.stack([PX * np.cos(u) * np.cos(v), FC + PY * np.sin(u) * np.cos(v), -PZ * np.sin(v)], 2).reshape(-1, 3)
    add("bowl", mesh("bowl", V, [(r * 36 + i, r * 36 + i + 1, r * 36 + 36 + i + 1, r * 36 + 36 + i) for r in range(15) for i in range(35)]), wall)
    top = [(PX * 1.02 * math.cos(q), FC + PY * math.sin(q) * (1 + .05 * math.sin(q * 7)), .012) for q in np.linspace(0, math.pi, 50)]
    add("pittop", mesh("pittop", top, [tuple(range(50))]), wet, smooth=False)
    glass = mat("pitf", "#A97F49", .25, coat=.3, alpha=.20)
    add("pitfront", mesh("pitfront", [(x, FC - .002, z) for x, z in bowl], [tuple(range(40))]), glass, smooth=False)
    tube("rimline", [(x, FC - .01, z) for x, z in bowl], [.022] * 40, mat("rimm", "#F6DDA4", .8), None, 8, up=(0, 1, 0))
    rg = np.random.default_rng(3)
    gm = [mat("gr" + c, c, .8) for c in ("#D9B273", "#6F4E2B", "#F1D8A2")]
    for i in range(60):
        x, z = rg.uniform(-PX, PX), rg.uniform(-PZ, -.1)
        if (x / PX) ** 2 + (z / PZ) ** 2 < .85:
            r = rg.uniform(.012, .030)
            ball("gr", (r, r * .6, r), (x, FC + .03, z), gm[i % 3], None)
    for i in range(40):
        r = rg.uniform(.02, .06)
        ball("peb", (r, r, r * .6), (rg.uniform(-6, 6), rg.uniform(2, 9), .01), gm[i % 3], None)
    # sea, far island, boat, palms
    box("seab", (600, 300, .2), (0, 161, -.05), mat("seab", "#1D9BD1", .15, coat=1, bump=(1.2, .6, .1), vary=(.2, "#1579B8", .8)), None, 0)
    for i in range(3):
        q = np.linspace(-60, 200, 300)
        tube("foam", np.stack([q, 12.0 + 1.1 * i + .35 * np.sin(q * .9 + i * 2), .06 + 0 * q], 1), .10 - .02 * i + 0 * q, mat("foam", "#FFFFFF", .6, emit=.2), None, 6, flat=.5)
    gr = mat("isle", "#4E9A4A", .95)
    for x, sx in ((-26, 9), (22, 13), (70, 12), (128, 12)):
        ball("isle", (sx, 5, 4.2), (x, 95, -.5), gr, None)
    for x in (-1.5, B + 2, S - 2):
        slab("hull", [(-1.6, .5), (1.7, .6), (1.2, -.1), (-1.2, -.1)], 24, .9, mat("hull", "#D9483B", .5), None, .05).location = (x, 0, 0)
        slab("sail", [(-.1, .8), (-.1, 4.2), (1.5, .9)], 24, .05, mat("sail", "#FFF8EA", .8), None, .01).location = (x, 0, 0)
    tr, leaf = mat("ptrunk", "#9A6B3C", .9, bump=(5, .6, .03, (1, 1, 6))), mat("palm", "#2F9A4A", .55)
    for x, y, h in ((-4.2, 6.5, 5.2), (4.9, 7.5, 5.8), (-7.5, 9, 6), (B - 4, 7, 5.5), (B + 4.6, 8, 6), (S - 4.2, 7, 5.6), (S + 4.4, 8, 6.2)):
        q = np.linspace(0, 1, 14)
        tube("ptr", np.stack([x + .9 * q ** 2, y + 0 * q, h * q], 1), .20 - .08 * q, tr, None, 14)
        for i in range(9):
            a_ = i * 2 * math.pi / 9
            r = np.linspace(0, 1, 9)
            tube("pl", np.stack([x + .9 + 2.0 * r * math.cos(a_), y + 2.0 * r * math.sin(a_), h + .55 * np.sin(r * 2.2) - 1.2 * r ** 2], 1), .24 * np.sin(np.pi * (.08 + .9 * r)) + .01, leaf, None, 8, up=(0, 0, 1), flat=.18)
        for i in range(3):
            ball("coco", (.14,) * 3, (x + .9 + .18 * math.cos(i * 2), y - .18, h - .12 - .05 * i), mat("coco", "#5B3A1E", .8), None)
    # wooden sign
    wd = mat("wood", "#9A5B2C", .6, bump=(12, .2, .005, (1, 8, 8)), vary=(9, "#6F3D1A", .7, (.5, 8, 8)))
    box("sp", (.09, .07, 1.5), (-1.45, 2.05, .72), wd, None, .01)
    box("sb", (1.02, .07, .42), (-1.45, 1.99, 1.32), wd, None, .03)
    h, _ = text("st", "DALDAL", FONT, .23, mat("twhite", "#FFFFFF", .4, emit=.5), None, .01, .003)
    put(h, (-1.45, 1.94, 1.28)); ANIM.remove(h)


def scales():
    st, gold = mat("carsteel", "#D5DADF", .30, metal=1), mat("gold", "#F2B52E", .3, metal=.8, coat=.4)
    cyl("sbase", .62, .12, (B, 0, .06), gold, None, 40, "z", .03)
    cyl("spost", .07, 2.1, (B, .25, 1.1), gold, None, 24, "z", .02)
    ball("stop", (.13,) * 3, (B, .25, 2.2), gold, None)
    b = O["beam"] = empty("beam")
    box("bm", (2.5, .10, .11), (0, 0, 0), gold, b, .03)
    for n in ("panL", "panR"):
        p = O[n] = empty(n)
        cyl("pan", .55, .06, (0, 0, 0), st, p, 40, "z", .02)
        for a in range(3):
            q = a * 2 * math.pi / 3 + math.pi / 2
            tube("chain", [(.5 * math.cos(q), .5 * math.sin(q), .02), (0, 0, 1.42)], [.014] * 2, gold, p, 8)
    k = O["cube"] = empty("cube")
    box("cb", (.66, .60, .62), (0, 0, .34), mat("wet", "#8F6B3E"), k, .05)
    for i in range(14):
        rg = np.random.default_rng(i)
        ball("cg", (.035, .02, .035), (rg.uniform(-.28, .28), -.30, rg.uniform(.1, .58)), mat("gr#F1D8A2", "#F1D8A2"), k)


def bag(name, par=None):
    b = O[name] = empty(name, par)
    m, d = mat("bagm", "#2E6FE0", .7, sheen=.3, bump=(30, .3, .01)), mat("bagd", "#F4C22B", .6)
    box("bb", (.38, .20, .46), (0, .30, .24), m, b, .07)
    box("bp", (.28, .09, .20), (0, .42, .14), d, b, .04)
    for s in (-1, 1):
        tube("bs", [(s * .13, .20, .44), (s * .14, .02, .52), (s * .145, -.16, .42), (s * .15, -.20, .22), (s * .17, -.05, .06), (s * .16, .2, .04)], [.024] * 6, d, b, 10)
    return b


def crab():
    c = O["crab"] = empty("crab")
    r, d, wh, bl = mat("crabm", "#F0503A", .35, coat=.5), mat("crabd", "#C93420", .4), mat("eyew", "#FFFFFF"), mat("black", "#0B0B0D")
    ball("cb", (.17, .11, .10), (0, 0, .13), r, c)
    for s in (-1, 1):
        for i in range(3):
            tube("cl", [(s * .12, -.04 + .05 * i, .12), (s * .23, -.05 + .07 * i, .15), (s * .27, -.06 + .09 * i, .0)], [.018, .016, .008], d, c, 8)
        tube("ca", [(s * .13, -.07, .15), (s * .24, -.13, .20), (s * .22, -.15, .30)], [.022] * 3, d, c, 8)
        ball("cw", (.065, .035, .075), (s * .20, -.16, .36), r, c)
        ball("ce", (.040, .03, .045), (s * .06, -.07, .27), wh, c)
        ball("cp", (.018, .012, .022), (s * .06, -.10, .27), bl, c)
        cyl("cs", .010, .1, (s * .06, -.05, .21), r, c, 8)


def build():
    fresh()
    bpy.context.scene.world = sky()
    camera(sun_rot=(.92, 0, -.42))
    f = bpy.data.lights.new("fill", "SUN")
    f.angle, f.color, f.energy = 1.5, (.85, .92, 1), 1.1
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.35, 0, .5)).to_quaternion()
    O["man"], O["bhai"] = Uncle(), person("#7A4FD0", "#3A4A5C")
    beach()
    scales()
    c, d, p = car("car", "#E23A2E")
    bag("bagw", O["man"].tor)
    bag("bagf")
    crab()
    basics()
    follow_button()
    box("pole", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    signs(2, 2)
    dk = mat("clay", "#5E4223", .9, bump=(9, .6, .03))
    for i in range(4):
        O[f"grip{i}"] = torus("grip", .17, .085, (0, 0, 0), dk, None, True, "z")
    for i in range(3):
        O[f"ring{i}"] = torus("ring", 1, .035, (0, 0, 0), mat("ringm", "#C79B5E", .3, coat=.6), None, True, "z")
    for i in range(16):
        O[f"drop{i}"] = ball("drop", (.034, .034, .05), (0, 0, 0), mat("dropm", "#4FC0FF", .08, coat=1, emit=.35), None, True)
    water(0, 0)
    c = O["clap"] = empty("clap")
    bk, wh = mat("dark", "#22252B", .4), mat("twhite", "#FFFFFF")
    box("c1", (.9, .05, .56), (0, 0, 0), bk, c, .03)
    a = O["claparm"] = empty("claparm", c)
    for par, z in ((c, .33), (a, .06)):
        box("c2", (.9, .05, .11), (.45 if par is a else 0, 0, z), bk, par, .01)
        for i in range(4):
            box("c3", (.10, .06, .10), ((.45 if par is a else 0) - .33 + .22 * i, 0, z), wh, par, .005)


def water(level, t):
    """Sea water that rises over the beach, cut open like the sand."""
    m, f = mat("tide", "#2AA9E0", .08, coat=1, bump=(2.2, .5, .06), alpha=.62), mat("tidef", "#2AA9E0", .15, alpha=.38)
    on = level > .005
    x = np.linspace(-14, 14, 90)
    z = level + .025 * np.sin(x * 2.3 + t * 4) + .012 * np.sin(x * 5 - t * 6) if on else np.full(90, -300.)
    V = [(a, FC, b) for a, b in zip(x, z)] + [(a, 14, b) for a, b in zip(x, z)]
    dyn("tidetop", V, [(i, i + 1, i + 91, i + 90) for i in range(89)], m)
    V = [(a, FC - .003, b) for a, b in zip(x, z)] + [(a, FC - .003, .0 if on else -300.01) for a in x]
    dyn("tidefr", V, [(i, i + 1, i + 91, i + 90) for i in range(89)], f)


# ------------------------------------------------------------------ helpers
def reset(t):
    hide_basics()
    hide_signs()
    for k in ["car", "bagf", "crab", "clap", "btn_h"] + [f"grip{i}" for i in range(4)] + [f"ring{i}" for i in range(3)] + [f"drop{i}" for i in range(16)]:
        put(O[k], FAR, (0, 0, 0), 1e-4)
    put(O["bagw"], (0, 0, 0), (0, 0, 0), 1e-4)
    put(O["claparm"], (-.45, 0, .36), (0, 0, 0))
    water(0, 0)
    balance(0)
    put(O["cube"], FAR, None, 1e-4)
    for n in ("man", "bhai"):
        who(n, STAND, FAR)


def balance(a):
    """a = tilt, plus = right side down."""
    put(O["beam"], (B, .10, 2.15), (0, a, 0))
    for n, s in (("panL", -1), ("panR", 1)):
        e = Vector((B + s * 1.18 * math.cos(a), .0, 2.15 - s * 1.18 * math.sin(a)))
        put(O[n], e - Vector((0, 0, 1.42)), (0, .03 * math.sin(a * 9), 0))


def crab_at(x, y, t, s=1.):
    put(O["crab"], (x + .05 * math.sin(t * 9), y, .03 * abs(math.sin(t * 14))), (0, .06 * math.sin(t * 14), 0), s)


def rings(t, x=0., y=.05, r=.42, a=1.):
    for i in range(3):
        q = (t * .55 + i / 3) % 1
        k = (r + .55 * q) * a
        put(O[f"ring{i}"], (x, y, .016), None, (max(k, 1e-4), max(k * .62, 1e-4), max(.9 * (1 - q) * a, 1e-4)))


IDLE = lambda t, **k: P(STAND, **{**dict(ms=.7, mo=.15, mw=.055, brow=.3, blink=blinkt(t, .8, 2.7), head=(0, 0, .12 * math.sin(t * 2))), **k})
LEGS = dict(fl=(-.15, .02, .04), fr=(.15, -.02, .0), flp=.3, frp=.2)


def scared(t, **k):
    return P(panic(t * .55), **{**dict(hip=(.02 * math.sin(t * 9), 0, .80), hl=(-.50, -.16, 1.34 + .10 * math.sin(t * 9)), hr=(.50, -.16, 1.34 + .10 * math.sin(t * 9 + 2)), **LEGS), **k})


def lie_back(tilt, h, x0=.35):
    """Root place and turn for a man who looks right and lies back to the left; h = height of the hips."""
    r = SIDE @ Euler((-tilt, 0, 0)).to_quaternion()
    return Vector((x0, .0, h)) - r @ Vector((0, 0, .80 * .95)), r


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    k = w("a", 2) + .05                                  # steps in, then drops
    put(O["bagw"], None, None, 1)
    st = ease(t / max(k - .05, .1))
    wk = math.sin(t * 13) * (t < k - .05)
    u = t - k
    z = 0 if u < 0 else -.60 * out(u / .30) - .24 * ease((u - .3) / 1.5) + .03 * math.sin(t * 6)
    walk = IDLE(t, ms=1, mo=.3, head=(-.05, 0, .15), hl=(-.34, -.12 - .18 * wk, .90), hr=(.34, -.12 + .18 * wk, .90), fl=(-.12, -.20 * wk, .07 * max(0, wk)), fr=(.12, .20 * wk, .07 * max(0, -wk)))
    who("man", walk if u < 0 else mix(walk, scared(t), ease(u / .18)), (lerp(.9, 0, st), lerp(1.3, .05, st), z), lerp(-.45, 0, ease((t - k + .15) / .2)))
    if u > 0:
        rings(t, a=ease(u / .2))
        for i in range(8):
            a = i * math.pi / 4
            q = u / .45
            if q < 1:
                put(O[f"puff{i}"], (.55 * math.cos(a) * (1 + q), .05 + .4 * math.sin(a), .1 + .5 * q - .6 * q * q), None, .10 * (1 - q))
    crab_at(1.95, -.35, t)
    put(O["q_h"], (1.15, -.3, 1.75), (0, .15 * math.sin(t * 6), 0), .85 * pop((t - w("a", 6)) / .3))
    e = ease(t / d)
    cam((lerp(.9, .1, e), lerp(-7.6, -6.6, e), lerp(2.3, 1.9, e)), (0, 0, lerp(.55, .35, e)), 38, .04 * math.exp(-u * 4) if u > 0 else 0, t)


def shot_b(t, d):
    k = w("b", 4)
    q = ease(t / max(w("b", 7) + .25, .1))
    z = lerp(-.55, -1.98, q)
    up = P(scared(t), hr=(.20, -.12, 1.98 + .03 * math.sin(t * 15)), hrd=(.1 * math.sin(t * 12), 0, 1), hrn=(0, -1, 0), er=(.8, .3, 0), hl=(-.42, -.14, 1.60), hld=(-.4, 0, 1), fl=(-.15, .05, .10 + .08 * math.sin(t * 9)), fr=(.15, -.05, .10 - .08 * math.sin(t * 9)), head=(-.30, 0, 0))
    who("man", up, (0, .05, z), 0)
    rings(t, r=.32)
    put(O["clap"], (-.02, -.6, 2.05), (0, -.06, 0), 1.0 * pop(t / .25))
    put(O["claparm"], None, (0, -.55 * (1 - ease((t - .25) / .10)), 0))
    say("sub", "FILM")
    put(O["sub_h"], (-.02, -.68, 1.94), (0, -.06, 0), .30 * max(pop(t / .25), 1e-3))
    put(O["cross0"], (-.0, -1.2, .0), None, .55 * max(1e-3, pop((t - w("b", 7, True) - .05) / .2)))
    crab_at(1.8, -.35, t)
    e = ease(t / d)
    cam((lerp(-.5, .2, e), lerp(-7.2, -6.6, e), 1.5), (0, 0, lerp(.35, .20, e)), 38, 0, t)


def shot_c(t, d):
    k = w("c", 5)
    z = lerp(-.25, -1.05, ease(t / max(k, .1))) if t < k else WAIST - .21 * math.exp(-(t - k) * 3.5) * math.cos((t - k) * 11)
    p = scared(t) if t < k else seq(t, (k, scared(t)), (k + .3, IDLE(t, hl=(-.46, -.20, 1.12), hr=(.46, -.20, 1.12), hld=(-.5, -.5, .2), hrd=(.5, -.5, .2), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open", look=(0, -.5), brow=.9, mo=.35, head=(.12, 0, 0), **LEGS)))
    who("man", p, (0, .05, z), 0)
    rings(t)
    a = pop((t - k) / .25)
    for i, s in ((0, -1), (1, 1)):
        put(O[f"ay{i}"], (s * (.98 + .05 * math.sin(t * 10)), -.5, .06), Euler((0, -s * math.pi / 2, 0)).to_quaternion(), .46 * a)
    card(0, "SIRF KAMAR TAK", "big", (0, -.6, 1.62), .27, pop((t - w("c", 4)) / .3), 2.35)
    crab_at(1.8, -.35, t)
    e = ease(t / d)
    cam((lerp(.5, -.1, e), lerp(-6.8, -6.0, e), 1.5), (0, 0, lerp(.35, .28, e)), 38, 0, t)


def shot_d1(t, d):
    k = w("d", 4) + .05
    u = t - k
    a = lerp(-.02, .27, out(u / .35)) + (.10 * math.exp(-u * 3.5) * math.sin(u * 12) if u > 0 else 0)
    balance(a)
    pl, pr = O["panL"].location, O["panR"].location
    who("man", mix(IDLE(t, look=(.7, 0), head=(0, 0, .35)), P(scared(t), fl=(-.12, 0, 0), fr=(.12, 0, 0), flp=0, frp=0, look=(.5, -.5)), ease(u / .2)), pl + Vector((0, 0, .03)), .1, .62)
    put(O["cube"], pr + Vector((0, 0, .03 + 1.2 * (1 - ease((t - .15) / .3)) ** 2)), None, pop((t - .1) / .2))
    card(0, "SHAREER 1X", "tag", (B - 1.0, -.7, 3.02), .20, pop((t - w("d", 3)) / .3), 1.52)
    card(1, "RET 2X", "sub", (B + .90, -.7, 3.02), .25, pop((t - k) / .3), 1.50)
    e = ease(t / d)
    cam((B + lerp(-.8, .3, e), lerp(-7.9, -7.3, e), 1.9), (B, 0, 1.45), 38, 0, t)


def shot_d2(t, d):
    z = WAIST + .07 * math.sin(t * 4.5)
    who("man", IDLE(t, hl=(-.50, -.16, 1.16), hr=(.50, -.16, 1.16), hld=(-.5, -.5, .1), hrd=(.5, -.5, .1), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open", ms=1, mo=.45, brow=.8, **LEGS), (0, .05, z), 0)
    rings(t)
    for i in range(4):
        q = (t * .8 + i / 4) % 1
        put(O[f"ay{i}"], ((-.72, .72, -1.12, 1.12)[i], -.75, -1.35 + .75 * q), (0, 0, 0), .42 * math.sin(q * math.pi) * pop(t / .2) + 1e-4)
    crab_at(1.8, -.35, t)
    e = ease(t / d)
    cam((lerp(-.3, .2, e), lerp(-6.0, -5.7, e), 1.2), (0, 0, lerp(.15, .1, e)), 38, 0, t)


def shot_e(t, d):
    k = w("e", 6)
    yank = max(0, math.sin(t * 7)) * (1 - .8 * ease((t - k) / .2))
    g = ease((t - k + .1) / .3)
    p = P(STAND, hip=(.03 * math.sin(t * 7), 0, .80 + .05 * yank), lean=(.30, .05 * math.sin(t * 7), 0), head=(-.20, 0, 0), hl=(-.20, -.34, .96 + .06 * yank), hr=(.30, -.34, .96 + .06 * yank), hld=(.2, -.5, -.8), hrd=(-.2, -.5, -.8), sl="fist", sr="fist", el=(-.9, .3, -.2), er=(.9, .3, -.2),
          fl=(-.15, .02, 0), fr=(.18, -.10, .10 + .14 * yank), flp=.1, frp=.4, blink=.15 + .3 * yank, brow=.1, anger=.9 - 1.6 * g, mo=.4 + .3 * yank, ms=-.5, mw=.055, look=(0, -.5))
    who("man", p, (0, .05, WAIST + .03 * yank), 0)
    rings(t * 1.6, r=.45)
    for i in range(4):
        fx = (-.15, .18)[i % 2] * .95
        put(O[f"grip{i}"], (fx, .02, WAIST + (.10 if i < 2 else .32) + .02 * math.sin(t * 30) * g), None, max(1e-4, (1.45 - .50 * g) * ease((t - .1) / .3)))
    for i in range(4):
        v = Vector(((-1, 1, -1, 1)[i], 0, (.28, .28, -.35, -.35)[i])).normalized()
        c = Vector((0, -.75, WAIST + .28))
        put(O[f"ar{i}"], c + v * (1.12 - .22 * g + .04 * math.sin(t * 12)), Vector((0, 0, 1)).rotation_difference(-v), .42 * pop((t - k - .05 * i) / .2))
    card(0, "AUR JAKAD!", "sub", (0, -.6, 1.55), .30, pop((t - k) / .3), 2.1)
    e = ease(t / d)
    cam((lerp(-.6, .1, e), lerp(-6.2, -5.5, e), 1.1), (0, 0, lerp(.18, .05, e)), 38, .02 * g * math.exp(-max(0, t - k) * 3), t)


def shot_f(t, d):
    k = w("f", 4)
    lift = ease((t - k + .25) / .45)
    q = math.sin(t * 34) * .010 * lift
    zc = lerp(1.15, 1.98, lift)
    a = P(STAND, hip=(.02 * math.sin(t * 7), 0, lerp(.62, .76, lift) + q), lean=(-.05, .05 * math.sin(t * 5), 0), head=(-.12, 0, 0), hl=(-.44, -.06, zc / .95 - .02), hr=(.44, -.06, zc / .95 - .02), hld=(-.2, -.2, 1), hrd=(.2, -.2, 1), hln=(0, 0, 1), hrn=(0, 0, 1), sl="open", sr="open", el=(-1, .2, -.1), er=(1, .2, -.1),
          fl=(-.24, 0, 0), fr=(.24, 0, 0), blink=.35, brow=.1, anger=.9, mo=.55, ms=-.4, mw=.062)
    who("man", a, (S, -.1, 0), 0)
    put(O["car"], (S + .02, -.05, zc + .02 + q * 2 - .10), (0, .05 * math.sin(t * 5), 0), .56)
    for i in range(6):
        u = (t * 1.6 + i / 6) % 1
        put(O[f"drop{i}"], (S + (-1, 1)[i % 2] * (.20 + .35 * u), -.35, 1.60 + .25 * u - .6 * u * u), None, 1.1 * (1 - u) * lift + 1e-4)
    card(0, "1 PAIR", "big", (S - .62, -.8, 3.45), .30, pop((t - w("f", 0)) / .3), 1.35)
    card(1, "= 1 CAR", "sub", (S + .72, -.8, 3.45), .30, pop((t - k) / .3), 1.35)
    e = ease(t / d)
    cam((S + lerp(.9, -.2, e), lerp(-8.2, -7.2, e), 1.4), (S, 0, 1.72), 38, 0, t)


def shot_g(t, d):
    k = w("g", 3)
    lv = .60 * ease((t - k + .5) / max(d - k + .1, .1)) + .01
    water(lv, t)
    p = scared(t, head=(-.25, 0, .25 * math.sin(t * 5)), look=(.6 * math.sin(t * 5), 0), hl=(-.50, -.14, 1.66 + .08 * math.sin(t * 11)), hr=(.50, -.14, 1.66 + .08 * math.sin(t * 11 + 2)))
    who("man", p, (0, .05, WAIST), 0)
    for i in range(4):
        q = (t * .9 + i / 4) % 1
        put(O[f"ay{i}"], ((-1.12, 1.12, -1.55, 1.55)[i], -.9, .15 + .75 * q), (0, 0, 0), .42 * math.sin(q * math.pi) * pop((t - k) / .2) + 1e-4)
    card(0, "PAANI CHADH RAHA HAI", "big", (0, -.6, 1.90), .22, pop((t - w("g", 5)) / .3), 2.6)
    e = ease(t / d)
    cam((lerp(.6, -.1, e), lerp(-7.0, -5.9, e), 1.7), (0, 0, lerp(.30, .36, e)), 38, 0, t)


def shot_h(t, d):
    k = w("h", 6)
    rel = k + .12
    calm = ease((t - w("h", 3)) / .35)
    c = IDLE(t, hl=(-.30, -.38, 1.14), hr=(.30, -.38, 1.14), hld=(0, -.6, -.3), hrd=(0, -.6, -.3), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open", blink=1 if t < k - .3 else 0, ms=.7, mo=.2, **LEGS)
    wind = P(IDLE(t), hr=(.50, .10, 1.62), hrd=(.2, .2, 1), sr="fist", hl=(-.40, -.20, 1.15), er=(.9, .4, 0), lean=(0, .12, 0), look=(.6, .2), anger=.4, **LEGS)
    thr = P(wind, hr=(.66, -.28, 1.50), hrd=(1, -.4, .2), sr="open", lean=(.05, .18, 0), mo=.5)
    done = P(THUMB, **LEGS)
    p = mix(scared(t), c, calm) if t < k - .25 else seq(t, (k - .25, c), (k - .02, wind), (rel, thr), (rel + .25, thr), (rel + .55, done))
    who("man", p, (0, .05, WAIST + .02 * math.sin(t * 4)), 0)
    rings(t * .6, a=.9)
    if t < k - .05:
        put(O["bagw"], None, None, 1)
    else:
        h0 = world("man", (.56, -.02, 1.55))
        u = max(0, t - rel)
        q = min(u / .55, 1)
        tr = Vector((2.05, .35, .02))
        pos = h0 if u <= 0 else h0.lerp(tr, q) + Vector((0, 0, 1.0 * 4 * q * (1 - q) * .5))
        put(O["bagf"], pos - Vector((0, .2, .18 * (1 - q))), (0, 5.0 * q * (q < 1), 0), .95)
    card(0, "1. GHABRAO MAT", "big", (0, -.6, 1.95), .25, pop((t - w("h", 3)) / .3), 2.25)
    card(1, "2. BAG PHENKO", "sub", (0, -.6, 1.55), .25, pop((t - w("h", 6)) / .3), 2.25)
    e = ease(t / d)
    cam((lerp(-.3, .3, e), lerp(-6.4, -6.9, e), 1.5), (lerp(0, .25, e), 0, lerp(.42, .48, e)), 38, 0, t)


REST = dict(hl=(-.62, -.02, 1.52), hr=(.62, -.02, 1.52), hld=(-.5, 0, .6), hrd=(.5, 0, .6), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open", el=(-.5, .6, 0), er=(.5, .6, 0))


def shot_i(t, d):
    k = w("i", 1)
    q = ease((t - k) / .9)
    loc, r = lie_back(.05 + .80 * q, lerp(-.02, -.08, q) + .015 * math.sin(t * 4), lerp(.0, .35, q))
    who("man", mix(IDLE(t, look=(.2, 0), **LEGS), P(IDLE(t), ms=.8, mo=.3, head=(.18, 0, -.45), look=(-.3, .2), **REST, **LEGS), q), loc, r)
    rings(t * .7, lerp(0, -.25, q), 0, lerp(.42, .62, q))
    for i, s in ((0, -1), (1, 1)):                       # weight spreads
        put(O[f"ay{i}"], (-.35 + s * (.62 + .18 * abs(math.sin(t * 5))), -.75, .68), Euler((0, s * math.pi / 2, 0)).to_quaternion(), .50 * pop((t - w("i", 5)) / .25))
    card(0, "3. PEECHE LETO", "big", (0, -.6, 1.60), .27, pop((t - w("i", 2)) / .3), 2.4)
    crab_at(1.75, -.35, t)
    e = ease(t / d)
    cam((lerp(.5, .0, e), lerp(-6.6, -5.9, e), 1.5), (0, 0, lerp(.35, .22, e)), 38, 0, t)


def shot_j(t, d):
    k, k2 = w("j", 5), w("j", 9)
    f = ease((t - k2) / 1.1)
    loc, r = lie_back(.85 + .68 * f, -.08 + .16 * f + .012 * math.sin(t * 4), .35)
    s = math.sin(t * 7)
    who("man", P(IDLE(t), ms=.7 + .3 * f, mo=.3 + .3 * f, head=(.18, 0, -.5), look=(-.3, .2), **REST, fl=(-.15, .12 * s, .06), fr=(.15, -.12 * s, .06), flp=.5, frp=.5), loc, r)
    rings(t, -.25, 0, .62)
    for i in range(16):                                  # water runs down along the legs
        q = (t * .8 + i / 16) % 1
        ax = .42 + .55 * (i % 4) / 3 + .10 * math.sin(i * 5)
        put(O[f"drop{i}"], (ax - .1 * q, -.55 - .1 * (i % 2), .05 - 1.15 * q), None, 1.25 * math.sin(math.pi * min(q * 1.3, 1)) * ease((t - k) / .3) + 1e-4)
    a = (1 - f) * pop((t - w("j", 1)) / .25)
    put(O["ar0"], (1.30, -.7, -.35 + .06 * s), Euler((0, .0, 0)).to_quaternion(), max(.34 * a, 1e-4))
    put(O["ar1"], (1.30, -.7, -.85 + .06 * s), DOWN, max(.34 * a, 1e-4))
    card(0, "4. PAIR HILAO", "big", (0, -.6, 1.55), .27, pop((t - w("j", 1)) / .3) * (1 - ease((t - k2 + .25) / .2)), 2.3)
    card(1, "RET DHEELI!", "sub", (0, -.6, 1.55), .30, pop((t - k2) / .3), 2.3)
    put(O["tick0"], (1.02, -.7, 1.12), None, .20 * max(1e-3, pop((t - k2 - .7) / .25)))
    e = ease(t / d)
    cam((lerp(-.1, .25, e), lerp(-5.9, -5.5, e), lerp(1.1, 1.3, e)), (.1, 0, lerp(.10, .16, e)), 38, 0, t)


def shot_k(t, d):
    k = w("k", 8)
    who("bhai", scared(t), (-.62, .05, WAIST), .15)
    rings(t, -.62)
    st = w("k", 4)
    q = ease(t / max(st, .1))
    wk = math.sin(t * 13) * (t < st - .05)
    base = Vector((lerp(2.9, 1.80, q), -.05, 0))
    run = P(IDLE(t), hl=(-.40, -.38, 1.25), hr=(.34, -.30, 1.25), sl="open", sr="open", hld=(-.1, -1, .3), hrd=(.1, -1, .3), fl=(-.12, -.22 * wk, .08 * max(0, wk)), fr=(.12, .22 * wk, .08 * max(0, -wk)), lean=(.12, 0, 0), brow=1, anger=-.7, mo=.5)
    stop = P(IDLE(t), hl=(-.42, -.34, 1.38), hr=(.42, -.34, 1.38), hld=(-.1, -.2, 1), hrd=(.1, -.2, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open", el=(-.8, .3, -.4), er=(.8, .3, -.4), lean=(-.10, 0, 0), brow=1, anger=-.6, mo=.5, look=(0, 0))
    who("man", seq(t, (st - .1, run), (st + .15, stop), (k - .25, stop), (k, phone_pose(t))), base, lerp(-1.2, -.35, ease((t - st) / .3)))
    if t > k - .08:
        hold_phone()
    put(O["cross0"], (.55, -.8, .62), None, .34 * max(1e-3, pop((t - st) / .22)) * (1 - ease((t - k + .2) / .2)) + 1e-4)
    for i, n in enumerate((8, 9, 10)):
        card(i, ("1", "1", "2")[i], ("big", "tag", "sub")[i], (.10 + .52 * i, -.7, 2.25), .56, max(pop((t - w("k", n)) / .25), 1e-3), .46)
    e = ease(t / d)
    cam((lerp(.2, .8, e), lerp(-7.9, -7.0, e), 1.8), (.62, 0, lerp(.60, .72, e)), 38, 0, t)


def shot_l(t, d):
    pr = w("l", 8) + .02
    c = pr + 1.0                                         # he sinks himself
    put(O["btn_h"], (.74, -.30, 1.42), (0, 0, -.06), 1)
    press_button(t, pr)
    u = t - c
    p = follow_act(t, "l", 7, pr)
    z = 0.
    rot = Quaternion()
    if u > 0:
        z = WAIST * out(u / .28) - .10 * math.exp(-u * 5) * math.sin(u * 14)
        oh = scared(t, look=(0, -.6), head=(.05, 0, 0))
        okk = P(THUMB, ms=1, mo=.5, mw=.064, hl=(-.36, -.36, 1.12), hld=(.35, -1, .1), hln=(1, .3, 0), sl="thumb", el=(-.7, .6, -.4), head=(-.05, .06 * math.sin(t * 9), 0), blink=blinkt(t, c + 1.35), **LEGS)
        p = seq(t, (c, p), (c + .12, oh), (c + .75, oh), (c + 1.0, okk))
        rings(t, 0, -.3, .45, ease(u / .2))
        for i in range(8):
            a = i * math.pi / 4
            q = u / .45
            if q < 1:
                put(O[f"puff{i}"], (.55 * math.cos(a) * (1 + q), -.3 + .4 * math.sin(a), .1 + .5 * q - .6 * q * q), None, .10 * (1 - q))
    who("man", p, (0, -.30, z), rot)
    crab_at(-1.15, -.45, t, 1.25)
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .35) / .5)
    c1 = lerp(np.array((-.05, -5.2, 1.45)) * (1 - k) + np.array((.42, -4.0, 1.5)) * k, np.array((.1, -6.2, 1.5)), e)
    c2 = lerp(np.array((.05, 0, 1.10)) * (1 - k) + np.array((.38, 0, 1.22)) * k, np.array((.15, 0, .52)), e)
    cam((c1[0], -.2 + c1[1], c1[2]), (c2[0], -.2, c2[2]), 38, .03 * math.exp(-u * 4) if u > 0 else 0, t)


def shot_cover(t, d):
    t = .6
    who("man", scared(t, mo=.9, hl=(-.50, -.18, 1.50), hr=(.50, -.18, 1.50)), (0, .05, WAIST), 0)
    rings(t)
    crab_at(1.15, -.55, t, 1.2)
    for i, s in ((0, -1), (1, 1)):
        put(O[f"ar{i}"], (s * .72, -.8, -.75), DOWN, .55)
    cam((.1, -5.0, 1.1), (.0, 0, .42), 38)


def COVER(f, font):
    return [("DALDAL MEIN", 280, "white", font(160)), ("PHAS GAYE TO?", 445, YEL, font(138))]


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def events():
    S_ = START
    e = [(w("a", 2) + .05, "splash", .8), (w("a", 2) + .05, "boing", .4), (w("a", 6), "pop", .6)]
    e += [(S_["b"] + .30, "clunk", .8), (S_["b"] + .6, "wind", .4, S_["c"] - S_["b"] - .6), (S_["b"] + w("b", 7, True) + .05, "pop", .8)]
    e += [(S_["c"] + w("c", 5), "boing", .6), (S_["c"] + w("c", 4), "pop", .6)]
    e += [(S_["d"] + .35, "clunk", .6), (S_["d"] + w("d", 3), "pop", .5), (S_["d"] + w("d", 4) + .05, "clunk", .9), (S_["d"] + w("d", 4) + .1, "boing", .5), (S_["d"] + w("d", 8), "shine", .4)]
    e += [(S_["e"] + .1 + .9 * i, "whoosh", .4) for i in range(2)] + [(S_["e"] + w("e", 6), "crash", .35), (S_["e"] + w("e", 6), "pop", .6)]
    e += [(S_["f"] + w("f", 0), "pop", .6), (S_["f"] + w("f", 4) - .2, "whoosh", .7), (S_["f"] + w("f", 4), "pop", .6)]
    e += [(S_["g"] + w("g", 3) - .3, "splash", .7), (S_["g"] + w("g", 5), "pop", .6), (S_["g"] + w("g", 5) + .3, "splash", .5)]
    e += [(S_["h"] + w("h", 3), "pop", .6), (S_["h"] + w("h", 6), "pop", .6), (S_["h"] + w("h", 6) + .12, "whoosh", .9), (S_["h"] + w("h", 6) + .67, "clunk", .6)]
    e += [(S_["i"] + w("i", 1), "whoosh", .6), (S_["i"] + w("i", 2), "pop", .6), (S_["i"] + w("i", 1) + .7, "splash", .4)]
    e += [(S_["j"] + w("j", 1), "pop", .6), (S_["j"] + w("j", 5), "splash", .4), (S_["j"] + w("j", 9), "pop", .6), (S_["j"] + w("j", 9) + .7, "shine", .6)]
    e += [(S_["k"] + w("k", 4), "screech", .25), (S_["k"] + w("k", 4), "pop", .7)] + [(S_["k"] + w("k", n), "ding", .4) for n in (8, 9, 10)]
    pr = S_["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + 1.0, "splash", .9), (pr + 1.0, "boing", .5), (pr + 2.0, "shine", .5)]
    return e
