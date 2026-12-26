"""Map pictures for a facts reel: relief maps of India and the state, real satellite pictures of the district and place.

  python tools/facts_reel/geo.py content/facts/queue/<id>    -> <id>/map/*.jpg + map.json (skipped if map.json exists)
story.json "map": {"steps": [...], "state": "Maharashtra", "district": "Buldana", "pin": [lon, lat],
                   "scenes": {"place": "2020-05", "name": "2020-06-10"}, "place_width": 7000}
"scenes" gives a month (the clearest day is chosen) or an exact day for each satellite picture.
Data: Copernicus Sentinel-2 (AWS open data), Mapzen terrain tiles, Natural Earth, datameet India borders. All free.
"""
import io
import json
import math
import os
import re
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import cv2
import mgrs
import numpy as np
import rasterio
import requests
import shapefile
from PIL import Image
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
from rasterio.warp import reproject

R = 6378137.0
S = requests.Session()
S2 = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
CACHE = Path(os.environ.get("GEO_CACHE", "out/geo"))


def mx(lon):
    return R * math.radians(lon)


def my(lat):
    return R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def lonlat(x, y):
    return math.degrees(x / R), math.degrees(2 * math.atan(math.exp(y / R)) - math.pi / 2)


def fetch(url, name):
    p = CACHE / name
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        r = S.get(url, timeout=300)
        r.raise_for_status()
        p.write_bytes(r.content)
    return p


def borders(kind):
    base = "https://raw.githubusercontent.com/datameet/maps/master/"
    src = {"state": "States/Admin2", "district": "Districts/Census_2011/2011_Dist"}[kind]
    for e in ("shp", "dbf", "shx"):
        fetch(f"{base}{src}.{e}", f"{Path(src).name}.{e}")
    return shapefile.Reader(str(CACHE / Path(src).name), encoding="latin1")


def rings(kind, keep, tol):
    out = []
    for r in borders(kind).iterShapeRecords():
        d = r.record.as_dict()
        if not keep(d):
            continue
        pts, parts = r.shape.points, list(r.shape.parts) + [len(r.shape.points)]
        for a, c in zip(parts, parts[1:]):
            p = np.array([(mx(x), my(y)) for x, y in pts[a:c]], np.float32)
            p = cv2.approxPolyDP(p[:, None], tol, True)[:, 0]
            if len(p) > 5 and cv2.contourArea(p) > tol * tol * 6:
                out.append([d["ST_NM"], p.round().astype(int).tolist()])
    return out


def terrain(z, x, y):
    for k in range(4):
        r = S.get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", timeout=30)
        if r.ok:
            a = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB")).astype(np.float32)
            return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    raise RuntimeError(f"terrain tile {z}/{x}/{y}: {r.status_code}")


