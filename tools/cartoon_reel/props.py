"""Bigger props shared by the cartoon stories: hatchback, child, Earth globe, city buildings."""
import tempfile
from PIL import Image, ImageDraw, ImageFilter
from kit import *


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


def car(name="car", colour="#E23A2E"):
    """Hatchback facing +x, wheels on z = 0. Returns (car, side doors, side windows); hide the doors for a cut-away view."""
    c = O[name] = empty(name)
    red = mat("paint" + colour, colour, .25, coat=1)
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
    d += [box("mirror", (.10, .16, .13), (.92, -.90, 1.08), red, c, .04)]
    p = [slab("panef", [(-.27, 1.0), (.96, 1.0), (.51, 1.83), (-.27, 1.89)], -.765, .012, glass, c, 0, True),
         slab("paner", [(-1.20, 1.0), (-.31, 1.0), (-.31, 1.89), (-1.17, 1.85)], -.765, .012, glass, c, 0, True)]
    return c, d, p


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


def globe_mat(name="globe", lat=90., lon=80., belt=False):
    """Earth picture as a material for shell()/ball_uv(). The point lat, lon becomes the top; with lat=90, lon faces the camera.
    belt=True: an Earth that does not spin, its water gathered at the poles."""
    W, H = 4096, 2048
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for ring in json.loads((Path(__file__).parent / "land.json").read_text()):
        d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in ring], fill=255)
    land = np.asarray(m, np.float32) / 255
    a0, l0 = math.radians(lat), math.radians(lon)
    ez = np.array([math.cos(a0) * math.cos(l0), math.cos(a0) * math.sin(l0), math.sin(a0)])
    ey = np.array([-math.sin(a0) * math.cos(l0), -math.sin(a0) * math.sin(l0), math.cos(a0)])
    ex = np.cross(ey, ez)
    ph, th = np.meshgrid(np.arange(W) / W * 2 * np.pi, (np.arange(H) + .5) / H * np.pi)
    v = (np.sin(th) * np.sin(ph))[..., None] * ex - (np.sin(th) * np.cos(ph))[..., None] * ey + np.cos(th)[..., None] * ez
    la_, lo_ = np.arcsin(np.clip(v[..., 2], -1, 1)), np.arctan2(v[..., 1], v[..., 0])
    r = ((np.pi / 2 - la_) / np.pi * H).astype(int).clip(0, H - 1)
    c = ((lo_ + np.pi) / (2 * np.pi) * W).astype(int) % W
    L = np.asarray(Image.fromarray((land[r, c] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255
    n = np.random.default_rng(1).normal(size=(H // 32, W // 32)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((W, H), Image.BICUBIC))[..., None]
    la = np.abs(np.degrees(la_))[..., None]
    dry = np.clip(1 - np.abs(la - 25) / 14, 0, 1) * .8
    green, sand, ice, sea = (np.array(x, np.float32) for x in ((92, 168, 62), (226, 190, 112), (244, 250, 255), (26, 112, 200)))
    g = green * (1 - dry) + sand * dry
    ic = np.clip((la - 66) / 6, 0, 1)
    g = (g * (1 - ic) + ice * ic) * (1 + .07 * n)
    s = sea * (1 + .05 * n)
    if belt:
        wet = np.clip((la - 38 - 5 * n) / 1.5, 0, 1)
        floor = np.array((196, 160, 104), np.float32) * (1 + .10 * n)
        dry_ = np.where(L > .5, g, floor)
        g, s, L = dry_, s, 1 - wet
    p = Path(tempfile.mkdtemp()) / "globe.png"
    Image.fromarray(np.clip(g * L + s * (1 - L), 0, 255).astype(np.uint8)).save(p, compress_level=1)
    m = mat(name, "#FFFFFF", .55, coat=.25)
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(p))
    t.image.pack()
    b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    return m


def shell(name, r, a, b, m, parent=None):
    """Sphere between two angles around the axis (0 = towards the camera)."""
    nu, nv = 160, 96
    ph, th = np.linspace(a, b, nu + 1), np.linspace(1e-3, np.pi - 1e-3, nv + 1)
    P_, T_ = np.meshgrid(ph, th)
    v = np.stack([np.sin(T_) * np.sin(P_), -np.sin(T_) * np.cos(P_), np.cos(T_)], 2).reshape(-1, 3) * r
    k = nu + 1
    f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(nv) for j in range(nu)]
    me = mesh(name, v, f)
    uv = me.uv_layers.new(name="UVMap")
    idx = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", idx)
    uv.data.foreach_set("uv", np.stack([P_.ravel()[idx] / (2 * np.pi), 1 - T_.ravel()[idx] / np.pi], 1).astype(np.float32).ravel())
    return add(name, me, m, parent)


# ------------------------------------------------------------------ helpers used by most stories
FAR = (0, 500, -500)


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


def who(n, p, loc, rot=0., k=None):
    O[n].pose(p)
    put(O[n].root, loc, rot if isinstance(rot, Quaternion) else ((0, 0, rot) if np.isscalar(rot) else rot), k or (.95 if n == "man" else .92))


def world(n, v):
    """Point of somebody's own frame in the scene."""
    r = O[n].root
    return r.location + r.rotation_quaternion @ (Vector(v) * r.scale[0])


def local(p, loc, yaw, k=.95):
    """Scene point as seen by somebody standing at loc."""
    return tuple(Euler((0, 0, -yaw)).to_quaternion() @ (Vector(p) - Vector(loc)) / k)


def signs(crosses=2, ticks=2):
    """card0..2, cross0.., tick0.., phone. Hide them with hide_signs()."""
    navy, r, wh, g = mat("navy", "#111C44", .5, coat=.3), mat("ared", RED), mat("twhite", "#FFFFFF", .4, emit=.5), mat("tickg", "#2FD65B", .35, emit=.4, coat=.3)
    for i in range(3):
        O[f"card{i}"] = box("card", (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    for n in range(crosses):
        x = O[f"cross{n}"] = empty("cross")
        for m, k, y in ((wh, 1.0, .06), (r, .82, 0)):
            for s in (-1, 1):
                b = box("cr", (1.9 * (k + .06), .10, .42 * k), (0, y, 0), m, x, .06)
                b.rotation_quaternion = Euler((0, s * math.pi / 4, 0)).to_quaternion()
    for n in range(ticks):
        c = O[f"tick{n}"] = empty("tick")
        for m, k, y in ((wh, .13, .06), (g, 0, 0)):
            for (x, z), L_, a in (((-.36, -.16), .72, math.pi / 4), ((.20, .10), 1.45, -math.pi / 4 - .12)):
                b = box("tk", (L_ + k, .10, .26 + k), (x, y, z), m, c, .05)
                b.rotation_quaternion = Euler((0, a, 0)).to_quaternion()
    p = O["phone"] = empty("phone")
    box("ph", (.085, .016, .17), (0, 0, 0), mat("dark", "#22252B", .4), p, .012)
    box("phs", (.075, .004, .15), (0, -.009, 0), mat("screen", "#7FE0FF", .2, emit=1.2), p, .004)


def hide_signs():
    for k in O:
        if k[:-1] in ("card", "cross", "tick") or k == "phone":
            put(O[k], FAR, (0, 0, 0), 1e-4)


def card(i, txt, s, loc, size=.42, a=1., wide=None, rot=(0, 0, 0)):
    """Navy board with text; s = which text object (big, sub, tag, tag2)."""
    say(s, txt)
    w_ = wide or (.62 * len(txt) + .7) * size
    put(O[f"card{i}"], loc, rot, (max(w_ * a, 1e-4), 1, max(size * 4.1 * a, 1e-4)))
    put(O[s + "_h"], Vector(loc) + Vector((0, -.10, -.10 * size)), rot, max(size * a, 1e-4))


def phone_pose(t, **k):
    return P(STAND, **{**dict(hr=(.255, -.10, 1.20), hrd=(-.15, 0, 1), hrn=(-1, 0, 0), sr="fist", er=(1, .1, -.5), hl=(-.36, -.30, 1.05), hld=(-.3, -.7, .5), hln=(0, -.4, 1), sl="open",
                              mo=.25 + .25 * abs(math.sin(t * 12)), brow=.9, anger=-.5, mw=.05, head=(.08, -.10, -.15), look=(-.3, -.4), blink=blinkt(t, .9)), **k})


def hold_phone(n="man"):
    r = O[n].root
    put(O["phone"], r.location + r.rotation_quaternion @ (Vector((.234, -.105, 1.30)) * r.scale[0]), r.rotation_quaternion @ Euler((0, .1, math.pi / 2)).to_quaternion(), 1.25)
