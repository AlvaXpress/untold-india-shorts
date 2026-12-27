"""Everest reel for @alvax.in: a snowy peak, a bedroom with a full almirah and a shop with the real product photos."""
import json
import math
import runpy
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler, Quaternion, Vector
from toon import *
from didi import Didi, paint

HERE = Path(__file__).parent
FONT = str(Path(__file__).parents[3] / "tools/cartoon_reel/fonts/LilitaOne-Regular.ttf")
LINES = runpy.run_path(str(HERE / "story.py"))["LINES"]
WORDS = json.loads((HERE / "voice/words.json").read_text())
FPS, GAP = 30, .12
START, t0 = {}, .0
for k, *_ in LINES:
    START[k] = t0
    t0 += WORDS[k][-1][2] + GAP + {"c": .15, "f": .25, "i": .35}.get(k, 0)
TOTAL = t0 + 1.1


def w(line, i, end=False):
    return WORDS[line][i][2 if end else 1]


SHOTS = [(k, round(START[k] * FPS) / FPS, round(e * FPS) / FPS) for (k, *_), e in zip(LINES, [START[k] for k, *_ in LINES[1:]] + [TOTAL])]
O, GROUPS = {}, {}
YEL, RED, GRN = "#FFD21F", "#F0312B", "#2BFF55"
# cloth colours seen in the product's own photos
COL = ["#7E1238", "#C2551C", "#0E6E9E", "#5FBF1A", "#D3145C", "#0F6B3F", "#6A1470", "#E58A4E", "#1C3F8F", "#0FA06E"]
SET = {"mtn": (0, 0, 0), "room": (300, 0, 0), "shop": (600, 0, 0)}
RM, SH = np.array(SET["room"], float), np.array(SET["shop"], float)


def group(name, f):
    """Everything f() creates belongs to one set and is hidden in the others."""
    old = set(bpy.data.objects)
    f()
    GROUPS[name] = [o for o in bpy.data.objects if o not in old and o.type != "EMPTY"]


def show(name):
    for g, objs in GROUPS.items():
        for o in objs:
            o.hide_render = g != name


# ------------------------------------------------------------------ mountain
PEAK, BASE = 60.0, 78.0
_r = np.random.default_rng(12)
_W = [(_r.uniform(-1, 1, 2) * f, _r.uniform(0, 6.28), 1 / f ** 1.05) for f in np.repeat([.10, .17, .3, .5, .9, 1.6], 5)]


def rough(x, y):
    s = 0
    for (a, b), p, g in _W:
        s = s + g * (1 - 2 * np.abs(np.sin(a * x + b * y + p)))
    return s


