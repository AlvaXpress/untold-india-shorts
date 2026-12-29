"""Angithi in a closed room: a cut-open bedroom at night, a blood vessel, and the yard outside. The gas is drawn as small two-ball monsters (C + O)."""
from pathlib import Path
from props import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"b": .3, "e": .1, "g": .3, "j": .1, "k": .25}, splits={"i": lambda: w("i", 6) - .06, "j": lambda: w("j", 8) - .02, "k": lambda: w("k", 4) - .06}, tail=2.1)
Y, B = 100.0, 200.0                                     # where the yard and the blood vessel stand
SETS, KK, NCO, NOX = {}, .74, 16, 3
BEDTOP, AX, AY = .56, 1.22, -.45                        # mattress height, place of the angithi
QX, QY = np.linspace(-1.02, .66, 34), np.linspace(-.12, 1.56, 30)


def on_set(name):
    have = {o for s in SETS.values() for o in s}
    SETS[name] = [o for o in bpy.data.objects if o not in have and o.type not in ("LIGHT", "CAMERA")]


def show(name, lamp=1.0):
    for n, objs in SETS.items():
        for o in objs:
            if o.type != "EMPTY":
                o.hide_render = n not in (name, "common")
    s, f = O["sun"].data, O["fill"].data
    s.energy, f.energy = {"room": (.75 + 2.1 * lamp, .75 + .85 * lamp), "yard": (2.1, .9), "blood": (3.0, 1.1)}[name]
    s.color = lerp((.62, .74, 1), (1, .93, .82), lamp) if name == "room" else ((.80, .87, 1) if name == "yard" else (1, .95, .9))
    O["bulb"].data.energy = 55 * lamp * (name == "room")


# ------------------------------------------------------------------ building
def angithi():
    e = O["ang"] = empty("ang")
    iron, clay = mat("iron", "#3B3E45", .55, metal=.4, bump=(30, .3, .01)), mat("clay", "#B5562E", .85, bump=(18, .4, .01))
    cyl("bowl", .20, .30, (0, 0, .29), clay, e, 40, "z", .02, r2=.31)
    torus("lip", .30, .032, (0, 0, .44), iron, e, axis="z")
    torus("band", .245, .018, (0, 0, .26), iron, e, axis="z")
    for i in range(3):
        a = i * 2 * math.pi / 3 + .5
        tube("leg", [(.17 * math.cos(a), .17 * math.sin(a), .18), (.25 * math.cos(a), .25 * math.sin(a), 0)], [.024] * 2, iron, e, 10)
    for s in (-1, 1):
        q = np.linspace(0, math.pi, 12)
        tube("hnd", np.stack([s * (.31 + .10 * np.sin(q)), 0 * q - .09 * np.cos(q), .38 + 0 * q], 1), [.014] * 12, iron, e, 8, up=(0, 0, 1))
    for i in range(-2, 3):
        a = -math.pi / 2 + i * .42
        o = cyl("vent", .032, .03, (.222 * math.cos(a), .222 * math.sin(a), .24), mat("ventg", "#FF6A12", .5, emit=2.6), e, 14, "y", .004)
        o.rotation_quaternion = Euler((0, 0, a + math.pi / 2)).to_quaternion()
    rg = np.random.default_rng(4)
    coal, hot, hot2 = mat("coal", "#1B1A1D", .9, bump=(14, .8, .03)), mat("ember", "#FF3A08", .7, emit=1.3), mat("ember2", "#FF7A14", .7, emit=1.5)
    cyl("bed_", .28, .05, (0, 0, .43), hot, e, 30)
    for i in range(34):
        r, a = .25 * math.sqrt(rg.random()), rg.uniform(0, 6.28)
        b = box("lump", tuple(rg.uniform(.07, .12, 3)), (r * math.cos(a), r * math.sin(a), .47 + .07 * (1 - r / .25) + rg.uniform(0, .02)), (coal, hot, coal, hot2)[i % 4], e, .02)
        b.rotation_quaternion = Euler(tuple(rg.uniform(0, 3, 3))).to_quaternion()
    L = bpy.data.lights.new("glow_", "POINT")
    L.energy, L.color, L.shadow_soft_size = 26, (1, .42, .14), .22
    g = add("glow_", L, None, e)
    g.location = (0, 0, .98)
    O["emberl"] = g


def gas():
    """CO: a dark carbon ball and a red oxygen ball with a cross little face."""
    c, o, wh, bl = mat("carb", "#5B4E86", .3, coat=.6, emit=.16), mat("oxy", "#E8402F", .3, coat=.6, emit=.2), mat("eyew", "#FFFFFF", .3, emit=.6), mat("black", "#0B0B0D", .25, coat=.4)
    for i in range(NCO):
        e = O[f"co{i}"] = empty("co")
        ball("cb", (.17,) * 3, (-.08, 0, 0), c, e)
        ball("ob", (.14,) * 3, (.15, .01, .03), o, e)
        for s in (-1, 1):
            ball("ew", (.050, .030, .058), (-.09 + s * .062, -.148, .035), wh, e)
            ball("ep", (.022, .016, .026), (-.082 + s * .055, -.176, .028), bl, e)
            b = box("br", (.095, .022, .024), (-.09 + s * .066, -.172, .098), bl, e, .008)
            b.rotation_quaternion = Euler((0, -s * .42, 0)).to_quaternion()
        q = np.linspace(-.05, .05, 8)
        tube("mo", np.stack([-.09 + q, -.168 + 0 * q, -.065 - 9 * q ** 2 + .01], 1), [.010] * 8, bl, e, 8)
    bu = mat("o2", "#35B6FF", .25, coat=.8, emit=.25)
    for i in range(NOX):
        e = O[f"ox{i}"] = empty("ox")
        ball("o1", (.17,) * 3, (-.10, 0, 0), bu, e)
        ball("o2", (.17,) * 3, (.12, 0, 0), bu, e)
        for s in (-1, 1):
            ball("ew", (.042, .028, .052), (.01 + s * .075, -.155, .035), wh, e)
            ball("ep", (.020, .016, .028), (.01 + s * .075, -.182, .035), bl, e)
        q = np.linspace(-.05, .05, 8)
        tube("mo", np.stack([.01 + q, -.165 + 0 * q, -.055 + 9 * q ** 2 - .01], 1), [.010] * 8, bl, e, 8)


