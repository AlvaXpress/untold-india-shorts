"""Tunnel through the Earth: cut-open Earth, tunnel close-up, the hole in the ground, a globe and the ocean on the other side."""
import json
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import kit
from kit import *

HERE = Path(__file__).parent
R = 10.0
TX, GX, WX, BX = 1000.0, 2000.0, 3000.0, 4000.0       # where each set stands: tunnel, ground, water, globe
LINES, TOTAL = timing(HERE, pauses={"b": .15, "h": .1}, splits={"j": lambda: w("j", 8) - .05}, tail=1.9)
SETS = {}


def on_set(name):
    """Everything made since the last call belongs to this set."""
    have = {o for s in SETS.values() for o in s}
    SETS[name] = [o for o in bpy.data.objects if o not in have and o.type not in ("LIGHT", "CAMERA")]


def show(name, sky_name):
    for n, objs in SETS.items():
        for o in objs:
            if o.type != "EMPTY":
                o.hide_render = n not in (name, "common")
    bpy.context.scene.world = O[sky_name]
    dark = sky_name == "space"
    O["sun"].data.energy = 3.6 if dark else 3.0
    O["fill"].data.energy = .9 if dark else .0
    O["btn_h"]


# ------------------------------------------------------------------ the globe picture, turned so India is the north pole
def globe_image():
    W, H = 4096, 2048
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for ring in json.loads((Path(kit.__file__).parent / "land.json").read_text()):
        d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in ring], fill=255)
    land = np.asarray(m, np.float32) / 255
    a0, l0 = math.radians(24.5), math.radians(76.0)      # a point in India; its antipode is open Pacific
    ez = np.array([math.cos(a0) * math.cos(l0), math.cos(a0) * math.sin(l0), math.sin(a0)])
    ey = np.array([-math.sin(a0) * math.cos(l0), -math.sin(a0) * math.sin(l0), math.cos(a0)])
    ex = np.cross(ey, ez)
    ph, th = np.meshgrid(np.arange(W) / W * 2 * np.pi, (np.arange(H) + .5) / H * np.pi)
    v = (np.sin(th) * np.sin(ph))[..., None] * ex - (np.sin(th) * np.cos(ph))[..., None] * ey + np.cos(th)[..., None] * ez
    lat, lon = np.arcsin(np.clip(v[..., 2], -1, 1)), np.arctan2(v[..., 1], v[..., 0])
    r = ((np.pi / 2 - lat) / np.pi * H).astype(int).clip(0, H - 1)
    c = ((lon + np.pi) / (2 * np.pi) * W).astype(int) % W
    L = np.asarray(Image.fromarray((land[r, c] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255
    n = np.random.default_rng(1).normal(size=(H // 32, W // 32)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((W, H), Image.BICUBIC))[..., None]
    la = np.abs(np.degrees(lat))[..., None]
    dry = np.clip(1 - np.abs(la - 25) / 14, 0, 1) * .8
    green, sand, ice, sea = (np.array(x, np.float32) for x in ((92, 168, 62), (226, 190, 112), (244, 250, 255), (26, 112, 200)))
    g = green * (1 - dry) + sand * dry
    ic = np.clip((la - 66) / 6, 0, 1)
    g = (g * (1 - ic) + ice * ic) * (1 + .07 * n)
    s = sea * (1 + .05 * n)
    p = Path(tempfile.mkdtemp()) / "globe.png"
    Image.fromarray(np.clip(g * L + s * (1 - L), 0, 255).astype(np.uint8)).save(p, compress_level=1)
    m = mat("globe", "#FFFFFF", .55, coat=.25)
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


def glowmat(name, c1, c2, scale, strength):
    """Moving-lava look: two colours mixed by noise, lit from inside."""
    m = mat(name, c1, .7, vary=(scale, c2, 1.0))
    nt = m.node_tree
    b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    r = next(q for q in nt.nodes if q.type == "VALTORGB")
    nt.links.new(r.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    return m


def pipe(name, r, h, m, parent=None, gap=1.0, seg=40, thick=.06):
    """Upright pipe, open towards the camera; top at z=0, runs down h."""
    a = np.linspace(-np.pi / 2 + gap, 1.5 * np.pi - gap, seg)
    c = np.stack([np.cos(a), np.sin(a)], 1)
    n = max(2, int(h / 2))
    V, F = [], []
    for z in np.linspace(0, -h, n):
        for q in (r, r + thick):
            V += [(x * q, y * q, z) for x, y in c]
    k = 2 * seg
    for i in range(n - 1):
        for j in range(seg - 1):
            F.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
            F.append((i * k + seg + j, (i + 1) * k + seg + j, (i + 1) * k + seg + j + 1, i * k + seg + j + 1))
        for j in (0, seg - 1):
            F.append((i * k + j, i * k + seg + j, (i + 1) * k + seg + j, (i + 1) * k + j))
    return add(name, mesh(name, V, F), m, parent)


def rings(name, r, zs, m, parent=None, gap=1.0, thick=.05):
    a = np.linspace(-np.pi / 2 + gap - .05, 1.5 * np.pi - gap + .05, 40)
    for z in zs:
        tube(name, np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1), [thick] * 40, m, parent, 8, up=(0, 0, 1))


def earth():
    e = O["earth"] = empty("earth")
    g = globe_image()
    q = math.radians(48)
    shell("crustball", R, q, 2 * np.pi - q, g, e)
    layers = [(10, 9.72, mat("crust", "#8A5A34", .9, bump=(5, .6, .05), vary=(6, "#5E3A1E", .8))),
              (9.72, 5.46, glowmat("mantle", "#D9431E", "#F2762E", .55, .30)),
              (5.46, 1.92, glowmat("outer", "#FF9A1F", "#FFC93C", .7, .75)),
              (1.92, .0, glowmat("inner", "#FFE27A", "#FFF6CF", 1.2, 1.5))]
    for r1, r2, m in layers:                             # two cut faces, each ring standing a little proud of the next
        for s in (-1, 1):
            a = np.linspace(0, np.pi, 90)
            d = np.array([s * math.sin(q), -math.cos(q)])
            nrm = np.array([-s * math.cos(q), -math.sin(q)]) * (.02 + .03 * (10 - r1) / 10 * 4)
            V = [(d[0] * r * math.sin(x) + nrm[0], d[1] * r * math.sin(x) + nrm[1], r * math.cos(x)) for r in (r1, max(r2, .001)) for x in a]
            F = [(j, j + 1, 90 + j + 1, 90 + j) for j in range(89)]
            add("cutface", mesh("cutface", V, F if s < 0 else [f[::-1] for f in F]), m, e)
    pm = mat("pipew", "#E9EEF2", .5, coat=.2)
    h = O["ebore"] = empty("ebore", e)
    h.location = (0, -.78, R + .02)
    pipe("epipe", .62, 2 * R + .04, pm, h, gap=.95, thick=.10)
    rings("ering", .66, [-i * 1.25 for i in range(17)], mat("ringm", "#2E7DD1", .35, metal=.3), h, gap=.95, thick=.07)
    d = O["drill"] = empty("drill", e)
    cyl("drillc", .75, 1.1, (0, 0, -.2), mat("frame", "#E9A21B", .45, coat=.3), d, r2=.75, seg=32)
    cyl("drillt", .02, 1.0, (0, 0, -1.2), mat("steelb", "#C3C9CF", .25, metal=1), d, r2=.75, seg=32)
    for i in range(5):
        torus("drillr", .12 + .13 * i, .05, (0, 0, -1.6 + .19 * i), mat("dark", "#22252B", .4), d, axis="z")
    # the deepest hole ever drilled: a scratch in the crust
    O["scratch"] = cyl("scratch", .018, .05, (0, 0, 0), mat("redg", RED, .4, emit=1.2), e, anim=True, seg=10)
    O["rig"] = empty("rig", e)
    st = mat("rigm", "#D7382E", .45)
    for s in (-1, 1):
        for y in (-1, 1):
            tube("rigleg", [(s * .10, y * .10, 0), (s * .02, y * .02, .62)], [.012] * 2, st, O["rig"], 8)
    for z, k in ((.2, .075), (.4, .045)):
        box("rigbar", (2 * k + .02, .015, .015), (0, -k, z), st, O["rig"], 0)
        box("rigbar", (2 * k + .02, .015, .015), (0, k, z), st, O["rig"], 0)
    on_set("earth")


def tunnel():
    e = empty("tunnelset", anim=False)
    e.location = (TX, 0, 0)
    wall = mat("tw", "#8A6A4E", .85, bump=(1.2, .5, .06))
    cutm = mat("tcut", "#6E4527", .9, bump=(2.2, .8, .08))
    for m, stops in ((wall, ((0, "#FFD36B"), (.22, "#FF9A2E"), (.45, "#B5512B"), (.7, "#8A6A4E"), (1, "#A58A6C"))),
                     (cutm, ((0, "#FFE08A"), (.22, "#FF8A1E"), (.42, "#C23A17"), (.62, "#6B3A20"), (.8, "#7A4E2B"), (1, "#5D7F33")))):
        nt = m.node_tree                                 # colour by depth, plus wavy rock bands
        b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
        tc, sp, mr, rp = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
        nz, mp, mul = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeMixRGB")
        nt.links.new(tc.outputs["Object"], sp.inputs[0])
        nt.links.new(sp.outputs[2], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -160, 0
        nt.links.new(mr.outputs[0], rp.inputs[0])
        el = rp.color_ramp.elements
        while len(el) < len(stops):
            el.new(.5)
        for x, (p, c) in zip(el, stops):
            x.position, x.color = p, srgb(c)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        mp.inputs["Scale"].default_value = (.12, .12, 1.1)
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        nz.inputs["Detail"].default_value = 5
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .35, .65
        cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (.45, .45, .45, 1), (1.25, 1.25, 1.25, 1)
        nt.links.new(nz.outputs[0], cr.inputs[0])
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1
        nt.links.new(rp.outputs[0], mul.inputs[1])
        nt.links.new(cr.outputs[0], mul.inputs[2])
        nt.links.new(mul.outputs[0], b.inputs["Base Color"])
        em, mr2 = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(sp.outputs[2], mr2.inputs["Value"])
        mr2.inputs["From Min"].default_value, mr2.inputs["From Max"].default_value = -70, -130
        em.operation = "MULTIPLY"
        em.inputs[1].default_value = .42
        nt.links.new(mr2.outputs[0], em.inputs[0])
        nt.links.new(mul.outputs[0], b.inputs["Emission Color"])
        nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    pipe("tpipe", 1.7, 170, wall, e, gap=.75, seg=48, thick=.2)
    for s in (-1, 1):
        x0 = 1.9 * math.sin(.75)
        o = box("tface", (7, .4, 170), (s * (x0 + 3.5), -1.35, -85), cutm, e, 0)
        for v in o.data.vertices:                        # the colour is by height measured from the top
            v.co.z -= 85
        o.location.z = 0
    rings("tring", 1.68, [-i * 3.2 for i in range(54)], mat("ringm", "#2E7DD1", .35, metal=.3), e, gap=.72, thick=.055)
    lampm = mat("tlamp", "#FFF1C9", .4, emit=9)
    for i in range(42):
        for s in (-1, 1):
            box("tlampb", (.10, .10, .55), (s * 1.38, .78, -1.6 - i * 3.2), lampm, e, .03)
    bone = mat("bone", "#F3E9D2", .6)
    rg = np.random.default_rng(6)
    for i in range(44):                                  # stones, crystals and a few bones in the cut face
        s, z = (-1, 1)[i % 2], -2 - i * 1.7
        x = s * rg.uniform(1.8, 3.2)
        if i % 7 == 3:
            for q in range(5):
                a = np.linspace(-1.2, 1.2, 9)
                tube("rib", np.stack([x + (q - 2) * .16 + 0 * a, -1.56 - .06 * np.cos(a), z + .30 * np.sin(a) * (1 - .12 * abs(q - 2))], 1), [.028] * 9, bone, e, 8)
            tube("spine", [(x - .42, -1.6, z), (x + .42, -1.6, z)], [.035] * 2, bone, e, 8)
            ball("skull", (.17, .07, .13), (x + s * .56, -1.58, z + .05), bone, e)
        else:
            c = ("#9C8B7A", "#5B4A3C", "#C9B79C", "#37B6A6", "#B45FD0")[i % 5]
            o = ball("stone", (rg.uniform(.12, .30), .10, rg.uniform(.09, .22)), (x, -1.56, z), mat("st" + c, c, .35 if i % 5 > 2 else .85, coat=.4 if i % 5 > 2 else 0), e)
            o.rotation_quaternion = Euler((0, rg.uniform(-.6, .6), 0)).to_quaternion()
    # the Sun, for comparing heat
    s = O["mini"] = empty("mini")
    ball("sunball", (.36,) * 3, (0, 0, 0), glowmat("sunm", "#FF6A00", "#FFC21F", 3, 1.2), s)
    for i in range(12):
        a = i * math.pi / 6
        o = cyl("ray", .07, .17, (math.cos(a) * .50, 0, math.sin(a) * .50), mat("raym", "#FFC21F", .4, emit=1.2), s, r2=.01, seg=12)
        o.rotation_quaternion = Euler((0, math.pi / 2 - a, 0)).to_quaternion()
    for i in range(8):
        O[f"drop{i}"] = ball("drop", (.022, .022, .034), (0, 0, 0), mat("dropm", "#7FD4FF", .1, coat=1), None, True)
    on_set("tunnel")


def ground():
    e = empty("groundset", anim=False)
    e.location = (GX, 0, 0)
    grass = mat("grass", "#5DAA3C", .95, bump=(30, .8, .05), vary=(1.5, "#3F8A2C", .9))
    soil = mat("soil", "#7A4E2B", .95, bump=(8, .6, .05), vary=(4, "#5A351B", .9))
    a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    V = [(math.cos(x) * r, math.sin(x) * r, 0) for r in (.85, 3, 12, 200) for x in a]
    F = [(i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j) for i in range(3) for j in range(64)]
    add("lawn", mesh("lawn", V, [f[::-1] for f in F]), grass, e)
    torus("rim", .92, .13, (0, 0, -.02), soil, e, axis="z")
    cr = np.stack([np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1) for z, r in ((0, .88), (-14, .88))])
    v, f = grid(cr)
    add("holew", mesh("holew", v, [q[::-1] for q in f[:-2]]), soil, e)
    leaf, trunk = mat("leaf", "#2F8F3E", .6), mat("trunk", "#6B4423", .9)
    rg = np.random.default_rng(12)
    for i in range(24):
        x, y = rg.uniform(-26, 26), rg.uniform(9, 34)
        r = rg.uniform(1.1, 2.1)
        cyl("trunk", .16, 2.4, (x, y, 1.1), trunk, e)
        for q in range(3):
            ball("crown", (r * (1 - q * .22),) * 2 + (r * .8,), (x + rg.normal() * .2, y, 2.8 + q * r * .7), leaf, e)
    for i in range(7):
        ball("hill", (rg.uniform(14, 24), 10, rg.uniform(6, 12)), (-54 + i * 18, 62, -1), mat(f"hill{i % 2}", ("#7DBB58", "#5E9F4B")[i % 2], .95), e)
    for i in range(60):                                  # grass tufts near the camera
        x, y = rg.uniform(-4, 4), rg.uniform(-2.6, 5)
        if x * x + y * y < 1.6:
            continue
        for q in range(4):
            o = cyl("blade", .018, rg.uniform(.10, .22), (x + rg.normal() * .05, y + rg.normal() * .05, .07), leaf, e, seg=5, r2=.002)
            o.rotation_quaternion = Euler((rg.normal() * .3, rg.normal() * .3, 0)).to_quaternion()
    for i in range(26):
        x = rg.normal() * .45
        y = rg.normal() * .3
        ball("dirt", (rg.uniform(.15, .30),) * 3, (-1.95 + x, .9 + y, .05 + .42 * math.exp(-(x * x + y * y) * 4)), soil, e)
    wood = mat("wood", "#9A5B2C", .6, bump=(12, .2, .005, (1, 8, 8)), vary=(9, "#6F3D1A", .7, (.5, 8, 8)))
    o = tube("shovel", [(-1.85, .55, .35), (-1.60, .35, 1.45)], [.022] * 2, wood, e, 10)
    b = box("blade2", (.22, .03, .30), (-1.88, .58, .36), mat("steelb", "#C3C9CF", .25, metal=1), e, .02)
    b.rotation_quaternion = Euler((.15, .2, 0)).to_quaternion()
    O["sign"] = empty("sign", e)
    O["sign"].location = (.98, 1.35, 0)
    box("post", (.09, .07, 1.5), (0, .05, .75), wood, O["sign"], .01)
    box("board", (1.25, .06, .56), (0, 0, 1.45), wood, O["sign"], .03)
    h, _ = text("signt", "DUNIYA KE", FONT, .19, mat("twhite", "#FFFFFF", .4, emit=.5), O["sign"], .008, .002)
    put(h, (0, -.045, 1.57)); ANIM.remove(h)
    h, _ = text("signt", "US PAAR", FONT, .19, mat("tyel", YEL, .4, emit=.45), O["sign"], .008, .002)
    put(h, (-.08, -.045, 1.34)); ANIM.remove(h)
    ar = arrow("signa", mat("tyel", YEL, .4), O["sign"])
    put(ar, (.45, -.05, 1.36), DOWN, .24); ANIM.remove(ar)
    for s in (0, 1):
        O[f"plank{s}"] = box("plank", (1.02, .42, .05), (0, 0, 0), wood, None, .01, True)
    on_set("ground")


def water():
    e = empty("waterset", anim=False)
    e.location = (WX, 0, 0)
    m = mat("sea", "#0E7FB8", .12, coat=1, bump=(.55, .9, .30), vary=(.12, "#0A5E9E", .9))
    box("seap", (900, 900, .2), (0, 380, -.1), m, e, 0)
    sand, palm, trunk = mat("sand", "#F0D9A0", .9), mat("palm", "#2FA04A", .6), mat("trunk", "#6B4423", .9)
    ball("isle", (5, 3, 1.0), (-7.5, 26, -.15), sand, e)
    q = np.linspace(0, 1, 9)
    tube("ptrunk", np.stack([-7.5 + 1.1 * q ** 2, 26 + 0 * q, .6 + 4.4 * q], 1), .20 - .07 * q, trunk, e, 10)
    for i in range(7):
        a = i * 2 * math.pi / 7
        tube("frond", np.stack([-6.4 + math.cos(a) * 2.1 * q, 26 + math.sin(a) * 2.1 * q, 5.0 + .7 * np.sin(q * 2.4) - 1.3 * q ** 2], 1), .28 * np.sin(q * 2.8 + .25).clip(.05), palm, e, 8, flat=.15, up=(0, 0, 1))
    fin = O["fin"] = empty("fin")
    v = [(-.30, 0, 0), (.36, 0, 0), (.30, 0, .46), (.12, 0, .34), (0, -.05, .02), (0, .05, .02)]
    add("finm", mesh("finm", v, [(0, 4, 3), (4, 1, 2, 3), (0, 3, 5), (5, 3, 2, 1)]), mat("finc", "#5B6B78", .35, coat=.4), fin, smooth=False)
    wh = mat("foam", "#F4FBFF", .5, emit=.15)
    rg = np.random.default_rng(9)
    for i in range(46):
        O[f"sp{i}"] = ball("sp", (1, 1, 1.25), (0, 0, 0), mat("spd", "#BFEAFF", .08, coat=1, emit=.1) if i % 2 else wh, None, True)
    for i in range(3):
        O[f"foam{i}"] = torus("foam", 1, .035, (0, 0, 0), wh, None, True, axis="z")
    on_set("water")


def globe():
    g = O["globe"] = empty("globe")
    ball_ = shell("globeball", 4, 0, 2 * np.pi, bpy.data.materials["globe"], g)
    for nm, z, c in (("pinA", 1, RED), ("pinB", -1, YEL)):
        p = O[nm] = empty(nm, g)
        m = mat(nm, c, .25, coat=.8, emit=.2)
        ball("pinh", (.34,) * 3, (0, 0, .95), m, p)
        cyl("pinc", .015, .75, (0, 0, .38), m, p, r2=.27)
        ball("pind", (.13,) * 3, (0, 0, 1.22), mat("twhite", "#FFFFFF"), p)
    on_set("globe")


def build():
    fresh()
    O["day"], O["space"] = sky(), sky("#0B1030", "#05060F", .8, False, stars=1.4)
    camera(sun_rot=(.85, 0, -.6))
    f = bpy.data.lights.new("fill", "SUN")
    f.angle = 1.5
    f.color = (.75, .85, 1)
    O["fill"] = add("fill", f)
    O["fill"].rotation_quaternion = Euler((1.2, 0, .7)).to_quaternion()
    earth(); tunnel(); ground(); water(); globe()
    basics()
    follow_button()
    box("pole", (.07, .05, 1.25), (0, .06, -.86), mat("carsteel", "#D5DADF"), O["btn_h"], .01)
    for i in range(6):
        O[f"ab{i}"] = arrow("ab", mat("ablue", "#12B5F5", .35, emit=.5, coat=.3))
    navy = mat("navy", "#111C44", .5, coat=.3)
    for nm in ("card", "card2"):
        O[nm] = box(nm, (1, .1, .30), (0, 0, 0), navy, None, .05, True)
    streaks("sparks", np.zeros((90, 3)), np.ones((90, 3)), np.full(90, 1e-5), mat("spark", "#FFC24A", .5, emit=14))
    O["man"] = Uncle()
    on_set("common")
    for nm in ("btn_h",):
        have = O[nm].children_recursive
        SETS["button"] = [o for o in have if o.type != "EMPTY"]
        SETS["common"] = [o for o in SETS["common"] if o not in SETS["button"]]


# ------------------------------------------------------------------ acting
def man(p, loc, rot=(0, 0, 0), k=.95):
    O["man"].pose(p)
    put(O["man"].root, loc, rot, k)


def dive(t):
    """Belly-down skydive, face to the camera."""
    q = t * 15
    return P(hip=(0, 0, .80), lean=(-.10, .05 * math.sin(t * 6), 0), head=(-.75, .05 * math.sin(t * 11), .08 * math.sin(t * 5)),
             hl=(-.58, .10, 1.42 + .05 * math.sin(q)), hr=(.58, .10, 1.42 + .05 * math.sin(q + 1.5)), hld=(-.8, .2, .5), hrd=(.8, .2, .5), hln=(0, -1, 0), hrn=(0, -1, 0), sl="open", sr="open",
             el=(-.3, .6, -.6), er=(.3, .6, -.6), fl=(-.24, .30, .14 + .04 * math.sin(q)), fr=(.24, .30, .14 - .04 * math.sin(q)), flp=.9, frp=.9, blink=-.1, brow=1.0, anger=-.6,
             mw=.058, mo=.8 + .15 * math.sin(t * 19), ms=.1 + .4 * math.sin(t * 2), look=(0, .2), glass=.05 * math.sin(t * 30))


def reset(t):
    hide_basics()
    for k in [k for k in O if k[:2] == "sp" and k[2:].isdigit()] + ["foam0", "foam1", "foam2", "card", "card2", "mini", "plank0", "plank1", "fin", "scratch", "rig", "drill"] + [f"drop{i}" for i in range(8)] + [f"ab{i}" for i in range(6)]:
        put(O[k], (0, 500, -500), None, 1e-4)
    put(O["ebore"], (0, -.78, R + .02), None, 1)
    put(O["earth"], (0, 0, 0), (0, 0, 0))
    put(O["btn_h"], (0, 500, -500))
    show("earth", "space")


def eman(p, z, t, tilt=.75, k=.95, x=0.):
    """The man on the big Earth, in front of the tunnel."""
    man(p, (x, -1.05 - .3 * math.sin(tilt), z - .85 * k), (tilt, .0, .10 * math.sin(t * 5)), k)


# ------------------------------------------------------------------ shots
def shot_a(t, d):
    k = ease((t - .35) / 1.75)
    put(O["ebore"], None, None, (1, 1, max(k, .001)))
    z = R - 2 * R * k
    vib = .03 * math.sin(t * 90) * (0 < k < 1)
    put(O["drill"], (vib, -.95, z + (.9 if k <= 0 else .3) + 1.4 * (1 - ease(t / .3))), (0, 0, t * 25), 1 if k < .995 else 1e-4)
    sparks((0, -1.5, z - .6), t - .35, 7, on=0 < k < 1, stream=True, up=6)
    man(STAND, (0, 500, 0))
    e = ease(t / d)
    a = lerp(.42, -.05, e)
    D = lerp(36, 30, e)
    cam((math.sin(a) * D, -math.cos(a) * D, lerp(9, 3.5, e)), (0, 0, lerp(.6, -.6, e)), 36, .03 * (0 < k < 1), t)


def shot_b(t, d):
    show("ground", "day")
    j = w("b", 3) + .02
    peek = P(hip=(0, .12, .74), lean=(.42, 0, 0), head=(.25, 0, 0), look=(0, -.9), hl=(-.30, .16, .80), hr=(.30, .16, .80), brow=.8, mo=.12, ms=-.1, fl=(-.13, 0, 0), fr=(.13, 0, 0))
    grin = P(look=(0, .1), ms=1, mo=.45, mw=.065, brow=.8, hl=(-.40, .0, .98), hr=(.40, .0, .98), sl="fist", sr="fist", el=(-1, .4, 0), er=(1, .4, 0))
    p = seq(t, (0, peek), (j - .55, peek), (j - .38, grin), (j - .18, CROUCH), (j, CROUCH), (j + .14, JUMP))
    u = max(0, t - j)
    y = .98 - 1.02 * out(u / .45)
    man(p, (GX, y, 3.6 * u - 8.2 * u * u if u else 0), (0, 0, .0), .95)
    k = ease(t / d)
    cam((GX + lerp(1.1, .2, k), lerp(-5.4, -4.4, k), lerp(1.7, 2.5, k)), (GX, .2, lerp(.95, .45, ease((t - j) / .6))), 38, .01 * (u > .5), t)
    q = pop((t - w("b", 5)) / .3)
    put(O["q_h"], (GX, -.1, 1.25 + .06 * math.sin(t * 7)), (0, .15 * math.sin(t * 6), 0), 1.5 * q)
    for i in range(12):
        x, yy, zz, s = PV[i]
        a = u - .62
        if a > 0:
            put(O[f"puff{i}"], (GX + x * (1 + a), yy * .8, .1 + abs(zz) * .7 * out(a / .5)), None, (.10 + .10 * abs(s)) * pop(a / .15) * (1 - ease(a / .8)))


def depth(t, z0, v0, acc):
    return z0 - v0 * t - acc * t * t


def shot_c(t, d):
    show("tunnel", "space")
    O["fill"].data.energy, O["sun"].data.energy = 2.6, 4.2
    z = depth(t, -4, 5.0, 1.15)
    man(dive(t), (TX + .10 * math.sin(t * 3), -.35, z - .55), (.80, .12 * math.sin(t * 2.3), .15 * math.sin(t * 1.7)), .95)
    k = ease(t / .7)
    cam((TX + lerp(.9, .15, k), lerp(-4.8, -7.4, k), z + lerp(1.5, .7, k)), (TX, 0, z + lerp(.1, .50, k)), 38, .012 + .02 * t / d, t)
    n = min(1, (t + .1) / (w("c", 7) + .1))
    say("big", f"{int(28000 * n ** 1.3):,}")
    a = pop((t - .2) / .3)
    hit = 1 + .22 * max(0, 1 - abs(t - w("c", 7) - .1) / .16)
    put(O["big_h"], (TX, -1.85, z + 2.10), (0, 0, 0), .62 * a * hit)
    say("sub", "km/h" if t < w("c", 11) else "km/h SE ZYADA")
    put(O["sub_h"], (TX, -1.85, z + 1.62), (0, 0, 0), (.36 if t < w("c", 11) else .29) * a)
    for i in range(4):
        y = (t * 2.2 + i / 4) % 1
        put(O[f"ar{i}"], (TX + (-1, 1)[i % 2] * 1.12, -1.95, z + 1.2 - 2.2 * y), DOWN, .42 * math.sin(math.pi * y) ** .5 * a)


def shot_d(t, d):
    c = w("d", 8)
    z = lerp(7.6, 0, ease(t / c) * .6 + .4 * min(1, t / c))
    eman(dive(t), z, t, k=1.15)
    k = ease(t / c)
    cam((lerp(1.2, 0, k), lerp(-24, -13.5, k), z * .75 + lerp(1.5, .4, k)), (0, 0, z * .75 + lerp(.4, .9, k)), 38, .008, t)
    a = pop((t - w("d", 2)) / .3)
    say("big", "20")
    say("sub", "MINUTE")
    zz = z * .75 + lerp(5.4, 3.3, k)
    s = lerp(2.3, 1.35, k)
    put(O["card"], (0, -3.0, zz - .22 * s), None, (s * 2.05 * a, 1, s * 5.4 * a))
    put(O["big_h"], (0, -3.2, zz), (0, 0, 0), s * a)
    put(O["sub_h"], (0, -3.2, zz - .72 * s), (0, 0, 0), s * .42 * a)


def hot(t):
    return P(panic(t * .7), hl=(-.50, -.20, 1.20 + .20 * math.sin(t * 22)), hr=(.50, -.20, 1.20 - .20 * math.sin(t * 22)), hld=(.2, -.3, 1), hrd=(-.2, -.3, 1), el=(-.8, .4, -.6), er=(.8, .4, -.6),
             anger=-1, brow=.8, mo=.35 + .1 * math.sin(t * 25), ms=-.7, mw=.055, blink=.15 + blinkt(t, 1.2, 2.9) * .85, look=(.5 * math.sin(t * 4), -.2))


def shot_e(t, d):
    show("tunnel", "space")
    z = depth(t, -128, 3.0, 0)
    man(hot(t), (TX, -.45, z - .95), (0, .10 * math.sin(t * 5), .12 * math.sin(t * 3)), .95)
    k = ease(t / d)
    cam((TX + lerp(-.5, .2, k), lerp(-4.3, -4.9, k), z + .35), (TX, 0, z + .42), 38, .008, t)
    for i in range(8):                                   # sweat flying off
        a = (t * 1.6 + i / 8) % 1
        s = -1 if i % 2 else 1
        put(O[f"drop{i}"], (TX + s * (.20 + .5 * a), -.70, z + .72 + .15 * (i % 3) + .5 * a), (0, s * .8, 0), 1.5 * (1 - a))
    for i in range(9):                                   # smoke from the hair
        a = (t * .8 + i / 9) % 1
        x, y, zz, s = PV[i]
        put(O[f"puff{i}"], (TX + x * .16 + .12 * math.sin(a * 6 + i), -.40 + .1 * y, z + 1.02 + 1.1 * a), None, (.05 + .10 * a) * (1 - a) ** .5)
    a = pop((t - w("e", 3)) / .3)
    say("big", "5,000°C+")
    put(O["big_h"], (TX, -1.4, z + 1.56), (0, 0, 0), .29 * a * (1 + .03 * math.sin(t * 20)))
    put(O["card"], (TX, -1.32, z + 1.56), None, (1.28 * a, 1, 1.2 * a))
    b = pop((t - w("e", 10)) / .35)
    put(O["mini"], (TX + .58, -1.4, z + 1.14), (0, t * .6, 0), .46 * b)


def shot_f(t, d):
    r = w("f", 6)
    z = 1.5 - 2.2 * t if t < r else 1.5 - 2.2 * r - 1.9 * (t - r) - .8 * (t - r) ** 2
    eman(dive(t), z, t, k=1.15)
    k = ease((t - .9) / 2.2)
    cam((lerp(-.8, .5, k), lerp(-13, -25, k), lerp(z + 1.2, -3.8, k)), (0, 0, lerp(z + .9, -3.6, k)), 38, .008, t)
    for i in range(6):
        a = pop((t - w("f", 8) - .10 * (i // 2)) / .25)
        put(O[f"ab{i}"], ((-1 if i % 2 else 1) * 2.1, -3.0, -2.6 - 2.2 * (i // 2) - .25 * math.sin(t * 9)), DOWN, 1.5 * a)


def shot_g(t, d):
    show("globe", "space")
    k = ease((t - w("g", 3)) / 1.25)
    put(O["globe"], (BX, 0, 0), (math.radians(lerp(78, -102, k)), 0, 0), 1)
    a = pop((t - w("g", 1) + .1) / .3)
    b = pop((t - w("g", 7)) / .3)
    put(O["pinA"], (0, 0, 3.98), (0, 0, 0), max(a, 1e-3) * 1.1)
    put(O["pinB"], (0, 0, -3.98), (math.pi, 0, 0), max(b, 1e-3) * 1.1)
    man(STAND, (0, 500, 0))
    e = ease(t / d)
    cam((BX + lerp(1.2, 0, e), -17.5, lerp(3.2, 2.2, e)), (BX, 0, -.15), 38)
    say("big", "INDIA")
    put(O["big_h"], (BX, -5.0, 3.85), (0, 0, 0), 1.35 * a * (1 - ease((t - w("g", 3)) / .3)))
    say("sub", "SAMUNDAR!")
    put(O["sub_h"], (BX, -5.0, 3.85), (0, 0, 0), 1.10 * pop((t - w("g", 8)) / .3))


SPV = np.random.default_rng(5)
SPV = np.stack([SPV.normal(size=46) * 1.5, SPV.normal(size=46) * .9, SPV.uniform(1.5, 6.5, 46), SPV.uniform(.03, .10, 46)], 1)


def splash(at, a, k=1.):
    for i, (vx, vy, vz, s) in enumerate(SPV):
        z = vz * k * a - 6.5 * a * a
        put(O[f"sp{i}"], (at + vx * a * k * 1.1 + np.sign(vx) * .3, -.2 + vy * a, z), None, s * k * pop(a / .1) if a > 0 and z > -.15 else 1e-4)
    for i in range(3):
        r = (a - .14 * i) * 1.5
        put(O[f"foam{i}"], (at, 0, .02), None, (max(r, 1e-4),) * 2 + (.6 * max(0, 1 - r / 1.5) + 1e-4,) if 0 < r < 1.5 else 1e-4)


def shot_h(t, d):
    show("water", "day")
    s = w("h", 1) + .02
    top = 1.05
    u = t - s
    back = w("h", 5) + .10
    T_ = back - s
    z = -2.6 if u < 0 else (-1.9 + (top + 1.9) * (1 - (2 * u / T_ - 1) ** 2) ** .55 if u < T_ else -1.9 - 6 * (u - T_))
    yell = P(JUMP, mo=.9, ms=.5, look=(0, 0))
    wow = P(JUMP, hl=(-.55, -.12, 1.42), hr=(.55, -.12, 1.42), hld=(-.6, 0, .8), hrd=(.6, 0, .8), mo=.35, ms=-.2, mw=.045, brow=1.1, anger=-.7, look=(.9 * math.sin(max(0, u - .45) * 7), -.1), head=(.05, 0, .30 * math.sin(max(0, u - .45) * 7)))
    p = seq(u, (0, yell), (.45, yell), (.62, wow), (T_ - .25, wow), (T_ - .08, panic(t)))
    man(p, (WX, 0, z), (0, .05 * math.sin(t * 6), 0), .95)
    if u < T_ * .75:
        splash(WX, u, 1.0)
    else:
        splash(WX, u - T_ + .06, .85)
    a = t * .8 + 2.2
    put(O["fin"], (WX + 1.9 * math.cos(a), 2.2 + 1.3 * math.sin(a), .02), (0, 0, a - math.pi / 2), 1.1)
    k = ease(t / d)
    cam((WX + lerp(-.8, .3, k), -5.4, lerp(1.0, 1.5, k)), (WX, 0, lerp(.9, 1.15, k)), 36, .02 * math.exp(-max(0, u) * 4) if u > 0 else 0, t)


def shot_i(t, d):
    z = 8.4 * math.cos(t * 4.6)
    v = -math.sin(t * 4.6)
    eman(P(dive(t), ms=.9, mo=.6, anger=-.2) if v < 0 else P(JUMP, mo=.7, ms=.9), z, t, tilt=.75 * max(0, -v), k=1.25)
    e = ease(t / d)
    cam((lerp(-3.5, 2.5, e), -29, 1.5), (0, 0, -.6), 38)
    for i in range(6):
        up = i % 2
        on = .35 + .65 * max(0, v if up else -v)
        put(O[f"ab{i}"], ((-1 if up else 1) * 2.3, -3.4, 5 - 5 * (i // 2)), (0, 0, 0) if up else DOWN, 1.7 * on * pop(t / .3))


def shot_j1(t, d):
    A = 8.0 * math.exp(-t * 1.25) * (1 - ease((t - d + .5) / .5))
    ph = t * 5.2
    z = A * math.cos(ph)
    eman(panic(t), z, t, tilt=.2, k=1.25)
    e = ease(t / d)
    cam((lerp(2.5, 0, e), lerp(-29, -17, e), lerp(1.5, .8, e)), (0, 0, lerp(-.6, .5, e)), 38)
    # the wind pushing against the fall
    q = np.linspace(0, 1, 14)
    a = pop((t - w("j", 3)) / .3)
    for i in range(6):
        y = (t * 1.7 + i / 6) % 1
        put(O[f"ab{i}"], ((-1 if i % 2 else 1) * (1.5 + .3 * (i % 3)), -3.0, -4.5 + 9 * y), (0, 0, 0), .9 * a * math.sin(math.pi * y))


def shot_j2(t, d):
    show("tunnel", "space")
    z = -140 + .06 * math.sin(t * 2)
    bored = P(hip=(0, .05, .62), lean=(.10, 0, .0), head=(.10, .22, 0), hl=(-.20, -.42, .74), hr=(.17, -.25, 1.24), hrd=(-.35, -.1, .9), hrn=(0, .4, 1), sr="fist", er=(.7, -.2, -1), el=(-.7, .1, -.5), sl="relaxed",
              fl=(.26, -.30, .36), fr=(-.26, -.40, .34), kl=(-1, -.5, .4), kr=(1, -.5, .4), flp=-.5, frp=-.5, blink=.42 + .5 * blinkt(t, .9, 1.6), look=(.7 * math.sin(t * 2.5), .35), brow=.2, ms=-.5, mo=0, mw=.042)
    man(bored, (TX - .04, -.45, z - .75), (0, .10 * math.sin(t * 1.7), .25 * math.sin(t * 1.1)), .95)
    k = ease(t / d)
    cam((TX + lerp(.5, -.2, k), lerp(-3.4, -4.3, k), z + .35), (TX, 0, z + .32), 38)
    for i in range(2):
        s = -1 if i else 1
        a = pop((t - .15) / .3)
        put(O[f"ay{i}"], (TX, -.9, z + .33 + s * (1.45 + .05 * math.sin(t * 9))), DOWN if s > 0 else (0, 0, 0), .42 * a)


def shot_k(t, d):
    """From the tiny real borehole to the whole Earth."""
    b = w("k", 4)
    put(O["ebore"], None, None, 1e-4)
    a = .10
    n = Vector((math.sin(-.0), -math.sin(a), math.cos(a)))
    put(O["rig"], (0, -.02, R - .02), (0, 0, 0), 1.0)
    dr = ease((t - .1) / 1.1)
    put(O["scratch"], (0, -.06, R - .030 * dr), (0, 0, 0), (1, 1, max(dr, .01)))
    proud = P(hl=(-.30, -.10, .88), hr=(.30, -.10, .88), sl="fist", sr="fist", el=(-1, .2, 0), er=(1, .2, 0), ms=.9, mo=.3, mw=.06, brow=.6, head=(-.12, 0, 0))
    shock = P(proud, look=(.2, -.9), head=(.22, 0, 0), mo=.4, ms=-.5, mw=.045, brow=1, anger=-.7)
    man(seq(t, (b + .15, proud), (b + .4, shock)), (-.36, -.10, R - .02), (0, 0, .15), .38)
    k = ease((t - b + .05) / 1.5)
    kk = k ** 2.2
    cam((lerp(.25, 1.2, k), lerp(-2.0, -31, kk), lerp(R + .55, 3.5, kk)), (-.12 * (1 - k), 0, lerp(R + .28, .4, kk)), 38)
    s = pop((t - b) / .3)
    say("tag", "12 KM")
    dist = lerp(2.0, 31, kk)
    f = dist * .055
    put(O["tag_h"], (dist * .10 * (1 - k), -.4 - 2.0 * kk, R + dist * .20 * (1 - .74 * k)), (0, 0, 0), max(f * 1.5, 1e-4) * s * (1 - ease((t - w("k", 9) + .1) / .2)))
    e = pop((t - w("k", 9)) / .3)
    say("big", "12,742 KM")
    put(O["card"], (0, -8.5, .2), None, (9.0 * e, 1, 6.4 * e))
    put(O["big_h"], (0, -8.8, .2), (0, 0, 0), 1.55 * e)
    put(O["ab0"], (0, -8.4, 5.0), (0, 0, 0), (2.1 * e, 1.5 * e, 6.6 * e))
    put(O["ab1"], (0, -8.4, -4.6), DOWN, (2.1 * e, 1.5 * e, 6.6 * e))


def shot_l(t, d):
    """Button beside the hole; the plank he stands on gives way at the end."""
    show("ground", "day")
    for o in SETS["button"]:
        o.hide_render = False
    pr = w("l", 8) + .02
    fall = pr + 1.35
    put(O["btn_h"], (GX + .74, -.10, 1.42), (0, 0, -.06), 1)
    put(O["sign"], None, None, 1e-4)
    press_button(t, pr)
    u = max(0, t - fall)
    p = follow_act(t, "l", 6, pr)
    if t > fall - .22:
        p = seq(t, (fall - .22, p), (fall - .05, P(p, look=(0, -.9), brow=1.1, mo=.2, ms=-.5)), (fall + .15, panic(t)))
    man(p, (GX, -.10, .06 - 5.6 * u * u), (0, 0, .10), .95)
    for s in (0, 1):
        q = -1 if s == 0 else 1
        a = min(1.35, 8 * u * u * 3)
        put(O[f"plank{s}"], (GX + q * (.98 - .5 * math.cos(a)), -.05, .035 - .5 * math.sin(a)), (0, -q * -a, 0), 1)
    k = ease((t - w("l", 6)) / .7)
    e = ease((t - pr - .2) / .6)
    c1 = lerp(lerp((-.05, -4.1, 1.45), (.42, -3.4, 1.5), k), (.25, -4.4, 1.6), e)
    c2 = lerp(lerp((.28, 0, 1.18), (.38, 0, 1.28), k), (.25, 0, 1.0), e)
    cam((GX + c1[0], c1[1], c1[2]), (GX + c2[0], c2[1], c2[2]), 38, .02 * (u > 0), t)
    for i in range(10):
        x, yy, zz, s = PV[i]
        a = u - .15
        if a > 0:
            put(O[f"puff{i}"], (GX + x * (.8 + a), -.5 + yy * .5, .1 + abs(zz) * .6 * out(a / .4)), None, (.08 + .08 * abs(s)) * pop(a / .12) * (1 - ease(a / .8)))


def shot_cover(t, d):
    put(O["btn_h"], (0, 500, -500))
    eman(P(panic(.33), mo=1.0, head=(-.1, 0, 0)), 1.8, .3, tilt=.15, k=4.2)
    cam((3.5, -29, 3.5), (0, 0, 1.4), 38)


def COVER(f, font):
    return [("DHARTI KE", 330, "white", font(150)), ("AAR-PAAR?", 490, YEL, font(176))]


def state(name, t, d):
    reset(t)
    put(O["sign"], None, None, 1)
    globals()["shot_" + name](t, d)


def events():
    A, S = SHOTS_AT, START
    e = [(.0, "whoosh", .5), (.35, "drillfx", .5, 1.75), (2.1, "ding", .4)]
    j = S["b"] + w("b", 3)
    e += [(j, "boing", .6), (j + .75, "whoosh", .6), (S["b"] + w("b", 5), "pop", .7)]
    e += [(S["c"], "wind", .6, S["d"] - S["c"]), (S["c"] + .2, "pop", .5), (S["c"] + w("c", 7), "ding", .5)]
    e += [(S["d"], "wind", .35, w("d", 8)), (S["d"] + w("d", 2), "pop", .6), (S["d"] + w("d", 8), "shine", .5)]
    e += [(S["e"], "sizzle", .5, S["f"] - S["e"]), (S["e"] + w("e", 3), "pop", .6), (S["e"] + w("e", 10), "shine", .5)]
    e += [(S["f"] + w("f", 6), "wind", .5, 2.4), (S["f"] + w("f", 8), "pop", .6), (S["f"] + w("f", 8) + .2, "pop", .5)]
    e += [(S["g"] + w("g", 1) - .1, "pop", .6), (S["g"] + w("g", 3), "whoosh", .8), (S["g"] + w("g", 7), "pop", .6)]
    e += [(S["h"] + w("h", 1), "splash", 1), (S["h"] + w("h", 5) + .1, "splash", .7)]
    e += [(S["i"] + .68 * i, "whoosh", .5) for i in range(4)] + [(S["j"] + w("j", 3), "wind", .45, 1.6)]
    e += [(A["j2"] + .15, "pop", .5), (A["j2"] + .5, "birds", .25), (S["k"] + .1, "drillfx", .3, 1.1), (S["k"] + w("k", 4), "pop", .7), (S["k"] + w("k", 4), "whoosh", .6), (S["k"] + w("k", 9), "ding", .6)]
    pr = S["l"] + w("l", 8)
    e += [(pr, "clunk", .5), (pr + .05, "bell", .8), (pr + 1.35, "snap", .6), (pr + 1.4, "whoosh", .8)]
    return e