def ground(x, y):
    """Height of the mountain at x, y (flat ledge at the very top)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    q = np.clip(r * (1 + .16 * np.cos(3 * a - 1.4) + .05 * np.cos(7 * a)) / BASE, 0, 1.3)
    h = PEAK * (1 - np.clip(q, 0, 1) ** .93) - np.clip(q - 1, 0, 1) * 8
    f = np.clip((r - 1.0) / 9, 0, 1)
    h = h + rough(x, y) * .23 * f * (1 - .6 * np.clip(q, 0, 1))
    k = np.clip((r - 1.7) / 5, 0, 1) ** .8
    return h * k + (PEAK - .62) * (1 - k)


def mountain():
    n, m = 300, 420
    r = np.r_[0, np.geomspace(.25, 135, n - 1)]
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    R, A = np.meshgrid(r, a, indexing="ij")
    x, y = R * np.cos(A), R * np.sin(A)
    v = np.stack([x, y, ground(x, y)], 2).reshape(-1, 3)
    f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]
    mt = bpy.data.materials.new("snowrock")
    mt.use_nodes = True
    nt = mt.node_tree
    N, L = nt.nodes.new, nt.links.new
    b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = .75
    geo, sep, nz, add_, ramp = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    tc = N("ShaderNodeTexCoord")
    L(tc.outputs["Object"], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = .45, 9
    L(geo.outputs["Normal"], sep.inputs[0])
    add_.operation = "MULTIPLY_ADD"
    L(nz.outputs[0], add_.inputs[0])
    add_.inputs[1].default_value = .75
    L(sep.outputs[2], add_.inputs[2])
    L(add_.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .93, srgb("#5B6272")
    e[1].position, e[1].color = 1.0, srgb("#F2F6FC")
    L(ramp.outputs[0], b.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .5, .5
    L(nz.outputs[0], bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    add("mount", mesh("mount", v, f), mt)
    rg = np.random.default_rng(5)
    for i in range(16):                                                    # clouds round the foot
        a, d = rg.uniform(3.5, 5.9), rg.uniform(82, 105)
        for q in range(5):
            ball("cloud", (rg.uniform(4, 7), 4, rg.uniform(2.2, 3.4)), (d * math.cos(a) + q * 4.5 - 9, d * math.sin(a) + 24, -3 + rg.uniform(-1, 1.5)), mat("cloudm", "#FFFFFF", 1, emit=.25))
    far = mat("farm", "#B9CBE2", .9, vary=(.08, "#EAF2FB", .9))
    for i in range(14):
        x, h = -190 + i * 29 + rg.uniform(-8, 8), rg.uniform(20, 40)
        cyl("far", 34, h, (x, 150 + rg.uniform(0, 40), h / 2 - 6), far, seg=9, r2=1)
    pole = mat("polem", "#8A5A2B", .5)
    cyl("pole", .03, 2.4, (.95, .35, PEAK + .3), pole)
    O["flag"] = add("flag", mesh("flag", *flag_v(0)), mat("flagm", "#FF7A1A", .6, emit=.15))
    O["flag"].location = (.98, .35, PEAK + 1.42)


def flag_v(t):
    n, k = 16, 5
    v = [(.75 * i / 15, .09 * math.sin(i * .55 - t * 11) * i / 15, -.42 * j / 4) for i in range(n) for j in range(k)]
    return v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]


def ribbon(name, P0, wid, seg, thick=.012, group_=None):
    """Chain of sarees along P0 (n,3) with side vectors; every `seg` rows a new colour, gold at each joint and along both edges."""
    n = len(P0)
    k = 9
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    o = add(name, mesh(name, np.zeros((n * k, 3)) + np.arange(n * k)[:, None] * 1e-5, f), mat("zari", "#E8B23A"))
    for c in COL:
        o.data.materials.append(mat("rib" + c, c, .6, sheen=.4, bump=(14, .15, .01)))
    idx = [0 if (q % (k - 1) in (0, k - 2) or (q // (k - 1)) % seg < max(1, seg // 12)) else 1 + (q // (k - 1) // seg) % len(COL) for q in range(len(f))]
    o.data.polygons.foreach_set("material_index", idx)
    s = o.modifiers.new("t", "SOLIDIFY")
    s.thickness = thick
    O[name] = o


def lay(name, P0, side, wid, up=None, fold=.0, t=0.):
    """Place a ribbon: P0 (n,3), side (n,3) unit vectors, up = normals for the ripples."""
    n, k = len(P0), 9
    q = np.linspace(-.5, .5, k)
    v = P0[:, None] + side[:, None] * q[None, :, None] * wid
    if up is not None:
        s = np.arange(n)[:, None]
        v = v + up[:, None] * (fold * np.sin(q[None] * 14 + s * .13 - t * 5))[..., None]
    O[name].data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    O[name].data.update()


NB = 640


def climb_path():
    """Winding way on the front face, from the foot (0) to the peak (1)."""
    s = np.linspace(0, 1, 1600)
    y = -lerp(60, .9, s ** .9)
    x = 15 * np.sin(s * 11.5) * (1 - s) ** .75
    z = ground(x, y)
    for _ in range(60):                                                    # cloth does not follow every little rock
        z[1:-1] = np.maximum(z[1:-1], (z[:-2] + z[2:]) / 2)
    p = np.stack([x, y, z + .55 + .2 * (1 - s)], 1)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    u = np.linspace(0, d[-1], NB)
    return np.stack([np.interp(u, d, p[:, i]) for i in range(3)], 1)


CLIMB = climb_path()
_t = np.gradient(CLIMB, axis=0)
_t /= np.linalg.norm(_t, axis=1)[:, None]
CSIDE = np.cross(_t, [0, -.75, .66])
CSIDE /= np.linalg.norm(CSIDE, axis=1)[:, None]
CUP = np.cross(CSIDE, _t)


def climb(a, b, t=0., wid=3.4):
    """Show the chain between a and b (0 foot, 1 peak)."""
    i = np.clip(np.arange(NB), a * (NB - 1), b * (NB - 1))
    g = lambda M: np.stack([np.interp(i, np.arange(NB), M[:, c]) for c in range(3)], 1)
    p, s, u = g(CLIMB), g(CSIDE), g(CUP)
    lay("climb", p, s, wid, u, .10, t)
    return p[-1]


# ------------------------------------------------------------------ bedroom
def folded(name, c, size, parent=None, anim=False):
    """A folded saree: soft block with a zari band."""
    x, y, z = size
    o = box(name, size, (0, 0, 0), mat("rib" + c, c, .6, sheen=.4, bump=(14, .15, .01)), parent, z * .42, anim)
    g = mat("zari", "#E8B23A")
    box("band", (x * .16, y * 1.012, z * 1.03), (x * .30, 0, 0), g, o, z * .40)
    box("band", (x * .035, y * 1.010, z * 1.025), (x * .16, 0, 0), g, o, z * .40)
    return o


FALL = []


def room():
    e = O["room"] = empty("roomset", None, False)
    e.location = RM
    wood = mat("woodf", "#B9793F", .45, coat=.3, bump=(10, .15, .004, (.6, 8, 1)), vary=(5, "#95592A", .7, (.5, 7, 1)))
    box("floor", (9, 7, .1), (0, .5, -.05), wood, e, 0)
    wall = mat("wallr", "#F3B9A6", .9, bump=(30, .08, .004))
    box("wall", (9, .1, 5), (0, 2.0, 2.5), wall, e, 0)
    box("skirt_", (9, .06, .16), (0, 1.94, .08), mat("trimw", "#FFF6EA", .5), e, .01)
    for i in range(9):
        for j in range(5):                                                 # small painted flowers
            ball("motif", (.045, .008, .045), (-4 + i + .5 * (j % 2), 1.945, .55 + j * .85), mat("motifm", "#FFE3CF", .8), e)
    cyl("rug", 1.55, .03, (0, -.1, .015), mat("rugm", "#2C7F86", .95, bump=(60, .6, .01)), e, 64)
    cyl("rug2", 1.25, .034, (0, -.1, .017), mat("rugm2", "#F6E3BE", .95, bump=(60, .6, .01)), e, 64)
    # almirah
    A = O["alm"] = empty("alm", e)
    lam = mat("almw", "#8C4A22", .38, coat=.4, bump=(10, .1, .003, (6, 6, 1)), vary=(7, "#6B3416", .7, (6, 6, .5)))
    ins = mat("almi", "#D9A56C", .6)
    aw, ah, ad = 1.9, 2.5, .75
    box("aback", (aw, .05, ah), (0, ad / 2, ah / 2), ins, A, .005)
    for s in (-1, 1):
        box("aside", (.07, ad, ah), (s * aw / 2, 0, ah / 2), lam, A, .012)
    for z in (.06, .68, 1.28, 1.88, ah):
        box("ashelf", (aw, ad, .06), (0, 0, z), lam if z in (.06, ah) else ins, A, .008)
    rg = np.random.default_rng(2)
    for r_, z in enumerate((.09, .71, 1.31, 1.91)):
        for c_ in range(3):
            zz = z
            for h in range(4 if r_ != 3 else 3):
                th = rg.uniform(.115, .14)
                o = folded("stack", COL[(r_ * 5 + c_ * 3 + h) % 10], (.50, .50, th), A)
                put(o, (-.58 + c_ * .58 + rg.normal() * .012, -.02 + rg.normal() * .02, zz + th / 2), (0, 0, rg.normal() * .05))
                zz += th * .97
    for s in (-1, 1):
        d = O[f"door{s}"] = empty("door", A)
        d.location = (s * aw / 2, -ad / 2 - .02, 0)
        box("doorp", (aw / 2 - .01, .05, ah - .06), (-s * (aw / 4), 0, ah / 2), lam, d, .012)
        for zc, hh in ((.70, 1.0), (1.82, 1.0)):
            box("doorq", (aw / 2 - .24, .02, hh), (-s * (aw / 4), -.028, zc), mat("almq", "#A65E30", .4, coat=.4), d, .02)
        cyl("knob", .028, .07, (-s * (aw / 2 - .10), -.05, 1.25), mat("gold", "#E2B14A"), d, axis="y")
    # day counter on the wall
    B = O["cal"] = empty("cal", e)
    box("calb", (1.50, .05, .95), (0, 0, 0), mat("calw", "#FFFDF6", .6), B, .04)
    box("calr", (1.50, .06, .26), (0, -.004, .36), mat("calrm", "#E2263B", .5), B, .04)
    h, _ = text("calt", "DIN", FONT, .20, mat("twhite", "#FFFFFF", .4, emit=.5), B, .004, .001)
    put(h, (0, -.045, .355))
    O["day_h"], O["day"] = text("day", "1", FONT, .52, mat("inkm", "#23262E", .5), B, .004, .001)
    put(O["day_h"], (0, -.035, -.11))
    # sarees that tumble out
    for i in range(34):
        o = folded("fall", COL[i % 10], (.46, .42, .12), None, True)
        O[f"fall{i}"] = o
    L = bpy.data.lights.new("roomlight", "AREA")
    L.energy, L.size, L.color = 190, 4, (1, .94, .85)
    o = add("roomlight", L, None, e)
    o.location = (0, -4.5, 4.5)
    o.rotation_quaternion = Euler((.75, 0, 0)).to_quaternion()


# ------------------------------------------------------------------ shop with the real photos
def photo(name, i, parent):
    """The shop's own photo, untouched, as a glowing print in a white frame (1 x 1)."""
    m = bpy.data.materials.new(f"ph{i}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    im, em, out_, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeTexCoord")
    im.image = bpy.data.images.load(str(HERE / f"photos/{i:02d}.jpg"), check_existing=True)
    im.interpolation = "Cubic"
    if not im.image.get("undone"):                                         # undo Blender's film look, so the print keeps the shop photo's own colours
        px = np.empty(len(im.image.pixels), np.float32)
        im.image.pixels.foreach_get(px)
        c = px.reshape(-1, 4)[:, :3]
        c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        lo = c.min(1, keepdims=True)
        c = np.clip(c + np.where(lo >= .04, .04, np.sqrt(lo / 6.25) - lo), 0, 1)
        px.reshape(-1, 4)[:, :3] = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
        im.image.pixels.foreach_set(px)
        im.image["undone"] = True
    nt.links.new(uv.outputs["UV"], im.inputs[0])
    nt.links.new(im.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out_.inputs[0])
    e = empty(name, parent)
    me = mesh(name, [(-.5, -.021, -.5), (.5, -.021, -.5), (.5, -.021, .5), (-.5, -.021, .5)], [(0, 1, 2, 3)])
    u = me.uv_layers.new()
    for q, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[q].uv = c
    add(name + "p", me, m, e)
    box(name + "f", (1.05, .04, 1.05), (0, 0, 0), mat("framew", "#FFFFFF", .5), e, .018)
    return e


