"""3D cartoon kit for Blender (bpy): materials, simple shapes and an original "office uncle" character.
Everything is built from code, so there is nothing to license. The character is posed with plain dicts (see POSE)."""
import math
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

ANIM = []   # objects whose transform changes; key() stores them so Blender can draw motion blur


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


# ------------------------------------------------------------------ materials
def mat(name, col, rough=.5, metal=0, sss=0, emit=0, coat=0, sheen=0, bump=None, vary=None, alpha=1):
    """bump=(scale, strength, distance[, stretch]) vary=(scale, second colour, amount[, stretch])"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    c = srgb(col)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1, .35, .2)
        b.inputs["Subsurface Scale"].default_value = .03
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Alpha"].default_value = alpha
    if bump or vary:
        tc = nt.nodes.new("ShaderNodeTexCoord")

        def noise(v):
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = v[3] if len(v) > 3 else (1, 1, 1)
            nt.links.new(tc.outputs["Object"], mp.inputs[0])
            n = nt.nodes.new("ShaderNodeTexNoise")
            n.inputs["Scale"].default_value = v[0]
            n.inputs["Detail"].default_value = 6
            nt.links.new(mp.outputs[0], n.inputs["Vector"])
            return n
        if bump:
            n = noise(bump)
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump[1]
            bp.inputs["Distance"].default_value = bump[2]
            nt.links.new(n.outputs[0], bp.inputs["Height"])
            nt.links.new(bp.outputs[0], b.inputs["Normal"])
        if vary:
            n = noise(vary)
            r = nt.nodes.new("ShaderNodeValToRGB")
            r.color_ramp.elements[0].position = .28
            r.color_ramp.elements[1].position = .72
            c2 = srgb(vary[1])
            r.color_ramp.elements[0].color = c
            r.color_ramp.elements[1].color = tuple(c[i] * (1 - vary[2]) + c2[i] * vary[2] for i in range(3)) + (1,)
            nt.links.new(n.outputs[0], r.inputs[0])
            nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ shapes
def add(name, me, m=None, parent=None, anim=False, smooth=True):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m and me:
        me.materials.append(m)
    if parent:
        o.parent = parent
    if me and smooth and hasattr(me, "polygons") and len(me.polygons):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o.rotation_mode = "QUATERNION"
    if anim:
        ANIM.append(o)
    return o


def empty(name, parent=None, anim=True):
    return add(name, None, parent=parent, anim=anim)


def mesh(name, v, f):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], f)
    me.update()
    return me


def bevel(o, w, seg=3, hard=False):
    b = o.modifiers.new("b", "BEVEL")
    b.width = w
    b.segments = seg
    b.limit_method = "ANGLE"
    b.harden_normals = hard
    return o


def box(name, size, loc, m, parent=None, bev=.01, anim=False, rot=None):
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = add(name, mesh(name, v, f), m, parent, anim, smooth=bool(bev))
    o.location = loc
    if rot:
        o.rotation_quaternion = Euler(rot).to_quaternion()
    if bev:
        bevel(o, bev, 3, True)
    return o


def grid(rings):
    """Closed rings (n, k, 3) -> verts, faces with capped ends."""
    n, k, _ = rings.shape
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    f.append(tuple(range(k))[::-1])
    f.append(tuple((n - 1) * k + j for j in range(k)))
    return rings.reshape(-1, 3), f


def cyl(name, r, h, loc, m, parent=None, seg=24, axis="z", bev=0, anim=False, r2=None):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    r2 = r if r2 is None else r2
    c = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    v, f = grid(np.stack([c * [r, r, 0] + [0, 0, -h / 2], c * [r2, r2, 0] + [0, 0, h / 2]]))
    if axis == "x":
        v = v[:, [2, 0, 1]]
    if axis == "y":
        v = v[:, [1, 2, 0]]
    o = add(name, mesh(name, v, f), m, parent, anim)
    o.location = loc
    return bevel(o, bev or min(r, h) * .04, 2, True)


def ball_v(nu=40, nv=24, zmin=-1.0):
    th = np.linspace(math.acos(max(-1, zmin)), 0, nv)
    a = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    r = np.sin(th)
    if zmin <= -1:
        r[0] = 1e-4
    r[-1] = 1e-4
    return np.stack([np.outer(r, np.cos(a)), np.outer(r, np.sin(a)), np.repeat(np.cos(th)[:, None], nu, 1)], 2)


def ball(name, scale, loc, m, parent=None, anim=False, zmin=-1.0, fn=None):
    r = ball_v(zmin=zmin)
    if fn:
        r = fn(r.reshape(-1, 3)).reshape(r.shape)
    v, f = grid(r)
    if zmin > -1:
        f = f[:-2] + f[-1:]
    o = add(name, mesh(name, v * np.array(scale), f), m, parent, anim)
    o.location = loc
    return o


def torus(name, R, r, loc, m, parent=None, anim=False, axis="y"):
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    b = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    A, B = np.meshgrid(a, b, indexing="ij")
    v = np.stack([(R + r * np.cos(B)) * np.cos(A), r * np.sin(B), (R + r * np.cos(B)) * np.sin(A)], 2).reshape(-1, 3)
    f = [(i * 12 + j, i * 12 + (j + 1) % 12, ((i + 1) % 48) * 12 + (j + 1) % 12, ((i + 1) % 48) * 12 + j) for i in range(48) for j in range(12)]
    if axis == "x":
        v = v[:, [1, 0, 2]] * [1, -1, 1]
    if axis == "z":
        v = v[:, [0, 2, 1]]
    o = add(name, mesh(name, v, f), m, parent, anim)
    o.location = loc
    return o


def tube_v(pts, rad, k=20, up=None, flat=1.0):
    """Sweep a circle along pts (n,3); up = plane normal so bends do not twist."""
    p = np.asarray(pts, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    u = np.array([0, 1, 0.]) if up is None else np.asarray(up, float)
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    res = []
    for i in range(len(p)):
        n = u - t[i] * (u @ t[i])
        if np.linalg.norm(n) < 1e-3:
            n = np.cross(t[i], [1, 0, 0.1])
        n /= np.linalg.norm(n)
        b = np.cross(t[i], n)
        res.append(p[i] + rad[i] * (np.outer(np.cos(a), n) * flat + np.outer(np.sin(a), b)))
    return np.stack(res)


def tube(name, pts, rad, m, parent=None, k=20, up=None, anim=False, flat=1.0):
    v, f = grid(tube_v(pts, rad, k, up, flat))
    return add(name, mesh(name, v, f), m, parent, anim)


def text(name, body, font, size, m, parent=None, ext=.03, bev=.008):
    """3D text facing -Y. Returns (holder to move, text object)."""
    c = bpy.data.curves.new(name, "FONT")
    c.body = body
    c.font = bpy.data.fonts.load(font, check_existing=True)
    c.size = size
    c.extrude = ext
    c.bevel_depth = bev
    c.bevel_resolution = 2
    c.align_x = c.align_y = "CENTER"
    c.materials.append(m)
    holder = empty(name + "_h", parent)
    o = add(name, c, None, holder)
    o.rotation_quaternion = Euler((math.pi / 2, 0, 0)).to_quaternion()
    return holder, o


def arrow(name, m, parent=None):
    """Chunky arrow pointing +Z, length 1, centred."""
    p = [(-.17, -.5), (.17, -.5), (.17, .02), (.42, .02), (0, .5), (-.42, .02), (-.17, .02)]
    n = len(p)
    v = [(x, -.12, z) for x, z in p] + [(x, .12, z) for x, z in p]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return bevel(add(name, mesh(name, v, f), m, parent, True, smooth=False), .035, 3)


# ------------------------------------------------------------------ helpers for motion
def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def pop(x):
    """0 -> overshoot -> 1"""
    x = min(max(x, 0), 1)
    return 0.001 if x <= 0 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def lerp(a, b, x):
    return np.asarray(a, float) * (1 - x) + np.asarray(b, float) * x


def put(o, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = tuple(map(float, loc))
    if rot is not None:
        o.rotation_quaternion = rot if isinstance(rot, Quaternion) else Euler(tuple(map(float, rot))).to_quaternion()
    if scale is not None:
        s = (scale,) * 3 if np.isscalar(scale) else scale
        o.scale = tuple(max(float(x), 1e-4) for x in s)


def aim(o, loc, target, roll=0):
    d = Vector(tuple(map(float, target))) - Vector(tuple(map(float, loc)))
    o.location = tuple(map(float, loc))
    o.rotation_quaternion = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)


def key(f):
    for o in ANIM:
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
        o.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ the character
POSE = dict(hip=(0, 0, .80), lean=(0, 0, 0), head=(0, 0, 0),
            hl=(-.33, -.06, .80), hr=(.33, -.06, .80), hld=None, hrd=None, hln=None, hrn=None,
            sl="relaxed", sr="relaxed", el=(-.5, .6, 0), er=(.5, .6, 0),
            fl=(-.115, 0, 0), fr=(.115, 0, 0), flp=0., frp=0., kl=(-.12, -1, 0), kr=(.12, -1, 0), toe=.25,
            blink=0., look=(0, 0), brow=0., anger=0., mw=.05, mo=.0, ms=.35, glass=0.)


def P(base=None, **k):
    return {**(base or POSE), **k}


def mix(a, b, x):
    o = {}
    for k in POSE:
        p, q = a[k], b[k]
        if isinstance(p, str) or p is None or q is None:
            o[k] = p if x < .5 else q
        else:
            r = lerp(p, q, x)
            o[k] = float(r) if np.ndim(r) == 0 else r
    return o


def seq(t, *keys):
    """keys: (time, pose) in order, eased between."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            return mix(a, b, ease((t - t0) / (t1 - t0)))
    return keys[-1][1]


