"""Render frames of a cartoon reel.  python render.py <story dir> <out dir> [--part i/n] [--frames 0,90] [--every 45] [--scale 50] [--samples 24]"""
import argparse
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bpy
import toon

a = argparse.ArgumentParser()
a.add_argument("story"); a.add_argument("out")
a.add_argument("--part", default="0/1"); a.add_argument("--frames"); a.add_argument("--every", type=int, default=1)
a.add_argument("--scale", type=int, default=100); a.add_argument("--samples", type=int, default=24)
a.add_argument("--shot"); a.add_argument("--cover", action="store_true")
a = a.parse_args()
sys.path.insert(0, a.story)
import scene as S

out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
sc = toon.studio(1080, 1920, a.samples)
sc.render.resolution_percentage = a.scale
S.build()
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = .45
F = S.FPS


def draw(name, t, d, path):
    if path.exists():
        return
    t0 = time.time()
    for o in toon.ANIM:
        o.animation_data_clear()
    for k, dt in ((0, -1 / F), (2, 1 / F), (1, 0)):   # the frame before and after give Blender the motion blur
        S.state(name, t + dt, d)
        toon.key(k)
    sc.frame_set(1)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {path.name} {name} {t:.2f}s took {time.time() - t0:.1f}s", flush=True)


if a.cover:
    draw("cover", 0, 1, out / "cover.png")
    raise SystemExit
n = round(S.TOTAL * F)
i, k = map(int, a.part.split("/"))
todo = [int(x) for x in a.frames.split(",")] if a.frames else range(0, n, a.every)
for f in todo:
    if not a.frames and (f // a.every) % k != i:
        continue
    t = f / F
    name, s, e = next((x for x in S.SHOTS if x[1] - 1e-6 <= t < x[2] - 1e-6), S.SHOTS[-1])
    if a.shot and name not in a.shot.split(","):
        continue
    draw(name, t - s, e - s, out / f"{f:05d}.png")
