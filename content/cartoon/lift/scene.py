"""Lift reel: a cutaway building with a lift, and every shot as a function of time (seconds inside the shot)."""
import json
import math
import runpy
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler, Quaternion, Vector
from toon import *

HERE = Path(__file__).parent
FONT = str(Path(__file__).parents[3] / "tools/cartoon_reel/fonts/LilitaOne-Regular.ttf")
LINES = runpy.run_path(str(HERE / "story.py"))["LINES"]
WORDS = json.loads((HERE / "voice/words.json").read_text())
FPS, GAP = 30, .15
START, t0 = {}, .0
for k, *_ in LINES:                                   # when each spoken line starts
    START[k] = t0
    t0 += WORDS[k][-1][2] + GAP + (.2 if k in "cf" else 0)
TOTAL = t0 + 1.1


def w(line, i, end=False):
    return WORDS[line][i][2 if end else 1]


SHOTS = []                                            # (name, start, end)
def _cut():
    n = [k for k, *_ in LINES] + [None]
    split = {"f": w("f", 1, True) + .28, "g": w("g", 2, True) + .45, "i": w("i", 4, True) + .22}
    for a, b in zip(n, n[1:]):
        s, e = START[a], START[b] if b else TOTAL
        if a in split:
            SHOTS.append((a + "1", s, s + split[a]))
            SHOTS.append((a + "2", s + split[a], e))
        else:
            SHOTS.append((a, s, e))
_cut()
SHOTS = [(n, round(a * FPS) / FPS, round(b * FPS) / FPS) for n, a, b in SHOTS]

O = {}                                                # named objects
GROUPS = {}
CW, CD, CH = 1.0, .72, 2.35                           # lift: half width, half depth, height
RX, SX = 1.17, 1.36                                   # guide rail and shaft wall positions
ROPES = [-.26, -.13, 0, .13, .26]
YEL, RED, GRN = "#FFD21F", "#F0312B", "#2BFF55"


def group(name, *objs):
    GROUPS.setdefault(name, []).extend(objs)
    return objs[0]


def show(*names):
    for g, objs in GROUPS.items():
        for o in objs:
            o.hide_render = g not in names