HX, HY, HZ, HP = .178, .180, .232, 2.55


def _taper(z):
    w = 1 - .13 * np.clip(-z, 0, 1) ** 1.5 - .05 * np.clip(z, 0, 1) ** 2
    return w, .045 * np.exp(-((z + .35) / .35) ** 2)


def head_fn(v):
    """Unit ball -> soft boxy head with a narrower jaw and full cheeks."""
    v = v / ((np.abs(v) ** HP).sum(1) ** (1 / HP))[:, None]
    w, ch = _taper(v[:, 2])
    return np.stack([v[:, 0] * HX * (w + ch), v[:, 1] * HY * (w + .02), v[:, 2] * HZ], 1)


def face_y(x, z):
    """Front surface of the head at x, z, looking to -Y."""
    zz = np.clip(np.asarray(z, float) / HZ, -.98, .98)
    w, ch = _taper(zz)
    xx = np.clip(np.asarray(x, float) / (HX * (w + ch)), -.98, .98)
    return -np.clip(1 - np.abs(zz) ** HP - np.abs(xx) ** HP, .001, 1) ** (1 / HP) * HY * (w + .02)


def top_z(x, y):
    return HZ * np.clip(1 - np.abs(x / .185) ** HP - np.abs(y / .19) ** HP, .02, 1) ** (1 / HP)