def shop():
    e = O["shop"] = empty("shopset", None, False)
    e.location = SH
    box("sfloor", (16, 14, .1), (0, 2, -.05), mat("sfl", "#E9D2B0", .35, coat=.4), e, 0)
    box("swall", (16, .1, 9), (0, 2.3, 4.5), mat("swl", "#136F63", .85), e, 0)
    g = mat("gold", "#E2B14A")
    for x in np.arange(-6, 6.1, 1.5):
        box("panel", (.03, .03, 9), (x, 2.23, 4.5), g, e, .005)
    for i in range(30):
        O[f"pw{i}"] = photo(f"pw{i}", i, None)
    for i, n in enumerate(HERO):
        O[f"ph{i}"] = photo(f"hero{i}", n, None)
    ribbon("hang", np.zeros((60, 3)), .9, 60, .008)
    b = O["btn_h"] = empty("btn_h")
    dark, steel = mat("dark", "#22252B", .4), mat("plate", "#F7F1E4", .4)
    box("plate", (.86, .05, .56), (0, .03, 0), steel, b, .03)
    box("plate2", (.80, .02, .50), (0, 0, 0), dark, b, .025)
    box("arm", (.08, .08, 2), (0, .10, -1.0), g, b, .01)
    O["bglow"] = box("bglow", (.70, .02, .33), (0, -.012, .05), mat("glow", GRN, .5, emit=3.5), b, .06, True)
    k = O["btn"] = empty("btn", b)
    O["bred"] = box("bred", (.62, .09, .25), (0, 0, 0), mat("bred", "#E81F3A", .3, coat=.6), k, .045)
    O["bgrn"] = box("bgrn", (.62, .09, .25), (0, 0, 0), mat("bgrn", "#18B43C", .3, coat=.6, emit=.3), k, .045)
    wt = mat("twhite", "#FFFFFF", .4, emit=.5)
    h, _ = text("ft", "FOLLOW", FONT, .165, wt, k, .008, .002)
    put(h, (0, -.050, 0))
    h, _ = text("fh", "@alvax.in", FONT, .115, wt, b, .004, .001)
    put(h, (0, -.018, -.170))
    # comment bubble
    c = O["bub"] = empty("bub")
    box("bubb", (1.0, .10, .62), (0, 0, 0), mat("bubm", "#FFFFFF", .4, emit=.2), c, .13)
    o = add("tail", mesh("tail", [(-.30, -.05, -.25), (-.08, -.05, -.25), (-.38, -.05, -.48), (-.30, .05, -.25), (-.08, .05, -.25), (-.38, .05, -.48)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]), mat("bubm", "#FFFFFF"), c, smooth=False)
    O["bn_h"], O["bn"] = text("bn", "10?", FONT, .40, mat("bnm", "#D3145C", .4, emit=.2), c, .015, .004)
    put(O["bn_h"], (0, -.07, 0))
    L = bpy.data.lights.new("shoplight", "AREA")
    L.energy, L.size, L.color = 230, 5, (1, .95, .87)
    o = add("shoplight", L, None, e)
    o.location = (0, -5, 5.5)
    o.rotation_quaternion = Euler((.75, 0, 0)).to_quaternion()


HERO = [2, 13, 11, 27, 6]