# ------------------------------------------------------------------ building
def building():
    conc = mat("conc", "#D6D3CA", .9, bump=(9, .3, .015), vary=(1.6, "#A9A69C", .8))
    cut = mat("cut", "#C65B34", .85, bump=(40, .5, .01), vary=(28, "#8E3A1E", .8))
    slabm = mat("slab", "#D9D4C8", .8)
    steel = mat("steel", "#C3C9CF", .32, metal=1, bump=(90, .05, .002, (1, 1, .02)))
    rail = mat("railm", "#8D969E", .28, metal=1)
    box("shaft_back", (2 * SX + .4, .2, 41), (0, 1.15, 18.5), conc, bev=0)
    for s in (-1, 1):
        box("shaft_wall", (.18, 2.0, 41), (s * (SX + .09), .13, 18.5), conc, bev=0)
        box("cutwall", (.18, .03, 41), (s * (SX + .09), -.88, 18.5), cut, bev=.008)
        box("rail", (.05, .09, 40), (s * RX, 0, 18.5), rail, bev=.008)
        for i in range(26):
            box("bracket", (SX - RX, .06, .07), (s * (SX + RX) / 2, .03, -.6 + i * 1.5), rail, bev=.008)
    walls = ["#F2B8A0", "#9CC9C0", "#F4D58A", "#B7B4DC", "#A9CBE8", "#F3A7A0", "#BFD79A"]
    wood = mat("wood", "#9A5B2C", .5, bump=(12, .2, .005, (1, 8, 8)), vary=(9, "#6F3D1A", .7, (.5, 8, 8)))
    leaf, pot = mat("leaf", "#2F8F3E", .6), mat("pot", "#E8E2D6", .5)
    lamp = mat("lamp", "#FFE9B8", .5, emit=2.2)
    seat = [mat(f"seat{i}", c, .85, sheen=.4) for i, c in enumerate(("#1F7A8C", "#D1495B", "#E0A030", "#5B4B8A"))]
    screen = mat("screen", "#5FC7FF", .3, emit=.8)
    num = mat("num", "#F7F3E8", .7)
    for n in range(-1, 12):
        z = n * 3
        for s in (-1, 1):
            cx = s * (SX + .18 + 1.9)
            box("slab", (3.8, 3.2, .24), (cx, .7, z - .12), slabm, bev=0)
            box("slabcut", (3.8, .03, .24), (cx, -.915, z - .12), cut, bev=.008)
            if n < 0 or n > 10:
                continue
            c = walls[(n * 2 + (s > 0) * 3) % 7]
            box("wall", (3.8, .1, 2.78), (cx, 2.2, z + 1.38), mat("w" + c, c, .9), bev=0)
            box("skirt", (3.8, .03, .12), (cx, 2.14, z + .06), slabm, bev=0)
            k = (n * 3 + (s > 0)) % 4
            x = lambda d: s * (SX + .18 + d)
            if k in (0, 2):                            # sofa and picture
                m = seat[(n + (s > 0)) % 4]
                box("sofa", (1.5, .7, .42), (x(1.5), 1.6, z + .25), m, bev=.09)
                box("sofab", (1.5, .22, .85), (x(1.5), 1.95, z + .5), m, bev=.09)
                for q in (-1, 1):
                    box("sofaa", (.2, .7, .62), (x(1.5) + q * .75, 1.6, z + .33), m, bev=.08)
                box("pic", (.8, .04, .55), (x(1.5), 2.13, z + 1.75), wood, bev=.01)
                box("pic2", (.7, .05, .45), (x(1.5), 2.125, z + 1.75), seat[(n + 2) % 4], bev=0)
            else:                                      # desk with a computer
                box("desk", (1.4, .7, .06), (x(1.5), 1.5, z + .75), wood, bev=.01)
                for q in (-1, 1):
                    box("leg", (.06, .6, .75), (x(1.5) + q * .62, 1.5, z + .37), wood, bev=.01)
                box("mon", (.62, .04, .38), (x(1.4), 1.6, z + 1.05), mat("dark", "#22252B", .4), bev=.01)
                box("mon2", (.57, .01, .33), (x(1.4), 1.575, z + 1.05), screen, bev=0)
                box("chair", (.5, .5, .1), (x(1.6), .85, z + .48), seat[n % 4], bev=.04)
                box("chairb", (.5, .08, .6), (x(1.6), .6, z + .85), seat[n % 4], bev=.04)
                cyl("chairl", .04, .45, (x(1.6), .85, z + .23), steel)
            px = x(.55 if k % 2 else 2.9)
            cyl("pot", .13, .3, (px, 1.6, z + .15), pot, r2=.18)
            for q in range(7):
                a = q * .9 + n
                b = ball("leafb", (.07, .035, .34), (px + math.cos(a) * .13, 1.6 + math.sin(a) * .13, z + .58 + .05 * (q % 3)), leaf)
                b.rotation_quaternion = Euler((-.5 * math.sin(a), .5 * math.cos(a), 0)).to_quaternion()
            cyl("lampc", .012, .35, (x(2.0), 1.0, z + 2.58), steel)
            ball("lampb", (.17, .17, .13), (x(2.0), 1.0, z + 2.36), lamp)
        if 0 <= n <= 10:                               # landing doors and big painted floor number
            for q in (-1, 1):
                box("ldoor", (.52, .04, 2.1), (q * .265, 1.03, z + 1.05), steel, bev=.008)
            box("lframe", (1.3, .05, .12), (0, 1.02, z + 2.17), mat("dark", "#22252B", .4), bev=.01)
            for q in (-1, 1):
                box("lframe", (.1, .05, 2.2), (q * .6, 1.02, z + 1.1), mat("dark", "#22252B", .4), bev=.01)
            h, _ = text("fl", str(n) if n else "G", FONT, .62, num, ext=.01, bev=.003)
            put(h, (0, 1.02, z + 2.58))
            ANIM.remove(h)
    for s in (-1, 1):
        box("outer", (.2, 3.2, 36.4), (s * (SX + .18 + 3.9), .7, 15), mat("facade", "#EFE7D8", .85, bump=(12, .2, .01)), bev=.02)
        box("outcut", (.2, .03, 36.4), (s * (SX + .18 + 3.9), -.915, 15), cut, bev=.008)
    # machine room on the roof
    mroom = mat("mroom", "#5E6B78", .8)
    box("mr_back", (3.6, .12, 3.0), (0, 1.3, 40.3), mroom, bev=0)
    box("mr_roof", (4.2, 2.6, .2), (0, .3, 41.9), mat("roofm", "#B53B2A", .6), bev=.03)
    for s in (-1, 1):
        box("mr_wall", (.16, 2.2, 3.0), (s * 1.75, .2, 40.3), mroom, bev=0)
        box("mr_beam", (3.4, .16, .2), (0, s * .35, 39.1), mat("beam", "#E3A21A", .5), bev=.02)
    O["sheave"] = cyl("sheave", .62, .75, (0, 0, 40.0), steel, axis="x", seg=48, anim=True)
    for x in ROPES:
        torus("groove", .60, .035, (x, 0, 0), mat("dark", "#22252B", .4), O["sheave"]).rotation_quaternion = Euler((0, 0, math.pi / 2)).to_quaternion()
    # pit springs
    for x in (-.55, .55):
        q = np.linspace(0, 1, 120)
        o = tube("spring", np.stack([.17 * np.cos(q * 34), .17 * np.sin(q * 34), q], 1), [.028] * 120, mat("spring", "#E8342A", .35, metal=.3), None, 10, up=(0, 0, 1), anim=True)
        o.location = (x, 0, -1.2)
        O[f"spring{x}"] = o
    box("pitfloor", (12, 4, .3), (0, .7, -1.36), conc, bev=0)
    box("pitcut", (12, .03, .3), (0, -1.3, -1.36), cut, bev=0)
    # outside: lawn, hedge, neighbours
    grass = mat("grass", "#5DAA3C", .95, bump=(30, .8, .05), vary=(1.5, "#3F8A2C", .9))
    box("lawn", (400, 300, .1), (0, 154, -.3), grass, bev=0)
    for s in (-1, 1):
        box("lawnf", (190, 60, .1), (s * 100.5, -25, -.3), grass, bev=0)
    soil = mat("soil", "#7A4E2B", .95, bump=(8, .6, .05), vary=(4, "#5A351B", .9))
    for s in (-1, 1):
        box("soil", (60, 3, 6), (s * 35.4, .6, -3.36), soil, bev=0)
    box("soilb", (12, 3, 6), (0, .6, -4.5), soil, bev=0)
    rg = np.random.default_rng(4)
    for i in range(46):
        x, y, h = rg.uniform(-75, 75), rg.uniform(28, 90), rg.uniform(7, 30)
        if abs(x) < 6:
            continue
        c = ("#E6D3B3", "#D8A48F", "#B9C6C9", "#EFE3CF", "#C9B29B")[i % 5]
        m = mat("nb" + c, c, .9)
        box("nb", (rg.uniform(6, 11), 7, h), (x, y, h / 2), m, bev=.05)
        for f in range(int(h // 3)):
            box("nbw", (5, 7.1, 1.1), (x, y, f * 3 + 2), mat("nbw", "#6F93A8", .25), bev=0)
    trunk = mat("trunk", "#6B4423", .9)
    for i in range(26):
        x, y = rg.uniform(-32, 32), rg.uniform(7, 24)
        r = rg.uniform(1.2, 2.1)
        cyl("trunk", .16, 2, (x, y, .8), trunk)
        for q in range(3):
            ball("crown", (r * (1 - q * .22),) * 2 + (r * .8,), (x + rg.normal() * .2, y, 2.4 + q * r * .7), leaf)


def lift():
    c = O["car"] = empty("car")
    steel = mat("carsteel", "#D5DADF", .30, metal=1, bump=(120, .06, .002, (1, 1, .015)))
    lam = mat("lam", "#8C4A22", .38, coat=.4, bump=(10, .1, .003, (6, 6, 1)), vary=(7, "#5F2D12", .7, (6, 6, .5)))
    frame = mat("frame", "#E9A21B", .45, coat=.3)
    trim = mat("trim", "#F3EDE2", .5)
    dark = mat("dark", "#22252B", .4)
    box("cfloor", (2 * CW + .08, 2 * CD, .10), (0, 0, -.05), mat("tile", "#D8CDB8", .35, coat=.4, vary=(60, "#B8A98D", .7)), c, .01)
    box("cfloortrim", (2 * CW + .1, .02, .12), (0, -CD - .01, -.05), trim, c, .005)
    box("cceil", (2 * CW + .08, 2 * CD, .10), (0, 0, CH + .05), trim, c, .01)
    box("cceiltrim", (2 * CW + .1, .02, .12), (0, -CD - .01, CH + .05), trim, c, .005)
    for x in (-.5, .5):
        box("light", (.62, .8, .02), (x, .05, CH - .008), mat("lightp", "#FFF6E2", .5, emit=5), c, .004)
    for s in (-1, 1):
        box("cside", (.04, 2 * CD, CH), (s * (CW + .02), 0, CH / 2), lam, c, .004)
        box("csidet", (.05, .02, CH), (s * (CW + .02), -CD - .01, CH / 2), trim, c, .004)
        cyl("hand", .022, 1.2, (s * (CW - .07), 0, .95), steel, c, axis="y")
        for y in (-.5, .5):
            cyl("handb", .014, .07, (s * (CW - .035), y, .95), steel, c, axis="x")
        box("cskirt", (.012, 2 * CD - .02, .12), (s * (CW - .008), 0, .06), steel, c, .003)
        box("cback", (.34, .04, CH), (s * (CW - .17), CD - .02, CH / 2), lam, c, .004)
        box("cdoor", (.645, .03, 2.05), (s * .326, CD - .01, 1.025), steel, c, .006)
        box("upright", (.07, .16, CH + .5), (s * (CW + .08), 0, CH / 2 + .2), frame, c, .01)
        # brake under the lift: housing and two red jaws beside the rail
        box("house", (.30, .22, .10), (s * RX, .02, -.47), frame, c, .02)
        for q in (-1, 1):
            O[f"jaw{s}{q}"] = box("jaw", (.055, .16, .26), (s * RX + q * .075, 0, -.27), mat("jaw", "#E3261F", .35, coat=.5), c, .014, True)
            O[f"jglow{s}{q}"] = box("jglow", (.105, .02, .31), (s * RX + q * .075, .10, -.27), mat("glow", GRN, .5, emit=3.5), c, .03, True)
    for s in (-1, 1):
        box("post", (.09, .14, .38), (s * (CW - .06), .02, -.28), frame, c, .012)
    box("clintel", (1.32, .04, CH - 2.05), (0, CD - .02, 2.05 + (CH - 2.05) / 2), lam, c, .004)
    box("cdisp", (.44, .03, .19), (0, CD - .05, 2.20), dark, c, .01)
    O["disp_h"], O["disp"] = text("disp", "10", FONT, .17, mat("led", "#FF3B22", .5, emit=4), c, .002, .0)
    put(O["disp_h"], (0, CD - .068, 2.20))
    box("cpanel", (.17, .02, .62), (CW - .19, CD - .045, 1.25), steel, c, .006)
    for i in range(10):
        cyl("cbtn", .026, .012, (CW - .225 + .07 * (i % 2), CD - .06, 1.05 + .09 * (i // 2)), mat("cbtn", "#FFE7A8", .4, emit=.8), c, axis="y")
    box("cross", (2 * CW + .3, .18, .16), (0, 0, CH + .42), frame, c, .015)
    box("plank", (2 * CW + .3, .18, .10), (0, .02, -.47), frame, c, .015)
    box("hitch", (.72, .24, .07), (0, 0, CH + .535), steel, c, .01)
    for x in ROPES:
        cyl("sock", .034, .14, (x, 0, CH + .63), dark, c)
    L = bpy.data.lights.new("carlight", "AREA")
    L.energy, L.size, L.color = 32, 1.2, (1, .93, .82)
    add("carlight", L, None, c).location = (0, 0, CH - .06)


def rope_v(pts, r=.0125, R=.0145):
    """Six twisted strands around a centre line."""
    p = np.asarray(pts, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = np.cross(d, [0, 1, 0.])
    n /= np.linalg.norm(n, axis=1)[:, None]
    b = np.cross(d, n)
    V, F, off = [], [], 0
    for k in range(6):
        a = (s / .21 + k / 6) * 2 * np.pi
        c = p + R * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * b)
        v, f = grid(tube_v(c, [r] * len(c), 6, up=(0, 1, 0)))
        V.append(v)
        F += [tuple(i + off for i in q) for q in f]
        off += len(v)
    return np.concatenate(V), F


def dyn(name, v, f, m):
    o = O.get(name)
    if o is None:
        o = O[name] = add(name, mesh(name, v, f), m)
    else:
        o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
        o.data.update()
    return o


def ropes(z, brk, t, sway=0.):
    """brk[i] = seconds since rope i broke (negative or None = whole)."""
    base = z + CH + .68
    n = 150
    for i, x in enumerate(ROPES):
        s = np.linspace(0, 1, n)
        b = -1 if brk[i] is None else brk[i]
        m = mat("ropem", "#9AA3AB", .35, metal=1)
        if b < 0:
            lo = np.stack([x + sway * np.sin(s * np.pi) * math.sin(t * 60 + i), 0 * s, base + s * 2.4], 1)
            hi = np.stack([x + 0 * s, 0 * s, base + 2.39 + s * 2.6], 1)
            top = base + 4.99
        else:
            a = min(b * 5, 1)
            ln = 1.25 + .12 * i
            wob = .30 * a * s ** 1.6
            lo = np.stack([x + wob * np.sin(s * 5 - b * 17 + i * 1.7) + (x or .06) * a * s * 1.2, -.28 * a * s ** 2 * math.cos(b * 9 + i), base + ln * s * (1 - .12 * a)], 1)
            up = ln + 3.8 * out(b * 2.2)
            wob = .34 * a * (1 - s) ** 1.6 * math.exp(-b * .8)
            hi = np.stack([x + wob * np.sin((1 - s) * 6 - b * 21 + i), -.2 * a * (1 - s) ** 2 * math.sin(b * 11 + i), base + up + s * 2.6], 1)
            top = base + up + 2.59
        dyn(f"rlo{i}", *rope_v(lo), m)
        dyn(f"rhi{i}", *rope_v(hi), m)
        L = max(40.0 - top, .01)
        put(O[f"rcy{i}"], (x, 0, top + L / 2), None, (1, 1, L))


def streaks(name, p, v, size, m):
    """Sparks: thin diamonds stretched along their speed. size 0 hides one."""
    n = len(p)
    d = v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9)
    a = np.cross(d, [.3, .9, .2])
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    L = size[:, None] * 9
    q = size[:, None]
    V = np.stack([p - d * L, p + a * q, p + b * q, p - a * q, p - b * q, p + d * L * .6], 1).reshape(-1, 3)
    F = [tuple(i * 6 + k for k in f) for i in range(n) for f in ((0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1))]
    return dyn(name, V, F, m)


_rs = np.random.default_rng(8)
SP_V = _rs.normal(size=(90, 3)) * [1, .6, 1]
SP_L = _rs.uniform(.25, .8, 90)
SP_T = _rs.uniform(0, 1, 90)


def sparks(at, age, speed=3.2, on=True, stream=False, up=0.):
    """Burst at a point; stream=True keeps emitting."""
    m = mat("spark", "#FFC24A", .5, emit=14)
    if stream:
        a = (age + SP_T * SP_L) % SP_L
        ok = age > a
    else:
        a = np.full(90, max(age, 0))
        ok = (age > 0) & (a < SP_L)
    v = SP_V * speed + [0, 0, up]
    p = np.asarray(at) + v * a[:, None] - np.array([0, 0, 4.9]) * a[:, None] ** 2
    v = v - np.array([0, 0, 9.8]) * a[:, None]
    streaks("sparks", p, v, np.where(ok & on, .0065 * (1 - a / SP_L).clip(0, 1) + .001, 1e-5), m)


def props():
    y, r, g = mat("ayel", YEL, .35, emit=.35, coat=.3), mat("ared", RED, .35, emit=.35, coat=.3), mat("glow", GRN, .5, emit=3.5)
    for i in range(9):
        O[f"ay{i}"] = arrow("ay", y)
    for i in range(4):
        O[f"ar{i}"] = arrow("ar", r)
    white = mat("twhite", "#FFFFFF", .4, emit=.5)
    O["big_h"], O["big"] = text("big", "85", FONT, 1, white, None, .09, .02)
    O["sub_h"], O["sub"] = text("sub", "km/h", FONT, 1, mat("tyel", YEL, .4, emit=.45), None, .07, .015)
    O["q_h"], O["q"] = text("q", "?", FONT, 1, mat("tyel", YEL, .4, emit=.45), None, .1, .03)
    O["min_h"], O["min"] = text("min", "-10", FONT, 1, mat("tyel", YEL, .4, emit=.45), None, .07, .015)
    for i in range(5):
        O[f"n{i}_h"], O[f"n{i}"] = text(f"n{i}", str(i + 1), FONT, .3, mat("tyel", YEL, .4, emit=.45), None, .03, .008)
    for i in range(30):
        O[f"puff{i}"] = ball("puff", (1, 1, 1), (0, 0, 0), mat("puffm", "#D9CBB4", 1, bump=(3, .5, .1)), None, True)
    a = np.arange(10) * np.pi / 5 + np.pi / 2
    rr = np.where(np.arange(10) % 2, .45, 1.0)
    v = [(x * q, d, z * q) for d in (-.18, .18) for x, z, q in zip(np.cos(a), np.sin(a), rr)]
    f = [tuple(range(10))[::-1], tuple(range(10, 20))] + [(i, (i + 1) % 10, (i + 1) % 10 + 10, i + 10) for i in range(10)]
    for i in range(6):
        O[f"star{i}"] = bevel(add("star", mesh("star", v, f), y, None, True, smooth=False), .06, 2)
    O["ropeglow"] = cyl("ropeglow", .043, 5.2, (0, 0, 0), g, None, anim=True)
    # a glow shell seen only from behind the rope, so it reads as an outline
    O["bodyglow"] = box("bodyglow", (1.95, .6, .015), (0, 0, 0), g, None, .005, True)
    # follow button
    b = O["btn_h"] = empty("btn_h", O["car"])
    steel = mat("carsteel", "#D5DADF")
    box("plate", (.74, .05, .50), (0, .03, 0), steel, b, .03)
    box("plate2", (.68, .02, .44), (0, .0, 0), mat("dark", "#22252B", .4), b, .025)
    box("arm", (.10, .55, .10), (0, .30, 0), steel, b, .01)
    O["bglow"] = box("bglow", (.65, .02, .30), (0, -.012, .04), g, b, .06, True)
    k = O["btn"] = empty("btn", b)
    O["bred"] = box("bred", (.58, .09, .23), (0, 0, 0), mat("bred", "#E81F3A", .3, coat=.6), k, .045)
    O["bgrn"] = box("bgrn", (.58, .09, .23), (0, 0, 0), mat("bgrn", "#18B43C", .3, coat=.6, emit=.3), k, .045)
    h, _ = text("ft", "FOLLOW", FONT, .155, white, k, .008, .002)
    put(h, (0, -.050, 0))
    ANIM.remove(h)
    h, _ = text("fh", "@desmon_alva", FONT, .072, white, b, .004, .001)
    put(h, (0, -.018, -.165))
    ANIM.remove(h)
    for i in range(5):
        O[f"rcy{i}"] = cyl("rcy", .026, 1, (0, 0, 0), mat("ropem", "#9AA3AB", .35, metal=1), None, seg=12, anim=True)
    # everything except these is always visible
    group("btn", *[o for o in b.children_recursive if o.type != "EMPTY"])


def world():
    s = bpy.context.scene
    wd = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky")
    s.world = wd
    wd.use_nodes = True
    nt = wd.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    tc, sep, ramp, bg, o = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld")
    nz, mp, cr, mx = N("ShaderNodeTexNoise"), N("ShaderNodeMapping"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
    mx.data_type = "RGBA"
    L = nt.links.new
    L(tc.outputs["Generated"], sep.inputs[0])
    L(sep.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, srgb("#CFE9F7")
    e[1].position, e[1].color = .55, srgb("#2F7FD6")
    L(tc.outputs["Generated"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (2.2, 2.2, 6)
    L(mp.outputs[0], nz.inputs["Vector"])
    nz.inputs["Detail"].default_value = 7
    L(nz.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .55, .75
    fac, a, b = [i for i in mx.inputs if i.enabled][:3]
    L(cr.outputs[0], fac)
    L(ramp.outputs[0], a)
    b.default_value = (1, 1, 1, 1)
    L([x for x in mx.outputs if x.enabled][0], bg.inputs[0])
    bg.inputs[1].default_value = .85
    L(bg.outputs[0], o.inputs[0])
    S = bpy.data.lights.new("sun", "SUN")
    S.energy, S.angle, S.color = 3.0, .06, (1, .95, .86)
    add("sun", S).rotation_quaternion = Euler((.95, 0, -.55)).to_quaternion()
    c = O["cam"] = add("cam", bpy.data.cameras.new("cam"), anim=True)
    s.camera = c
    c.data.clip_start = .05
    c.data.clip_end = 400


def build():
    fresh()
    world()
    building()
    lift()
    props()
    O["man"] = Uncle(O["car"])


# ------------------------------------------------------------------ acting
S_ = .95                                              # character size
STAND = P()
RELIEF = P(hr=(.08, -.29, 1.70), hrd=(-1, .1, .25), hrn=(0, 1, .3), er=(.9, .2, -.2), sr="relaxed", blink=1, mo=.25, ms=.7, mw=.05, head=(-.08, 0, .1), brow=.3)
THUMB = P(hr=(.36, -.36, 1.12), hrd=(-.35, -1, .1), hrn=(-1, .3, 0), sr="thumb", er=(.7, .6, -.4), mo=.5, ms=1, mw=.065, brow=.7, head=(0, 0, 0))


def panic(t, a=1.):
    """Floating and flapping in free fall."""
    q = t * 17
    return P(hip=(0, 0, .86), lean=(.08 * math.sin(t * 5), .06 * math.sin(t * 7), 0), head=(-.05, .06 * math.sin(t * 13), .1 * math.sin(t * 6)),
             hl=(-.52, -.12, 1.52 + .17 * math.sin(q)), hr=(.52, -.12, 1.52 + .17 * math.sin(q + 2)), hld=(-.3, 0, 1), hrd=(.3, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0),
             el=(-.6, .5, -.5), er=(.6, .5, -.5), sl="open", sr="open", fl=(-.20, .10, .10 + .10 * math.sin(q * .6)), fr=(.20, .06, .10 - .10 * math.sin(q * .6)), flp=.55, frp=.5,
             blink=-.1, look=(.12 * math.sin(t * 9), -.2), brow=1.1, anger=-.7, mw=.058, mo=.85 + .12 * math.sin(t * 21), ms=-.25)


CROUCH = P(hip=(0, .10, .47), lean=(.55, 0, 0), head=(-.45, 0, 0), hl=(-.42, .32, .62), hr=(.42, .32, .62), sl="fist", sr="fist", brow=.1, anger=.8, mo=0, ms=-.4, mw=.045, look=(0, .3))
JUMP = P(hip=(0, 0, .84), lean=(-.10, 0, 0), head=(-.15, 0, 0), hl=(-.40, -.10, 1.93), hr=(.40, -.10, 1.93), hld=(-.15, 0, 1), hrd=(.15, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0),
         el=(-.8, .3, 0), er=(.8, .3, 0), sl="open", sr="open", fl=(-.16, .26, .22), fr=(.16, .12, .12), flp=.9, frp=.7, brow=1, mo=.8, ms=.6, mw=.062, look=(0, .3), blink=-.05)
LIE = P(hip=(0, 0, .80), hl=(-.40, .03, .74), hr=(.40, .03, .74), hld=(-.2, .1, -1), hrd=(.2, .1, -1), hln=(0, 1, 0), hrn=(0, 1, 0), sl="open", sr="open",
        head=(0, 0, -.75), fl=(-.17, .03, -.08), fr=(.17, .03, -.08), flp=.35, frp=.35, toe=.45, brow=.5, mo=.0, ms=.5, look=(0, 0))


def man(p, x=0., y=0., z=0., yaw=0., lie=0., squash=1.):
    m = O["man"]
    m.pose(p)
    q = Euler((0, 0, yaw)).to_quaternion().slerp(Quaternion((0, 0, 1), math.pi / 2) @ Quaternion((1, 0, 0), -math.pi / 2), lie)
    k = S_ * squash
    put(m.root, (x + .83 * lie, y, z + .150 * lie + .35 * math.sin(lie * math.pi) * .4), q, (S_ / squash ** .5, S_ / squash ** .5, k))


def car(z, tilt=0., disp=None):
    put(O["car"], (0, 0, z), (0, tilt, 0))
    d = disp if disp is not None else ("G" if z < 1.5 else str(int(min(10, round(z / 3)))))
    if O["disp"].data.body != d:
        O["disp"].data.body = d


def cam(loc, at, lens=40, shake=0., t=0., roll=0.):
    n = np.array([math.sin(t * 71) + math.sin(t * 113 + 1), 0, math.sin(t * 83 + 2) + math.sin(t * 127)]) * shake
    aim(O["cam"], np.asarray(loc, float) + n, np.asarray(at, float) + n * .6, roll)
    O["cam"].data.lens = lens


def jaws(a, glow=0.):
    for s in (-1, 1):
        for q in (-1, 1):
            x = s * RX + q * lerp(.088, .053, a)
            put(O[f"jaw{s}{q}"], (x, 0, lerp(-.30, -.25, a)))
            put(O[f"jglow{s}{q}"], (x + q * .012, .10, lerp(-.30, -.25, a)), None, max(glow, 1e-4))


HIDE = ["big_h", "sub_h", "q_h", "min_h", "ropeglow", "bodyglow"] + [f"ay{i}" for i in range(9)] + [f"ar{i}" for i in range(4)] + [f"n{i}_h" for i in range(5)] \
    + [f"puff{i}" for i in range(30)] + [f"star{i}" for i in range(6)]
DOWN = Euler((math.pi, 0, 0)).to_quaternion()


def reset(t):
    for n in HIDE:
        put(O[n], (0, 60, -50), None, 1e-4)
    show()
    jaws(0)
    put(O["sheave"], None, (0, 0, 0))
    for x in (-.55, .55):
        put(O[f"spring{x}"], (x, 0, -1.2), (0, 0, 0), (1, 1, .62))
    sparks((0, 0, -50), -1)
    man(STAND)
    ropes(27, [None] * 5, t)


def say(o, s):
    if O[o].data.body != s:
        O[o].data.body = s


def blinkt(t, *at):
    return max([max(0, 1 - abs(t - a) / .09) for a in at] + [0])


def talk(t, line, p):
    """Rough lip movement while the words of a line are spoken."""
    on = any(a - .02 < t < b for _, a, b in WORDS[line])
    return P(p, mo=(.22 + .30 * abs(math.sin(t * 13)) + .12 * math.sin(t * 29)) if on else .12)


# ------------------------------------------------------------------ shots: f(t, d)   t seconds in, d length
def shot_a(t, d):
    z = 30.0
    b = w("a", 4) + .10                                # "toot"
    f = max(0, t - b - .10)
    z -= 4.9 * f * f * 1.6
    car(z)
    man(P(look=(.4, .5) if t > .9 else (0, 0), brow=.6 if t > .9 else 0, blink=blinkt(t, .5), hr=(.33, -.06, .80)))
    ropes(z, [t - b - .03 * abs(i - 2) for i in range(5)], t, .012 * ease((t - .7) / .5) if t < b else 0)
    sparks((0, -.02, 30 + CH + .68 + 1.35), t - b, 3.0)
    k = ease((t - .10) / .72)
    p = lerp((1.5, -19, 31.5), (.75, -2.7, 30 + CH + 2.0), k)
    q = lerp((0, 0, 31.0), (0, 0, 30 + CH + 1.65), k)
    cam(p, q, lerp(34, 44, k), .010 * (t > b) * math.exp(-(t - b) * 3) if t > b else 0, t)


def shot_b(t, d):
    z = 26 - 7.5 * t
    car(z)
    c, j = w("b", 4) - .25, w("b", 6) - .02            # crouch, jump
    base = panic(t)
    p = seq(t, (c, base), (c + .32, CROUCH), (j, CROUCH), (j + .16, JUMP))
    up = .16 * (1 - ease((t - c) / .25)) if t < j else .36 * out((t - j) / .4)
    man(p, 0, 0, up + .02 * math.sin(t * 8), .12 * math.sin(t * 3))
    ropes(z, [t + .5] * 5, t)
    k = ease(t / d)
    cam((lerp(.75, .1, k), lerp(-4.7, -3.9, k), z + lerp(1.5, 1.15, k)), (0, 0, z + lerp(1.02, 1.12, k)), 40, .012, t)


def shot_c(t, d):
    """Time frozen: camera swings around him."""
    z = 26 - 7.5 * 2.79
    car(z)
    k = ease(t / d)
    p = P(JUMP, mo=.15, ms=-.5, mw=.045, look=(lerp(.1, .55, k), .15), brow=1, anger=-.8, blink=blinkt(t, .7), head=(-.05, 0, lerp(0, .25, k)))
    man(p, 0, 0, .36)
    ropes(z, [3.29] * 5, 2.79)
    a = lerp(.05, .62, k)
    cam((math.sin(a) * 3.5, -math.cos(a) * 3.5, z + 1.25), (.05, 0, z + 1.25), 41)
    q = pop((t - .12) / .3)
    put(O["q_h"], (-.25, -.70, z + 1.36), (0, .15 * math.sin(t * 6), .3), .58 * q)


def shot_d(t, d):
    top, v0 = 30.0, 2.2
    z = top - v0 * t - (top - 2.6 - v0 * d) * (t / d) ** 2
    car(z, .012 * math.sin(t * 19))
    man(panic(t), 0, 0, .14)
    ropes(z, [t + .6] * 5, t)
    k = ease(t / .8)
    cam(lerp((3.4, -8.2, z + 3.6), (1.7, -10.2, z + .9), k), (0, 0, z + lerp(1.3, 1.25, k)), 40, .012 + .02 * t / d, t)
    n = int(85 * min(1, ((t + .15) / (w("d", 9) + .15)) ** 1))
    say("big", str(n))
    a = pop((t - .25) / .3)
    hit = 1 + .25 * max(0, 1 - abs(t - w("d", 9) - .1) / .16)
    put(O["big_h"], (-.12, -1.35, z + 4.05), (0, 0, .1), 1.75 * a * hit)
    say("sub", "km/h")
    put(O["sub_h"], (-.10, -1.35, z + 3.18), (0, 0, .1), .62 * a)
    for i in range(3):
        y = ((t * 1.6 + i / 3) % 1)
        for s, nme in ((-1, "ar"), (1, "ar")):
            j = i if s < 0 else i + 3
            o = O[f"ar{j}"] if j < 4 else None
            if o and s < 0:
                put(o, (-2.05, -1.2, z + 2.2 - 2.4 * y), DOWN, .8 * math.sin(math.pi * y) ** .5 * a)


def shot_e(t, d):
    z = 24 - 7.5 * t
    car(z)
    j = w("e", 2) - .10
    p = seq(t, (0, CROUCH), (j, CROUCH), (j + .16, JUMP), (j + .9, JUMP), (d, panic(t)))
    man(p, 0, 0, .40 * out((t - j) / .4) + .02 * math.sin(t * 8), -.1)
    ropes(z, [t + .9] * 5, t)
    k = ease(t / d)
    cam((lerp(-.7, .25, k), -6.1, z + lerp(.8, 1.05, k)), (0, 0, z + 1.17), 38, .010, t)
    a = pop((t - .15) / .3)
    for i in (0,):
        put(O["ar0"], (-.98, -1.0, z + 1.35 - .06 * math.sin(t * 9)), DOWN, (.95 * a, .9 * a, 1.7 * a))
    say("big", "85")
    put(O["big_h"], (-.98, -1.15, z + 1.62), (0, 0, 0), .33 * a)
    b = pop((t - w("e", 4)) / .28)
    put(O["ay0"], (1.02, -1.0, z + 1.45 + .04 * math.sin(t * 12)), (0, 0, 0), .55 * b)
    say("min", "-10")
    h = pop((t - w("e", 5) + .05) / .25)
    put(O["min_h"], (1.02, -1.05, z + 1.92), (0, 0, 0), .42 * h * (1 + .15 * math.sin(max(0, t - w("e", 5)) * 14) * math.exp(-max(0, t - w("e", 5)) * 4)))


F_HIT = w("f", 1) + .16
PV = np.random.default_rng(2).uniform(-1, 1, (30, 4))


def shot_f1(t, d):
    """Crash into the pit springs."""
    a = t - F_HIT
    if a < 0:
        z = -.70 - 15 * a
    else:
        z = -.70 + (-.16 * math.sin(min(a * 14, math.pi)) + .16 * math.sin(max(0, min((a - .22) * 11, math.pi)))) * 1.0
    car(z, 0 if a < 0 else .05 * math.sin(a * 23) * math.exp(-a * 5), "G")
    man(panic(t) if a < 0 else P(CROUCH, hip=(0, .05, .33), mo=.7, ms=-.4, blink=1), 0, 0, .2 if a < 0 else 0, squash=1 if a < 0 else .86)
    ropes(z, [1.5 + t] * 5, t)
    sq = 1 if a < 0 else (z + .55 + 1.2 - .42) / .62
    for x in (-.55, .55):
        put(O[f"spring{x}"], (x, 0, -1.2), (0, 0, 0), (1, 1, .62 if a < 0 else .10))
    cam((.9, -7.6, 1.1), (0, 0, lerp(1.25, 1.0, ease(t / d))), 38, 0 if a < 0 else .09 * math.exp(-a * 6), t)
    sparks((0, -.5, -.9), a, 6)
    for i in range(30):
        x, y, zz, s = PV[i]
        if a > 0:
            g = out(a / .5)
            put(O[f"puff{i}"], (x * .7 + np.sign(x) * 1.5 * g * (1.2 - abs(zz) * .5), -.8 - abs(y) * 1.0 * g, -1.0 + (zz + 1) * .55 * g), (x * 3 + a, y * 3, 0), (.22 + .16 * abs(s)) * pop(a / .2) * (1 - ease((a - .2) / .8)))


DAZED = P(hip=(0, .22, .17), lean=(-.12, .10, 0), head=(.05, .2, 0), hl=(-.42, .12, .10), hr=(.42, .10, .10), hld=(-.5, -.6, -.2), hrd=(.5, -.6, -.2), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open",
          fl=(-.30, -.60, .10), fr=(.30, -.62, .10), flp=-1.25, frp=-1.25, kl=(-.3, 0, 1), kr=(.3, 0, 1), toe=.4, blink=.45, mo=.35, ms=-.6, mw=.045, brow=.3, anger=-.9, glass=.22)


def shot_f2(t, d):
    z = -.70
    car(z, .025, "G")
    for x in (-.55, .55):
        put(O[f"spring{x}"], None, None, 1e-4)
    r = t * 3.1
    p = P(DAZED, head=(.05 + .07 * math.sin(r), .2 + .12 * math.cos(r), .10 * math.sin(r)), look=(.6 * math.cos(r * 2), .6 * math.sin(r * 2)))
    man(p, 0, -.05, 0)
    ropes(z, [3 + t] * 5, t)
    cam((lerp(.5, .2, t / d), -4.0, z + 1.35), (0, 0, z + 1.12), 40, .02 * math.exp(-t * 4), t)
    for i in range(6):
        a = t * 4.2 + i * math.pi / 3
        put(O[f"star{i}"], (.36 * math.cos(a) + .05, .05 + .30 * math.sin(a) - .05, z + 1.22 + .04 * math.sin(a * 2)), (0, a * 1.5, 0), .062)
    say("big", "75")
    a = pop((t - .02) / .28)
    hit = 1 + .15 * math.sin(t * 16) * math.exp(-t * 4)
    put(O["big_h"], (-.30, -.75, z + 1.92), (0, 0, 0), .72 * a * hit)
    say("sub", "km/h")
    put(O["sub_h"], (.42, -.75, z + 1.83), (0, 0, 0), .27 * a * hit)
    for i in range(8):
        x, y, zz, s = PV[i]
        put(O[f"puff{i}"], (x * 1.3, -.9, z + .05 + zz * .08), None, .13 * (1 - ease(t / 1.0)))


def shot_g1(t, d):
    z = 15
    car(z)
    k = out(t / .35)
    p = talk(t, "g", P(hl=(-.40, -.34, 1.22), hr=(.40, -.34, 1.22), hld=(-.12, -.1, 1), hrd=(.12, -.1, 1), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open", el=(-.8, .4, -.4), er=(.8, .4, -.4),
                       ms=.9, mw=.062, brow=.6, head=(0, 0, .08 * math.sin(t * 9))))
    if t > w("g", 2, True) + .05:
        p = seq(t, (w("g", 2, True) + .05, p), (w("g", 2, True) + .3, P(hr=(.36, -.22, 1.60), hrd=(.05, 0, 1), hrn=(0, -1, 0), sr="point", er=(.9, .3, -.3), look=(.1, .8), head=(-.25, 0, 0), brow=.8, mo=.2, ms=.9, mw=.055)))
    man(p, 0, -.1, 0)
    ropes(z, [None] * 5, t)
    cam((.12, lerp(-2.9, -2.45, k), z + 1.42), (0, 0, z + 1.36), 40)


def shot_g2(t, d):
    """Up over the roof of the lift to the ropes, counted one by one."""
    z = 15
    car(z)
    man(P(look=(0, .8), head=(-.3, 0, 0), brow=.7), 0, -.1)
    ropes(z, [None] * 5, t)
    k = ease(t / .42)
    e = t / d
    p0, p1 = (.12, -2.45, z + 1.42), (lerp(1.05, .55, e), lerp(-2.75, -2.35, e), z + CH + 1.65)
    cam(lerp(p0, p1, k), lerp((0, 0, z + 2.1), (0, 0, z + CH + 1.28), k), 40)
    s0 = w("g", 6) - (SHOTS_AT["g2"] - START["g"])
    for i in range(5):
        a = pop((t - s0 - i * .22) / .25)
        put(O[f"n{i}_h"], (ROPES[i] * 1.12 + .02, -.10, z + CH + 1.42 + (.17 if i % 2 else -.05)), (0, 0, .15), .68 * a)


def shot_h(t, d):
    """Four ropes go, one holds everything."""
    z = 15
    b = [.55, .18, None, .36, .02]
    q = w("h", 3)
    dip = -.10 * math.exp(-max(0, t - .55) * 3.5) * math.cos((t - .55) * 13) if t > .55 else 0
    car(z + dip, .02 * math.sin(t * 9) * math.exp(-t))
    ropes(z + dip, [None if x is None else t - x for x in b], t, 0)
    last = max([x for x in b if x is not None and x < t] or [0])
    sparks((ROPES[b.index(last)] if last else 0, -.02, z + CH + .68 + 1.3), t - last if last else -1, 2.6)
    p = P(panic(t), hip=(0, 0, .8), fl=POSE["fl"], fr=POSE["fr"], flp=0, frp=0, look=(0, .9), head=(-.25, 0, 0)) if t < 1.3 else P(look=(0, .9), head=(-.28, 0, 0), brow=.8, mo=.2, ms=.6)
    man(p, 0, -.1)
    k = ease((t - w("h", 3)) / .8)
    cam(lerp((.5, -2.5, z + CH + 1.7), (1.5, -8.6, z + 2.5), k), lerp((0, 0, z + CH + 1.35), (0, 0, z + 2.0), k), 40, .012 * (t < .8), t)
    g = pop((t - q) / .3)
    put(O["ropeglow"], (0, .035, z + dip + CH + .72 + 2.6), (0, 0, 0), (g * 1.0, g * .4, 1))
    for i in range(2):
        s = -1 if i else 1
        a = pop((t - w("h", 5) - .1) / .3)
        put(O[f"ay{i}"], (s * .62, -.5, z + CH + 1.55 + .08 * math.sin(t * 9)), (0, 0, 0), .75 * a)


def shot_i1(t, d):
    z = 15
    b = w("i", 3) + .02
    f = max(0, t - b - .06)
    zc = z - 7 * f * f
    car(zc)
    man(P(look=(0, .8), brow=.9, mo=.3) if t < b else panic(t), 0, 0, .1 * ease(f * 4))
    ropes(zc, [5, 5, t - b, 5, 5], t, .02 * ease(t / b) if t < b else 0)
    sparks((0, -.02, z + CH + .68 + 1.35), t - b, 3.4)
    k = ease((t - b - .10) / .45)
    cam(lerp((.5, -2.6, z + CH + 1.75), (1.9, -4.6, zc - .2), k), lerp((0, 0, z + CH + 1.4), (.75, 0, zc - .15), k), 40, .012 * (t > b), t)


def shot_i2(t, d):
    """Brake jaws under the lift bite the rail."""
    j = w("i", 13) - (SHOTS_AT["i2"] - START["i"]) - .02
    v = 5.0
    if t < j:
        z = 15 - v * t
    else:
        u = min(t - j, .55)
        z = 15 - v * j - (v * u - v / 1.1 * u * u)
    car(z, 0)
    a = ease((t - j + .10) / .12)
    jaws(a, pop((t - j - .02) / .25))
    man(panic(t), 0, 0, .1)
    ropes(z, [t + 1] * 5, t)
    k = ease(t / .5)
    e = ease((t - j) / .8)
    cam((RX + lerp(.5, .06, k), lerp(-3.2, lerp(-1.95, -2.2, e), k), z - .12), (RX + .0, 0, z - .22), 40, .007 + .012 * (0 < t - j < .55), t)
    for i in range(2):
        s = -1 if i else 1
        p = pop((t - .55 - .1 * i) / .3) * (1 if t < j + 1.2 else 1)
        push = .05 * math.sin(t * 11) if t < j else -.03
        put(O[f"ay{i}"], (RX + s * (.165 + push * .5), -1.0, z - .20), Euler((0, -s * math.pi / 2, 0)).to_quaternion(), (.10 * p, .10 * p, .125 * p))
    sparks((RX, -.06, z - .20), t - j, 2.2, on=0 < t - j < .75, stream=True, up=2.4)


def shot_j(t, d):
    z = 9.0
    s = w("j", 3)
    u = min(t, s)
    zz = z + 1.1 * (1 - out(u / s)) + (-.05 * math.sin((t - s) * 18) * math.exp(-(t - s) * 7) if t > s else 0)
    car(zz)
    jaws(1, 1)
    p = seq(t, (s - .1, panic(t)), (s + .12, P(CROUCH, hip=(0, .05, .68), lean=(.2, 0, 0), brow=.8, mo=.4, look=(0, 0))), (s + .5, RELIEF))
    man(p, 0, -.05, .08 * (1 - ease(t / s)))
    ropes(zz, [t + 3] * 5, t)
    sparks((RX, -.06, zz - .2), t + 1, 2, on=t < s, stream=True, up=2)
    k = ease(t / d)
    cam((lerp(.9, .3, k), lerp(-6.6, -5.0, k), zz + 1.2), (0, 0, zz + 1.02), 40, .012 * (t < s + .1), t)


def shot_k(t, d):
    z = 27 - 5.5 * t
    car(z)
    a0, l0 = w("k", 5), w("k", 7) - .10
    no = P(hr=(.30 + .09 * math.sin(t * 19), -.40, 1.36), hrd=(.25 * math.sin(t * 19), -.1, 1), hrn=(0, -1, 0), sr="point", er=(.9, .3, -.5), hl=(-.30, -.02, .84), sl="fist", el=(-1, .5, 0),
           head=(0, 0, .22 * math.sin(t * 13)), anger=.7, brow=.1, mo=.25, ms=-.2, mw=.05)
    p = seq(t, (a0 - .35, panic(t)), (a0 - .05, no), (l0, no), (l0 + .5, LIE))
    lie = ease((t - l0) / .62)
    man(p, 0, -.05, .1 * (1 - ease((t - a0 + .3) / .3)), 0, lie)
    ropes(z, [t + 2] * 5, t)
    k = ease((t - l0) / .8)
    cam(lerp((.3, -4.0, z + 1.35), (.15, -4.0, z + 2.0), k), lerp((0, 0, z + 1.12), (-.02, 0, z + .55), k), 40, .009, t)


def shot_l(t, d):
    z = 20 - 1.2 * t
    car(z)
    man(P(LIE, blink=blinkt(t, .9, 2.6), look=(-.2, .1), ms=.9, mo=.12), 0, -.12, 0, 0, 1)
    ropes(z, [t + 4] * 5, t)
    k = ease(t / d)
    cam((lerp(.4, -.25, k), lerp(-4.7, -4.3, k), z + lerp(1.75, 1.35, k)), (-.02, 0, z + .30), 40, .005, t)
    j = w("l", 4) - .05
    for i in range(7):
        a = pop((t - j - .055 * abs(i - 3)) / .3)
        x = (i - 3) * .255
        put(O[f"ay{i}"], (x, -.86, z - .52 + .07 * math.sin(t * 8)), (0, 0, 0), (.25 * a, .3 * a, .52 * a))
    g = ease((t - w("l", 9)) / .35)
    put(O["bodyglow"], (0, -.14, z + .012), (0, 0, 0), (g, 1, 1) if g > .01 else 1e-4)


def shot_m(t, d):
    show("btn")
    pr = w("m", 9) + .02
    u = max(0, t - pr - .25)
    z = 3.0 + (2.6 * u * u if u < 1 else 2.6 + 5.2 * (u - 1))
    car(z, 0, None)
    on = t > pr + .03
    O["bred"].hide_render, O["bgrn"].hide_render = on, not on
    put(O["btn_h"], (.42, -.02, 1.42), (0, 0, -.06), 1)
    dep = .035 * max(0, 1 - abs(t - pr - .06) / .12)
    put(O["btn"], (0, -.055 + dep, .045), (0, 0, 0), 1 + .06 * math.sin(max(0, t - pr) * 20) * math.exp(-max(0, t - pr) * 5) + (0 if on else .02 * math.sin(t * 9)))
    put(O["bglow"], None, None, pop((t - pr) / .3) if on else 1e-4)
    side = dict(head=(0, 0, .12), look=(.1, 0))
    idle = talk(t, "m", P(hl=(-.36, -.34, 1.10), hld=(-.3, -.6, .8), hln=(0, -.5, 1), sl="open", el=(-.8, .5, -.2), ms=.9, mw=.062, brow=.6 + .3 * math.sin(t * 5), blink=blinkt(t, 1.1), **side))
    tip = (.60, -.30, 1.45)
    ready = talk(t, "m", P(idle, hr=(tip[0] - .02, tip[1] - .10, tip[2] - .02), hrd=(.25, 1, .05), hrn=(0, 0, -1), sr="point", er=(.6, .1, -1), look=(.7, 0), head=(0, 0, .38)))
    press = P(ready, hr=(tip[0], tip[1] + .015, tip[2]), mo=.3)
    happy = P(THUMB, hl=(-.40, -.36, 1.20), hld=(.3, -.9, .25), hln=(1, .3, 0), sl="thumb", el=(-.7, .6, -.4), hr=(.36, -.05, .82), hrd=None, hrn=None, sr="relaxed", er=(.5, .6, 0),
              head=(0, .06 * math.sin(t * 8), .06), blink=blinkt(t, pr + .9))
    p = seq(t, (w("m", 6) - .15, idle), (w("m", 7) + .1, ready), (pr - .08, ready), (pr + .02, press), (pr + .16, press), (pr + .5, happy))
    man(p, -.32, -.02, 0, .10)
    ropes(z, [None] * 5, t)
    k = ease((t - w("m", 6)) / .7)
    e = ease((t - pr - .2) / .6)
    cam(lerp(lerp((-.1, -3.6, z + 1.35), (.22, -2.95, z + 1.45), k), (.05, -3.5, z + 1.35), e), lerp(lerp((0, 0, z + 1.22), (.16, 0, z + 1.30), k), (0, 0, z + 1.18), e), 40)


def shot_cover(t, d):
    """Still for the thumbnail."""
    z = 18
    car(z, .07)
    man(P(panic(.33), mo=1.0), 0, -.15, .16)
    ropes(z, [.35] * 5, .35)
    sparks((0, -.3, z + CH + 1.75), .13, 4)
    cam((1.0, -5.3, z + .55), (0, 0, z + 1.62), 38)


SHOTS_AT = {n: a for n, a, _ in SHOTS}


def events():
    """(time, sound, loudness) for the sound mix."""
    A, e = SHOTS_AT, []
    a, b, g2, i2 = START["a"], START["b"], A["g2"], A["i2"]
    snap = a + w("a", 4) + .10
    e += [(a + .10, "whoosh", .7), (snap, "snap", 1), (snap + .06, "snap", .7), (b, "wind", .5, START["d"] - .9 - b), (b + w("b", 6) - .02, "boing", .7)]
    e += [(START["c"], "whoosh", .5), (START["c"] + .12, "pop", .7), (START["d"], "wind", .55, START["f"] + F_HIT - START["d"]), (START["d"] + .25, "pop", .6), (START["d"] + w("d", 9), "ding", .5)]
    e += [(START["e"] + .15, "pop", .6), (START["e"] + w("e", 2) - .1, "boing", .6), (START["e"] + w("e", 4), "pop", .6), (START["e"] + w("e", 5) - .05, "ding", .4)]
    e += [(START["f"] + F_HIT, "crash", 1), (A["f2"] + .02, "pop", .6), (A["f2"] + .1, "birds", .35)]
    e += [(g2 - .05, "whoosh", .7)] + [(START["g"] + w("g", 6) + i * .22, "pop", .55) for i in range(5)]
    e += [(START["h"] + x, "snap", .7) for x in (.02, .18, .36, .55)] + [(START["h"] + w("h", 3), "shine", .5)]
    e += [(START["i"] + w("i", 3) + .02, "snap", 1), (START["i"] + w("i", 3) + .1, "whoosh", .7), (i2, "wind", .5, START["i"] + w("i", 13) - i2)]
    e += [(START["i"] + w("i", 13) - .06, "screech", .55), (START["j"], "screech", .35), (START["j"] + w("j", 3), "clunk", .8), (START["j"] + w("j", 3) + .35, "shine", .4)]
    e += [(START["k"], "wind", .4, w("k", 7)), (START["k"] + w("k", 7) + .35, "clunk", .4), (START["l"] + w("l", 4) - .05, "pop", .6), (START["l"] + w("l", 9), "shine", .5)]
    e += [(START["m"], "whoosh", .4), (START["m"] + w("m", 9) + .02, "clunk", .5), (START["m"] + w("m", 9) + .06, "bell", .8), (START["m"] + w("m", 9) + .3, "whoosh", .5)]
    return e


def state(name, t, d):
    reset(t)
    globals()["shot_" + name](t, d)


def COVER(f, font):
    """Thumbnail words (inside the 3:4 crop of the profile grid)."""
    return [("LIFT GIRI TO", 380, "white", font(150)), ("UCHHLOGE?", 545, YEL, font(172))]
