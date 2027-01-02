"""Space without a suit: a small station above the Earth, a friend in a suit, and one room inside the station."""
from pathlib import Path
from props import *

HERE = Path(__file__).parent
LINES, TOTAL = timing(HERE, pauses={"b": .15, "c": .15, "e": .15, "j": .1}, splits={"j": lambda: w("j", 10) - .06}, tail=3.0)
ROOM = 60.0
UPQ = (0, 0, 0)


# ------------------------------------------------------------------ building
def suit(k, stripe="#F4792B"):
    """White space suit over one of our people, with a clear helmet."""
    wh, st, steel = mat("suitw", "#F3F5F8", .75, sheen=.3, bump=(26, .28, .012)), mat("suits" + stripe, stripe, .6), mat("carsteel", "#D5DADF", .30, metal=1)
    for o in list(k.root.children_recursive):
        n = o.name.split(".")[0]
        if n in ("tie", "pen", "pocket", "collar", "buckle"):
            bpy.data.objects.remove(o)
        elif o.type == "MESH" and (n in ("shirt", "pelvis", "belt", "shoe", "sole") or o in k.hands.values()):
            o.data.materials[0] = st if n in ("belt", "sole") else wh
    k.mats = {**k.mats, "shirt": wh, "pant": wh, "skin": wh}
    ball("helm", (.315, .315, .325), (0, .0, .035), mat("helmg", "#CFEFFF", .03, coat=1, alpha=.07), k.head)
    r = torus("helmr", .20, .035, (0, 0, .535), st, k.tor, axis="z")
    b = box("pack", (.36, .17, .50), (0, .25, .28), wh, k.tor, .05)
    box("packs", (.37, .175, .06), (0, .25, .40), st, k.tor, .02)
    box("panel", (.20, .05, .13), (0, -.19, .27), mat("panelg", "#AEB6C2", .4, metal=.4), k.tor, .015)
    for i, c in enumerate((RED, GRN, YEL)):
        ball("pb", (.016, .012, .016), (-.05 + .05 * i, -.22, .29), mat("pb" + c, c, .3, emit=1.5), k.tor)
    return k


def station():
    wh, gr, gold, dk = mat("stw", "#E9EDF2", .45, metal=.2, coat=.3), mat("stg", "#8E98A6", .45, metal=.5), mat("foil", "#E7A93A", .35, metal=.8, bump=(14, .9, .03)), mat("dark", "#22252B", .4)
    s = O["station"] = empty("station")
    cyl("mod", 1.15, 4.4, (-2.3, 0, 0), wh, s, 48, "x", .10)
    for x in (-4.3, -3.0, -1.6, -.35):
        cyl("band", 1.19, .14, (x, 0, 0), gr, s, 48, "x", .03)
    cyl("neck", .86, .5, (.05, 0, 0), gold, s, 40, "x", .05)
    torus("hatch", .74, .09, (.32, 0, 0), gr, s, axis="x")
    cyl("hole", .70, .02, (.31, 0, 0), mat("warm", "#FFD98A", .6, emit=1.6), s, 40, "x")
    for x in (-3.65, -2.3, -.95):
        torus("wr", .25, .05, (x, -1.10, .22), gr, s)
        ball("wg", (.24, .06, .24), (x, -1.09, .22), mat("warm2", "#FFE9B0", .2, coat=1, emit=1.2), s)
    for z in (-1, 1):
        tube("mast", [(-2.3, 0, z * 1.0), (-2.3, 0, z * 1.9)], [.06] * 2, gr, s, 12)
        for i in range(4):
            box("sol", (1.5, .04, .62), (-2.3, 0, z * (2.25 + .68 * i)), mat("solar", "#1D3FA8", .2, coat=1), s, .01)
            for q in range(4):
                box("sg", (.015, .05, .62), (-2.9 + .4 * q, 0, z * (2.25 + .68 * i)), gr, s, 0)
    tube("ant", [(-4.0, 0, 1.1), (-4.0, 0, 1.8)], [.03] * 2, gr, s, 8)
    ball("dish", (.42, .42, .16), (-4.0, 0, 1.95), wh, s)


