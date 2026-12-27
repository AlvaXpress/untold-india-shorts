"""Things every cartoon reel needs: timing from the voice, props, poses, camera and the follow button.
A new reel is content/cartoon/<id>/ with story.py (words) and scene.py (sets + shot_<name>(t, d) functions); see tunnel/scene.py."""
import json
import math
import runpy
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler, Quaternion, Vector
from toon import *

FONT = str(Path(__file__).parent / "fonts/LilitaOne-Regular.ttf")
YEL, RED, GRN = "#FFD21F", "#F0312B", "#2BFF55"
FPS, O = 30, {}
WORDS, START, SHOTS, SHOTS_AT = {}, {}, [], {}


def timing(here, pauses=None, splits=None, tail=1.1, gap=.15):
    """Line starts and shots. splits: {line: seconds into it} cuts it in two shots (a1, a2). Returns total seconds."""
    lines = runpy.run_path(str(Path(here) / "story.py"))["LINES"]
    WORDS.update(json.loads((Path(here) / "voice/words.json").read_text()))
    t = 0.0
    for k, *_ in lines:
        START[k] = t
        t += WORDS[k][-1][2] + gap + (pauses or {}).get(k, 0)
    total = t + tail
    keys = [k for k, *_ in lines]
    for a, b in zip(keys, keys[1:] + [None]):
        s, e = START[a], START[b] if b else total
        cut = (splits or {}).get(a)
        cut = cut() if callable(cut) else cut
        SHOTS.extend([(a + "1", s, s + cut), (a + "2", s + cut, e)] if cut else [(a, s, e)])
    SHOTS[:] = [(n, round(a * FPS) / FPS, round(b * FPS) / FPS) for n, a, b in SHOTS]
    SHOTS_AT.update({n: a for n, a, _ in SHOTS})
    return lines, total


def w(line, i, end=False):
    return WORDS[line][i][2 if end else 1]



def dyn(name, v, f, m):
    o = O.get(name)
    if o is None:
        o = O[name] = add(name, mesh(name, v, f), m)
    else:
        o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
        o.data.update()
    return o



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


def cam(loc, at, lens=40, shake=0., t=0., roll=0.):
    n = np.array([math.sin(t * 71) + math.sin(t * 113 + 1), 0, math.sin(t * 83 + 2) + math.sin(t * 127)]) * shake
    aim(O["cam"], np.asarray(loc, float) + n, np.asarray(at, float) + n * .6, roll)
    O["cam"].data.lens = lens


DOWN = Euler((math.pi, 0, 0)).to_quaternion()


def say(o, s):
    if O[o].data.body != s:
        O[o].data.body = s



def blinkt(t, *at):
    return max([max(0, 1 - abs(t - a) / .09) for a in at] + [0])



def talk(t, line, p):
    """Rough lip movement while the words of a line are spoken."""
    on = any(a - .02 < t < b for _, a, b in WORDS[line])
    return P(p, mo=(.22 + .30 * abs(math.sin(t * 13)) + .12 * math.sin(t * 29)) if on else .12)


PV = np.random.default_rng(2).uniform(-1, 1, (30, 4))

DAZED = P(hip=(0, .22, .17), lean=(-.12, .10, 0), head=(.05, .2, 0), hl=(-.42, .12, .10), hr=(.42, .10, .10), hld=(-.5, -.6, -.2), hrd=(.5, -.6, -.2), hln=(0, 0, -1), hrn=(0, 0, -1), sl="open", sr="open",
          fl=(-.30, -.60, .10), fr=(.30, -.62, .10), flp=-1.25, frp=-1.25, kl=(-.3, 0, 1), kr=(.3, 0, 1), toe=.4, blink=.45, mo=.35, ms=-.6, mw=.045, brow=.3, anger=-.9, glass=.22)


def camera(world_colour=None, sun=3.0, sun_rot=(.95, 0, -.55)):
    s = bpy.context.scene
    S = bpy.data.lights.new("sun", "SUN")
    S.energy, S.angle, S.color = sun, .06, (1, .95, .86)
    O["sun"] = add("sun", S)
    O["sun"].rotation_quaternion = Euler(sun_rot).to_quaternion()
    c = O["cam"] = add("cam", bpy.data.cameras.new("cam"), anim=True)
    s.camera = c
    c.data.clip_start, c.data.clip_end = .05, 900


def basics(n_up=9, n_down=4, n_puff=30, n_star=6):
    """Arrows ay0.. (yellow) ar0.. (red), big / sub / tag / tag2 texts, dust puffs, stars. All hidden by reset()."""
    y, r = mat("ayel", YEL, .35, emit=.35, coat=.3), mat("ared", RED, .35, emit=.35, coat=.3)
    white, yel = mat("twhite", "#FFFFFF", .4, emit=.5), mat("tyel", YEL, .4, emit=.45)
    for i in range(n_up):
        O[f"ay{i}"] = arrow("ay", y)
    for i in range(n_down):
        O[f"ar{i}"] = arrow("ar", r)
    for nm, m in (("big", white), ("sub", yel), ("tag", white), ("tag2", yel), ("q", yel)):
        O[nm + "_h"], O[nm] = text(nm, "?", FONT, 1, m, None, .08, .02)
    for i in range(n_puff):
        O[f"puff{i}"] = ball("puff", (1, 1, 1), (0, 0, 0), mat("puffm", "#D9CBB4", 1, bump=(3, .5, .1)), None, True)
    a = np.arange(10) * np.pi / 5 + np.pi / 2
    rr = np.where(np.arange(10) % 2, .45, 1.0)
    v = [(x * q, d, z * q) for d in (-.18, .18) for x, z, q in zip(np.cos(a), np.sin(a), rr)]
    f = [tuple(range(10))[::-1], tuple(range(10, 20))] + [(i, (i + 1) % 10, (i + 1) % 10 + 10, i + 10) for i in range(10)]
    for i in range(n_star):
        O[f"star{i}"] = bevel(add("star", mesh("star", v, f), y, None, True, smooth=False), .06, 2)
    global HIDE
    HIDE = [k for k in O if k[:2] in ("ay", "ar") or k[:4] in ("puff", "star") or k in ("big_h", "sub_h", "tag_h", "tag2_h", "q_h")]