def props():
    y, wt = mat("tyel", YEL, .4, emit=.45), mat("twhite", "#FFFFFF", .4, emit=.5)
    ay = mat("ayel", YEL, .35, emit=.35, coat=.3)
    O["big_h"], O["big"] = text("big", "0", FONT, 1, wt, None, .09, .02)
    O["sub_h"], O["sub"] = text("sub", "sarees", FONT, 1, y, None, .07, .015)
    for n, b in (("big", "0"), ("sub", "sarees")):                          # dark outline behind the numbers
        c = O[n].data.copy()
        c.offset, c.extrude, c.bevel_depth = .045, .02, .02
        c.materials.clear()
        c.materials.append(mat("outl", "#15181F", .8))
        o = O[n + "o"] = add(n + "o", c, None, O[n + "_h"])
        o.rotation_quaternion = Euler((math.pi / 2, 0, 0)).to_quaternion()
        o.location = (0, .11, 0)
    O["q_h"], O["q"] = text("q", "?", FONT, 1, y, None, .1, .03)
    for i in range(3):
        O[f"ay{i}"] = arrow("ay", ay)
    O["bar"] = box("bar", (1, 1, 1), (0, 0, 0), ay, None, 0, True)
    a = np.arange(10) * np.pi / 5 + np.pi / 2
    rr = np.where(np.arange(10) % 2, .45, 1.0)
    v = [(x * q, d, z * q) for d in (-.18, .18) for x, z, q in zip(np.cos(a), np.sin(a), rr)]
    f = [tuple(range(10))[::-1], tuple(range(10, 20))] + [(i, (i + 1) % 10, (i + 1) % 10 + 10, i + 10) for i in range(10)]
    for i in range(10):
        O[f"star{i}"] = bevel(add("star", mesh("star", v, f), ay, None, True, smooth=False), .06, 2)