def room():
    wl, pad, gr = mat("rw", "#DCE4EC", .8), mat("rp", "#F6F8FA", .8, bump=(9, .25, .02)), mat("stg", "#8E98A6")
    box("rback", (6, .2, 5), (ROOM, 2.0, 1.4), wl, None, 0)
    for i in range(6):
        for j in range(5):
            if (i, j) not in ((1, 3), (2, 3)):
                box("pd", (.86, .10, .86), (ROOM - 2.25 + .92 * i, 1.88, -.55 + .92 * j), pad, None, .07)
    box("rfl", (6, 4.4, .2), (ROOM, .2, -.52), mat("rfl", "#9FB2C6", .7), None, 0)
    box("rcl", (6, 4.4, .2), (ROOM, .2, 3.42), wl, None, 0)
    for s in (-1, 1):
        box("rsd", (.2, 4.4, 5), (ROOM + s * 2.35, .2, 1.4), wl, None, 0)
        box("lit", (.5, 3, .05), (ROOM + s * .9, 0, 3.30), mat("lite", "#FFFFFF", .5, emit=5), None, .02)
    torus("rwin", .52, .09, (ROOM - .87, 1.86, 2.21), gr, None)
    cyl("rwg", .50, .04, (ROOM - .87, 1.90, 2.21), mat("rwg", "#0B1030", .1, coat=1), None, 40, "y")
    ball("rwe", (.46, .03, .30), (ROOM - .87, 1.87, 2.0), mat("rwe", "#2F86D8", .4, emit=.6), None)
    for x, c in ((1.25, "#F4792B"), (1.72, "#3E8EDB")):
        cyl("tank", .17, .9, (ROOM + x, 1.5, .1), mat("tank" + c, c, .3, coat=.6), None, 28, "z", .07)
        cyl("tkn", .05, .14, (ROOM + x, 1.5, .62), gr, None, 14)
    L = bpy.data.lights.new("rl", "AREA")
    L.energy, L.size = 55, 2.2
    O["rl"] = add("rl", L)
    O["rl"].location = (ROOM, -1.5, 3.2)
    O["rl"].rotation_quaternion = Euler((.5, 0, 0)).to_quaternion()


def watch():
    h = O["watch"] = empty("watch")
    dk, wh = mat("dark", "#22252B", .4), mat("wface", "#FFFFFF", .5, emit=.35)
    cyl("wring", .62, .16, (0, .05, 0), mat("ared", RED), h, 48, "y", .04)
    cyl("wfc", .52, .10, (0, -.03, 0), wh, h, 48, "y", .01)
    cyl("wbtn", .09, .20, (0, .05, .72), mat("carsteel", "#D5DADF"), h, 20, "z", .02)
    for i in range(12):
        a = i * math.pi / 6
        b = box("wt", (.035, .02, .09 if i % 3 else .14), (.42 * math.sin(a), -.085, .42 * math.cos(a)), dk, h, 0)
        b.rotation_quaternion = Euler((0, a, 0)).to_quaternion()
    k = O["hand"] = empty("hand", h)
    box("wh", (.05, .025, .42), (0, 0, .17), mat("ared", RED), k, .01)
    ball("wc", (.06, .03, .06), (0, 0, 0), dk, k)


def extras():
    c = O["clap"] = empty("clap")
    bk, wh = mat("dark", "#22252B", .4), mat("twhite", "#FFFFFF")
    box("c1", (.9, .05, .56), (0, 0, 0), bk, c, .03)
    a = O["claparm"] = empty("claparm", c)
    for par, z in ((c, .33), (a, .06)):
        box("c2", (.9, .05, .11), (.45 if par is a else 0, 0, z), bk, par, .01)
        for i in range(4):
            box("c3", (.10, .06, .10), ((.45 if par is a else 0) - .33 + .22 * i, 0, z), wh, par, .005)
    O["ice"] = box("ice", (1.15, .95, 2.0), (0, 0, 0), mat("icem", "#A9E4FF", .06, coat=1, alpha=.42, bump=(4, .5, .03)), None, .12, True)
    for i in range(14):
        O[f"shard{i}"] = box("shard", (.16, .12, .20), (0, 0, 0), mat("iceb", "#BDEBFF", .08, coat=1, alpha=.7), None, .03, True)
    for i in range(24):
        O[f"bub{i}"] = ball("bub", (1, 1, 1), (0, 0, 0), mat("bubm", "#9FE3FF", .05, coat=1, emit=.25, alpha=.55), None, True)
    for i in range(6):
        O[f"ring{i}"] = torus("ring", 1, .05, (0, 0, 0), mat("ared", RED), None, True, "x")
    f = O["flask"] = empty("flask")
    stl, red = mat("carsteel", "#D5DADF"), mat("flr", "#D9362E", .3, coat=.6)
    cyl("fb", .30, 1.0, (0, 0, .5), red, f, 40, "z", .05)
    cyl("fs", .305, .10, (0, 0, .80), stl, f, 40, "z", .01)
    cyl("fs", .305, .08, (0, 0, .08), stl, f, 40, "z", .01)
    cyl("fc", .24, .28, (0, 0, 1.15), stl, f, 40, "z", .04)
    O["glow"] = ball("glow", (.62, .45, 1.02), (0, 0, 0), mat("glowm", "#FF9A3C", .5, emit=.8, alpha=.11), None, True)
    l = O["lungs"] = empty("lungs", O["man"].tor)
    pk = mat("lungm", "#FF7C93", .35, coat=.6, emit=.25, bump=(20, .3, .01))
    for s in (-1, 1):
        b = ball("lg", (.062, .045, .115), (s * .075, 0, -.01), pk, l)
        b.rotation_quaternion = Euler((0, s * .18, 0)).to_quaternion()
        tube("br", [(0, 0, .15), (0, 0, .10), (s * .05, 0, .06)], [.016] * 3, mat("lungt", "#FFD0D8", .4), l, 10)