def room():
    wall = mat("rwall", "#7FA8B8", .9, bump=(3, .15, .02), vary=(1.2, "#6D97A8", .7))
    wood, dark = mat("wood", "#9A5B2C", .6, bump=(12, .2, .005, (1, 8, 8)), vary=(9, "#6F3D1A", .7, (.5, 8, 8))), mat("dwood", "#5A3519", .6)
    trim, brick = mat("rtrim", "#EFE4CF", .8), mat("brick", "#A9573A", .9, bump=(9, .5, .03), vary=(7, "#8A4129", .8))
    box("rfloor", (4.7, 3.7, .16), (0, .55, -.08), mat("rfloor", "#B9713F", .6, coat=.2, bump=(8, .2, .01), vary=(2.2, "#99572C", .8)), None, .01)
    box("rback", (4.7, .16, 3.2), (0, 2.38, 1.6), wall, None, .01)
    for s in (-1, 1):
        box("rside", (.16, 3.7, 3.2), (s * 2.33, .55, 1.6), wall, None, .01)
        box("rcut", (.20, .05, 3.2), (s * 2.33, -1.32, 1.6), brick, None, .01)
    box("rroof", (5.0, 3.9, .18), (0, .52, 3.29), brick, None, .02)
    box("skirt", (4.5, .05, .14), (0, 2.28, .07), trim, None, .01)
    box("rug", (1.7, 1.0, .02), (.75, -.55, .01), mat("rug", "#C5343F", .95, sheen=.5, bump=(60, .4, .01), vary=(5, "#E5A93A", .8)), None, .01)
    # bed
    box("frame", (2.45, 1.75, .16), (-.62, .72, .26), wood, None, .03)
    for x in (-1.80, .56):
        for y in (-.10, 1.54):
            box("bleg", (.10, .10, .5), (x, y, .25), dark, None, .02)
    box("headb", (.10, 1.80, 1.15), (-1.88, .72, .60), wood, None, .05)
    box("mattr", (2.38, 1.70, .22), (-.62, .72, .45), mat("sheet", "#F3EBDD", .9, sheen=.4), None, .07)
    pil = mat("pillow", "#FFFFFF", .85, sheen=.4)
    for y in (.33, 1.12):
        ball("pil", (.24, .36, .11), (-1.50, y, BEDTOP + .06), pil, None, fn=lambda v: np.sign(v) * np.abs(v) ** .8)
    # window: night outside, two shutters on hinges
    wx, wz = .30, 1.95
    box("wnight", (1.0, .04, 1.0), (wx, 2.28, wz), mat("wnight", "#16275E", .5, emit=.55), None, 0)
    ball("wmoon", (.13, .02, .13), (wx + .24, 2.25, wz + .25), mat("moonm", "#FFF6D8", .5, emit=2.2), None)
    for dx, dz, sx, sz in ((-.55, 0, .10, 1.2), (.55, 0, .10, 1.2), (0, .55, 1.2, .10), (0, -.55, 1.2, .10)):
        box("wfr", (sx, .12, sz), (wx + dx, 2.25, wz + dz), trim, None, .015)
    for s in (-1, 1):
        h = O[f"sash{s}"] = empty("sash")
        h.location = (wx + s * .50, 2.17, wz)
        for dx, dz, sx, sz in ((-.03, 0, .06, 1.0), (-.47, 0, .06, 1.0), (-.25, .47, .5, .06), (-.25, -.47, .5, .06), (-.25, 0, .5, .04)):
            box("sfr", (sx, .04, sz), (s * dx, 0, dz), dark, h, .008)
        box("sgl", (.44, .012, .94), (s * -.25, 0, 0), mat("sgl", "#A9D4F0", .1, coat=1, alpha=.22), h, 0)
    box("door", (.86, .08, 2.05), (1.62, 2.27, 1.03), wood, None, .02)
    for z in (.62, 1.5):
        box("dpan", (.56, .03, .62), (1.62, 2.22, z), dark, None, .03)
    box("bolt", (.26, .04, .05), (1.36, 2.19, 1.10), mat("carsteel", "#D5DADF", .30, metal=1), None, .01)
    box("pic", (.62, .04, .46), (-1.15, 2.27, 2.05), mat("gold", "#E2B14A", .22, metal=1), None, .02)
    box("pic2", (.50, .05, .34), (-1.15, 2.26, 2.05), mat("picm", "#F2A65A", .7, vary=(3, "#3F8A7A", 1)), None, .005)
    tube("wire", [(0, .2, 3.2), (0, .2, 2.78)], [.012] * 2, mat("black", "#0B0B0D"), None, 8)
    O["lampb"] = ball("lampb", (.085, .085, .11), (0, .2, 2.70), mat("lampm", "#FFE9B0", .4, emit=5), None, True)
    dyn("quilt", quilt(0), quilt_f(), mat("quilt", "#C8326B", .9, sheen=.6, bump=(7, .5, .03), vary=(4.5, "#F0B23C", .9)))
    O["quilt"].modifiers.new("t", "SOLIDIFY").thickness = .035
    on_set("room")
    b = bpy.data.lights.new("bulb", "POINT")
    b.color, b.shadow_soft_size = (1, .80, .52), .12
    O["bulb"] = add("bulb", b)
    O["bulb"].location = (0, .1, 2.5)


def quilt_f():
    n, m = len(QX), len(QY) + 5
    return [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]


def quilt(t, a=1.):
    """Blanket over the man (back) and the child (front); it rises and falls with their breath."""
    X, YY = np.meshgrid(QX, QY, indexing="ij")
    br = 1 + .055 * math.sin(t * 2.3) * a
    fade = np.clip((.50 - X) / .22, 0, 1)
    z = .045 + .40 * br * np.exp(-((YY - 1.10) / .37) ** 4) * (.35 + .65 * fade) + .32 * br * np.exp(-((YY - .30) / .33) ** 4) * np.clip((.10 - X) / .25, 0, 1)
    z += .010 * np.sin(X * 17 + 2 * YY) * np.sin(YY * 13)
    top = np.stack([X, YY, BEDTOP + z], 2)
    f = [np.stack([QX, 0 * QX - .155 - .02 * k * np.sin(QX * 9), BEDTOP + z[:, 0] - .02 - .072 * k], 1)[:, None] for k in range(5, 0, -1)]
    return np.concatenate(f + [top], 1).reshape(-1, 3)