def world():
    s = bpy.context.scene
    wd = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky")
    s.world = wd
    wd.use_nodes = True
    nt = wd.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, sep, ramp, bg, o = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld")
    L(tc.outputs["Generated"], sep.inputs[0])
    L(sep.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, srgb("#CFE9F7")
    e[1].position, e[1].color = .55, srgb("#2477D2")
    L(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = .80
    L(bg.outputs[0], o.inputs[0])
    S = O["sun"] = bpy.data.lights.new("sun", "SUN")
    S.energy, S.angle, S.color = 3.0, .06, (1, .95, .86)
    add("sun", S).rotation_quaternion = Euler((.85, 0, -.75)).to_quaternion()
    c = O["cam"] = add("cam", bpy.data.cameras.new("cam"), anim=True)
    s.camera = c
    c.data.clip_start, c.data.clip_end = .05, 900


def build():
    fresh()
    O["girl"] = Didi()
    world()

    def m():
        mountain()
        ribbon("climb", CLIMB, 3.4, 20, .10)
        ribbon("near", np.zeros((160, 3)), .5, 34, .008)
    group("mtn", m)
    group("room", room)
    group("shop", shop)
    props()


# ------------------------------------------------------------------ acting
S_ = .95
HAPPY = P(ms=.9, mw=.055, brow=.5, mo=.15)


def girl(p, at, yaw=0., k=1.):
    g = O["girl"]
    g.pose(p)
    put(g.root, at, (0, 0, yaw), S_ * k)


def cam(loc, at, lens=40, shake=0., t=0.):
    n = np.array([math.sin(t * 71) + math.sin(t * 113 + 1), 0, math.sin(t * 83 + 2) + math.sin(t * 127)]) * shake
    aim(O["cam"], np.asarray(loc, float) + n, np.asarray(at, float) + n * .6)
    O["cam"].data.lens = lens


def say(o, s):
    if O[o].data.body != s:
        O[o].data.body = s
        if o + "o" in O:
            O[o + "o"].data.body = s


def blinkt(t, *at):
    return max([max(0, 1 - abs(t - a) / .09) for a in at] + [0])


def talk(t, line, p):
    on = any(a - .02 < t < b for _, a, b in WORDS[line])
    return P(p, mo=(.20 + .28 * abs(math.sin(t * 13)) + .12 * math.sin(t * 29)) if on else .12)


FAR = (0, -400, -200)
HIDE = ["big_h", "sub_h", "q_h", "bar"] + [f"ay{i}" for i in range(3)] + [f"star{i}" for i in range(10)] + [f"fall{i}" for i in range(34)] + ["btn_h", "bub"] \
    + [f"pw{i}" for i in range(30)] + [f"ph{i}" for i in range(len(HERO))]
WHERE = dict(a="mtn", b="mtn", c="mtn", d="shop", e="mtn", f="mtn", g="room", h="room", i="room", j="shop", k="shop", l="shop", m="shop", n="shop", cover="mtn")


def reset(name, t):
    for n in HIDE:
        put(O[n], FAR, None, 1e-4)
    show(WHERE[name])
    if WHERE[name] == "mtn":
        O["flag"].data.vertices.foreach_set("co", np.array(flag_v(t)[0], np.float32).ravel())
        O["flag"].data.update()
        near(-1, t)
        climb(0, 0, 0, 1e-3)
    if WHERE[name] == "shop":
        lay("hang", np.tile(np.array(FAR, float), (60, 1)), np.tile([1., 0, 0], (60, 1)), 1e-3)
    O["bred"].hide_render = O["bred"].hide_render or False
    paint(O["girl"].cloth, "#8C1238")


# ------------------------------------------------------------------ shots
def near(q, t, hand=(0, -.42, PEAK + .9)):
    """Chain of sarees thrown from her hands, over the edge and down the slope; q = how far it has run (0..1)."""
    n = 160
    if q < 0:
        lay("near", np.tile(np.array(FAR, float), (n, 1)), np.tile([1., 0, 0], (n, 1)), 1e-3)
        return
    s = np.linspace(0, 1, n) * q
    h = np.array(hand)
    y = h[1] - 13 * s ** .85
    x = h[0] + 1.1 * np.sin(s * 7) * np.clip(s * 3, 0, 1)
    air = h[2] + .30 * np.sin(np.clip(s / .10, 0, 1) * math.pi) * (1 - q) - 60 * s ** 2 * .9
    z = np.maximum(air, ground(x, y) + .22)
    p = np.stack([x, y, z], 1)
    d = np.gradient(p, axis=0) + 1e-9
    d /= np.linalg.norm(d, axis=1)[:, None]
    sd = np.cross(d, [0, -.6, .8])
    sd /= np.linalg.norm(sd, axis=1)[:, None]
    wid = np.interp(np.linspace(0, 1, n), [0, .06, 1], [.10, .62, .8])
    O["near"].modifiers["t"].thickness = .012
    q_ = np.linspace(-.5, .5, 9)
    up = np.cross(sd, d)
    v = p[:, None] + sd[:, None] * (q_[None, :] * wid[:, None])[..., None] + up[:, None] * (.045 * np.sin(q_[None] * 14 + np.arange(n)[:, None] * .2 - t * 9))[..., None]
    O["near"].data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    O["near"].data.update()


Z0 = PEAK - .56                                       # where her feet stand
WIND = lambda t: P(HAPPY, blink=blinkt(t, .9))


def shot_a(t, d):
    th = .30                                          # the throw
    back = P(WIND(t), hip=(0, .03, .74), lean=(-.12, 0, 0), hl=(-.24, -.30, 1.12), hr=(.24, -.30, 1.12), hld=(.2, -1, .3), hrd=(-.2, -1, .3), sl="fist", sr="fist", el=(-.8, .4, -.3), er=(.8, .4, -.3), mo=.5, brow=.9)
    fwd = P(back, hip=(0, -.05, .76), lean=(.30, 0, 0), head=(-.15, 0, 0), hl=(-.18, -.50, 1.02), hr=(.18, -.50, 1.02), hld=(.1, -1, .2), hrd=(-.1, -1, .2), sl="open", sr="open", mo=.8, ms=1)
    hold = P(fwd, lean=(.12, 0, 0), hip=(0, 0, .80), hl=(-.10, -.40, .95), hr=(.10, -.40, .95), sl="fist", sr="fist", look=(0, -.5))
    p = seq(t, (0, back), (th, fwd), (th + .35, fwd), (th + .75, hold))
    girl(p, (0, 0, Z0))
    hz = lerp(1.14, .98, ease(t / th))
    near(max(.02, ease((t - th * .4) / 1.7)), t, (0, lerp(-.36, -.47, ease(t / th)), Z0 + float(hz) * S_))
    k = ease(t / d)
    cam(lerp((1.1, -3.1, PEAK + .75), (3.6, -10.5, PEAK + 1.6), k), lerp((0, 0, PEAK + .60), (0, -2.2, PEAK - 1.9), k), 36)


def hud(o, y, k, D=40.0):
    """Hold a number at a fixed place in the picture (y: -18 bottom .. 18 top)."""
    c, a = np.array(O["cam"].location), O["cam"].rotation_quaternion
    f, up = np.array(a @ Vector((0, 0, -1))), np.array(a @ Vector((0, 1, 0)))
    put(O[o], c + f * D + up * y, a @ Euler((-math.pi / 2, 0, 0)).to_quaternion(), k)


def tiny(t, k=5.0, p=None):
    """In far shots she is drawn bigger so you can still see her."""
    q = p or P(HAPPY, hl=(-.42, -.1, 1.45 + .1 * math.sin(t * 12)), hr=(.42, -.1, 1.45 - .1 * math.sin(t * 12)), sl="open", sr="open", el=(-.8, .3, 0), er=(.8, .3, 0), hld=(-.1, 0, 1), hrd=(.1, 0, 1), hln=(0, -1, 0), hrn=(0, -1, 0), mo=.6)
    girl(q, (0, 0, Z0), 0, k)


def shot_b(t, d):
    """Pull back: the chain runs all the way down the mountain."""
    tiny(t, lerp(1, 4.5, ease(t / .8)))
    climb(1 - ease(t / (d * .85)), 1, t)
    k = ease(t / (d * .75))
    cam(lerp((5, -20, PEAK + 5), (14, -178, 40), k), lerp((0, -2, PEAK - 2), (0, 0, 27), k), 40)


def shot_c(t, d):
    k = ease(t / d)
    sh = ease((t - .12) / .3)
    p = talk(t, "c", mix(HAPPY, P(HAPPY, hl=(-.42, -.24, 1.16), hr=(.42, -.24, 1.16), hld=(-.7, -.5, .35), hrd=(.7, -.5, .35), hln=(0, -.2, 1), hrn=(0, -.2, 1), sl="open", sr="open", el=(-.6, .6, -.6), er=(.6, .6, -.6),
                                   brow=1.1, look=(.3, .6), head=(-.05, .12, .1)), sh))
    girl(p, (0, 0, Z0), .05)
    cam(lerp((.5, -3.6, PEAK + .75), (.15, -3.1, PEAK + .75), k), (0, 0, PEAK + .72), 40)
    put(O["q_h"], (-.62, -.1, PEAK + 1.55), (0, .15 * math.sin(t * 6), .1), .75 * pop((t - .10) / .3))


def shot_d(t, d):
    """One saree at true scale beside her: 5.5 m tall."""
    L = 5.5
    f = out((t - .10) / .8)
    n = 60
    s = np.linspace(0, 1, n)
    x0 = .55
    z = L + .1 - s * L * f
    x = np.full(n, x0) + .03 * np.sin(s * 9 + t * 2) * s
    y = 1.35 + .10 * np.sin(s * 7 - t * 3) * s
    P0 = np.stack([x, y, z], 1) + SH
    lay("hang", P0, np.tile([1., 0, 0], (n, 1)), 1.1, np.tile([0, -1., 0], (n, 1)), .05, t * .3)
    e = ease((t - .15) / .9)
    look = P(HAPPY, look=(.5, .9), head=(-.32, 0, .22), brow=1, mo=.5, hr=(.44, -.12, 1.50), hrd=(.25, 0, 1), hrn=(0, -1, 0), sr="point", er=(.8, .3, -.3))
    girl(seq(t, (0, talk(t, "d", HAPPY)), (.5, look)), SH + (-.80, .6, 0), .15)
    cam(SH + lerp((-.2, -4.4, 1.5), (.1, -9.6, 2.6), e), SH + lerp((-.2, .5, 1.3), (0, 1, 2.25), e), 40)
    a = ease((t - w("d", 4) + .15) / .35)
    X = SH + (-.35, 1.0, 0)
    put(O["bar"], X + (0, 0, L / 2 + .1), None, (.06, .05, (L - .6) * a))
    put(O["ay0"], X + (0, 0, .1 + L / 2 + (L / 2 - .25) * a), None, .55 * a)
    put(O["ay1"], X + (0, 0, .1 + L / 2 - (L / 2 - .25) * a), (math.pi, 0, 0), .55 * a)
    say("big", "5.5 m")
    put(O["big_h"], SH + (-1.28, .7, 3.55), (0, 0, .05), .78 * pop((t - w("d", 4)) / .3))


def shot_e(t, d):
    """Up the whole height of Everest."""
    tiny(t, 4.5)
    k = ease(t / d)
    cam(lerp((-22, -165, 12), (-6, -182, 44), k), lerp((3, 0, 16), (2, 0, 34), k), 40)
    a = ease((t - .2) / (w("e", 7) - .2))
    X = np.array((-19.0, -72, 0))
    H = 66.0
    put(O["bar"], X + (0, 0, 2 + (H - 5) * a / 2), None, (1.1, .6, max((H - 5) * a, .01)))
    put(O["ay0"], X + (0, 0, 2 + (H - 5) * a), None, 7)
    v = int(8849 * a)
    say("big", f"{v:,} m")
    hit = 1 + .18 * max(0, 1 - abs(t - w("e", 7) - .05) / .15)
    hud("big_h", 13.2, 4.7 * pop((t - .1) / .3) * hit)


def shot_f(t, d):
    """The chain climbs to the top and is counted."""
    e = w("f", 6) + .10
    u = min(t / e, 1)
    q = u ** 1.25
    tip = climb(0, q, t)
    tiny(t, 4.5, None if u >= 1 else P(HAPPY, look=(0, -.8), head=(.25, 0, 0), brow=.8))
    k = ease((t - e + .45) / .6)
    follow = np.array([tip[0] * .5, tip[1] - 62, tip[2] + 14])
    cam(lerp(follow, (8, -180, 42), k), lerp(np.array([tip[0] * .55, tip[1], tip[2] + 1.5]), np.array([0, 0, 35.]), k), 40, .25 * max(0, 1 - abs(t - e) / .2), t)
    say("big", f"{int(1609 * q):,}")
    hit = 1 + .25 * max(0, 1 - abs(t - e - .02) / .16)
    hud("big_h", 13.6, 6.4 * pop(t / .25) * hit)
    hud("sub_h", 9.5, 2.5 * pop((t - .1) / .25))
    say("sub", "SAREES")
    for i in range(10):
        z = t - e
        if z > 0:
            an, g = i * 2 * math.pi / 10 + .3, out(z / .7)
            put(O[f"star{i}"], (math.cos(an) * 15 * g, -8, PEAK + 4 + math.sin(an) * 11 * g), (0, z * 4 + i, 0), 1.5 * max(0, 1 - z / 1.0) ** .5)


def shot_g(t, d):
    """A new saree every moment, the day counter runs."""
    n = int(t / .27)
    paint(O["girl"].cloth, COL[(n * 3) % 10])
    f = (t % .27) / .27
    e = w("g", 12)
    spin = 2 * math.pi * ease(f * 1.4) if n % 4 == 3 else 0
    styles = [P(HAPPY, hr=(.27, -.05, .92), hrd=(-1, -.2, -.3), sr="fist", er=(1, .5, 0), hl=(-.45, -.2, 1.35), hld=(-.2, 0, 1), hln=(0, -1, 0), sl="open", lean=(0, .08, 0)),
              P(HAPPY, hl=(-.27, -.05, .92), hld=(1, -.2, -.3), sl="fist", el=(-1, .5, 0), hr=(.45, -.2, 1.35), hrd=(.2, 0, 1), hrn=(0, -1, 0), sr="open", lean=(0, -.08, 0)),
              P(HAPPY, hl=(-.42, -.3, 1.05), hr=(.42, -.3, 1.05), hld=(-.8, -.5, .2), hrd=(.8, -.5, .2), hln=(0, -.3, 1), hrn=(0, -.3, 1), sl="open", sr="open")]
    p = mix(styles[(n - 1) % 3], styles[n % 3], ease(f * 1.8))
    girl(talk(t, "g", P(p, brow=.7)), RM + (0, .1, 0), spin, 1 - .035 * math.sin(math.pi * min(f * 2, 1)))
    k = ease(t / d)
    put(O["alm"], (3.0, 1.45, 0))
    put(O["cal"], (.0, 1.80, 2.85), None, 1)
    for s in (-1, 1):
        put(O[f"door{s}"], None, (0, 0, 0))
    say("day", f"{max(1, int(1609 * min(1, t / e) ** 1.6)):,}")
    hit = 1 + .15 * max(0, 1 - abs(t - e) / .15)
    put(O["day_h"], None, None, hit)
    cam(RM + lerp((.5, -4.9, 1.7), (-.3, -4.0, 1.75), k), RM + (0, .3, 1.42), 36)
    say("sub", "4+ SAAL!")
    put(O["sub_h"], RM + (0, .9, 1.98), (0, 0, .0), .30 * pop((t - w("g", 6)) / .3))


ALM = np.array((.42, 1.05, 0))
OPEN = 1.95


def shot_h(t, d):
    """She pulls the almirah open: full to the top."""
    o = w("h", 3) - .05
    a = ease((t - o) / .45)
    put(O["alm"], ALM)
    put(O["cal"], (-3.2, 1.8, 2.6))
    for s in (-1, 1):
        put(O[f"door{s}"], None, (0, 0, s * OPEN * a))
    paint(O["girl"].cloth, COL[2])
    reach = P(HAPPY, hl=(-.24, -.42, 1.18), hr=(.24, -.42, 1.18), hld=(0, -1, .3), hrd=(0, -1, .3), sl="fist", sr="fist", el=(-1, .3, -.5), er=(1, .3, -.5))
    pull = P(reach, hl=(-.50, -.18, 1.22), hr=(.50, -.18, 1.22), hld=(-.6, -.6, .6), hrd=(.6, -.6, .6), sl="open", sr="open", brow=.9)
    think = talk(t, "h", P(brow=.2, anger=-.5, ms=-.3, mw=.045, look=(.3, .5), hr=(.13, -.33, 1.25), hrd=(-.35, .25, 1), hrn=(0, 1, 0), sr="point", er=(.8, .3, -.6), hl=(-.05, -.24, 1.02), hld=(1, 0, .1), hln=(0, -1, 0), sl="fist"))
    turn = ease((t - w("h", 5) + .30) / .45)
    p = seq(t, (0, reach), (o, reach), (o + .35, pull), (w("h", 5) - .1, pull), (w("h", 5) + .35, think))
    girl(p, RM + lerp((.42, -.15, 0), (-.62, -.45, 0), turn), lerp(math.pi, .12, turn))
    k = ease((t - o) / 1.2)
    cam(RM + lerp((1.0, -3.6, 1.8), (.1, -4.7, 1.65), k), RM + lerp((.42, .6, 1.4), (.05, .5, 1.22), k), 36)


_f = np.random.default_rng(21)
FV = _f.uniform(-1, 1, (34, 6))


def shot_i(t, d):
    """Everything falls out while she complains."""
    put(O["alm"], ALM)
    put(O["cal"], (-3.2, 1.8, 2.6))
    for s in (-1, 1):
        put(O[f"door{s}"], None, (0, 0, s * OPEN))
    paint(O["girl"].cloth, COL[2])
    q = t * 8
    cry = talk(t, "i", P(hl=(-.40, -.30, 1.22 + .05 * math.sin(q)), hr=(.40, -.30, 1.22 + .05 * math.sin(q + 1)), hld=(-.5, -.5, .6), hrd=(.5, -.5, .6), hln=(0, -.3, 1), hrn=(0, -.3, 1), sl="open", sr="open", el=(-.8, .5, -.4), er=(.8, .5, -.4),
                         brow=1.1, anger=-1.1, ms=-.9, mw=.055, head=(-.08, .05 * math.sin(t * 7), .14 * math.sin(t * 5)), blink=blinkt(t, .5, 1.6)))
    girl(cry, RM + (-.62, -.45, 0), .12)
    for i in range(34):
        a, b, c, e, g, h = FV[i]
        t1 = t - .05 - i * .055
        z0 = 2.2 - (i % 4) * .5
        if t1 < 0:
            continue
        lx, ly = .42 + .75 * a + .5 * b, -.35 - .75 * abs(c) - .25 * (i % 3)
        if lx < -.05 and ly > -1.25:
            lx = .25 + abs(b) * .7
        lz = .08 + .115 * (i // 9) + .02 * abs(e)
        tf = math.sqrt(max((z0 - lz) / 4.9, .01))
        u = min(t1 / tf, 1)
        bounce = .10 * abs(math.sin((t1 - tf) * 9)) * math.exp(-(t1 - tf) * 6) if t1 > tf else 0
        put(O[f"fall{i}"], RM + (lerp(.42 + .6 * a, lx, u), lerp(.65, ly, u), lerp(z0, lz, u ** 2) + bounce), ((1 - u) * 5 * e + .10 * a, (1 - u) * 4 * g + .1 * b, h * 2.5), 1)
    k = ease(t / d)
    cam(RM + lerp((.1, -4.7, 1.65), (-.15, -4.0, 1.6), k), RM + lerp((.05, .5, 1.22), (-.08, .2, 1.22), k), 36, .010 * (t < 2), t)


def shot_j(t, d):
    """First saree: the real photo."""
    p0 = P(HAPPY, hr=(.46, -.22, 1.42), hrd=(.7, .1, .6), hrn=(0, -1, .1), sr="open", er=(.7, .4, -.4), look=(.6, .4), head=(-.08, 0, .28), brow=.8)
    girl(talk(t, "j", seq(t, (0, HAPPY), (.35, p0))), SH + (-.86, .2, 0), .12)
    a = pop((t - .10) / .40)
    k = ease(t / d)
    put(O["ph0"], SH + (.42, 1.0, 1.95), (0, .02 * math.sin(t * 3), -.10), 1.55 * a)
    put(O["ay0"], SH + (.42, .55, .72 + .07 * math.sin(t * 10)), None, .42 * pop((t - w("j", 3)) / .3))
    cam(SH + lerp((.0, -4.9, 1.7), (.08, -4.2, 1.72), k), SH + (.02, .7, 1.62), 38)


def shot_k(t, d):
    """All 30 photos fly onto the wall, camera close then wide."""
    girl(HAPPY, SH + (0, -30, 0))
    e = w("k", 5) - .15
    cw = .93
    for i in range(30):
        c, r = i % 5, i // 5
        X = SH + ((c - 2) * cw, 1.6, 5.55 - r * cw)
        s0 = .02 + .035 * ((c * 7 + r * 11) % 30)
        a = out((t - s0) / .4)
        put(O[f"pw{i}"], X + (0, -(1 - a) * 3.2, (1 - a) * .8), ((1 - a) * .8, 0, (1 - a) * (1 if c < 2 else -1)), max(.87 * a, 1e-4))
    pan = ease(t / e)
    k = ease((t - e) / .7)
    cam(SH + lerp((lerp(-.95, .95, pan), -1.75, 4.65), (0, -9.0, 2.9), k), SH + lerp((lerp(-.95, .95, pan), 1.6, 4.35), (0, 1.6, 2.55), k), 38)
    say("big", "30")
    put(O["big_h"], SH + (-1.25, 1.2, 6.55), None, 1.25 * pop((t - w("k", 6)) / .3))
    say("sub", "DESIGNS")
    put(O["sub_h"], SH + (.75, 1.2, 6.55), None, .66 * pop((t - w("k", 7)) / .3))


def shot_l(t, d):
    """Big real photos, one by one."""
    girl(HAPPY, SH + (0, -30, 0))
    n = len(HERO)
    b = d / n
    i = min(int(t / b), n - 1)
    f = t - i * b
    for j in range(n):
        if j == i:
            a = out(f / .22)
            put(O[f"ph{j}"], SH + ((1 - a) * 2.6, .5, 2.35), (0, 0, (1 - a) * .9), 1.94 + .05 * f / b)
        elif j == i - 1 and f < .22:
            a = out(f / .22)
            put(O[f"ph{j}"], SH + (-a * 2.8, .62, 2.35), (0, 0, a * .5), 1.99)
    cam(SH + (0, -4.35, 2.05), SH + (0, .5, 2.05), 40)
    say("big", "100% COTTON")
    put(O["big_h"], SH + (0, .35, 3.70), None, .325 * pop((t - .05) / .3))


def shot_m(t, d):
    k = ease(t / d)
    ask = talk(t, "m", P(HAPPY, hr=(.16, -.52, 1.22), hrd=(-.05, -1, .15), hrn=(0, 0, -1), sr="point", er=(.9, .3, -.4), brow=.7 + .3 * math.sin(t * 4), head=(0, .10 * math.sin(t * 3), .05), blink=blinkt(t, 1.0)))
    down = talk(t, "m", P(HAPPY, hr=(.38, -.30, 1.02), hrd=(.05, -.2, -1), hrn=(0, 1, 0), sr="point", er=(.9, .5, .4), brow=.9, blink=blinkt(t, 2.1)))
    c = w("m", 5)
    girl(seq(t, (c - .1, ask), (c + .25, down)), SH + (-.32, .1, 0), .08)
    cam(SH + lerp((.05, -3.4, 1.62), (.05, -3.0, 1.62), k), SH + (.05, .1, 1.40), 38)
    a = pop((t - w("m", 3)) / .3)
    say("bn", ("10?", "50?", "100?", "1,609?")[min(3, int(max(0, t - w("m", 3)) / .42))])
    put(O["bn_h"], None, None, .72 if O["bn"].data.body == "1,609?" else 1)
    put(O["bub"], SH + (.40, -.05, 2.06 + .02 * math.sin(t * 5)), (0, .04 * math.sin(t * 4), -.06), .66 * a)


def shot_n(t, d):
    pr = w("n", 2, True) + .05
    on = t > pr + .03
    O["bred"].hide_render, O["bgrn"].hide_render = on, not on
    B = SH + (.44, -.02, 1.42)
    put(O["btn_h"], B, (0, 0, -.06), 1)
    dep = .035 * max(0, 1 - abs(t - pr - .06) / .12)
    put(O["btn"], (0, -.055 + dep, .055), (0, 0, 0), 1 + .06 * math.sin(max(0, t - pr) * 20) * math.exp(-max(0, t - pr) * 5))
    put(O["bglow"], None, None, pop((t - pr) / .3) if on else 1e-4)
    tip = (.62, -.32, 1.46)
    ready = talk(t, "n", P(HAPPY, hr=(tip[0] - .02, tip[1] - .10, tip[2]), hrd=(.25, 1, .05), hrn=(0, 0, -1), sr="point", er=(.6, .1, -1), look=(.7, 0), head=(0, 0, .36)))
    press = P(ready, hr=(tip[0], tip[1] + .02, tip[2]))
    wave = talk(t, "n", P(HAPPY, hl=(-.42, -.28, 1.40), hld=(.30 * math.sin(t * 13), 0, 1), hln=(0, -1, 0), sl="open", el=(-.8, .4, -.4), hr=(.27, -.05, .92), hrd=(-1, -.2, -.3), sr="fist", er=(1, .5, 0),
                          ms=1, mw=.062, brow=.7, head=(0, .06 * math.sin(t * 7), .06), blink=blinkt(t, pr + .8)))
    girl(seq(t, (0, ready), (pr - .1, ready), (pr, press), (pr + .14, press), (pr + .5, wave)), SH + (-.36, -.02, 0), .10)
    k = ease(t / d)
    cam(SH + lerp((.2, -3.0, 1.55), (.08, -3.5, 1.45), k), SH + lerp((.12, 0, 1.40), (.04, 0, 1.30), k), 38)


def shot_cover(t, d):
    p = P(HAPPY, hl=(-.42, -.24, 1.16), hr=(.42, -.24, 1.16), hld=(-.7, -.5, .35), hrd=(.7, -.5, .35), hln=(0, -.2, 1), hrn=(0, -.2, 1), sl="open", sr="open", el=(-.6, .6, -.6), er=(.6, .6, -.6), brow=1.1, mo=.7, ms=.9)
    girl(p, (0, 0, Z0), .05)
    near(1, .4, (0, -.30, Z0 + .55))
    cam((1.1, -5.2, PEAK + 1.6), (0, -.4, PEAK + .55), 36)


SHOTS_AT = {n: a for n, a, _ in SHOTS}


def events():
    A, e = START, []
    e += [(A["a"] + .12, "whoosh", .9), (A["a"] + .4, "wind", .45, w("a", 4) - .1), (A["b"], "whoosh", .7), (A["c"] + .10, "boing", .5)]
    e += [(A["d"] + .10, "whoosh", .7), (A["d"] + w("d", 4), "pop", .7), (A["e"] + .1, "wind", .35, 1.6), (A["e"] + w("e", 7), "ding", .6)]
    e += [(A["f"] + .1, "whoosh", .5), (A["f"] + w("f", 6) + .1, "bell", .6), (A["f"] + w("f", 6) + .12, "shine", .6)]
    e += [(A["g"] + i * .27, "pop", .30) for i in range(int((START["h"] - START["g"]) / .27))] + [(A["g"] + w("g", 6), "ding", .4)]
    e += [(A["h"] + w("h", 3) - .05, "whoosh", .7), (A["h"] + w("h", 3) + .35, "clunk", .5), (A["i"] + .02, "whoosh", .6)] + [(A["i"] + .6 + i * .17, "clunk", .16) for i in range(10)]
    e += [(A["j"] + .10, "pop", .7), (A["j"] + .25, "shine", .5)] + [(A["k"] + .05 + i * .09, "pop", .25) for i in range(11)] + [(A["k"] + w("k", 5) - .15, "whoosh", .6), (A["k"] + w("k", 6), "ding", .6)]
    b = (START["m"] - START["l"]) / len(HERO)
    e += [(A["l"] + i * b, "whoosh", .45) for i in range(len(HERO))]
    e += [(A["m"] + w("m", 3), "pop", .6), (A["n"], "whoosh", .4), (A["n"] + w("n", 2, True) + .05, "clunk", .5), (A["n"] + w("n", 2, True) + .1, "bell", .8)]
    return e


def state(name, t, d):
    reset(name, t)
    globals()["shot_" + name](t, d)


def COVER(f, font):
    return [("EVEREST TAK", 400, "white", font(158)), ("KITNI SAREES?", 560, YEL, font(142))]