def hide_basics():
    for n in HIDE:
        put(O[n], (0, 500, -500), None, 1e-4)
    sparks((0, 0, -500), -1)


def follow_button(handle="@desmon_alva"):
    """Panel with a FOLLOW button that turns green. Move O['btn_h']; press with press_button()."""
    g, white = mat("glow", GRN, .5, emit=3.5), mat("twhite", "#FFFFFF", .4, emit=.5)
    steel = mat("carsteel", "#D5DADF", .30, metal=1, bump=(120, .06, .002, (1, 1, .015)))
    dark = mat("dark", "#22252B", .4)
    b = O["btn_h"] = empty("btn_h")
    box("plate", (.74, .05, .50), (0, .03, 0), steel, b, .03)
    box("plate2", (.68, .02, .44), (0, .0, 0), dark, b, .025)
    O["bglow"] = box("bglow", (.65, .02, .30), (0, -.012, .04), g, b, .06, True)
    k = O["btn"] = empty("btn", b)
    O["bred"] = box("bred", (.58, .09, .23), (0, 0, 0), mat("bred", "#E81F3A", .3, coat=.6), k, .045)
    O["bgrn"] = box("bgrn", (.58, .09, .23), (0, 0, 0), mat("bgrn", "#18B43C", .3, coat=.6, emit=.3), k, .045)
    for par, tx, size, loc in ((k, "FOLLOW", .155, (0, -.050, 0)), (b, handle, .072, (0, -.018, -.165))):
        h, _ = text("ft", tx, FONT, size, white, par, .008, .002)
        put(h, loc)
        ANIM.remove(h)


def press_button(t, pr):
    """pr = moment of the press."""
    on = t > pr + .03
    O["bred"].hide_render, O["bgrn"].hide_render = on, not on
    dep = .035 * max(0, 1 - abs(t - pr - .06) / .12)
    put(O["btn"], (0, -.055 + dep, .045), (0, 0, 0), 1 + .06 * math.sin(max(0, t - pr) * 20) * math.exp(-max(0, t - pr) * 5) + (0 if on else .02 * math.sin(t * 9)))
    put(O["bglow"], None, None, pop((t - pr) / .3) if on else 1e-4)


def follow_act(t, line, i_ready, pr):
    """Pose for a man at x = button x - .74, y = button y, who talks, reaches out, presses and gives a thumbs up."""
    idle = talk(t, line, P(hl=(-.36, -.34, 1.10), hld=(-.3, -.6, .8), hln=(0, -.5, 1), sl="open", el=(-.8, .5, -.2), ms=.9, mw=.062, brow=.6 + .3 * math.sin(t * 5), blink=blinkt(t, 1.1), head=(0, 0, .12), look=(.1, 0)))
    tip = (.60, -.30, 1.45)
    ready = talk(t, line, P(idle, hr=(tip[0] - .02, tip[1] - .10, tip[2] - .02), hrd=(.25, 1, .05), hrn=(0, 0, -1), sr="point", er=(.6, .1, -1), look=(.7, 0), head=(0, 0, .38)))
    press = P(ready, hr=(tip[0], tip[1] + .015, tip[2]), mo=.3)
    happy = P(THUMB, hl=(-.40, -.36, 1.20), hld=(.3, -.9, .25), hln=(1, .3, 0), sl="thumb", el=(-.7, .6, -.4), hr=(.36, -.05, .82), hrd=None, hrn=None, sr="relaxed", er=(.5, .6, 0),
              head=(0, .06 * math.sin(t * 8), .06), blink=blinkt(t, pr + .9))
    r = w(line, i_ready)
    return seq(t, (r - .25, idle), (r, ready), (pr - .08, ready), (pr + .02, press), (pr + .16, press), (pr + .5, happy))


def sky(bottom="#CFE9F7", top="#2F7FD6", strength=.85, clouds=True, stars=0.0):
    """Gradient sky with clouds, or a dark star field (stars = brightness)."""
    wd = bpy.data.worlds.new("sky")
    wd.use_nodes = True
    nt = wd.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, sep, ramp, bg, o = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld")
    L(tc.outputs["Generated"], sep.inputs[0])
    L(sep.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, srgb(bottom), .55, srgb(top)
    col = ramp.outputs[0]
    if clouds or stars:
        nz, mp, cr, mx = N("ShaderNodeTexNoise"), N("ShaderNodeMapping"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(tc.outputs["Generated"], mp.inputs[0])
        mp.inputs["Scale"].default_value = (90, 90, 90) if stars else (2.2, 2.2, 6)
        L(mp.outputs[0], nz.inputs["Vector"])
        nz.inputs["Detail"].default_value = 1 if stars else 7
        L(nz.outputs[0], cr.inputs[0])
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = (.715, .775) if stars else (.55, .75)
        fac, a, b = [i for i in mx.inputs if i.enabled][:3]
        L(cr.outputs[0], fac)
        L(col, a)
        b.default_value = (stars, stars, stars * 1.1, 1) if stars else (1, 1, 1, 1)
        col = [x for x in mx.outputs if x.enabled][0]
    L(col, bg.inputs[0])
    bg.inputs[1].default_value = strength
    L(bg.outputs[0], o.inputs[0])
    return wd