def build():
    fresh()
    bpy.context.scene.world = sky("#0B1030", "#05060F", .8, False, stars=1.4)
    camera(sun=3.4, sun_rot=(.95, 0, -.60))
    f = bpy.data.lights.new("fill", "SUN")
    f.angle, f.color, f.energy = 1.5, (.80, .88, 1), 1.5
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.45, 0, .6)).to_quaternion()
    O["man"], O["astro"], O["bhai"] = Uncle(), suit(Uncle()), person("#7A4FD0", "#3A4A5C")
    O["pal"] = suit(person("#7A4FD0", "#3A4A5D"), "#7A4FD0")
    g = O["globe"] = empty("globe")
    shell("ball", 16, 0, 2 * np.pi, globe_mat("globe"), g)
    shell("air", 16.35, 0, 2 * np.pi, mat("airm", "#6FC3FF", .6, emit=.5, alpha=.16), g)
    rg = np.random.default_rng(5)
    for i in range(170):
        q = rg.uniform(.035, .13)
        ball("str", (q, q, q), (rg.uniform(-26, 26), 78, rg.uniform(-14, 44)), mat(f"str{i % 3}", ("#FFFFFF", "#BFD8FF", "#FFE6B8")[i % 3], .5, emit=4), None)
    station(); room(); watch(); extras()
    mat("puffm", "#DFF4FF", .6, emit=.15, alpha=.7)
    basics()
    follow_button()
    signs(2, 3)


# ------------------------------------------------------------------ helpers
def reset(t):
    hide_basics()
    hide_signs()
    for k in O:
        if (k[:3] in ("bub",) and k[3:].isdigit()) or (k[:4] == "ring" and k[4:].isdigit()) or (k[:5] == "shard") or k in ("clap", "ice", "flask", "glow", "watch", "station", "btn_h"):
            put(O[k], FAR, (0, 0, 0), 1e-4)
    put(O["claparm"], (-.45, 0, .36), (0, 0, 0))
    put(O["lungs"], (0, -.21, .30), None, 1e-4)
    put(O["hand"], (0, -.11, 0), (0, 0, 0))
    for n in ("man", "astro", "bhai", "pal"):
        who(n, STAND, FAR)
    earth(t)
    stn(-1.3, 14, 2.9 + .1 * math.sin(t * .6), -.45)


def earth(t, x=0., z=-20.5):
    put(O["globe"], (x, 24, z), Euler((-.62, 0, .12 + t * .012)).to_quaternion(), 1)


def stn(x=-1.9, y=1.2, z=1.0, yaw=-.35):
    put(O["station"], (x, y, z), (0, 0, yaw), 1)


def fl(t, **k):
    """Hanging in space: soft arms and legs."""
    return P(STAND, **{**dict(hip=(0, 0, .80), hl=(-.46, -.16, 1.16 + .05 * math.sin(t * 2.1)), hr=(.46, -.16, 1.18 + .05 * math.sin(t * 2.1 + 1)), sl="open", sr="open", el=(-.6, .6, -.3), er=(.6, .6, -.3),
                              fl=(-.17, .10 + .05 * math.sin(t * 2), .10), fr=(.16, -.02 - .05 * math.sin(t * 2), .03), flp=.6, frp=.5, ms=.6, mo=.2, mw=.057, brow=.4, blink=blinkt(t, .9, 2.8)), **k})


def scared(t, **k):
    return P(panic(t * .6), **{**dict(hip=(0, 0, .80), fl=(-.20, .12, .12 + .06 * math.sin(t * 7)), fr=(.20, .02, .10 - .06 * math.sin(t * 7))), **k})


def drift(t, z=0., a=.06):
    return Vector((.03 * math.sin(t * .9), 0, z + .05 * math.sin(t * 1.5))), (0, a * math.sin(t * 1.1), 0)


def bubbles(i0, n, at, t, r, size, a, up=.5):
    """Little boiling bubbles that swell and fly off."""
    for i in range(n):
        rg = np.random.default_rng(i0 * 50 + i)
        q = (t * rg.uniform(.9, 1.5) + rg.uniform()) % 1
        d = rg.normal(size=3) * (1, .5, .7)
        d /= np.linalg.norm(d)
        p = np.array(tuple(at)) + np.array((d[0] * r, -abs(d[1]) * r * .8, d[2] * r + up * r)) * q
        put(O[f"bub{i0 + i}"], p, None, max(1e-4, size * rg.uniform(.6, 1.2) * math.sin(math.pi * min(q * 1.1, 1)) ** .7 * a))


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    k = w("a", 5)
    q = ease(t / max(k + .2, .1))
    stn(lerp(-1.15, -1.5, q), 2.6, 1.5, -.55)
    o = Vector((-.75, 2.3, .55)).lerp(Vector((.35, -.1, .05)), q)
    u = ease((t - w("a", 7)) / .25)
    who("man", mix(fl(t, ms=1, mo=.5, hl=(-.40, -.10, 1.75), hr=(.46, -.16, 1.75), head=(-.1, 0, .1), brow=.8), scared(t), u), o, (0, lerp(.9, .05, q) + .05 * math.sin(t * 2), 0))
    put(O["q_h"], (1.05, -.3, 2.35), (0, .15 * math.sin(t * 6), 0), .85 * pop((t - w("a", 10)) / .3))
    e = ease(t / d)
    cam((lerp(-1.2, .1, e), lerp(-8.6, -7.0, e), 1.6), (lerp(-.7, .05, e), 0, lerp(1.1, 1.2, e)), 38, 0, t)


