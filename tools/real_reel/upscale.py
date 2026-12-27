"""Sharper copies (x4 made, kept at x2) of the photos that shots marked "hd" use (fabric and embroidery close-ups, never a face).
"hd": [photo numbers] in reel.json names photos without any face, sharpened as a whole.

  python tools/real_reel/upscale.py content/alvaxreal/<id>/reel.json <out folder>     (run before edit.py)
Real-ESRGAN general v3 (BSD-3), on the machine's own CPU.
"""
import io
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch import nn

WEIGHTS = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth"


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        body = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
        for _ in range(32):
            body += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
        self.body = nn.ModuleList(body + [nn.Conv2d(64, 48, 3, 1, 1)])
        self.up = nn.PixelShuffle(4)

    def forward(self, x):
        y = x
        for m in self.body:
            y = m(y)
        return self.up(y) + nn.functional.interpolate(x, scale_factor=4, mode="nearest")


def main():
    story, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    w = out / "esrgan.pth"
    if not w.exists():
        urllib.request.urlretrieve(WEIGHTS, w)
    net = Net().eval()
    net.load_state_dict(torch.load(w, map_location="cpu", weights_only=True)["params"])
    for n in sorted({s["photo"] for s in story.get("shots", []) if s.get("hd")} | set(story.get("hd", []))):
        req = urllib.request.Request(story["photos"][n], headers={"User-Agent": "Mozilla/5.0", "Referer": "https://alvax.in/"})
        im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read())).convert("RGB")
        x = torch.from_numpy(np.array(im)).permute(2, 0, 1)[None].float() / 255
        with torch.no_grad():
            y = net(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
        im = Image.fromarray((y * 255).round().astype(np.uint8))
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        if story.get("face"):  # the part of the photo with a face (from the top, as a fraction) is only enlarged, never sharpened by the network
            plain, cut = Image.fromarray((x[0].permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)).resize(im.size, Image.LANCZOS), round(im.height * story["face"])
            im.paste(plain.crop((0, 0, im.width, cut)), (0, 0))
        im.save(out / f"photo{n}_x4.png", compress_level=1)
        print("sharper photo", n, y.shape, flush=True)


if __name__ == "__main__":
    main()
