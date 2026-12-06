"""Render sample thumbnails (for checking the design): python tools/thumb_test.py <image> <outdir>"""
import json, sys, glob, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from thumbnail import make_thumbnail, _font
cfg = json.load(open("config.json"))
print("font:", _font(cfg))
os.makedirs(sys.argv[2], exist_ok=True)
for f in sorted(glob.glob("content/queue/*.json"))[:4]:
    s = json.load(open(f)); n = os.path.basename(f)[:-5]
    make_thumbnail(s, sys.argv[1], cfg, f"{sys.argv[2]}/{n}.jpg", sys.argv[2]); print(n, repr(s.get("thumb_text")))