def shot_b(t, d):
    k = w("b", 4)
    q = ease(t / max(k - .1, .1))
    fat = lerp(1.05, 1.85, q) + .04 * math.sin(t * 30) * q
    if t > k:
        fat = 1 + .85 * math.exp(-(t - k) * 9) * math.cos((t - k) * 18)
    o, r = drift(t, .05)
    who("man", scared(t, mo=.3, mw=.045, hl=(-.40, -.12, 1.40), hr=(.40, -.12, 1.40)) if t < k else mix(scared(t), fl(t, ms=.8, mo=.4, look=(.3, .5)), ease((t - k) / .3)), o, r, (.95 * fat, .95 * fat, .95 * (1 + (fat - 1) * .18)))
    put(O["cross0"], (0, -1.9, 1.05), None, .50 * max(1e-3, pop((t - k) / .2)) * (1 - ease((t - w("b", 7) + .2) / .2)) + 1e-4)
    a = pop((t - w("b", 7)) / .25)
    put(O["clap"], (0, -.5, 2.35), (0, -.06, 0), 1.1 * max(a, 1e-3))
    put(O["claparm"], None, (0, -.55 * (1 - ease((t - w("b", 7) - .25) / .10)), 0))
    say("sub", "FILM")
    put(O["sub_h"], (0, -.58, 2.24), (0, -.06, 0), .33 * max(a, 1e-3))
    for i in range(4):
        v = Vector(((-1, 1, -1, 1)[i], 0, (.45, .45, -.45, -.45)[i])).normalized()
        put(O[f"ar{i}"], Vector((0, -.6, 1.0)) + v * (1.15 + .12 * abs(math.sin(t * 8))), Vector((0, 0, 1)).rotation_difference(v), .42 * pop((t - w("b", 2)) / .2) * (1 - ease((t - k) / .15)) + 1e-4)
    e = ease(t / d)
    cam((lerp(.5, -.2, e), lerp(-6.6, -6.2, e), 1.4), (0, 0, 1.18), 38, 0, t)


def shot_c(t, d):
    k = w("c", 8) - .02
    a = pop((t - w("c", 2)) / .25)
    o, r = drift(t, .05, .03)
    ic = t < k and a > .05
    sh = .012 * math.sin(t * 70) * ease((t - k + .7) / .3)
    froz = P(fl(0), hl=(-.34, -.16, 1.30), hr=(.34, -.16, 1.30), hld=(.3, 0, 1), hrd=(-.3, 0, 1), mo=.45, ms=-.5, mw=.06, brow=1, anger=-.8, blink=-.1, look=(.3 * math.sin(t * 5), 0), fl=(-.13, 0, .04), fr=(.13, 0, .04))
    who("man", froz if ic else (fl(t, look=(0, .4)) if t < k else mix(froz, fl(t, ms=1, mo=.5, brow=.8, hl=(-.50, -.2, 1.30), hr=(.50, -.2, 1.30)), ease((t - k) / .25))), o + Vector((sh, 0, 0)), r)
    if ic:
        put(O["ice"], o + Vector((sh, 0, .93)), r, a)
    u = t - k
    if u > 0:
        for i in range(14):
            rg = np.random.default_rng(i)
            v = rg.normal(size=3) * (1.3, .7, 1.5)
            v[1] = -abs(v[1])
            put(O[f"shard{i}"], np.array((0, -.3, 1.0)) + v * (.35 + 1.5 * (1 - math.exp(-u * 1.6))), (u * 4 * v[0], u * 3, u * 4 * v[2]), 1.1 * max(0, 1 - u / 1.5) + 1e-4)
    card(0, "BARF?", "big", (0, -.6, 2.45), .42, a * (1 - ease((t - k + .2) / .2)), 2.0)
    put(O["cross0"], (0, -.9, 2.45), None, .36 * max(1e-3, pop((t - k) / .2)))
    e = ease(t / d)
    cam((lerp(-.5, .2, e), lerp(-6.6, -5.9, e), 1.4), (0, 0, 1.22), 38, .03 * math.exp(-u * 5) if u > 0 else 0, t)


