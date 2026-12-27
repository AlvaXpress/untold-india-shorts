"""@alvax.in cartoon character "Didi": an original girl in a saree, built on the Uncle rig (own hair, blouse, saree, jewellery).
Import before building anything else: the materials below win over the Uncle's because mat() keeps the first one made."""
import math
import numpy as np
from mathutils import Euler, Vector
import toon
from toon import *

ROWS = [(-.02, .150, .118, 0), (.04, .148, .112, -.004), (.12, .128, .098, -.004), (.19, .128, .100, -.006), (.27, .150, .118, -.012), (.34, .164, .128, -.014),
        (.40, .172, .110, -.004), (.445, .160, .088, .004), (.480, .118, .068, .010)]


def girth(z, col):
    return np.interp(z, [r[0] for r in ROWS], [r[col] for r in ROWS])


def body_y(x, z, side=-1, off=0.):
    """Front (side=-1) or back (1) of the body at x, z."""
    w, d, y = girth(z, 1) + off, girth(z, 2) + off, girth(z, 3)
    return y + side * d * np.clip(1 - np.abs(np.clip(x / w, -.97, .97)) ** 2.4, .02, 1) ** (1 / 2.4)


def paint(m, c):
    """Change a cloth colour for this frame."""
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = srgb(c)


def split(o, faces, m):
    """Give some faces a second material (the zari border)."""
    o.data.materials.append(m)
    idx = np.zeros(len(o.data.polygons), np.int32)
    idx[faces] = len(o.data.materials) - 1
    o.data.polygons.foreach_set("material_index", idx)