def relief(path, box, ex):
    """Shaded relief picture of a web-mercator box; returns its exact bounds."""
    world = 2 * math.pi * R
    z = max(4, min(10, round(math.log2(world / (box[2] - box[0]) * 2300 / 256))))
    ts = world / 2 ** z
    x0, x1 = int((box[0] + world / 2) // ts), int((box[2] + world / 2) // ts)
    y0, y1 = int((world / 2 - box[3]) // ts), int((world / 2 - box[1]) // ts)
    dem = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)

    def put(c):
        dem[(c[1] - y0) * 256:(c[1] - y0 + 1) * 256, (c[0] - x0) * 256:(c[0] - x0 + 1) * 256] = terrain(z, *c)
    with ThreadPoolExecutor(16) as p:
        list(p.map(put, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
    h, w = dem.shape
    res = ts / 256
    left, top = x0 * ts - world / 2, world / 2 - y0 * ts
    b = [left, top - h * res, left + w * res, top]
    tif = CACHE / "NE2_50M_SR_W" / "NE2_50M_SR_W.tif"
    if not tif.exists():
        with zipfile.ZipFile(fetch("https://naturalearth.s3.amazonaws.com/50m_raster/NE2_50M_SR_W.zip", "ne2.zip")) as f:
            f.extractall(tif.parent if not any("/" in n for n in f.namelist()) else CACHE)
    col = np.zeros((3, h, w), np.uint8)
    with rasterio.open(tif) as d:
        for k in range(3):
            reproject(rasterio.band(d, k + 1), col[k], dst_transform=from_bounds(*b, w, h), dst_crs="EPSG:3857",
                      src_crs="EPSG:4326", resampling=Resampling.cubic)
    col = col.transpose(1, 2, 0).astype(np.float32) / 255
    gy, gx = np.gradient(np.maximum(dem, 0) * ex / res)
    sh = ((gx * 0.55 + gy * 0.55) + 0.63) / np.sqrt(gx * gx + gy * gy + 1) / 0.63
    land = col * np.array([.62, .66, .52]) * np.clip(sh, .3, 1.7)[..., None]
    deep = np.clip(-dem / 4000, 0, 1)[..., None]
    sea = np.array([.10, .26, .36]) * (1 - deep) + np.array([.03, .11, .20]) * deep
    o = np.where((dem <= 0)[..., None], sea, land)
    Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(path, quality=92)
    print(f"  {path.name} {w}x{h} (zoom {z})", flush=True)
    return b


def tiles(box, n=5):
    """Sentinel-2 grid squares that cover a web-mercator box."""
    m, out = mgrs.MGRS(), []
    for i in range(n):
        for j in range(n):
            lon, lat = lonlat(box[0] + (box[2] - box[0]) * i / (n - 1), box[1] + (box[3] - box[1]) * j / (n - 1))
            t = m.toMGRS(lat, lon, MGRSPrecision=0)
            t = t.decode() if isinstance(t, bytes) else t
            if t not in out:
                out.append(t)
    return out


def scenes(tile, month):
    y, mo = month.split("-")[:2]
    t = f"{int(tile[:-3])}/{tile[-3]}/{tile[-2:]}"
    x = S.get(f"{S2}?list-type=2&prefix=sentinel-s2-l2a-cogs/{t}/{y}/{int(mo)}/&delimiter=/", timeout=60).text
    return re.findall(r"<Prefix>([^<]*_0_L2A/)", x)


def read(scene, b, w):
    h = int(w * (b[3] - b[1]) / (b[2] - b[0]))
    o = np.zeros((3, h, w), np.uint8)
    url = f"/vsicurl/{S2}{scene}TCI.tif"
    try:
        with rasterio.open(url) as d:
            lv = [i for i, f in enumerate(d.overviews(1)) if f * 10 <= (b[2] - b[0]) / w * 1.3]
        with rasterio.open(url, **({"overview_level": lv[-1]} if lv else {})) as d:
            for k in range(3):
                reproject(rasterio.band(d, k + 1), o[k], dst_transform=from_bounds(*b, w, h), dst_crs="EPSG:3857",
                          src_nodata=0, resampling=Resampling.cubic)
    except rasterio.errors.RasterioError as e:
        print("   skipped", scene[-26:], str(e)[:60])
    return o.transpose(1, 2, 0)


def mosaic(path, b, months):
    """Cloud-free district picture: scenes are matched in tone, then the darker-middle value is kept per pixel."""
    jobs = [(t, m) for t in tiles(b) for m in months]
    with ThreadPoolExecutor(8) as p:
        found = list(p.map(lambda a: scenes(*a), jobs))
        by = {}
        for (t, _), f in zip(jobs, found):
            by.setdefault(t, []).extend(f)
        st = list(p.map(lambda s: read(s, b, 1000), [s for f in by.values() for s in f[-7:]]))
    st = np.stack([a for a in st if a.any()])
    h, w = st.shape[1:3]
    f = st.astype(np.float16)
    ok = st.sum(3) > 0
    clear = ok & (st.min(3) < 120)
    means = [f[i][clear[i]].astype(np.float32).mean(0) for i in range(len(f)) if clear[i].sum() > 5000 and clear[i].sum() > 0.4 * ok[i].sum()]
    goal = np.median(means, 0)
    goal = goal * float(np.clip(85 / goal.mean(), 1.0, 1.35))
    for i in range(len(f)):
        if clear[i].sum() > 5000:
            f[i] *= np.clip(goal / f[i][clear[i]].astype(np.float32).mean(0), 0.75, 1.35)
    lum = f.astype(np.float32).sum(3)
    lum[~ok] = 1e9
    idx = np.argsort(lum, 0)
    pick = np.take_along_axis(idx, np.maximum((ok.sum(0) - 1) * 2 // 5, 0)[None], 0)[0]
    o = np.clip(f[pick, np.arange(h)[:, None], np.arange(w)[None]], 0, 255).astype(np.uint8)
    Image.fromarray(o).save(path, quality=92)
    print(f"  {path.name} from {len(st)} satellite scenes, {100 * (ok.sum(0) == 0).mean():.1f}% empty", flush=True)


def place(path, b, when):
    """One real satellite picture: an exact day, or the clearest day of a month."""
    c = [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]
    days = {}
    for month in ([when] if isinstance(when, str) else when):
        for t in tiles(b, 3):
            for s in scenes(t, month):
                day = re.search(r"_(20\d{6})_", s).group(1)
                if month.count("-") < 2 or day == month.replace("-", ""):
                    days.setdefault(day, []).append(s)
    found = sorted(days)
    if not found:
        raise SystemExit(f"no satellite picture for {when}")
    q = (b[2] - b[0]) / 5
    core = [c[0] - q, c[1] - q, c[0] + q, c[1] + q]

    def join(day, box, w):
        o = None
        for s in days[day]:  # tiles of one day overlap, so fill only what is still empty
            a = read(s, box, w)
            o = a if o is None else np.where(o.sum(2, keepdims=True) == 0, a, o)
        return o

    def cloud(day):
        small, mid = join(day, b, 160), join(day, core, 80)
        empty = (small.sum(2) == 0).mean()
        bad = lambda a: ((a.min(2) > 150) | (a.sum(2) == 0)).mean()
        return empty * 6 + bad(small) + 2 * bad(mid)
    with ThreadPoolExecutor(8) as p:
        score = list(p.map(cloud, found))
    best = found[int(np.argmin(score))]
    Image.fromarray(join(best, b, 1000)).save(path, quality=94)
    print(f"  {path.name}: {best} (cloud score {min(score):.2f})", flush=True)
    return best


def main(sdir):
    story = json.loads((sdir / "story.json").read_text(encoding="utf-8"))
    cfg, out = story.get("map"), sdir / "map"
    if not cfg or (out / "map.json").exists():
        return
    out.mkdir(exist_ok=True)
    states = rings("state", lambda d: True, 1500)
    dist = rings("district", lambda d: d["DISTRICT"] == cfg["district"] and d["ST_NM"] == cfg.get("district_state", cfg["state"]), 150)
    if not dist:
        raise SystemExit(f"district not found: {cfg['district']}")

    def around(p, pad, least):
        p = np.array(p)
        cx, cy = (p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2
        w = max(np.ptp(p[:, 0]) / 0.86, np.ptp(p[:, 1]) / 0.60 * 9 / 16, least) * pad / 2
        return [cx - w, cy - w * 16 / 9, cx + w, cy + w * 16 / 9]
    big = lambda n: max((p for s, p in states if s == n), key=lambda p: cv2.contourArea(np.array(p, np.float32)))
    pin = [mx(cfg["pin"][0]), my(cfg["pin"][1])]
    B = {"india": relief(out / "india.jpg", [mx(52), my(-14), mx(112), my(52)], 7),
         "state": relief(out / "state.jpg", around(big(cfg["state"]), 1.8, 3e5), 5)}
    B["district"] = around(max((p for _, p in dist), key=len), 1.25, 6e4)
    if cfg.get("district_relief") or B["district"][2] - B["district"][0] > 2.6e5:  # snow, open sea or a huge district
        B["district"] = relief(out / "district.jpg", B["district"], 4)
    else:
        mosaic(out / "district.jpg", B["district"], cfg.get("district_months", ["2020-03", "2020-04"]))
    hw = cfg.get("place_width", 7000) * 0.74
    B["place"] = [pin[0] - hw, pin[1] - hw * 1.8, pin[0] + hw, pin[1] + hw * 1.8]
    dates = {}
    for n, w in cfg["scenes"].items():
        try:
            dates[n] = place(out / f"{n}.jpg", B["place"], w)
        except SystemExit as e:  # no Sentinel-2 scene for that spot (some coastal squares are missing): terrain map instead
            print(f"  {n}: {e}; the district picture is used instead", flush=True)
            (out / f"{n}.jpg").write_bytes((out / "district.jpg").read_bytes())
            B["place"] = B["district"]
            dates[n] = None
    (out / "map.json").write_text(json.dumps({"bounds": B, "states": states, "district": dist, "dates": dates}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