def shot_d(t, d):
    o, r = drift(t, .05, .03)
    o = o + Vector((-.45, 0, 0))
    who("man", fl(t, ms=.9, mo=.35, look=(.6, 0), head=(0, 0, .25), hl=(-.20, -.30, 1.10), hr=(.20, -.30, 1.06), hln=(0, 1, 0), hrn=(0, 1, 0)), o, r)
    g = pop((t - w("d", 7)) / .3)
    put(O["glow"], o + Vector((0, 0, .90)), r, max(1e-4, g * (1 + .03 * math.sin(t * 6))))
    f = pop((t - w("d", 8)) / .3)
    put(O["flask"], (.88, -.2, .35 + .04 * math.sin(t * 2)), (0, .12 + .05 * math.sin(t * 1.7), 0), 1.0 * max(f, 1e-3))
    card(0, "HAWA = 0", "big", (0, -.6, 2.58), .34, pop((t - w("d", 2)) / .3), 2.0)
    card(1, "JAISE THERMOS", "sub", (0, -.6, 2.12), .22, f, 2.0)
    e = ease(t / d)
    cam((lerp(.5, -.1, e), lerp(-6.6, -6.1, e), 1.4), (.05, 0, 1.28), 38, 0, t)


def shot_e(t, d):
    k = w("e", 11) - .05
    o, r = drift(t, -.10, .03)
    f = ease((t - k) / .4)
    lim = P(fl(t), hl=(-.50, -.22, 1.42), hr=(.50, -.22, 1.38), sl="relaxed", sr="relaxed", hld=(-.3, -.8, .3), hrd=(.3, -.8, .3), blink=1, mo=.35, ms=-.2, mw=.05, head=(.30, .25, 0), fl=(-.15, -.16, .18), fr=(.15, -.20, .10), brow=.1, anger=-.7)
    who("man", mix(scared(t, look=(.1, .9), head=(-.18, 0, 0)), lim, f), o, (.10 * f, r[1] - .28 * f, 0))
    a = pop(t / .25)
    tick = min(t / max(k, .1), 1)
    put(O["watch"], (0, -.6, 2.42), (0, .05 * math.sin(t * 28) * (t < k), 0), .68 * a)
    put(O["hand"], (0, -.11, 0), (0, tick * 2 * math.pi * .25 * 1.0 + .0, 0))
    card(0, "10-15 SECOND", "big", (0, -.75, 1.86), .25, pop((t - w("e", 4)) / .3), 1.95)
    for i in range(6):
        b = t * 3.5 + i * math.pi / 3
        put(O[f"star{i}"], world("man", (0, 0, 1.50)) + Vector((.38 * math.cos(b), -.05 + .28 * math.sin(b), .05 * math.sin(b * 2))), (0, t * 5, t * 3), .075 * pop((t - k - .15) / .3))
    e = ease(t / d)
    cam((lerp(-.4, .2, e), lerp(-6.8, -6.3, e), 1.4), (0, 0, 1.25), 38, 0, t)


def shot_f(t, d):
    k, k2 = w("f", 7), w("f", 10) + .05
    o, r = drift(t, .0, .03)
    g = ease((t - k + .2) / 1.0)
    u = t - k2
    hold = P(fl(t), mo=0, ms=-.5, mw=.032, brow=.9, anger=.7, blink=-.1, hl=(-.34, -.16, 1.02), hr=(.34, -.16, 1.02), sl="fist", sr="fist", head=(-.05, .05 * math.sin(t * 25) * g, 0), look=(0, -.4 * g))
    after = scared(t, hl=(-.50, -.16, 1.45), hr=(.50, -.16, 1.45))
    who("man", hold if u < 0 else mix(hold, after, ease(u / .15)), o + Vector((.008 * math.sin(t * 60) * g * (u < 0), 0, 0)), r, 1.18)
    s = lerp(1.0, 1.75, g) * (1 + .05 * math.sin(t * 6))
    if u > 0:
        s = lerp(1.75, .8, out(u / .15))
    put(O["lungs"], None, None, s * pop((t - .1) / .3))
    c = world("man", (0, -.3, 1.10))
    for i, sg in ((0, -1), (1, 1)):
        put(O[f"ay{i}"], c + Vector((sg * (.62 + .10 * g + .05 * math.sin(t * 9)), -.3, 0)), Euler((0, sg * math.pi / 2, 0)).to_quaternion(), .44 * pop((t - k) / .2))
    if u > 0:
        for i in range(10):
            a = i * .628
            put(O[f"puff{i}"], c + Vector((math.cos(a), -.35, math.sin(a))) * (.2 + .75 * out(u / .5)), None, .12 * max(0, 1 - u / .6) + 1e-4)
    card(0, "SAANS MAT ROKO", "big", (0, -.6, 2.62), .27, pop((t - w("f", 1)) / .3), 2.35)
    put(O["cross0"], c + Vector((0, -.55, 0)), None, .36 * max(1e-3, pop((u - .1) / .2)))
    e = ease(t / d)
    cam((lerp(.4, -.1, e), lerp(-5.8, -4.9, e), 1.5), (0, 0, lerp(1.30, 1.42, e)), 38, .03 * math.exp(-u * 5) if u > 0 else 0, t)