def yard():
    e = O["yardset"] = empty("yardset", anim=False)
    grass = mat("ngrass", "#4C8F4A", .95, bump=(30, .8, .05), vary=(1.5, "#2F6B45", .9))
    ball("lawn", (60, 60, 4), (Y, 20, -4.0), grass, e)
    box("path", (1.7, 9, .06), (Y, -.4, .01), mat("path", "#B7A58C", .9, bump=(9, .5, .03)), e, .02)
    wall, trim, wood = mat("hwall", "#E8B06A", .85, bump=(4, .3, .02)), mat("rtrim", "#EFE4CF", .8), bpy.data.materials["wood"]
    for x, wd in ((-2.05, 3.1), (2.05, 3.1)):
        box("hw", (wd, .25, 3.0), (Y + x, 4.0, 1.5), wall, e, .02)
    box("hw", (1.0, .25, .85), (Y, 4.0, 2.58), wall, e, .02)
    box("hin", (1.1, .05, 2.3), (Y, 5.0, 1.1), mat("hin", "#FFC46B", .6, emit=.9), e, 0)
    for s in (-1, 1):
        box("hins", (.05, 1.2, 2.3), (Y + s * .56, 4.5, 1.1), mat("hins", "#D9904A", .8), e, 0)
        box("hjamb", (.10, .34, 2.2), (Y + s * .52, 3.96, 1.08), trim, e, .01)
        box("hwin", (.95, .06, .85), (Y + s * 1.95, 3.86, 1.65), mat("hwinl", "#FFD27A", .4, emit=1.0), e, .01)
        for a_, b_ in (((1.12, .10, .09), 0), ((.05, .10, .85), 1)):
            for q in ((-.46, .46) if not b_ else (-.5, 0, .5)):
                box("hwf", a_, (Y + s * 1.95 + (q if b_ else 0), 3.82, 1.65 + (0 if b_ else q)), trim, e, .01)
    box("hlint", (1.24, .34, .12), (Y, 3.96, 2.20), trim, e, .01)
    r = box("hroof", (8.2, 2.6, .16), (Y, 4.6, 3.35), mat("hroof", "#A8432F", .8, bump=(3, .9, .06, (6, 1, 1))), e, .03)
    r.rotation_quaternion = Euler((.32, 0, 0)).to_quaternion()
    d = O["ydoor"] = empty("ydoor", e)
    d.location = (Y - .47, 3.84, 0)
    box("yd", (.92, .07, 2.12), (.46, 0, 1.08), wood, d, .02)
    leaf, trunk = mat("nleaf", "#2C7A4C", .6), mat("trunk", "#6B4423", .9)
    for x, y, r_ in ((-5.2, 6, 1.6), (5.3, 7, 1.9), (-8.5, 11, 2.3), (9, 12, 2.2), (-2.5, 13, 2.2), (3.2, 14, 2.4)):
        cyl("trunk", .16, 2.4, (Y + x, y, 1.0), trunk, e)
        for q in range(3):
            ball("crown", (r_ * (1 - q * .22),) * 2 + (r_ * .8,), (Y + x + .15 * q, y, 2.8 + q * r_ * .7), leaf, e)
    ball("moon", (1.5,) * 3, (Y + 4.8, 40, 17.5), mat("moonm", "#FFF6D8", .5, emit=2.2), e)
    on_set("yard")


def blood():
    e = O["bloodset"] = empty("bloodset", anim=False)
    box("bback", (60, .3, 40), (B, 7, 0), mat("bback", "#8E0F1E", .7, bump=(.7, .9, .4), vary=(.35, "#C4263A", 1), emit=.12), e, 0)
    rbc = mat("rbc", "#E2293A", .32, coat=.5, sss=.15)

    def disc(v):
        r = np.hypot(v[:, 0], v[:, 1])
        return v * np.stack([0 * r + 1, 0 * r + 1, .36 * (1 - .60 * np.exp(-(r / .48) ** 2))], 1)
    O["cell"] = empty("cell", e)
    ball("rbcb", (1.55,) * 3, (0, 0, 0), rbc, O["cell"], fn=disc)
    seat = mat("seatm", "#FFB9A6", .5)
    for x in (-.86, 0, .86):
        torus("seat", .20, .045, (x, -.50, .47 - .02), seat, O["cell"], axis="z")
    for i in range(12):
        O[f"rb{i}"] = empty("rb", e)
        ball("rbcs", (.62,) * 3, (0, 0, 0), rbc, O[f"rb{i}"], fn=disc)
    on_set("blood")