class Didi(Uncle):
    def __init__(s, parent=None, cloth="#8C1238", blouse="#1B7F6B"):
        mat("skin", "#C48255", .42, sss=.18, bump=(420, .05, .001))
        mat("skin2", "#A86543", .5)
        mat("shirt", blouse, .6, sheen=.4, bump=(60, .2, .006))
        mat("pant", cloth, .7)
        mat("shoe", "#C9963C", .3, metal=.6)
        mat("hair", "#17100E", .40, coat=.3, bump=(60, .4, .004, (1, 1, .12)))
        s.cloth = mat("cloth", cloth, .62, sheen=.5, bump=(140, .12, .002))
        s.zari = mat("zari", "#E8B23A", .30, metal=.75, bump=(70, .6, .004))
        super().__init__(parent)
        import bpy
        for o in list(s.root.children_recursive):
            if o.name.split(".")[0] in ("tie", "pocket", "pen", "collar", "belt", "buckle", "rim", "temple", "bridge", "moustache", "shirt", "pelvis", "neck", "ear", "earin", "nose", "nostril"):
                if o in toon.ANIM:
                    toon.ANIM.remove(o)
                bpy.data.objects.remove(o)
        skin, h = s.mats["skin"], s.head
        gold = mat("gold", "#E2B14A")
        loft("waist", [(z, w - .004, d - .004, y) for z, w, d, y in ROWS] + [(.505, .070, .058, .010), (.54, .054, .054, .010), (.63, .056, .056, .010)], skin, s.tor)
        loft("blouse", [(.165, .125, .096, -.006)] + [(z, w + .006, d + .006, y) for z, w, d, y in ROWS if .18 < z < .45], s.mats["shirt"], s.tor)
        s.pallu()
        # face
        ball("nose", (.024, .030, .026), (0, float(face_y(0, -.030)) - .006, -.034), skin, h)
        ball("nosepin", (.0055,) * 3, (.023, float(face_y(.022, -.034)) - .014, -.036), gold, h)
        ball("bindi", (.0125, .005, .0125), (0, float(face_y(0, .098)) - .002, .092), mat("bindi", "#D3122E", .3, coat=.5), h)
        for sx in (-1, 1):
            ball("ear", (.018, .030, .042), (sx * .180, .010, -.012), skin, h)
            ball("jh1", (.013,) * 3, (sx * .194, -.006, -.062), gold, h)
            cyl("jh2", .030, .034, (sx * .196, -.006, -.092), gold, h, r2=.008)
            for i in range(6):
                a = i * math.pi / 3
                ball("jh3", (.006,) * 3, (sx * .196 + .026 * math.cos(a), -.006 + .026 * math.sin(a), -.113), mat("pearl", "#FFF6E6", .2, coat=.8), h)
            c = ball("blush", (.036, .012, .024), (sx * .118, float(face_y(.118, -.070)) + .0075, -.070), mat("blush", "#D9805F", .6), h)
            c.rotation_quaternion = Euler((0, 0, sx * .45)).to_quaternion()
        for sx, *_, lid in s.eyes:
            lid.parent.scale = (.053, .036, .060)
            a = np.linspace(math.pi * 1.02, math.pi * 1.98, 18)          # lashes along the edge of the lid
            r = np.stack([1.13 * np.cos(a), 1.17 * np.sin(a), 0 * a], 1)
            out_ = 0 if sx < 0 else -1
            r[out_] += [sx * .28, -.05, .22]
            r[1 if sx < 0 else -2] += [sx * .10, -.03, .08]
            tube("lash", r, [.075] * 18, mat("lashm", "#0C0909", .5), lid, 8, up=(0, 0, 1))
        a = np.linspace(-2.6, -.54, 22)                                   # necklace
        for i, x in enumerate(np.cos(a) * .078):
            z = .470 + .030 * math.sin(a[i])
            ball("bead", (.0095,) * 3, (x, float(body_y(x, z, off=.004)) - .002, z), gold, s.tor)
        ball("pend", (.018, .010, .022), (0, float(body_y(0, .418, off=.006)) - .010, .420), gold, s.tor)
        s.bang = {}
        for sd in (-1, 1):
            e = s.bang[sd] = empty("bang", s.root)
            for i, c in enumerate(("#E2B14A", "#D3122E", "#E2B14A")):
                o = torus("bangle", .043, .0055, (0, 0, -.022 - i * .013), gold if i != 1 else mat("bang2", c, .25, coat=.8), e, axis="z")
        s.skirt()

    def build_hair(s, m):
        h = s.head

        def cap(v):
            u = head_fn(v)
            f = np.clip((-v[:, 1] - .2) / .8, 0, 1)
            line = .176 * f - .16 * np.clip(.25 - f, 0, 1) - .10 * np.clip(v[:, 1] + .35, 0, 1) - .055 * np.clip(np.abs(v[:, 0]) - .1, 0, 1)
            g = np.clip((u[:, 2] - line) / .028, 0, 1)
            part = .004 * np.exp(-(v[:, 0] / .05) ** 2) * (v[:, 1] < .3)
            return u * (.955 + (.125 - part * 3) * g)[:, None] + np.stack([0 * g, 0 * g, .012 * g], 1)
        ball("haircap", (1, 1, 1), (0, 0, 0), m, h, fn=cap)
        for sx in (-1, 1):                                                 # locks swept from the centre parting
            for i in range(9):
                y = -.146 + i * .023
                q = np.linspace(0, 1, 16)
                x = sx * (-.004 + .186 * np.sin(q * math.pi / 2))
                z = top_z(np.clip(x, -.176, .176), y) + .022 - (.035 + .016 * i) * q ** 4 + (.010 if i == 0 else 0)
                yy = y + .05 * q ** 2
                tube("hlock", np.stack([x, yy, z], 1), .0235 * (1 - .62 * q ** 3), m, h, 12, up=(0, 1, 0))
        ball("bun", (.105, .085, .100), (0, .225, .055), m, h)
        ros = mat("rose", "#D3122E", .5, sheen=.4)
        for i in range(7):                                                 # red flower tucked beside the bun
            t = i * 2 * math.pi / 6
            ball("petal", (.024, .016, .024), (.085 + (.024 * math.cos(t) if i < 6 else 0), .262 if i < 6 else .272, .115 + (.024 * math.sin(t) if i < 6 else 0)), ros, h)
        jas, a = mat("jasmine", "#FFFDF3", .6, sss=.2), np.linspace(0, 2 * math.pi, 26, endpoint=False)
        for i, t in enumerate(a):                                          # jasmine garland round the bun
            ball("gajra", (.019, .017, .019), (.112 * math.cos(t), .200 + .008 * (i % 2), .055 + .108 * math.sin(t)), jas, h)

    def pallu(s):
        n, k = 46, 9
        g = np.zeros((n, k, 3))
        for i in range(n):
            u = i / (n - 1)
            for j in range(k):
                q = j / (k - 1) - .5
                fold = .0045 * math.cos(j * math.pi)
                if u < .5:                                                 # across the front, right hip to left shoulder
                    e = u / .5
                    c = np.array([-.150 + .262 * e ** .9, .035 + .400 * e])
                    d = np.array([.83, .56]) / 1.001
                    wd = .27 - .125 * e
                    x, z = c + np.array([-d[1], d[0]]) * q * wd * -1
                    z = max(z, -.02)
                    x = np.clip(x, -.165, .17)
                    y = float(body_y(x, z, off=.018)) - .004 + fold
                elif u < .62:                                              # over the shoulder
                    e = (u - .5) / .12
                    x = .114 + q * .135
                    zt = .462 - .30 * max(x - .10, 0)
                    z = .435 + (zt + .030 - .435) * math.sin(math.pi * e)
                    y = lerp(float(body_y(.114, .43, off=.018)), .115, e) + fold * 0
                else:                                                      # hanging down the back
                    e = (u - .62) / .38
                    x = .108 + q * (.145 + .10 * e)
                    z = .43 - .86 * e
                    y = .118 + .055 * math.sin(e * 2.2) + fold * 2
                g[i, j] = x, y, z
        F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
        o = add("pallu", mesh("pallu", g.reshape(-1, 3), F), s.cloth, s.tor)
        split(o, [i for i in range(len(F)) if i % (k - 1) in (0, k - 2) or i // (k - 1) > n - 6], s.zari)
        o.modifiers.new("t", "SOLIDIFY").thickness = .006
        b = o.modifiers.new("s", "SUBSURF")
        b.levels = b.render_levels = 2

    def skirt(s):
        s.K, s.N = 72, 22

    def skirt_v(s, p):
        hip, lean = np.array(p["hip"], float), p["lean"]
        fl, fr = np.array(p["fl"], float), np.array(p["fr"], float)
        bot = (fl + fr) / 2
        zb = min(fl[2], fr[2]) + .012
        spread = abs(fr[0] - fl[0]) / 2
        a = np.linspace(0, 2 * np.pi, s.K, endpoint=False)
        c, si = np.cos(a), np.sin(a)
        R = []
        for i in range(s.N):
            q = i / (s.N - 1)
            ctr = lerp([hip[0], hip[1] - .004, 0], [bot[0], bot[1] - .01, 0], q ** 1.3)
            z = hip[2] + .075 + (zb - hip[2] - .075) * q
            hipb = math.exp(-((q - .20) / .16) ** 2)
            w = lerp(.150, .165 + spread * .55, q ** 1.2) + .036 * hipb
            d = lerp(.116, .185, q ** 1.2) + .030 * hipb
            fr_ = np.clip(-si, 0, 1) ** 2 * np.exp(-((c - .05) / .42) ** 2)    # pleats in front
            r = 1 + (.055 * np.cos(a * 26) * fr_ + .014 * np.cos(a * 9 + 1)) * min(1, q * 3)
            R.append(np.stack([ctr[0] + w * c * r, ctr[1] + d * si * r, 0 * a + z], 1))
        R = np.array(R)
        inner = (R[-1:] - R[-1:].mean(1, keepdims=True)) * .93 + R[-1:].mean(1, keepdims=True) + [0, 0, .02]
        return grid(np.concatenate([R, inner]))

    def pose(s, p):
        super().pose({**p, 'ms': p['ms'] * .8})
        v, f = s.skirt_v(p)
        new = "skirt" not in s.dyn
        s.surf("skirt", v, f, s.cloth, 1)
        if new:
            split(s.dyn["skirt"], [i for i in range(len(f)) if s.N - 4 <= i // s.K < s.N], s.zari)
            v2, f2 = v, f
        for sd in (-1, 1):                                                 # legs stay under the saree
            s.dyn[f"leg{sd}"].hide_render = True
        for sx in (-1, 1):                                                 # slim arched brows
            q = np.linspace(-1, 1, 12)
            x = sx * (.070 + .046 * q)
            z = .108 + .026 * p["brow"] + .010 * (1 - q ** 2) - .007 * q + p["anger"] * .018 * q
            v, f = grid(tube_v(np.stack([x, face_y(x, z) - .006, z], 1), .0085 * (1 - np.clip(q, 0, 1) ** 2 * .7), 12, up=(0, 1, 0), flat=.8))
            s.surf(f"brow{sx}", v, f, s.mats["hair"], parent=s.head)
        for (kind, sd), o in s.hands.items():
            if not o.hide_render:
                put(s.bang[sd], o.location, o.rotation_quaternion.copy())
        W, O, S = p["mw"], p["mo"], p["ms"] * .8                                # lips
        q = np.linspace(-1, 1, 21)
        up = -.128 + S * .030 * q ** 2 - S * .012
        lo = up - (.007 + O * .075) * np.sqrt(np.clip(1 - q ** 2, 0, 1)) - .0005
        for n, z, r in (("lipu", up + .003 - .002 * np.exp(-(q / .16) ** 2), .0072), ("lipl", lo - .003, .0088)):
            x = q * (W + .003)
            t = np.stack([x, face_y(x, z) - .004, z], 1)
            v, f = grid(tube_v(t, r * (1 - np.abs(q) ** 4 * .75), 10, up=(0, 1, 0), flat=.7))
            s.surf(n, v, f, mat("lips", "#C2314A", .3, coat=.5), parent=s.head)