def shot_g(t, d):
    k = w("g", 2)
    q = pop(ease((t - k) / 1.2)) if t > k else 0
    q = ease((t - k + .1) / 1.1)
    f = 1 + .95 * q + .03 * math.sin(t * 8) * q
    o, r = drift(t, .0, .10)
    who("man", mix(fl(t, look=(0, -.5), brow=.9, mo=.4, ms=-.2), scared(t, mo=.35, mw=.045, ms=-.2, hl=(-.44, -.14, 1.30), hr=(.44, -.14, 1.30)), q), o, r, (.95 * f, .95 * f, .95 * (1 + .12 * q)))
    card(0, "GUBBARA!", "sub", (0, -.6, 2.60), .38, pop((t - w("g", 2)) / .3), 2.1)
    for i, sg in ((0, -1), (1, 1)):
        put(O[f"ay{i}"], (sg * (.75 + .38 * q + .05 * math.sin(t * 10)), -.8, 1.0), Euler((0, sg * math.pi / 2, 0)).to_quaternion(), .40 * pop((t - w("g", 4)) / .2))
    e = ease(t / d)
    cam((lerp(-.5, .2, e), lerp(-6.4, -6.0, e), 1.3), (0, 0, 1.25), 38, 0, t)


def shot_h(t, d):
    o, r = drift(t, .0, .03)
    f = 1.25
    who("man", scared(t, mo=.75, mw=.062, head=(.0, .04 * math.sin(t * 9), 0), look=(.2 * math.sin(t * 8), -.3), hl=(-.50, -.12, 1.45), hr=(.50, -.12, 1.45)), o, r, (.95 * f, .95 * f, 1.0))
    h = O["man"].head.matrix_world if False else None
    root = O["man"].root
    def at(x, y, z):
        v = Vector((x * .95 * f, y * .95 * f, z * 1.0))
        return root.location + root.rotation_quaternion @ v
    a1, a2 = ease((t - w("h", 0) - .1) / .3), ease((t - w("h", 4) + .05) / .3)
    b = 1 + .6 * ease((t - w("h", 5)) / .3)
    bubbles(0, 10, at(0, -.25, 1.475), t, .30 * b, .040, a1, -.2)
    bubbles(10, 7, at(-.075, -.25, 1.625), t, .22 * b, .028, a2, .7)
    bubbles(17, 7, at(.075, -.25, 1.625), t, .22 * b, .028, a2, .7)
    for i in range(10):
        q = (t * .8 + i / 10) % 1
        put(O[f"puff{i}"], at((-1, 1)[i % 2] * (.10 + .22 * q), -.30, 1.62 + .50 * q), None, .055 * math.sin(math.pi * q) * ease((t - w("h", 5) + .1) / .2) + 1e-4)
    card(0, "UBAL RAHA HAI!", "sub", (0, -.5, 2.12), .125, pop((t - w("h", 5)) / .3), 1.05)
    e = ease(t / d)
    cam((lerp(.3, -.1, e), lerp(-3.5, -2.9, e), 1.6), (0, 0, lerp(1.62, 1.66, e)), 38, 0, t)


def shot_i(t, d):
    o, r = drift(t, .05, .03)
    ma = o + Vector((-.62, -.1, 0))
    yaw = .62
    sh = math.sin(t * 24)
    who("man", P(fl(t), mo=.95 + .05 * sh, mw=.066, ms=-.1, blink=.25, brow=.2, anger=.8, hl=(-.33, -.24, 1.47), hr=(.33, -.24, 1.47), hld=(.1, -.5, .9), hrd=(-.1, -.5, .9), head=(-.15, 0, 0), lean=(.05 + .02 * sh, 0, 0)), ma, (0, 0, yaw))
    s2 = w("i", 3)
    who("pal", P(fl(t + 1), hl=(-.40, -.26, 1.12), hr=(.40, -.26, 1.12), hld=(-.5, -.5, .4), hrd=(.5, -.5, .4), hln=(0, -.3, 1), hrn=(0, -.3, 1), ms=.2, mo=.15, brow=.9, look=(-.5, .1), head=(0, .14 * math.sin(t * 2.5), -.25)), o + Vector((.86, .35, .10)), (0, -.05, -.35), 1.0)
    m = ma + Vector((.26, -.22, 1.45))
    for i in range(4):
        q = (t * 1.5 + i / 4) % 1
        put(O[f"ring{i}"], m + Vector((.10 + .42 * q, -.10 * q, .02)), (0, 0, -.5), (.10 + .18 * q,) * 3 if q < .86 else 1e-4)
    put(O["cross0"], (.16, -.9, 1.50), None, .25 * max(1e-3, pop((t - w("i", 5)) / .2)))
    card(0, "AWAAZ = 0", "big", (0, -.6, 2.50), .36, pop((t - w("i", 5)) / .3), 2.2)
    card(1, "HAWA NAHI, AWAAZ NAHI", "sub", (0, -.6, 2.02), .155, pop((t - w("i", 8)) / .3), 2.2)
    e = ease(t / d)
    cam((lerp(-.5, .2, e), lerp(-6.6, -6.1, e), 1.4), (.05, 0, 1.28), 38, 0, t)