def extras():
    r, wh, g = mat("ared", RED, .35, emit=.35, coat=.3), mat("twhite", "#FFFFFF", .4, emit=.5), mat("tickg", "#2FD65B", .35, emit=.4, coat=.3)
    for n in ("cross", "cross2"):
        x = O[n] = empty(n)
        for m, k, y in ((wh, 1.0, .06), (r, .82, 0)):
            for s in (-1, 1):
                b = box("cr", (1.9 * (k + .06), .10, .42 * k), (0, y, 0), m, x, .06)
                b.rotation_quaternion = Euler((0, s * math.pi / 4, 0)).to_quaternion()
    c = O["tick"] = empty("tick")
    for m, k, y in ((wh, .13, .06), (g, 0, 0)):
        for (x, z), L_, a in (((-.36, -.16), .72, math.pi / 4), ((.20, .10), 1.45, -math.pi / 4 - .12)):
            b = box("tk", (L_ + k, .10, .26 + k), (x, y, z), m, c, .05)
            b.rotation_quaternion = Euler((0, a, 0)).to_quaternion()
    navy = mat("navy", "#111C44", .5, coat=.3)
    for i in range(3):
        O[f"card{i}"] = box("card", (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    p = O["phone"] = empty("phone")
    box("ph", (.085, .016, .17), (0, 0, 0), mat("dark", "#22252B", .4), p, .012)
    box("phs", (.075, .004, .15), (0, -.009, 0), mat("screen", "#7FE0FF", .2, emit=1.2), p, .004)
    for i in range(3):
        O[f"z{i}_h"], _ = text("z", "Z", FONT, 1, mat("zm", "#BFE3FF", .4, emit=.9), None, .08, .02)


def build():
    fresh()
    bpy.context.scene.world = sky("#1B2A66", "#070B22", .9, False, stars=1.3)
    camera(sun_rot=(.95, 0, -.45))
    f = bpy.data.lights.new("fill", "SUN")
    f.angle, f.color = 1.5, (.75, .85, 1)
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.3, 0, .6)).to_quaternion()
    room(); yard(); blood()
    basics()
    follow_button()
    box("pole", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    angithi(); gas(); extras()
    streaks("sparks", np.zeros((90, 3)), np.ones((90, 3)), np.full(90, 1e-5), mat("spark", "#FFC24A", .5, emit=14))
    O["man"], O["kid"] = Uncle(), child()
    on_set("common")


# ------------------------------------------------------------------ acting
FAR = (0, 500, -500)


def reset(t):
    hide_basics()
    for k in [f"co{i}" for i in range(NCO)] + [f"ox{i}" for i in range(NOX)] + ["card0", "card1", "card2", "cross", "cross2", "tick", "phone", "z0_h", "z1_h", "z2_h"]:
        put(O[k], FAR, None, 1e-4)
    for k in ("btn_h", "ang"):
        put(O[k], FAR, None, 1)
    put(O["ydoor"], None, (0, 0, 0))
    for s in (-1, 1):
        put(O[f"sash{s}"], None, (0, 0, 0))
    for n in ("man", "kid"):
        O[n].pose(STAND)
        put(O[n].root, FAR, (0, 0, 0), 1)


def who(n, p, loc, yaw=0., k=None):
    O[n].pose(p)
    put(O[n].root, loc, (0, 0, yaw), k or (.95 if n == "man" else KK))


def ang(t, loc=(AX, AY, 0), k=1.):
    put(O["ang"], loc, None, k)
    O["emberl"].data.energy = 26 * k * (1 + .12 * math.sin(t * 13) + .08 * math.sin(t * 29))


LYING = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_quaternion()
SLEEP = P(hip=(0, 0, .80), hl=(-.22, -.05, .84), hr=(.22, -.05, .84), fl=(-.09, 0, -.02), fr=(.09, 0, -.02), flp=.4, frp=.4, blink=1, mo=.10, ms=.35, mw=.045, head=(.10, 0, -.55))


def in_bed(t, man=SLEEP, kid=SLEEP, breath=1.):
    for n, p, x, y, z, k in (("man", man, .28, 1.10, .155, .95), ("kid", kid, -.17, .30, .125, KK)):
        O[n].pose(p)
        put(O[n].root, (x, y, BEDTOP + z), LYING, k)
    dyn("quilt", quilt(t, breath), quilt_f(), None)


def flat_quilt():
    v = quilt(0).copy()
    v[:, 2] = np.minimum(v[:, 2], BEDTOP + .06)
    dyn("quilt", v, quilt_f(), None)


def card(i, txt, s, loc, size=.42, a=1., wide=None, rot=(0, 0, 0)):
    say(s, txt)
    w_ = wide or (.62 * len(txt) + .7) * size
    put(O[f"card{i}"], loc, rot, (max(w_ * a, 1e-4), 1, max(size * 4.1 * a, 1e-4)))
    put(O[s + "_h"], Vector(loc) + Vector((0, -.10, -.10 * size)), rot, max(size * a, 1e-4))


def co(i, loc, t, k=1., face=0.):
    q = i * 1.7
    put(O[f"co{i}"], (loc[0] + .05 * math.sin(t * 3 + q), loc[1], loc[2] + .05 * math.sin(t * 4.1 + q)), (0, .22 * math.sin(t * 5 + q), face + .15 * math.sin(t * 2 + q)), k)


def rise(t, n, src=(AX, AY, .55), top=2.2, k=.62, speed=.42, first=0, start=0., wide=.45):
    """Gas climbing out of the coals."""
    for i in range(n):
        u = (t - start) * speed - i / n
        if u < 0:
            continue
        u %= 1
        co(first + i, (src[0] + wide * math.sin(i * 2.4 + u * 4) * u, src[1] - .10 + .12 * math.cos(i * 1.9), src[2] + (top - src[2]) * u), t, k * pop(u / .14) * (1 - ease((u - .86) / .14)))


# floating places in the room, front to back
PL = [(-1.55, .1, 1.75), (-.75, -.5, 2.25), (.15, -.4, 1.75), (1.05, -.6, 2.45), (1.65, .2, 1.65), (-1.35, .8, 2.65), (.55, .5, 2.70), (-.45, .3, 1.45), (1.75, .7, 2.75), (-.10, 1.0, 2.35),
      (1.15, -.3, 1.25), (-1.75, -.6, 1.25), (-1.0, .9, 1.55), (.75, 1.0, 1.95), (-1.85, .4, 2.35), (.1, .6, 1.3)]


def crowd(t, n, k=.8, start=0., step=.12, down=0.):
    for i in range(n):
        x, y, z = PL[i]
        co(i, (x + .10 * math.sin(t * .9 + i), y, z - down), t, k * pop((t - start - step * i) / .35))


WARM = P(hip=(0, .12, .44), lean=(.42, 0, 0), head=(-.30, 0, 0), fl=(-.17, -.02, 0), fr=(.17, .02, 0), hl=(-.15, -.46, .74), hr=(.15, -.46, .74), hld=(0, -1, .15), hrd=(0, -1, .15), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open",
         ms=.8, mo=.2, mw=.058, brow=.5, look=(0, -.5))
WOOZY = lambda t: P(hip=(.05 * math.sin(t * 3), 0, .77), lean=(.10 + .05 * math.sin(t * 2.3), .16 * math.sin(t * 3), 0), head=(-.12, .18 * math.sin(t * 3 + .7), 0), hl=(-.17, -.24, 1.62), hr=(.17, -.24, 1.62), hld=(.4, .5, .8), hrd=(-.4, .5, .8), hln=(1, 0, 0), hrn=(-1, 0, 0),
                    sl="open", sr="open", el=(-1, -.1, .1), er=(1, -.1, .1), blink=.50, brow=.5, anger=-1, mo=.35, ms=-.9, mw=.05, glass=.06, look=(.4 * math.sin(t * 4), 0), fl=(-.14, .05, 0), fr=(.14, -.05, 0))


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    show("room")
    ang(t)
    flat_quilt()
    rub = .035 * math.sin(t * 16)
    look = ease((t - w("a", 7)) / .3)
    p = P(WARM, hl=(-.12 + rub, -.46, .74), hr=(.12 + rub, -.46, .74 + .02 * math.sin(t * 16)))
    p = mix(p, P(WARM, head=(-.35, 0, -.85), look=(-.2, 0), ms=1, mo=.5), look)
    who("man", p, (AX - .68, AY - .05, 0), .95)
    who("kid", P(WARM, hl=(-.2, -.4, .8), hr=(.2, -.4, .8), look=(.2 * math.sin(t * 3), -.2), blink=blinkt(t, .9, 2.3), ms=.9, mo=.35), (AX - .15, AY + .85, 0), .10)
    e = ease(t / d)
    cam((lerp(1.9, .25, e), lerp(-5.8, -7.7, e), lerp(1.3, 1.9, e)), (lerp(.80, .0, e), .4, lerp(.80, 1.40, e)), 38, 0, t)


def shot_b(t, d):
    lamp = 1 if t < .14 else .10
    show("room", lamp)
    O["lampb"].scale = (1, 1, 1)
    ang(t)
    in_bed(t)
    e = ease(t / d)
    cam((lerp(.5, -.15, e), lerp(-7.7, -6.4, e), lerp(2.2, 2.0, e)), (lerp(.05, -.15, e), .4, lerp(1.35, 1.25, e)), 38, 0, t)
    zed(t)
    put(O["q_h"], (.35, -.9, 2.30), (0, .15 * math.sin(t * 6), 0), 1.0 * pop((t - w("b", 3)) / .3))


def zed(t):
    for i in range(3):
        u = (t * .55 + i / 3) % 1
        put(O[f"z{i}_h"], (-1.22 + .40 * u + .06 * math.sin(u * 9), .1, 1.05 + 1.0 * u), (0, .3 * math.sin(u * 6), 0), (.10 + .20 * u) * math.sin(math.pi * u) ** .5 + 1e-4)


def shot_c(t, d):
    show("room", .45)
    ang(t)
    in_bed(t)
    rise(t + .5, 9, top=2.0, k=.80, speed=.36, wide=.40)
    e = ease(t / d)
    cam((AX + lerp(-.5, -.1, e), lerp(-3.4, -4.6, e), lerp(1.5, 1.55, e)), (AX - .06, 0, lerp(.72, 1.22, e)), 38, 0, t)
    a = pop((t - w("c", 3)) / .3)
    card(0, "CARBON", "big", (AX - .05, -1.0, 2.30), .24, a, 1.35)
    card(1, "MONOXIDE", "tag2", (AX - .05, -1.0, 2.02), .24, pop((t - w("c", 4)) / .3), 1.45)


def shot_d(t, d):
    show("room", .85)
    ang(t)
    flat_quilt()
    crowd(t, 14, .85, -2)
    q = t * 2.2
    sniff = P(STAND, hl=(-.38, -.18, 1.0), hr=(.38, -.18, 1.0), hld=(-.6, -.6, .3), hrd=(.6, -.6, .3), hln=(0, -.3, 1), hrn=(0, -.3, 1), sl="open", sr="open", el=(-.8, .5, -.2), er=(.8, .5, -.2),
              head=(-.10 + .04 * math.sin(t * 20) * (t < w("d", 4)), 0, .55 * math.sin(q)), look=(.8 * math.sin(q), .3), blink=blinkt(t, .5, 2.1), brow=.9, mo=.10, ms=.1, mw=.042)
    shrug = P(sniff, hl=(-.46, -.20, 1.22), hr=(.46, -.20, 1.22), hld=(-.8, -.4, .5), hrd=(.8, -.4, .5), head=(0, .20, 0), look=(0, 0), ms=-.2, brow=1.1)
    a = w("d", 5)
    who("man", seq(t, (a - .25, sniff), (a + .1, shrug)), (0, -.75, 0), 0)
    e = ease(t / d)
    cam((lerp(-.7, .3, e), lerp(-6.4, -5.7, e), 1.6), (0, 0, 1.52), 38, 0, t)
    for i, (n, tx, s, c, x) in enumerate(((1, "RANG", "big", "cross", -.60), (3, "BADBOO", "sub", "cross2", .48))):
        u = pop((t - w("d", n)) / .3)
        card(i, tx, s, (x, -1.35, 2.50), .22, u, (.80, 1.12)[i])
        put(O[c], (x, -1.50, 2.18), (0, 0, 0), .17 * max(pop((t - w("d", n, True)) / .25), 1e-3))


def shot_e(t, d):
    show("blood")
    hit = w("e", 6) + .1
    for i in range(12):
        s = 1 + (i % 3) * .5
        x = ((i * 1.37 + t * (1.6 / s + .5)) % 9) - 4.5
        put(O[f"rb{i}"], (B + x, 2.6 + (i % 4) * .8, -3.2 + (i * 2.3) % 7.2), (t * .7 + i, i, t * .4 + i * 2), .85)
    tl = .55
    bob_ = .06 * math.sin(t * 2.2)
    rk = .10 * math.sin(max(0, t - hit) * 9) * math.exp(-max(0, t - hit) * 2.5) if t > hit else 0
    q = Euler((tl, rk, 0)).to_quaternion()
    put(O["cell"], (B, 0, bob_), q)

    def seat(x, up=.18):
        return Vector((B, 0, bob_)) + q @ Vector((x, -.50, .47 + up))
    for i, x in enumerate((-.86, 0, .86)):
        h = hit + (0, .75, 1.35)[(1, 0, 2)[i]]
        u = t - h
        p = seat(x)
        r = (0, .10 * math.sin(t * 5 + i), 0)
        if u > 0:
            v = Vector(((-1.6, 1.2, 1.8)[i], -.6, 3.4))
            p = p + v * u + Vector((0, 0, -1.2 * u * u))
            r = (0, u * (7, -8, 8)[i], 0)
        put(O[f"ox{i}"], p, r, 1.18)
        g = ease((t - h + .55) / .55)
        s0 = Vector((B + (-2.6, .3, 2.6)[i], -.5, 3.6))
        land = seat(x, .16)
        c = s0.lerp(land, g)
        sq = 1 - .25 * max(0, 1 - abs(t - h - .06) / .10)
        put(O[f"co{i}"], c, (0, .15 * math.sin(t * 7 + i) * (1 - g), 0), (1.25, 1.25, 1.25 * sq) if t > h - .6 else 1e-4)
    e = ease(t / d)
    cam((B + lerp(1.0, -.2, e), lerp(-6.0, -6.6, e), lerp(1.6, 1.4, e)), (B, 0, lerp(.35, .75, e)), 38, .02 * max(0, 1 - abs(t - hit) / .2), t)
    a = pop((t - .15) / .3) * (1 - ease((t - w("e", 10) + .25) / .2))
    card(0, "KHOON", "sub", (B, -1.4, 2.28), .36, max(a, 1e-3), 1.65)
    b = pop((t - w("e", 10)) / .3)
    card(1, "200 GUNA", "big", (B, -1.4, 2.40), .36, b, 2.2)
    card(2, "ZYADA PAKAD", "tag2", (B, -1.4, 1.99), .25, pop((t - w("e", 13)) / .3), 2.0)


def shot_f(t, d):
    show("room", .85)
    ang(t)
    flat_quilt()
    crowd(t, 12, .70, -2)
    p = WOOZY(t)
    u = w("f", 5)
    sick = P(p, lean=(.35, 0, 0), head=(-.12, 0, 0), hl=(-.12, -.40, 1.05), hr=(.12, -.34, 1.38), hld=(.5, .5, 0), hrd=(-.3, .7, .6), hln=(0, 1, 0), hrn=(0, 1, 0), mo=.1, blink=.75)
    weak = P(sick, hip=(0, .10, .40), lean=(.30, .10, 0), head=(-.02, .15, 0), hl=(-.30, -.36, .42), hr=(.30, -.36, .42), hld=(0, -.5, -1), hrd=(0, -.5, -1), hln=(0, 1, 0), hrn=(0, 1, 0), fl=(-.2, -.15, 0), fr=(.2, .1, 0), blink=.7, mo=.3)
    k = w("f", 7)
    who("man", seq(t, (u - .2, p), (u + .12, sick), (k - .1, sick), (k + .35, weak)), (0, -.75, 0), 0)
    cx, cz = 0 + .08 * math.sin(t * 3), lerp(1.92, 1.42, ease((t - k + .1) / .45))
    for i in range(6):
        a = t * 4 + i * math.pi / 3
        put(O[f"star{i}"], (cx + .36 * math.cos(a), -.80 + .30 * math.sin(a), cz + .04 * math.sin(a * 2)), (0, t * 5, t * 3), .070 * pop((t - w("f", 1)) / .3))
    e = ease(t / d)
    cam((.5 * math.sin(t * 1.4), lerp(-5.9, -5.2, e), 1.6), (0, 0, lerp(1.50, 1.42, e)), 38, 0, t, .05 * math.sin(t * 2.2))
    for i, (n, tx, s, wd) in enumerate(((1, "SIR DARD", "big", 1.75), (4, "CHAKKAR", "sub", 1.65), (5, "ULTI", "tag", 1.0))):
        card(i, tx, s, ((-.42, .37, -.55)[i], -1.35, (2.58, 2.32, 2.06)[i]), .20, pop((t - w("f", n)) / .3), wd * .70)


def shot_g(t, d):
    k = ease(t / d)
    show("room", lerp(.35, .0, k))
    ang(t)
    in_bed(t * (1 - .35 * k), breath=1 - .5 * k)
    for i in range(NCO):
        x, y, z = PL[i]
        tx, ty, tz = -1.55 + .20 * (i % 9), -.25 + .28 * (i % 4), 1.45 + .27 * (i % 5) + .1 * (i // 9)
        co(i, lerp((x, y, z), (tx, ty, tz), k), t, .72 * pop((t + 1) / .3))
    n = 1 - ease((t - w("g", 6)) / .6)
    zed(t)
    for i in range(3):
        O[f"z{i}_h"].scale = tuple(max(1e-4, s * n) for s in O[f"z{i}_h"].scale)
    cam((lerp(.3, -.55, k), lerp(-7.4, -5.2, k), lerp(2.2, 2.05, k)), (lerp(-.1, -.72, k), .4, lerp(1.35, 1.30, k)), 38, 0, t)


def shot_h(t, d):
    show("room", .75)
    ang(t)
    flat_quilt()
    a = w("h", 4)
    peer = P(WARM, hip=(0, .10, .56), lean=(.50, 0, 0), head=(.05, 0, 0), hl=(-.30, -.05, .62), hr=(.28, -.42, 1.02), hrd=(.0, -.6, .8), hrn=(0, .6, .3), sr="open", look=(0, -.6), ms=.8, mo=.4)
    shock = P(peer, hip=(0, .20, .60), lean=(.05, 0, 0), head=(-.10, 0, 0), hl=(-.45, -.20, 1.32), hr=(.45, -.20, 1.32), hld=(-.2, 0, 1), hrd=(.2, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", er=(.8, .3, -.3), el=(-.8, .3, -.3), blink=-.1, brow=1.1, anger=-.7, mo=.8, ms=-.2, look=(0, .2))
    who("man", seq(t, (a + .25, peer), (a + .55, shock)), (AX - .72, AY - .02, 0), .80)
    rise(t, 9, top=2.35, k=.80, speed=.45, start=a, wide=.35)
    e = ease(t / d)
    cam((lerp(.3, .75, e), lerp(-4.4, -5.2, e), 1.45), (lerp(.80, .82, e), 0, lerp(1.0, 1.25, e)), 38, 0, t)
    u = pop((t - w("h", 0)) / .3)
    card(0, "DHUAAN", "big", (.62, -1.1, 2.18), .27, u, 1.45)
    put(O["cross"], (1.30, -1.35, 2.24), None, .17 * max(1e-3, pop((t - w("h", 1)) / .25)))
    v = pop((t - w("h", 8)) / .3)
    card(1, "GAS: HAAN!", "tag2", (.62, -1.1, 1.86), .24, v, 1.65)


def shot_i1(t, d):
    show("room", .75)
    ang(t)
    flat_quilt()
    o = ease((t - w("i", 1)) / .7)
    put(O["sash1"], None, (0, 0, .75 * o))
    for i in range(12):
        a = i * 2.4 + t * .8
        co(i, (.30 + (1.0 + .10 * (i % 3)) * math.cos(a), 1.35 - .2 * (i % 3), 1.85 + (1.0 + .1 * (i % 2)) * math.sin(a)), t, .72)
    if t > w("i", 2):                                   # one small one finds the gap
        u = (t - w("i", 2)) / .8
        co(12, lerp((.45, 1.7, 1.9), (.62, 2.10, 1.95), ease(u)), t, .55 * (1 - ease(u)) + 1e-3)
    e = ease(t / d)
    cam((lerp(-.5, .5, e), lerp(-2.6, -3.0, e), 1.8), (.30, 2.2, 1.95), 38, 0, t)
    put(O["cross"], (-.05, .35, 1.60), (0, .06 * math.sin(t * 12), 0), .40 * max(1e-3, pop((t - w("i", 4)) / .25)))


def shot_i2(t, d):
    show("room", .85)
    ang(t, (.45, -.70, 0), 1.25)
    flat_quilt()
    s = START["i"]
    t0 = SHOTS_AT["i2"] - s
    rise(t + 1.5, 7, src=(.45, -.70, .70), top=2.5, k=.72, speed=.4, wide=.5)
    m = w("i", 11) - t0
    point = P(STAND, hl=(-.38, -.36, 1.12), hld=(.6, -.7, .2), hln=(0, -1, .2), sl="open", hr=(.30, -.42, .98), hrd=(.5, -.8, -.4), hrn=(0, 0, -1), sr="point", anger=.9, brow=.0, mo=.25 + .3 * abs(math.sin(t * 13)), ms=-.4, mw=.055, look=(0, 0), head=(0, .12 * math.sin(t * 9), .1))
    who("man", point, (-.58, -.80, 0), .35)
    e = ease(t / d)
    cam((lerp(.6, .1, e), lerp(-5.6, -5.0, e), 1.4), (-.10, 0, 1.22), 38, 0, t)
    x = pop((t - m) / .22)
    put(O["cross"], (.45, -1.25, .55), (0, .05 * math.sin(t * 12), 0), .52 * max(1e-3, x))


def running(t, s=0., scare=True):
    q = t * 11 + s
    a, b = math.sin(q), math.cos(q)
    return P(hip=(0, 0, .76 + .035 * abs(b)), lean=(.22, .05 * a, 0), head=(-.15, 0, 0), fl=(-.11, -.30 * a, .02 + .20 * max(0, b)), fr=(.11, .30 * a, .02 + .20 * max(0, -b)), flp=.5 * max(0, b), frp=.5 * max(0, -b),
             hl=(-.32, .28 * a - .10, 1.02 + .10 * a), hr=(.32, -.28 * a - .10, 1.02 - .10 * a), sl="fist", sr="fist", brow=1.0, anger=-.7, mo=.6 + .1 * math.sin(t * 21), ms=-.1, mw=.055, blink=-.05)


def shot_j1(t, d):
    show("yard")
    go = w("j", 5) - .45
    op = ease((t - go + .35) / .3)
    put(O["ydoor"], None, (0, 0, -1.9 * op))
    u = max(0, t - go)
    y = 4.6 - 3.9 * u
    vis = t > go - .3
    who("man", running(t) if t > go else WOOZY(t), (Y - .22, y if vis else 500, .02), 0)
    who("kid", running(t, 1.6), (Y + .34, (y - .35) if vis else 500, .02), 0)
    for i in range(6):                                  # some gas follows them out and thins
        v = u - .35 - .12 * i
        if v > 0:
            co(i, (Y + .35 * math.sin(i * 2.4) * (1 + v), 3.6 - .5 * v, 1.2 + .22 * (i % 3) + 1.1 * v), t, .60 * pop(v / .2) * (1 - ease((v - .5) / .7)) + 1e-4)
    if t <= go:
        for i in range(3):
            a = t * 4 + i * 2.1
            put(O[f"star{i}"], (Y + .35 * math.cos(a), 3.4, 2.75 + .1 * math.sin(a)), (0, t * 4, 0), .10)
    e = ease(t / d)
    cam((Y + lerp(1.6, .5, e), lerp(-4.2, -5.6, e), lerp(1.8, 1.6, e)), (Y, 1.5, lerp(1.55, 1.40, e)), 38, 0, t)
    card(0, "BAHAR!", "big", (Y, -.9, 2.50), .32, pop((t - w("j", 6)) / .3), 1.6)


def shot_j2(t, d):
    show("yard")
    put(O["ydoor"], None, (0, 0, -1.9))
    t0 = SHOTS_AT["j2"] - START["j"]
    hp = (.255, -.10, 1.20)
    br = .015 * math.sin(t * 6)
    who("man", P(STAND, hip=(0, 0, .79 + br), hr=hp, hrd=(-.15, 0, 1), hrn=(-1, 0, 0), sr="fist", er=(1, .1, -.5), hl=(-.36, -.30, 1.05), hld=(-.3, -.7, .5), hln=(0, -.4, 1), sl="open", mo=.25 + .25 * abs(math.sin(t * 12)), ms=.0, brow=.9, anger=-.4, mw=.05, head=(0, -.10, .05), blink=blinkt(t, .9)), (Y - .32, -.4, .02), .10)
    r = O["man"].root
    v = r.location + r.rotation_quaternion @ Vector((.222, -.10, 1.235))
    put(O["phone"], v, r.rotation_quaternion @ Euler((0, .1, math.pi / 2)).to_quaternion(), 1.25)
    who("kid", P(STAND, head=(-.18, 0, 0), mo=.45, ms=.6, mw=.055, look=(0, .3), brow=.6, hl=(-.36, -.1, 1.0 + br * 2), hr=(.36, -.1, 1.0 + br * 2), blink=blinkt(t, .5, 1.6)), (Y + .46, -.55, .02), -.10)
    e = ease(t / d)
    cam((Y + lerp(.5, -.1, e), lerp(-5.4, -4.9, e), 1.55), (Y, 0, 1.45), 38, 0, t)
    for i, n in enumerate((9, 10, 11)):
        a = pop((t + t0 - w("j", n)) / .25)
        card(i, ("1", "1", "2")[i], ("big", "tag", "sub")[i], (Y - .58 + .58 * i, -.9, 2.42), .66, max(a, 1e-3), .52)


def shot_k1(t, d):
    show("yard")
    ang(t, (Y, -.6, .02), 1.5)
    put(O["ydoor"], None, (0, 0, 0))
    for i in range(6):
        u = (t * .5 + i / 6) % 1
        co(i, (Y + 1.6 * u * math.sin(i * 2.4), -.5, .9 + 2.4 * u), t, .62 * pop(u / .15) * (1 - u) + 1e-4)
    e = ease(t / d)
    cam((Y + lerp(-.9, .2, e), lerp(-5.8, -5.2, e), 1.5), (Y, 0, 1.22), 38, 0, t)
    card(0, "1. ANGITHI BAHAR", "big", (Y, -1.2, 2.25), .215, pop((t - w("k", 2)) / .3), 2.05)
    put(O["tick"], (Y + .72, -1.3, 1.10), None, .42 * max(1e-3, pop((t - w("k", 3)) / .25)))


def shot_k2(t, d):
    show("room", 1)
    aw = P(SLEEP, blink=blinkt(t, .7), ms=1, mo=.40, mw=.066, brow=.7, head=(.18, 0, -1.05), look=(-.2, 0))
    in_bed(t, aw, P(aw, blink=blinkt(t, 1.0), head=(.45, 0, -.85)))
    e = ease(t / d)
    cam((lerp(-.2, -.45, e), lerp(-5.4, -4.7, e), lerp(2.0, 1.9, e)), (lerp(-.45, -.62, e), .3, 1.18), 38, 0, t)
    card(0, "2. RAJAI ANDAR", "big", (-.55, -.7, 1.86), .215, pop((t + .1) / .3), 1.85)
    put(O["tick"], (.16, -.8, 1.36), None, .26 * max(1e-3, pop((t - .45) / .25)))


def shot_l(t, d):
    """Button in the yard; one last gas monster peeks in and gets blown away."""
    show("yard")
    pr = w("l", 8) + .02
    put(O["btn_h"], (Y + .74, -.70, 1.42), (0, 0, -.06), 1)
    press_button(t, pr)
    p = follow_act(t, "l", 7, pr)
    c = pr + .85
    blow = P(STAND, hl=(-.34, -.10, .95), hr=(.36, -.05, .82), sr="relaxed", sl="fist", lean=(.10, 0, 0), head=(-.25, 0, -.35), look=(-.5, .8), mo=.35, ms=-1, mw=.028, brow=.2, anger=.6)
    if t > c:
        p = seq(t, (c, p), (c + .22, blow), (c + .75, blow), (c + 1.0, P(THUMB, hl=(-.40, -.36, 1.20), hld=(.3, -.9, .25), hln=(1, .3, 0), sl="thumb", el=(-.7, .6, -.4), hr=(.36, -.05, .82), hrd=None, hrn=None, sr="relaxed", er=(.5, .6, 0))))
    who("man", p, (Y, -.70, .02), .10)
    kc = P(STAND, ms=1, mo=.45, mw=.062, look=(.6, .3), brow=.6, blink=blinkt(t, .7, 2.6), head=(-.05, 0, .30))
    if t > c - .3:
        kc = P(kc, hl=(-.42, -.12, 1.50 + .1 * math.sin(t * 12)), hr=(.42, -.12, 1.50 + .1 * math.sin(t * 12)), hld=(-.2, 0, 1), hrd=(.2, 0, 1), sl="fist", sr="fist", look=(.3, .8))
    who("kid", kc, (Y - .82, -.35, .02), .2)
    u = t - c
    if u > -.55:
        q = ease((u + .55) / .5)
        f = max(0, u - .42)
        co(0, (Y - 1.5 + .95 * q - 3.2 * f, -.95 - .4 * f, 2.55 - .22 * q + 2.6 * f), t, 1.05)
        if f:
            put(O["co0"], None, (f * 5, -f * 14, 0), 1.05)
        for i in range(8):
            g = u - .30 - .03 * i
            if 0 < g < .55:
                put(O[f"puff{i}"], (Y - .18 - .85 * g + .05 * math.sin(i * 2), -1.05, 1.80 + 1.0 * g + .05 * math.cos(i * 3)), None, (.03 + .10 * g) * (1 - g / .55))
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .2) / .6)
    c1 = lerp(np.array((-.05, -4.7, 1.45)) * (1 - k) + np.array((.42, -3.6, 1.5)) * k, np.array((.05, -5.1, 1.65)), e)
    c2 = lerp(np.array((.10, 0, 1.25)) * (1 - k) + np.array((.38, 0, 1.28)) * k, np.array((.08, 0, 1.42)), e)
    cam((Y + c1[0], -.6 + c1[1], c1[2]), (Y + c2[0], -.6, c2[2]), 38, 0, t)


def shot_cover(t, d):
    show("room", .75)
    ang(t, (.62, -1.0, 0), 1.45)
    flat_quilt()
    who("man", P(panic(.33), mo=1.0, hip=(0, 0, .80), fl=(-.14, 0, 0), fr=(.14, 0, 0), flp=0, frp=0), (-.42, -.7, 0), .15, 1.05)
    for i, (x, y, z, k) in enumerate(((-1.35, -.8, 1.95, 1.5), (.62, -1.0, 1.35, 1.35), (.75, -.6, 2.05, 1.6), (-1.3, -1.0, 1.05, 1.3), (1.45, -.2, 1.6, 1.1), (.05, .4, 2.55, 1.2), (1.35, .3, 2.6, 1.1), (-1.1, .6, 2.6, 1.0))):
        co(i, (x, y, z), .4, k)
    cam((.2, -6.6, 1.5), (0, 0, 1.75), 38)


def COVER(f, font):
    return [("BAND KAMRE", 290, "white", font(158)), ("MEIN ANGITHI?", 455, YEL, font(142))]


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def events():
    S = START
    e = [(S["a"], "sizzle", .35, S["b"]), (S["a"] + .2, "wind", .2, 2.0), (S["b"] + .14, "clunk", .3), (S["b"] + w("b", 3), "pop", .7)]
    e += [(S["c"], "sizzle", .5, S["d"] - S["c"]), (S["c"] + w("c", 3), "pop", .6), (S["c"] + w("c", 4), "pop", .6)]
    for n in (1, 3):
        e += [(S["d"] + w("d", n), "pop", .5), (S["d"] + w("d", n, True), "clunk", .35)]
    h = S["e"] + w("e", 6) + .1
    e += [(h, "boing", .6), (h, "clunk", .5), (h + .75, "boing", .6), (h + 1.35, "boing", .6), (S["e"] + w("e", 10), "ding", .6)]
    e += [(S["f"] + w("f", n), "pop", .6) for n in (1, 4, 5)] + [(S["f"] + w("f", 7), "clunk", .4)]
    e += [(S["g"], "wind", .35, S["h"] - S["g"])]
    e += [(S["h"] + w("h", 0), "pop", .5), (S["h"] + w("h", 1), "clunk", .35), (S["h"] + w("h", 4), "sizzle", .5, 1.8), (S["h"] + w("h", 8), "ding", .5)]
    e += [(S["i"] + w("i", 1), "clunk", .2), (S["i"] + w("i", 4), "pop", .7), (S["i"] + w("i", 11), "clunk", .8)]
    e += [(S["j"] + w("j", 5) - .6, "clunk", .7), (S["j"] + w("j", 5) - .4, "whoosh", .6), (S["j"] + w("j", 6), "pop", .6)] + [(S["j"] + w("j", n), "ding", .4) for n in (9, 10, 11)]
    e += [(S["k"] + w("k", 2), "pop", .6), (S["k"] + w("k", 3), "ding", .5), (S["k"] + w("k", 4), "pop", .6), (S["k"] + w("k", 5), "shine", .5)]
    pr = S["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + .35, "pop", .5), (pr + 1.15, "whoosh", .8), (pr + 1.35, "boing", .4)]
    return e
