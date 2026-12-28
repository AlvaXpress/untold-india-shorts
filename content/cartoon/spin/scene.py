"""Earth stops spinning: a globe in space, and one city street where east is to the right."""
from pathlib import Path
from props import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"b": .1, "d": .15, "e": .2, "g": .1}, tail=2.0)
C = 1000.0                                              # where the city stands
SETS, HOUSES, TREES = {}, [], []
RIGHT = Euler((0, math.pi / 2, 0)).to_quaternion()
SUN = Euler((.80, 0, -.5)).to_quaternion()
KK = .74


def on_set(name):
    have = {o for s in SETS.values() for o in s}
    SETS[name] = [o for o in bpy.data.objects if o not in have and o.type not in ("LIGHT", "CAMERA")]


def show(name):
    for n, objs in SETS.items():
        for o in objs:
            if o.type != "EMPTY":
                o.hide_render = n not in (name, "common")
    bpy.context.scene.world = O["day" if name == "city" else "space"]
    O["fill"].data.energy = 0 if name == "city" else .9
    O["sun"].data.energy = 3.2 if name == "city" else 3.6
    O["sun"].rotation_quaternion = SUN


# ------------------------------------------------------------------ building
def globe():
    g = O["globe"] = empty("globe")
    m = globe_mat("globe")
    im = next(n.image for n in globe_mat("belt", belt=True).node_tree.nodes if n.type == "TEX_IMAGE")
    nt = m.node_tree
    a = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    b, x = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeMixRGB")
    b.image = im
    nt.links.new(a.outputs[0], x.inputs[1])
    nt.links.new(b.outputs[0], x.inputs[2])
    nt.links.new(x.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    O["belt"] = x.inputs[0]
    shell("ball", 4, 0, 2 * np.pi, m, g)
    p = O["pin"] = empty("pin", g)
    r = mat("pinr", RED, .25, coat=.8, emit=.2)
    ball("pinh", (.34,) * 3, (0, 0, .95), r, p)
    cyl("pinc", .015, .75, (0, 0, .38), r, p, r2=.27)
    ball("pind", (.13,) * 3, (0, 0, 1.22), mat("twhite", "#FFFFFF"), p)
    s = O["star"] = empty("star")
    ball("sunb", (1.3,) * 3, (0, 0, 0), mat("sunm", "#FFB31F", .5, emit=1.7), s)
    for i in range(12):
        a = i * math.pi / 6
        o = cyl("ray", .22, .6, (math.cos(a) * 1.9, 0, math.sin(a) * 1.9), mat("raym", "#FFC93C", .4, emit=1.4), s, r2=.02, seg=12)
        o.rotation_quaternion = Euler((0, math.pi / 2 - a, 0)).to_quaternion()
    on_set("space")


def house(x, y, wd, dp, h, col, seed):
    """Block of flats with windows, balconies and a water tank; its origin is the lower right edge, so it can topple east."""
    e = empty("house")
    HOUSES.append((e, Vector((x, y, 0)), h))
    wall = mat("wall" + col, col, .8, bump=(6, .15, .02))
    trim, glass, lit = mat("wtrim", "#F6F1E6", .7), mat("wglass", "#3E6C8F", .15, coat=.8), mat("wlit", "#FFE39A", .4, emit=.7)
    box("body", (wd, dp, h), (-wd / 2, 0, h / 2), wall, e, .04)
    box("top", (wd + .2, dp + .2, .22), (-wd / 2, 0, h), trim, e, .04)
    rg = np.random.default_rng(seed)
    n = max(2, int(wd / 1.05))
    V, F, M = [], [], []
    for r in range(int((h - 1.6) / 1.25)):
        z = 2.1 + r * 1.25
        for i in range(n):
            q = -wd + (i + .5) * wd / n
            b = len(V)
            V += [(q + sx * .27, -dp / 2 - .012, z + sz * .36) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            F.append((b, b + 1, b + 2, b + 3))
            M.append(int(rg.random() < .25))
            box("sill", (.68, .14, .07), (q, -dp / 2 - .05, z - .41), trim, e, .01)
    w_ = add("windows", mesh("windows", V, F), glass, e, smooth=False)
    w_.data.materials.append(lit)
    for p, k in zip(w_.data.polygons, M):
        p.material_index = k
    box("door", (.75, .08, 1.25), (-wd / 2, -dp / 2 - .02, .62), mat("door", "#6B3F22", .6), e, .02)
    a = box("awn", (wd * .8, .7, .08), (-wd / 2, -dp / 2 - .33, 1.48), mat("awn" + str(seed % 2), ("#E5533D", "#2FA08F")[seed % 2], .6), e, .02)
    a.rotation_quaternion = Euler((.3, 0, 0)).to_quaternion()
    if seed % 2:
        cyl("tank", .42, .8, (-wd * .7, 0, h + .55), mat("tank", "#24272C", .6), e, 24, "z", .06)


def city():
    e = O["cityset"] = empty("cityset", anim=False)
    grass = mat("grass", "#5DAA3C", .95, bump=(30, .8, .05), vary=(1.5, "#3F8A2C", .9))
    box("land", (600, 400, 1), (C, 150, -.62), grass, None, 0)
    box("road", (600, 3.4, .06), (C, 1.1, -.10), mat("road", "#4B5058", .9, bump=(40, .4, .02)), None, 0)
    walk = mat("walk", "#C9C3B6", .9, bump=(20, .3, .01))
    box("walk", (600, 2.6, .12), (C, -1.85, -.06), walk, None, .02)
    box("walk", (600, 1.6, .12), (C, 3.6, -.06), walk, None, .02)
    for i in range(40):
        box("dash_", (1.0, .11, .02), (C - 48 + 2.4 * i, 1.1, -.065), mat("twhite2", "#F2F2EC", .7), None, 0)
    cols = ["#E9A66B", "#7FB7D9", "#E37F7A", "#F1CE6A", "#9CC98A", "#B79AD6", "#E9A66B", "#7FB7D9", "#F1CE6A"]
    x = C - 13
    for i, col in enumerate(cols):
        wd = (3.0, 3.6, 2.8)[i % 3]
        house(x, 6.6, wd, 3.2, (6.2, 8.6, 5.0, 7.4)[i % 4], col, i)
        x += (3.0, 3.6, 2.8)[(i + 1) % 3] + .5
    leaf, trunk = mat("leaf", "#2F8F3E", .6), mat("trunk", "#6B4423", .9)
    for x in (-6.2, -2.6, 2.9, 6.4):
        t = empty("tree")
        TREES.append((t, Vector((C + x, 3.7, 0))))
        cyl("trunk", .10, 1.5, (0, 0, .75), trunk, t)
        for q in range(3):
            ball("crown", (.72 - .14 * q,) * 2 + (.55,), (0, 0, 1.7 + .5 * q), leaf, t)
    p = O["post"] = empty("post")
    st = mat("poststeel", "#3C444E", .4, metal=.6)
    cyl("pole", .065, 4.4, (0, 0, 2.2), st, p, 20)
    cyl("polef", .16, .3, (0, 0, .15), st, p, 20)
    tube("arm", [(0, 0, 4.3), (-.25, 0, 4.55), (-.8, 0, 4.6)], [.05] * 3, st, p, 10)
    ball("lampb", (.24, .15, .10), (-.9, 0, 4.55), mat("lampw", "#FFF7DC", .15, coat=1, emit=1.2), p)
    for nm, col in (("car", "#E23A2E"), ("car2", "#F4C22B"), ("car3", "#3E8EDB")):
        car(nm, col)
    # the wave: a curling sheet, 40 m wide
    pr = np.array([(-30, 0), (-22, 2.0), (-14, 4.0), (-8, 5.9), (-4, 7.2), (-1.4, 7.9), (.6, 7.9), (1.9, 7.2), (2.4, 6.2), (2.1, 5.5), (1.3, 5.9), (.2, 5.7), (-.8, 4.6), (-1.2, 3.0), (-.9, 1.4), (.2, 0)])
    q = np.linspace(0, len(pr) - 1, 70)
    P2 = np.stack([np.interp(q, np.arange(len(pr)), pr[:, i]) for i in (0, 1)], 1)
    ys = np.linspace(-9, 40, 50)
    V = [(a + .5 * math.sin(y * .7) + .3 * math.sin(y * 1.9), y, b * (1 + .07 * math.sin(y * .9 + 1))) for y in ys for a, b in P2]
    F = [(i * 70 + j, i * 70 + j + 1, (i + 1) * 70 + j + 1, (i + 1) * 70 + j) for i in range(49) for j in range(69)]
    w_ = O["wave"] = empty("wave")
    o = add("wavem", mesh("wavem", V, F), mat("sea", "#2196DE", .12, coat=1, bump=(1.2, .6, .12), vary=(.35, "#1270B8", .8)), w_)
    foam = mat("foam", "#F4FBFF", .5, emit=.15)
    rg = np.random.default_rng(4)
    for i in range(260):
        y = rg.uniform(-9, 14)
        k = rg.random()
        a, b = (rg.uniform(1.0, 2.5), rg.uniform(5.4, 7.6)) if k < .6 else (rg.uniform(-.8, 1.4), rg.uniform(0, .9))
        ball("foamb", (rg.uniform(.12, .38),) * 3, (a + .5 * math.sin(y * .7) + .3 * math.sin(y * 1.9), y, b), foam, w_)
    on_set("city")


def extras():
    navy, r, wh = mat("navy", "#111C44", .5, coat=.3), mat("ared", RED, .35, emit=.35, coat=.3), mat("twhite", "#FFFFFF", .4, emit=.5)
    for i in range(3):
        O[f"card{i}"] = box("card", (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    for i in range(6):
        O[f"ab{i}"] = arrow("ab", mat("ablue", "#12B5F5", .35, emit=.5, coat=.3))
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
    s = O["stop"] = empty("stop")
    a = np.arange(8) * np.pi / 4 + np.pi / 8
    slab("so", [(math.cos(x) * 1.12, math.sin(x) * 1.12) for x in a], .05, .10, wh, s, .02)
    slab("si", [(math.cos(x), math.sin(x)) for x in a], 0, .10, r, s, .02)
    t, _ = text("st", "STOP", FONT, .62, wh, s, .02, .005)
    put(t, (0, -.07, 0)); ANIM.remove(t)
    air = mat("air", "#FFFFFF", .5, emit=.6, alpha=.55)
    for i in range(22):
        O[f"wd{i}"] = box("wd", (1, .02, .02), (0, 0, 0), air, None, 0, True)
    paper, lf = mat("paper", "#F7F3E8", .8), mat("leafl", "#6FBF4B", .7)
    for i in range(26):
        O[f"db{i}"] = box("db", (.22, .02, .16), (0, 0, 0), (paper, lf, mat("brick", "#B5533A", .9))[i % 3], None, .005, True)


def build():
    fresh()
    O["day"], O["space"] = sky(), sky("#0B1030", "#05060F", .8, False, stars=1.4)
    camera(sun=3.2)
    f = bpy.data.lights.new("fill", "SUN")
    f.angle, f.color = 1.5, (.75, .85, 1)
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.2, 0, .7)).to_quaternion()
    globe(); city()
    basics()
    follow_button()
    box("pole2", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    extras()
    streaks("sparks", np.zeros((90, 3)), np.ones((90, 3)), np.full(90, 1e-5), mat("spark", "#FFC24A", .5, emit=14))
    O["man"], O["kid"] = Uncle(), child()
    on_set("common")


# ------------------------------------------------------------------ helpers
def who(n, p, loc, rot=(0, 0, 0), k=None):
    O[n].pose(p)
    put(O[n].root, loc, rot, k or (.95 if n == "man" else KK))


def reset(t):
    hide_basics()
    for k in O:
        if (k[:2] in ("wd", "db", "ab") and k[2:].isdigit()) or k in ("card0", "card1", "card2", "watch", "stop", "pin", "star", "wave", "car", "car2", "car3", "globe"):
            put(O[k], (0, 500, -500), (0, 0, 0), 1e-4)
    put(O["btn_h"], (0, 500, -500))
    for n in ("man", "kid"):
        who(n, STAND, (0, 500, -500))
    for h, p, _ in HOUSES:
        put(h, p, (0, 0, 0), 1)
    for h, p in TREES:
        put(h, p, (0, 0, 0), 1)
    put(O["post"], (C + .2, -1.5, 0), (0, 0, 0), 1)
    O["belt"].default_value = 0


def card(i, txt, s, loc, size=.42, a=1., wide=None, rot=(0, 0, 0)):
    say(s, txt)
    w_ = wide or (.62 * len(txt) + .7) * size
    put(O[f"card{i}"], loc, rot, (max(w_ * a, 1e-4), 1, max(size * 4.1 * a, 1e-4)))
    put(O[s + "_h"], Vector(loc) + Vector((0, -.10, -.10 * size)), rot, max(size * a, 1e-4))


def cars(t, u=-1.):
    """Three cars; u = seconds since the Earth stopped."""
    for nm, x, y, s, q in (("car", -4.6, .45, 1, .0), ("car2", 3.4, .45, 1, .25), ("car3", -.6, 1.85, 1, .12)):
        v = max(0, u - q)
        put(O[nm], (C + x + 9 * v * v, y, .30 * math.sin(min(v, 2) * 2.2) + 1.7 * v * v - (.0 if v else 0) - .07), (0, -1.1 * v - 1.6 * v * v, .25 * v), .92 * s)


def debris(t, x0, a=1., speed=14., lo=.2, hi=4.5):
    for i in range(26):
        x, y, z, s = PV[i]
        q = (t * speed / 16 + i / 26) % 1
        put(O[f"db{i}"], (x0 - 8 + 16 * q, -1.2 + 2.2 * y, lerp(lo, hi, (z + 1) / 2) + .3 * math.sin(t * 9 + i)), (t * 9 + i, t * 7 * x, t * 5), (.7 + .5 * abs(s)) * a)


def gust(t, x0, a=1., lo=.3, hi=5.):
    for i in range(22):
        x, y, z, s = PV[i]
        q = (t * (1.5 + .5 * abs(s)) + i * .618) % 1
        put(O[f"wd{i}"], (x0 - 8 + 16 * q, -2.2 + 2.0 * x, lerp(lo, hi, (z + 1) / 2)), None, (2.2 + abs(y) * 1.5, 1, max(a, 1e-3)))


IDLE = lambda t, **k: P(STAND, **{**dict(ms=.7, mo=.15, mw=.055, brow=.3, blink=blinkt(t, .8, 2.7), head=(0, 0, .12 * math.sin(t * 2))), **k})


def fly(t, s=0.):
    q = t * 15 + s
    return P(panic(t + s), hl=(-.50, -.15, 1.55 + .15 * math.sin(q)), hr=(.50, -.15, 1.55 + .15 * math.sin(q + 2)))


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    show("space")
    k = w("a", 4)                                        # the brake
    sp = 2.6
    ang = sp * t if t < k else sp * k + sp * .14 * out((t - k) / .3)
    u = t - k
    sh = .10 * math.sin(u * 60) * math.exp(-u * 5) if u > 0 else 0
    put(O["globe"], (sh, 0, 0), (0, 0, ang - 1.8), 1)
    if u < .06:
        who("man", IDLE(t, hl=(-.5, 0, 1.15), hr=(.5, 0, 1.15), ms=1, mo=.5), (sh, 0, 3.97), (0, 0, .5 * math.sin(ang)), 1.45)
    else:
        v = u - .06
        who("man", fly(t), (3.4 * v * v + 1.2 * v, -.4 * v, 3.97 + 2.0 * v - 1.1 * v * v), (0, 1.5 * v, 0), 1.45)
    a = pop(u / .22)
    put(O["stop"], (-1.0, -5.2, 1.55), (0, -.12 + .05 * math.sin(t * 20) * math.exp(-max(0, u) * 3), 0), 1.35 * a)
    e = ease(t / d)
    cam((lerp(-1.6, .2, e), lerp(-20, -18.5, e), lerp(3.6, 3.0, e)), (.1, 0, lerp(1.3, 1.5, e)), 38, .05 * math.exp(-max(0, u) * 4) if u > 0 else 0, t)


def shot_b(t, d):
    show("city")
    cars(t)
    tk = talk(t, "b", IDLE(t, brow=.9, anger=-.5, ms=-.1, hl=(-.34, -.30, 1.15), hld=(-.4, -.4, .8), sl="open", hln=(0, -.5, 1), look=(.2, .4), head=(-.08, 0, .1)))
    who("man", tk, (C - .75, -1.7, 0), (0, 0, .15))
    who("kid", IDLE(t + 1, look=(-.5, .5), brow=.8, mo=.3, head=(-.08, 0, -.25)), (C + .95, -1.8, 0), (0, 0, -.15))
    a = pop((t - w("b", 2)) / .3)
    put(O["watch"], (C - .92, -2.0, 3.05), (0, .06 * math.sin(t * 30), 0), .62 * a)
    put(O["hand"], (0, -.11, 0), (0, t * 3.2, 0))
    card(0, "1 SECOND", "big", (C + .62, -2.0, 3.05), .36, pop((t - w("b", 2) - .08) / .3), 1.75)
    e = ease(t / d)
    cam((C + lerp(1.4, .3, e), lerp(-8.4, -7.6, e), 2.0), (C, 0, lerp(1.75, 1.85, e)), 38, 0, t)


def shot_c(t, d):
    show("space")
    put(O["globe"], (0, 0, 0), (.30, 0, lerp(-.85, .60, t / d)), 1)
    n = Vector((0, -math.cos(.38), math.sin(.38)))
    put(O["pin"], n * 3.98, Vector((0, 0, 1)).rotation_difference(n), 1.0 * pop((t - .1) / .3))
    m = min(1, (t - w("c", 1)) / (w("c", 5) - w("c", 1)))
    a = pop((t - w("c", 1)) / .3)
    v = int(1500 * max(0, m) ** .8)
    card(0, f"{v:,} km/h", "big", (0, -5, 4.9), .95, a, 6.3)
    for i in range(3):
        q = (t * .9 + i / 3) % 1
        put(O[f"ay{i}"], (-3.4 + 6.8 * q, -5.2, -2.75), RIGHT, 1.25 * math.sin(math.pi * q) * pop((t - w("c", 9)) / .3))
    e = ease(t / d)
    cam((lerp(1.5, 0, e), -19.5, 2.6), (0, 0, .5), 38, 0, t)


def shot_d(t, d):
    show("city")
    k = w("d", 1)
    u = t - k
    cars(t, u - 1.0)
    sh = math.sin(t * 70) * .05 * math.exp(-max(0, u) * 4) if u > 0 else 0
    a = max(0, w("d", 3) - k - .1)
    v = max(0, u - a)                                    # he leaves the ground
    lean = .30 * out(u / .25) if u > 0 else 0
    p = seq(t, (k, IDLE(t)), (k + .18, P(STAND, hl=(-.55, 0, 1.25), hr=(.55, 0, 1.25), brow=1.1, anger=-.7, mo=.5, ms=-.3)), (k + a, P(STAND, hl=(-.55, 0, 1.35), hr=(.55, 0, 1.35), brow=1.1, anger=-.7, mo=.6, ms=-.3)), (k + a + .25, fly(t)))
    who("man", p, (C - .6 + 1.1 * v * v, -1.7, .75 * v), (0, lean + 1.0 * v, .1))
    who("kid", seq(t, (k, IDLE(t + 1)), (k + .2, fly(t, 1))), (C + .9 + 1.5 * v * v, -1.7, .9 * v), (0, lean + .8 * v, -.1))
    b = pop((t - k + .05) / .22)
    put(O["stop"], (C + .05, -1.9, 3.1), (0, .08 * math.sin(t * 25) * math.exp(-max(0, u) * 4), 0), .62 * b * (1 - ease((t - w("d", 3)) / .25)) + 1e-4)
    for h, p0, _ in HOUSES:
        put(h, p0 + Vector((sh, 0, 0)), (0, .04 * out(u / .3) if u > 0 else 0, 0))
    for h, p0 in TREES:
        put(h, p0, (0, .5 * out(u / .5) if u > 0 else 0, 0))
    e = ease(t / d)
    cam((C + .3, lerp(-7.4, -6.6, e), 1.8), (C + .1, 0, lerp(1.7, 1.75, e)), 38, .05 * math.exp(-max(0, u) * 4) if u > 0 else 0, t)


def shot_e(t, d):
    show("city")
    q = t * .62 + .05
    cars(t, q + .25)
    k = w("e", 3) - .1
    for i, (h, p0, H) in enumerate(HOUSES):
        v = max(0, (t - k) * .75 - .06 * (i % 3))
        put(h, p0 + Vector((5.5 * v * v, -.5 * v, 1.9 * v * v)), (0, .16 * out(t / .4) + .42 * v * v + .1 * v, .10 * v * (-1) ** i))
    for i, (h, p0) in enumerate(TREES):
        v = max(0, t * .8 - .1 * i)
        put(h, p0 + Vector((7 * v * v, 0, 1.8 * v)), (0, .5 + 2.2 * v, 0))
    x = C - 1.6 + 1.5 * t
    who("man", fly(t), (x - 1.2, -2.4, 1.7 + .5 * math.sin(t * 2)), (0, .9 + .35 * math.sin(t * 2.4), .2))
    who("kid", fly(t, 1), (x + 1.3, -2.2, 2.9 + .4 * math.sin(t * 2.3 + 1)), (0, 1.2 + .5 * math.sin(t * 2 + 1), -.2))
    a = pop((t - w("e", 5)) / .25)
    card(0, "POORAB", "big", (x - .4, -2.6, 5.35), .50, a, 2.0)
    put(O["ay0"], (x + 1.35, -2.6, 5.35), RIGHT, .62 * a)
    debris(t, x, 1, 15)
    e = ease(t / d)
    cam((x + lerp(-.6, .1, e), lerp(-9.0, -11.2, e), 2.2), (x, 0, lerp(2.6, 3.1, e)), 38, .02, t)


def shot_f(t, d):
    show("city")
    px, z = C - 1.55, 2.05
    put(O["post"], (px, -1.6, 0), (0, .09 + .015 * math.sin(t * 13), 0), 1)
    fl = .07 * math.sin(t * 9)
    hug = P(panic(t), hl=(-.05, -.16, 1.93), hr=(.07, -.16, 1.88), hld=(.6, -.5, 1), hrd=(-.6, -.5, 1), sl="fist", sr="fist", el=(-1, .3, 0), er=(1, .3, 0), hip=(0, 0, .82), lean=(0, .05 * math.sin(t * 9), 0),
            fl=(-.10, .06 + .05 * math.sin(t * 14), .02), fr=(.10, .06 + .05 * math.cos(t * 14), .02), flp=.9, frp=.9, blink=.25 + .3 * abs(math.sin(t * 3)), head=(0, .0, .25))
    a = -math.pi / 2 + .10 + fl                          # feet blown out to the right
    ax = Vector((math.sin(a), 0, math.cos(a)))           # his up direction
    top = Vector((px + .10, -1.72, z))
    root = top - ax * 1.90 * .95
    who("man", hug, root, (0, a, 0))
    a2 = a + .10 * math.sin(t * 9 + 1)
    ax2 = Vector((math.sin(a2), 0, math.cos(a2)))
    who("kid", P(hug, mo=.9), root + ax * .10 - ax2 * 1.90 * KK, (0, a2, 0))
    for i, (h, p0) in enumerate(TREES):
        put(h, p0, (0, .95 + .10 * math.sin(t * 11 + i), 0))
    for i, (h, p0, H) in enumerate(HOUSES):
        put(h, p0, (0, .10 + .01 * math.sin(t * 12 + i), 0))
    gust(t, C + .5)
    debris(t, C + .5, 1, 20, .3, 5)
    q = max(0, t - w("f", 4))
    put(O["car2"], (C - 7 + 9 * q, .8, 3.7 + .3 * math.sin(q * 5)), (0, 2.6 * q, .3), .92)
    card(0, "KAI GUNA TEZ!", "big", (C - .40, -2.2, 4.05), .36, pop((t - w("f", 8)) / .3), 2.75)
    e = ease(t / d)
    cam((C + lerp(-1.4, -.5, e), lerp(-8.2, -8.8, e), 2.0), (C + lerp(-.5, -.35, e), 0, lerp(2.1, 2.35, e)), 38, .025, t)


def run(t, s=0.):
    q = t * 13 + s
    return P(hip=(0, 0, .78 + .04 * abs(math.sin(q))), lean=(.22, 0, 0), fl=(-.11, -.36 * math.sin(q), .20 * max(0, math.cos(q))), fr=(.11, .36 * math.sin(q), .20 * max(0, -math.cos(q))), flp=.5 * max(0, math.cos(q)), frp=.5 * max(0, -math.cos(q)),
             hl=(-.36, -.25 + .25 * math.sin(q), 1.45), hr=(.36, -.25 - .25 * math.sin(q), 1.45), hld=(0, -.2, 1), hrd=(0, -.2, 1), sl="open", sr="open", brow=1.1, anger=-.7, mo=.85, ms=-.2, mw=.06, look=(-.5, .2), head=(-.1, 0, -.5))


def shot_g(t, d):
    show("city")
    e = t / d
    put(O["wave"], (C - 8.6 + 5.6 * e, 0, -.2 + .15 * math.sin(t * 5)), None, (1, 1, .95 + .12 * e))
    x = C - .6 + 1.4 * e
    put(O["post"], (C + 6.2, -1.6, 0))
    who("man", run(t), (x + .3, -1.9, 0), (0, 0, .95))
    who("kid", run(t, 1.6), (x + 1.55, -1.6, 0), (0, 0, .95))
    put(O["car3"], (C - 2.4 + 3.4 * e, 1.4, .25 + .15 * math.sin(t * 6)), (.1 * math.sin(t * 5), .25, .3), .92)
    for i in range(12):
        a, y, z, s = PV[i]
        q = (t * 1.3 + i / 12) % 1
        put(O[f"puff{i}"], (C - 8.6 + 5.6 * e + 1.2 + 2.0 * q, -2 + y, .3 + (1.4 + z) * math.sin(q * math.pi)), None, .16 * (1 - q))
    cam((C + lerp(2.4, 2.0, e), lerp(-9.2, -10.6, e), 1.5), (C + lerp(-.2, -.4, e), 0, lerp(2.6, 3.3, e)), 36, .03, t)


def shot_h(t, d):
    show("space")
    O["sun"].rotation_quaternion = (Euler((0, 0, .18)).to_quaternion() @ Euler((0, -1.45, 0)).to_quaternion())
    O["sun"].data.energy = 5
    O["fill"].data.energy = .17
    put(O["globe"], (0, 0, 0), (.3, 0, .15), 1)
    put(O["star"], (-4.7, 4, 6.2), (0, t * .5, 0), 1.0)
    a, b = pop((t - w("h", 1)) / .3), pop((t - w("h", 5)) / .3)
    for i, (x, r, kk) in enumerate(((-1, -.36, a), (1, .42, b))):
        n = Vector((math.sin(r), 0, math.cos(r)))
        if i == 0:
            p = P(hot_pose(t))
        else:
            p = P(STAND, hl=(.10, -.26, 1.12), hr=(-.10, -.28, 1.18), el=(-1, 0, -.4), er=(1, 0, -.4), blink=.35, brow=.6, anger=-.8, ms=-.6, mo=.2, hip=(.012 * math.sin(t * 60), 0, .78), fl=(-.08, 0, 0), fr=(.08, 0, 0))
        who("man" if i == 0 else "kid", p, n * 3.97, (0, r, 0), (1.85 if i == 0 else 1.75) * max(kk, 1e-3))
    card(0, "DIN", "sub", (-1.95, -5, -4.3), 1.05, a, 3.2)
    card(1, "RAAT", "big", (1.75, -5, -4.3), 1.05, b, 3.6)
    e = ease(t / d)
    cam((lerp(-1.0, .6, e), -22, 2.4), (0, 0, 1.0), 38, 0, t)


def hot_pose(t):
    return P(STAND, hr=(.10, -.30, 1.62 + .03 * math.sin(t * 9)), hrd=(-1, .1, .3), hrn=(0, 1, .3), sr="relaxed", er=(.9, .2, -.2), blink=.5, brow=-.1, anger=.4, mo=.5, ms=-.4, mw=.05, head=(-.05, 0, .1))


def shot_i(t, d):
    show("space")
    k = ease((t - w("i", 4) + .2) / 1.7)
    O["belt"].default_value = k
    put(O["globe"], (0, 0, 0), (.12, 0, lerp(-.9, .9, t / d)), 1)
    a = pop((t - w("i", 3)) / .3)
    for i in range(6):
        s = 1 if i < 3 else -1
        q = (t * .8 + (i % 3) * .12) % 1
        put(O[f"ab{i}"], (-1.9 + 1.9 * (i % 3), -4.9, s * (1.0 + 1.5 * q)), (0, 0, 0) if s > 0 else DOWN, 1.15 * a * math.sin(math.pi * q) ** .6)
    e = ease(t / d)
    cam((lerp(1.5, -.8, e), -19.5, 1.2), (0, 0, -.9), 38, 0, t)


def shot_j(t, d):
    show("city")
    cars(t)
    m = talk(t, "j", IDLE(t, ms=1, mw=.062, brow=.7, hl=(-.42, -.32, 1.10), hld=(-.5, -.6, .5), hln=(0, -.3, 1), sl="open", hr=(.42, -.32, 1.10), hrd=(.5, -.6, .5), hrn=(0, -.3, 1), sr="open", blink=blinkt(t, .5, 2.2, 3.6)))
    n = w("j", 11)
    m = seq(t, (n - .1, m), (n + .2, talk(t, "j", P(THUMB, hl=(-.36, -.05, .80)))))
    who("man", m, (C - .7, -1.7, 0), (0, 0, .15))
    kd = seq(t, (0, IDLE(t, brow=.8, mo=.3, ms=-.4, look=(-.6, .5), head=(-.1, 0, -.35))), (w("j", 4), IDLE(t, brow=.8, mo=.3, ms=-.4, look=(-.6, .5), head=(-.1, 0, -.35))),
             (w("j", 4) + .4, P(RELIEF)), (w("j", 8), P(RELIEF)), (w("j", 8) + .4, IDLE(t, ms=1, mo=.5, mw=.062, hl=(-.42, -.12, 1.5), hr=(.42, -.12, 1.5), hld=(-.2, 0, 1), hrd=(.2, 0, 1), sl="fist", sr="fist")))
    who("kid", kd, (C + 1.0, -1.8, 0), (0, 0, -.2))
    put(O["post"], (C + 2.6, -1.4, 0))
    card(0, "DARO MAT!", "big", (C, -2.0, 3.1), .42, pop((t - w("j", 1)) / .3), 2.3)
    e = ease(t / d)
    cam((C + lerp(-.8, .5, e), lerp(-8.2, -7.0, e), 2.0), (C + .05, 0, lerp(1.9, 1.75, e)), 38, 0, t)


def shot_k(t, d):
    show("space")
    put(O["globe"], (0, 0, 0), (.3, 0, t * .55 - .6), 1)
    a, b = pop((t - w("k", 1)) / .3), pop((t - w("k", 7)) / .3)
    put(O["watch"], (0, -5.2, .15), (0, 0, 0), 2.7 * a)
    put(O["hand"], (0, -.11, 0), (0, t * 1.2, 0))
    card(0, "100 SAAL", "big", (0, -5.4, 4.6), .85, a, 4.6)
    card(1, "+2 MILLISECOND", "sub", (0, -5.6, -3.1), .80, b * (1 + .06 * math.sin(max(0, t - w("k", 7)) * 14) * math.exp(-max(0, t - w("k", 7)) * 3)), 6.4)
    e = ease(t / d)
    cam((lerp(-1.2, .5, e), lerp(-21, -19.8, e), 1.8), (0, 0, .7), 38, 0, t)


def shot_l(t, d):
    """Button on the pavement; at the end the Earth 'stops' again and he is off."""
    show("city")
    cars(t)
    put(O["post"], (C - 1.75, -1.5, 0))
    pr = w("l", 8) + .02
    fall = pr + 1.30
    put(O["btn_h"], (C + .74, -1.70, 1.42), (0, 0, -.06), 1)
    press_button(t, pr)
    u = t - fall
    p = follow_act(t, "l", 6, pr)
    if u > -.05:
        p = seq(t, (fall - .05, p), (fall + .12, fly(t)))
    v = max(0, u)
    who("man", p, (C + 1.6 * v + 5 * v * v, -1.70 - .8 * out(v / .2), 1.5 * v), (0, 1.8 * v, .10))
    kp = IDLE(t, ms=1, mo=.4, mw=.062, look=(.7, .3), head=(-.05, 0, .35))
    hold = P(IDLE(t), hl=(-.30, -.30, 1.05), hr=(-.10, -.36, 1.25), sl="fist", sr="fist", ms=.2, mo=.6, brow=1.1, anger=-.6, look=(.9, .2), head=(0, 0, .6))
    who("kid", seq(t, (fall - .5, kp), (fall - .15, hold)), (C - 1.40, -1.15 - .35, 0), (0, .18 * out(v / .2), .1))
    if u > -.1:
        gust(t, C, min(1, (u + .1) * 6), .3, 3.5)
        for h, p0 in TREES:
            put(h, p0, (0, .5 * out(v / .3), 0))
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .2) / .6)
    A, B, D_ = np.array((-.05, -4.5, 1.45)), np.array((.42, -3.6, 1.5)), np.array((-.45, -5.9, 1.7))
    a_, b_, d_ = np.array((.20, 0, 1.20)), np.array((.38, 0, 1.28)), np.array((-.40, 0, 1.35))
    c1, c2 = lerp(lerp(A, B, k), D_, e), lerp(lerp(a_, b_, k), d_, e)
    cam((C + c1[0], -1.6 + c1[1], c1[2]), (C + c2[0], -1.6, c2[2]), 38, .02 * (u > 0), t)


def shot_cover(t, d):
    show("space")
    put(O["globe"], (0, 0, 0), (.45, 0, .1), 1)
    who("man", P(fly(.35), mo=1), (-.9, -4.6, -1.6), (0, .5, 0), 2.4)
    put(O["stop"], (2.0, -4.6, -2.0), (0, .12, 0), 1.25)
    cam((0, -20, 1.6), (0, 0, 1.6), 38)


def COVER(f, font):
    return [("DHARTI RUK", 300, "white", font(160)), ("JAYE TO?", 465, YEL, font(180))]


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def events():
    S = START
    e = [(.0, "wind", .35, w("a", 4)), (w("a", 4), "screech", .6), (w("a", 4) + .05, "clunk", .7), (w("a", 4) + .15, "boing", .5)]
    e += [(S["b"] + w("b", 2), "pop", .7), (S["b"] + w("b", 2) + .3, "ding", .4), (S["c"] + w("c", 1), "pop", .6), (S["c"] + w("c", 1), "wind", .3, 1.6), (S["c"] + w("c", 5), "ding", .5)]
    e += [(S["d"] + w("d", 1), "screech", .5), (S["d"] + w("d", 1), "crash", .5), (S["d"] + w("d", 3), "whoosh", .8)]
    e += [(S["e"], "wind", .6, S["f"] - S["e"]), (S["e"] + w("e", 3), "crash", .6), (S["e"] + w("e", 5), "pop", .6), (S["e"] + .4, "whoosh", .6)]
    e += [(S["f"], "wind", .9, S["g"] - S["f"]), (S["f"] + w("f", 4) + .6, "whoosh", .7), (S["f"] + w("f", 8), "pop", .6)]
    e += [(S["g"], "wind", .5, S["h"] - S["g"]), (S["g"] + .3, "splash", .8), (S["g"] + 1.4, "splash", .8)]
    e += [(S["h"] + w("h", 1), "pop", .6), (S["h"] + w("h", 1), "sizzle", .25, 1.0), (S["h"] + w("h", 5), "pop", .6)]
    e += [(S["i"] + w("i", 3), "pop", .5), (S["i"] + w("i", 4), "splash", .4), (S["i"] + w("i", 7), "whoosh", .4)]
    e += [(S["j"] + w("j", 1), "ding", .5), (S["j"] + .3, "birds", .3), (S["j"] + w("j", 11), "shine", .4)]
    e += [(S["k"] + w("k", 1), "pop", .6), (S["k"] + w("k", 7), "ding", .6)]
    pr = S["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + 1.3, "screech", .4), (pr + 1.35, "whoosh", .9)]
    return e