LIMP = dict(sl="relaxed", sr="relaxed", hld=None, hrd=None, hln=None, hrn=None, blink=1, mo=.25, ms=-.1, mw=.05, head=(.12, .15, 0), brow=.1, anger=-.5)


def shot_j1(t, d):
    k = w("j", 7)
    stn(-1.45, 2.6, 1.3, -.55)
    q = ease(t / d)
    c = Vector((lerp(.95, -.20, q), -.15, .10 + .04 * math.sin(t * 2)))
    g = c + Vector((.02, -.18, 1.20))                     # where the hands meet
    pb = c + Vector((-.55, -.05, .12))
    who("pal", P(fl(t), hr=local(g, pb, .2, 1.0), hrd=(1, -.2, 0), sr="fist", hl=(-.50, -.14, 1.62), hld=(-.8, 0, .6), sl="open", ms=.1, mo=.25, anger=.6, look=(-.6, .2), head=(0, 0, -.45)), pb, (0, -.25, .2), 1.0)
    pm = c + Vector((.55, .0, -.05))
    who("man", P(fl(t), **{**LIMP, "hl": local(g, pm, -.2), "hr": (.46, -.10, 1.05 + .06 * math.sin(t * 3))}), pm, (0, -.20, -.2), (1.10, 1.10, .96))
    a = pop((t - .1) / .25)
    put(O["watch"], (-.62, -.6, 2.66), (0, .05 * math.sin(t * 28), 0), .42 * a)
    put(O["hand"], (0, -.11, 0), (0, 4.5 * t / d, 0))
    card(0, "90 SECOND", "big", (.38, -.6, 2.62), .27, pop((t - w("j", 2)) / .3), 1.5)
    for i in range(3):
        put(O[f"ay{i}"], (.55 - .42 * i - .1 * ((t * 2) % 1), -.8, 2.14), Euler((0, -math.pi / 2, 0)).to_quaternion(), .34 * pop((t - k - .06 * i) / .2))
    cam((lerp(.5, -.3, q), lerp(-7.6, -7.0, q), 1.5), (lerp(.1, -.35, q), 0, 1.35), 38, 0, t)


def shot_j2(t, d):
    q = ease((t - .15) / .5)
    o, r = drift(t, .15, .03)
    weak = P(fl(t), **LIMP)
    ok = P(THUMB, fl=(-.17, .06, .08), fr=(.16, -.02, .03), flp=.5, frp=.4, ms=1, mo=.5, brow=.8, head=(-.05, 0, .1), blink=blinkt(t, 1.2))
    who("man", mix(weak, ok, q), o + Vector((ROOM - .48, -.2, 0)), (0, r[1], .1))
    who("bhai", fl(t + 1, ms=1, mo=.5, hl=(-.40, -.16, 1.72), hr=(.42, -.16, 1.72), hld=(0, 0, 1), hrd=(0, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), el=(-.9, .3, 0), er=(.9, .3, 0), look=(-.4, 0), brow=.8), o + Vector((ROOM + .55, .05, .05)), (0, -r[1], -.15))
    card(0, "JAAN BACH SAKTI HAI", "big", (ROOM, -.7, 2.56), .21, pop((t - w("j", 11) + (SHOTS_AT["j2"] - START["j"])) / .3), 2.35)
    put(O["tick0"], (ROOM + .95, -.8, 2.20), None, .20 * max(1e-3, pop((t - .55) / .25)))
    e = ease(t / d)
    cam((ROOM + lerp(.4, -.1, e), lerp(-6.2, -5.8, e), 1.5), (ROOM, 0, 1.32), 38, 0, t)


def shot_k(t, d):
    o, r = drift(t, .0, .04)
    who("astro", fl(t, ms=1, mo=.45, hl=(-.36, -.10, .98), hr=(.36, -.10, .98), sl="fist", sr="fist", hld=(.6, -.6, 0), hrd=(-.6, -.6, 0), el=(-1, .4, 0), er=(1, .4, 0), head=(-.05, 0, .15 * math.sin(t * 2))), o, (0, r[1], .25 * math.sin(t * 1.3)), 1.05)
    a, b = pop((t - w("k", 2)) / .3), pop((t - w("k", 7)) / .3)
    card(0, "HAWA", "big", (-.60, -.6, 2.50), .28, a, 1.15)
    card(1, "DABAAV", "sub", (.60, -.6, 2.50), .25, b, 1.15)
    put(O["tick0"], (-.60, -.8, 2.14), None, .17 * max(a, 1e-3))
    put(O["tick1"], (.60, -.8, 2.14), None, .17 * max(b, 1e-3))
    for i in range(8):                                   # pressure from all sides
        an = (i + .5) * math.pi / 4
        v = Vector((math.cos(an) * .85, 0, math.sin(an) * 1.12))
        put(O[f"ay{i}"], o + Vector((0, -.55, .95)) + v * (1.0 + .07 * math.sin(t * 7)), Vector((0, 0, 1)).rotation_difference(-v.normalized()), .30 * pop((t - w("k", 7) - .03 * i) / .2) * (abs(v.z) < 1.0 or v.z < 0) + 1e-4)
    e = ease(t / d)
    cam((lerp(-.5, .2, e), lerp(-6.5, -5.9, e), 1.3), (0, 0, 1.28), 38, 0, t)