CURL = {"relaxed": (.35, .45, .5, .55, .35), "open": (.04, .02, .02, .05, .0), "fist": (1.5, 1.55, 1.6, 1.6, 1.15),
        "point": (.03, 1.5, 1.6, 1.6, 1.1), "thumb": (1.5, 1.55, 1.6, 1.6, -.25)}


def hand_mesh(kind, side, m):
    """Hand frame: wrist at 0, fingers +Z, palm faces -Y, thumb to -X * side (towards the body when raised)."""
    curl = CURL[kind]
    spread = {"open": .16, "relaxed": .05}.get(kind, .02)
    s = ball_v(28, 18).reshape(-1, 3)
    palm = s / ((np.abs(s) ** 3.2).sum(1) ** (1 / 3.2))[:, None] * [.046, .021, .052] + [0, 0, .062]
    parts = [grid(palm.reshape(18, 28, 3)), grid(tube_v([(0, 0, -.03), (0, 0, 0), (0, 0, .03), (0, 0, .05)], [.029, .029, .031, .03], 20))]
    for i in range(4):
        x0 = .034 - i * .0225
        ln = (.074, .083, .077, .060)[i]
        p, pts = np.array([x0, 0, .102]), []
        for j in range(13):
            pts.append(p.copy())
            a = curl[i] * min(1, j / 6) * 1.25
            d = np.array([math.sin(spread * (1.5 - i)), -math.sin(a), math.cos(a)])
            p = p + d / np.linalg.norm(d) * ln / 12
        parts.append(grid(tube_v([(x0, 0, .08)] + pts, [.0125] + [.0122] * 11 + [.0112, .006], 14, up=(1, 0, 0))))
    c = curl[4]
    if c < 0:
        dirs = [(1, -.15, .10)] * 2 + [(1, 0, -.05)] * 2
    else:
        dirs = [(.85, -.35 * c - .15, .65), (.55 - .5 * c, -.3 - .5 * c, .8), (.35 - .8 * c, -.2 - .5 * c, .85), (.3 - .9 * c, -.15 - .3 * c, .9)]
    pts = [np.array([.030, -.004, .030])]
    for d in dirs:
        d = np.array(d, float)
        for _ in range(3):
            pts.append(pts[-1] + d / np.linalg.norm(d) * .0068 * (1.15 if c < 0 else 1))
    parts.append(grid(tube_v(pts, [.017] * 4 + [.0145] * 7 + [.0125, .007], 14, up=(0, 1, .01))))
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F += [tuple(i + off for i in q) for q in f]
        off += len(v)
    V = np.concatenate(V) * 1.22
    if side > 0:
        V = V * [-1, 1, 1]
        F = [q[::-1] for q in F]
    o = add(f"hand_{kind}_{side}", mesh("hand", V, F), m)
    r = o.modifiers.new("r", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = .0032
    sm = o.modifiers.new("s", "SMOOTH")
    sm.factor = .5
    sm.iterations = 5
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ANIM.append(o)
    return o


def loft(name, rows, m, parent=None, k=40, p=2.4):
    """rows: (z, half width, half depth, y offset)"""
    a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    n = (np.abs(c) ** p + np.abs(s) ** p) ** (1 / p)
    v, f = grid(np.stack([np.stack([c / n * w, s / n * d + y, 0 * a + z], 1) for z, w, d, y in rows]))
    o = add(name, mesh(name, v, f), m, parent)
    sub = o.modifiers.new("s", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return o


class Uncle:
    """Office uncle: marigold half-sleeve shirt, maroon tie, navy trousers, big moustache, round glasses."""
    UP, FORE, THIGH, SHIN = .275, .265, .39, .385

    def __init__(s, parent=None):
        skin = mat("skin", "#A8653B", .42, sss=.18, bump=(420, .06, .001))
        hair = mat("hair", "#120D0B", .58, bump=(60, .5, .004, (1, 1, .12)))
        shirt = mat("shirt", "#F59A0E", .78, sheen=.35, bump=(26, .28, .012), vary=(260, "#FFB53A", .35))
        pant = mat("pant", "#1E2F57", .82, sheen=.3, bump=(24, .3, .012), vary=(300, "#2D4376", .4))
        tie = mat("tie", "#8E1530", .5, sheen=.4)
        black = mat("black", "#0B0B0D", .25, coat=.4)
        shoe = mat("shoe", "#4A2412", .28, coat=.7, bump=(40, .1, .004))
        white = mat("white", "#F6F4EE", .18, coat=.6)
        gold = mat("gold", "#E2B14A", .22, metal=1)
        s.mats = dict(skin=skin, shirt=shirt, pant=pant, hair=hair, mouth=mat("mouth", "#4A0F12", .5),
                      teeth=mat("teeth", "#FFFDF6", .25, coat=.5), tongue=mat("tongue", "#D2555A", .5))
        s.root = empty("char", parent)
        s.pel = empty("pel", s.root)
        s.tor = empty("tor", s.root)
        s.head = h = empty("head", s.tor)
        # torso, z = 0 at the hips
        loft("shirt", [(.035, .165, .125, -.012), (.05, .172, .135, -.018), (.10, .184, .150, -.028), (.18, .186, .152, -.030), (.27, .184, .140, -.018),
                       (.36, .192, .124, -.004), (.43, .194, .112, .004), (.475, .170, .098, .008), (.505, .120, .082, .010), (.525, .080, .070, .010), (.54, .066, .064, .010)], shirt, s.tor)
        loft("pelvis", [(-.115, .06, .06, 0), (-.095, .125, .095, 0), (-.05, .165, .118, 0), (.0, .172, .128, -.008), (.05, .170, .130, -.012), (.06, .165, .124, -.012)], pant, s.pel)
        loft("belt", [(.028, .172, .133, -.014), (.032, .179, .141, -.014), (.064, .179, .143, -.016), (.068, .172, .135, -.016)], mat("belt", "#2A140B", .35, coat=.5), s.pel)
        box("buckle", (.05, .012, .042), (0, -.160, .048), gold, s.pel, .006)
        loft("neck", [(.50, .062, .060, .012), (.56, .058, .058, .010), (.63, .062, .062, .010)], skin, s.tor)
        for sx in (-1, 1):                                                 # collar
            v = [(sx * .008, -.078, .520), (sx * .062, -.052, .558), (sx * .082, -.082, .500), (sx * .046, -.108, .468)]
            o = add("collar", mesh("collar", v, [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)]), shirt, s.tor)
            o.modifiers.new("t", "SOLIDIFY").thickness = .010
            bevel(o, .004, 2)

        def front(z):
            return float(np.interp(z, [.05, .10, .18, .27, .36, .43, .475, .505], [-.153, -.178, -.182, -.158, -.128, -.108, -.090, -.072]))
        rows = []
        for z in np.linspace(.485, .13, 18):
            w = np.interp(z, [.13, .165, .40, .455, .465, .485], [.004, .034, .021, .016, .024, .020])
            y = front(z)
            rows.append([[-w, y - .006, z], [0, y - .016, z], [w, y - .006, z], [0, y + .004, z]])
        v, f = grid(np.array(rows))
        o = add("tie", mesh("tie", v, f), tie, s.tor)
        sb = o.modifiers.new("s", "SUBSURF")
        sb.levels = sb.render_levels = 2
        box("pocket", (.075, .008, .080), (.098, front(.36), .345), shirt, s.tor, .003, rot=(-.18, 0, .33))
        cyl("pen", .006, .06, (.110, front(.38) - .004, .392), mat("pen", "#1C5FD1", .2, coat=1), s.tor)
        # head
        ball("skull", (1, 1, 1), (0, 0, 0), skin, h, fn=head_fn)
        for sx in (-1, 1):
            e = ball("ear", (.022, .036, .052), (sx * .183, .012, -.005), skin, h)
            e.rotation_quaternion = Euler((.15, 0, sx * .35)).to_quaternion()
            ball("earin", (.010, .020, .032), (sx * .199, .000, -.005), mat("skin2", "#8A4C2B", .5), h)
            ball("nostril", (.019, .022, .018), (sx * .026, float(face_y(.026, -.042)) - .002, -.042), skin, h)
        ball("nose", (.034, .040, .036), (0, float(face_y(0, -.030)) - .010, -.030), skin, h)
        s.eyes = []
        for sx in (-1, 1):
            e = empty("eye", h, False)
            e.location = (sx * .068, float(face_y(.068, .035)) + .016, .035)
            e.scale = (.047, .034, .054)
            ball("white", (1, 1, 1), (0, 0, 0), white, e)
            ir = ball("iris", (.50, .16, .46), (0, -1, 0), mat("iris", "#3A1D0C", .15, coat=1), e, True)
            pu = ball("pupil", (.28, .10, .26), (0, -1.12, 0), black, e, True)
            gl = ball("glint", (.09, .05, .08), (.15, -1.2, .17), mat("glint", "#FFFFFF", .2, emit=1.5), e, True)
            lid = ball("lid", (1.10, 1.12, 1.08), (0, 0, 0), skin, e, True, zmin=0.0)
            s.eyes.append((sx, ir, pu, gl, lid))
        s.gl = empty("glasses", h)
        for sx in (-1, 1):
            r = torus("rim", .066, .0062, (sx * .071, -.196, .034), black, s.gl)
            r.rotation_quaternion = Euler((0, 0, sx * .14)).to_quaternion()
            tube("temple", [(sx * .137, -.186, .044), (sx * .178, -.13, .046), (sx * .194, -.05, .04), (sx * .194, .02, .03)], [.005] * 4, black, s.gl, 10, up=(0, 0, 1))
        tube("bridge", [(-.014, -.202, .045), (0, -.208, .052), (.014, -.202, .045)], [.0055] * 3, black, s.gl, 10)
        for sx in (-1, 1):                                                 # moustache
            q = np.linspace(0, 1, 16)
            x = sx * (.002 + .098 * q)
            z = -.074 - .012 * np.sin(q * np.pi) + .030 * q ** 3
            tube("moustache", np.stack([x, face_y(x, z) - .008, z], 1), .0205 * (1 - q ** 2.6) ** .8 + .002, hair, h, 16, up=(0, 1, 0), flat=.75)
        s.build_hair(hair)
        s.dyn = {}
        s.hands = {(k, sd): hand_mesh(k, sd, skin) for sd in (-1, 1) for k in CURL}
        for o in s.hands.values():
            o.parent = s.root
        s.shoes = {}

        def upper(v):
            v = v.copy()
            v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .35, v[:, 2])
            fr = np.clip(-v[:, 1], 0, 1)
            v[:, 2] *= 1 - .45 * fr
            v[:, 0] *= 1 + .12 * fr
            return v * [.056, .142, .098] + [0, -.045, .042]

        def under(v):
            v = v / ((np.abs(v) ** 4).sum(1) ** .25)[:, None]
            v[:, 0] *= 1 + .12 * np.clip(-v[:, 1], 0, 1)
            return v * [.060, .147, .012] + [0, -.045, .012]
        for sd in (-1, 1):
            e = s.shoes[sd] = empty("foot", s.root)
            ball("shoe", (1, 1, 1), (0, 0, 0), shoe, e, fn=upper)
            ball("sole", (1, 1, 1), (0, 0, 0), black, e, fn=under)

    def build_hair(s, m):
        h = s.head

        def cap(v):
            u = head_fn(v)
            f = np.clip((-v[:, 1] - .2) / .8, 0, 1)
            line = .118 + .012 * f - .10 * np.clip(.15 - f, 0, 1) - .07 * np.clip(v[:, 1] + .35, 0, 1) - .02 * np.abs(v[:, 0])
            g = np.clip((u[:, 2] - line) / .03, 0, 1)
            return u * (.955 + .115 * g)[:, None] + np.stack([0 * g, 0 * g, .010 * g], 1)
        ball("haircap", (1, 1, 1), (0, 0, 0), m, h, fn=cap)
        rg = np.random.default_rng(3)
        px = -.085                                                         # side parting, locks combed across
        for i in range(17):
            y = -.165 + i * .020
            q = np.linspace(0, 1, 14)
            x = px + (.247 + .006 * rg.normal()) * q
            z = top_z(x, y) + .020 + .034 * np.sin(q * np.pi) ** .8 * (1.2 - .5 * i / 16) - .012 * q
            z = np.maximum(z, .120 - .01 * q)
            yy = y - .030 * np.sin(q * np.pi * .8) * (1 if i < 6 else .3) + rg.normal() * .003
            r = .0235 * (1 - np.abs(2 * q - .75) ** 3 * .55).clip(.12, 1) * (1 - q ** 6 * .8)
            tube("lock", np.stack([x, yy, z], 1), r, m, h, 12, up=(0, 1, 0))
        for i in range(9):
            y = -.150 + i * .034
            q = np.linspace(0, 1, 9)
            x = px - (.095 - .004 * i) * q
            z = np.maximum(top_z(x, y) + .014 + .012 * np.sin(q * np.pi), .085)
            tube("lock2", np.stack([x, y + 0 * q, z], 1), .021 * (1 - q ** 4 * .7), m, h, 12, up=(0, 1, 0))

    def surf(s, name, v, f, m, sub=0, parent=None):
        """Mesh rebuilt every frame."""
        o = s.dyn.get(name)
        if o is None:
            o = s.dyn[name] = add(name, mesh(name, v, f), m, parent or s.root)
            if sub:
                k = o.modifiers.new("s", "SUBSURF")
                k.levels = k.render_levels = sub
        else:
            o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
            o.data.update()

    @staticmethod
    def ik(a, b, l1, l2, pole):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = max(np.linalg.norm(d), 1e-3)
        if L > (l1 + l2) * .999:                                           # cartoon stretch keeps the hand on target
            k = L / (l1 + l2) * 1.001
            l1, l2 = l1 * k, l2 * k
        u = d / L
        x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
        p = np.asarray(pole, float)
        p = p - u * (p @ u)
        p /= np.linalg.norm(p) + 1e-9
        return a + u * x + p * math.sqrt(max(l1 * l1 - x * x, 1e-8)), np.cross(u, p)

    @staticmethod
    def path(a, e, b, n=34, r=.32):
        p1, p2 = e + (a - e) * r, e + (b - e) * r
        k = n // 3
        A = [lerp(a, p1, i / k) for i in range(k)]
        B = [(1 - x) ** 2 * p1 + 2 * x * (1 - x) * e + x * x * p2 for x in np.linspace(0, 1, n - 2 * k)]
        return np.array(A + B + [lerp(p2, b, (i + 1) / k) for i in range(k)])

    def pose(s, p):
        T = Matrix.LocRotScale(Vector(tuple(map(float, p["hip"]))), Euler(tuple(map(float, p["lean"]))), None)
        half = Euler(tuple(float(x) * .45 for x in p["lean"]))
        Pm = Matrix.LocRotScale(Vector(tuple(map(float, p["hip"]))), half, None)
        put(s.tor, p["hip"], T.to_quaternion())
        put(s.pel, p["hip"], half)
        put(s.head, (0, -.012, .800), p["head"])
        put(s.gl, (0, 0, 0), (0, p["glass"], 0))
        for sx, ir, pu, gl, lid in s.eyes:
            lx, lz = p["look"]
            d = Vector((lx * .55 - sx * .06, -1, lz * .5)).normalized()
            q = Vector((0, -1, 0)).rotation_difference(d)
            put(ir, d * .94, q)
            put(pu, d * 1.05, q)
            put(gl, d * 1.10 + Vector((.17, -.02, .18)), q)
            put(lid, (0, 0, 0), (-.62 + 1.75 * p["blink"], 0, 0))
        for sx in (-1, 1):                                                 # brows
            q = np.linspace(-1, 1, 12)
            x = sx * (.068 + .048 * q)
            z = .112 + .030 * p["brow"] - .012 * q ** 2 + p["anger"] * .020 * q
            v, f = grid(tube_v(np.stack([x, face_y(x, z) - .010, z], 1), .0125 * (1 - np.abs(q) ** 3 * .65), 12, up=(0, 1, 0), flat=.8))
            s.surf(f"brow{sx}", v, f, s.mats["hair"], parent=s.head)
        W, O, S = p["mw"], p["mo"], p["ms"]                                # mouth, teeth, tongue on the face surface
        q = np.linspace(-1, 1, 25)
        up = -.128 + S * .030 * q ** 2 - S * .012
        lo = up - (.007 + O * .075) * np.sqrt(np.clip(1 - q ** 2, 0, 1)) - .0005

        def strip(name, a, b, off, m, n=7):
            g = np.stack([np.stack([q * W, 0 * q, lerp(a, b, i / (n - 1))], 1) for i in range(n)])
            g[..., 1] = face_y(g[..., 0], g[..., 2]) - off
            k = len(q)
            F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
            s.surf(name, g.reshape(-1, 3), F, s.mats[m], parent=s.head)
        strip("mouth", up, lo, .0035, "mouth")
        th = np.minimum(up - lo, .016 * min(1, O * 6)) * .92
        strip("teeth", up - .001, up - .001 - th, .0050, "teeth")
        strip("tongue", lo + np.clip((up - lo) - .034, 0, 1) * .9 + .0005, lo + .001, .0045, "tongue")
        for sd, tk, ek, dk, nk, hk in ((-1, "hl", "el", "hld", "hln", "sl"), (1, "hr", "er", "hrd", "hrn", "sr")):
            sh = np.array(T @ Vector((sd * .178, .006, .435)))
            tg = np.array(p[tk], float)
            e, nr = s.ik(sh, tg, s.UP, s.FORE, p[ek])
            pts = np.vstack([np.array(T @ Vector((sd * .10, .006, .425))), s.path(sh, e, tg)])
            ra = np.interp(np.linspace(0, 1, len(pts)), [0, .1, .45, .55, .75, 1], [.050, .052, .042, .043, .043, .0345])
            v, f = grid(tube_v(pts, ra, 20, up=nr))
            s.surf(f"arm{sd}", v, f, s.mats["skin"], 1)
            k = 15
            tail = pts[k - 1] - pts[k - 2]
            sp = np.vstack([pts[:k], pts[k - 1] + tail * .15, pts[k - 1] - tail * .5])
            rs = np.append(np.interp(np.arange(k), [0, 1, 3, k - 1], [.072, .080, .076, .070]), [.064, .052])
            c = tube_v(pts[:k], rs[:k], 24, up=nr)                         # open cuff: fold the last rings inwards
            a = pts[k - 1]
            v, f = grid(np.concatenate([c, (c[-1:] - a) * .92 + a + tail * .1, (c[-1:] - a) * .74 + a - tail * .6]))
            s.surf(f"sleeve{sd}", v, f, s.mats["shirt"], 1)
            d = np.array(p[dk], float) if p[dk] is not None else tg - e
            d = d / np.linalg.norm(d)
            n = np.array(p[nk], float) if p[nk] is not None else np.array([-sd, .25, .15])
            n = n - d * (n @ d)
            n /= np.linalg.norm(n) + 1e-9
            M = Matrix(np.stack([np.cross(-n, d), -n, d], 1).tolist())     # columns: X, Y (= -palm normal), Z fingers
            for (kind, sd2), o in s.hands.items():
                if sd2 == sd:
                    o.hide_render = kind != p[hk]
                    put(o, tg - d * .004, M.to_quaternion(), 1)
        for sd, fk, pk, kk in ((-1, "fl", "flp", "kl"), (1, "fr", "frp", "kr")):
            hp = np.array(Pm @ Vector((sd * .088, 0, -.045)))
            ft = np.array(p[fk], float)
            fq = Euler((float(p[pk]), 0, sd * p["toe"])).to_quaternion()
            an = ft + np.array(fq @ Vector((0, .012, .085)))
            kn, nr = s.ik(hp, an, s.THIGH, s.SHIN, p[kk])
            pts = s.path(hp, kn, an, r=.28)
            rl = np.interp(np.linspace(0, 1, len(pts)), [0, .15, .5, .8, 1], [.092, .092, .074, .068, .070])
            c = tube_v(pts, rl, 22, up=nr)
            c = np.concatenate([c, (c[-1:] - pts[-1]) * .9 + pts[-1] + (pts[-1] - pts[-2]) * .15])
            v, f = grid(c)
            s.surf(f"leg{sd}", v, f, s.mats["pant"], 1)
            put(s.shoes[sd], ft, fq)


def studio(w, h, samples):
    s = bpy.context.scene
    import addon_utils
    addon_utils.enable("cycles")
    s.render.engine = "CYCLES"
    s.render.resolution_x, s.render.resolution_y = w, h
    c = s.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .04
    c.use_denoising = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 5, 2, 2, 2
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    for v in ("Khronos PBR Neutral", "Standard"):
        try:
            s.view_settings.view_transform = v
            break
        except TypeError:
            pass
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 10
    return s


def fresh():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for x in list(coll):
            coll.remove(x)
    ANIM.clear()