def shot_l(t, d):
    """He presses the button and the push sends him flying backwards."""
    pr = w("l", 8) + .02
    u = max(0, t - pr - .12)
    put(O["btn_h"], (.74 + .10 * (1 - math.exp(-u * 1.5)), -.30, 1.42 + .02 * math.sin(t * 2)), (0, 0, -.06), 1)
    press_button(t, pr)
    p = follow_act(t, "l", 7, pr)
    if u > 0:
        p = seq(t, (pr + .12, p), (pr + .35, scared(t, mo=.6)), (pr + 1.55, scared(t, mo=.6)), (pr + 1.95, P(THUMB, ms=1, mo=.6, fl=(-.2, .1, .12), fr=(.2, 0, .1), blink=blinkt(t, pr + 2.3))))
    s = 1 - math.exp(-u * 1.1)
    ang = -1.0 * 2 * math.pi * ease(u / 1.9) if u > 0 else .03 * math.sin(t * 2)
    piv = Vector((0, 0, .95))
    r = Euler((0, ang, 0)).to_quaternion()
    pos = Vector((-.85 * s, -.30 + .5 * s, .04 * math.sin(t * 2) * min(1, 1) + .15 * s))
    who("astro", p, pos + piv - r @ piv, r, .95)
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .2) / .8)
    c1 = lerp(np.array((-.05, -5.2, 1.45)) * (1 - k) + np.array((.42, -4.0, 1.5)) * k, np.array((-.05, -6.6, 1.5)), e)
    c2 = lerp(np.array((.05, 0, 1.15)) * (1 - k) + np.array((.38, 0, 1.25)) * k, np.array((-.08, 0, 1.12)), e)
    cam((c1[0], -.2 + c1[1], c1[2]), (c2[0], -.2, c2[2]), 38, 0, t)


def shot_cover(t, d):
    stn(-1.35, 3.2, 1.35, -.55)
    t = .5
    who("man", scared(t, mo=.9, hl=(-.50, -.18, 1.55), hr=(.50, -.18, 1.55)), (.1, 0, -.15), (0, .12, 0), (1.12, 1.12, 1.0))
    bubbles(0, 10, (.28, -.32, 1.30), t, .30, .034, 1, -.2)
    cam((.1, -5.1, 1.1), (.05, 0, 1.15), 38)


def COVER(f, font):
    return [("BINA SPACESUIT", 280, "white", font(132)), ("KYA HOGA?", 430, YEL, font(170))]


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def events():
    S = START
    e = [(.2, "wind", .25, 2.0), (w("a", 7), "boing", .4), (w("a", 10), "pop", .6)]
    e += [(S["b"] + w("b", 2), "boing", .6), (S["b"] + w("b", 4), "pop", .9), (S["b"] + w("b", 7), "pop", .5), (S["b"] + w("b", 7) + .30, "clunk", .7)]
    e += [(S["c"] + w("c", 2), "snap", .6), (S["c"] + w("c", 8), "crash", .5), (S["c"] + w("c", 8), "pop", .6)]
    e += [(S["d"] + w("d", 2), "pop", .6), (S["d"] + w("d", 8), "pop", .5), (S["d"] + w("d", 9), "shine", .4)]
    e += [(S["e"] + .1 + .25 * i, "clunk", .22) for i in range(int((w("e", 11) - .1) / .25))] + [(S["e"] + w("e", 4), "pop", .6), (S["e"] + w("e", 11), "boing", .5)]
    e += [(S["f"] + w("f", 1), "pop", .6), (S["f"] + w("f", 7), "wind", .4, .8), (S["f"] + w("f", 10) + .05, "snap", .9), (S["f"] + w("f", 10) + .15, "pop", .7)]
    e += [(S["g"] + w("g", 2), "boing", .7), (S["g"] + w("g", 2), "pop", .5), (S["g"] + w("g", 4), "boing", .5)]
    e += [(S["h"] + .1, "sizzle", .5, S["i"] - S["h"] - .1), (S["h"] + w("h", 5), "pop", .5)]
    e += [(S["i"] + w("i", 5), "pop", .8), (S["i"] + w("i", 8), "pop", .5)]
    e += [(S["j"] + .15 + .3 * i, "clunk", .2) for i in range(int((w("j", 9)) / .3))] + [(S["j"] + w("j", 2), "pop", .5), (S["j"] + w("j", 7), "whoosh", .7), (S["j"] + w("j", 10), "clunk", .8), (S["j"] + w("j", 11), "shine", .6)]
    e += [(S["k"] + w("k", 2), "ding", .5), (S["k"] + w("k", 7), "ding", .6)]
    pr = S["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + .15, "whoosh", .9), (pr + .4, "boing", .4), (pr + 2.0, "shine", .5)]
    return e
