"""Free pictures without Cloudflare: FLUX.2 [klein] 4B (Apache-2.0) run on the GitHub machine's own CPU with stable-diffusion.cpp.

  python tools/facts_reel/local_pictures.py --list content/facts/queue/<id>            -> JSON list of scene ids that need a picture
  python tools/facts_reel/local_pictures.py content/facts/queue/<id> out/<id> <scene>  -> <img or scene>.png, same prompt and size as assets.py
SD_CLI = path of the stable-diffusion.cpp program, MODELS = folder for the model files.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from assets import STYLE

W, H = os.environ.get("SIZE", "768x1360").split("x")  # 1072x1904 as on Cloudflare takes over 25 minutes a picture on 4 cores
FILES = [("unsloth/FLUX.2-klein-4B-GGUF", ("Q8_0.gguf",)),          # picture model
         ("unsloth/Qwen3-4B-GGUF", ("Q8_0.gguf",)),                 # text encoder
         ("Comfy-Org/flux2-klein-4B", ("flux2-vae.safetensors",))]  # picture decoder


def fetch():
    from huggingface_hub import HfApi, hf_hub_download
    out = []
    for repo, ends in FILES:
        names = HfApi().list_repo_files(repo)
        hit = [n for n in names if n.endswith(ends)]
        if not hit:
            raise SystemExit(f"{repo}: none of {ends} in {names}")
        out.append(hf_hub_download(repo, hit[0], local_dir=Path(os.environ["MODELS"]) / repo.split("/")[1]))
    return out


def main():
    if sys.argv[1] == "--list":
        story = json.loads((Path(sys.argv[2]) / "story.json").read_text(encoding="utf-8"))
        have = os.environ.get("HAVE", "").split()  # picture files made earlier
        print(json.dumps([s["id"] for s in story["scenes"] if "prompt" in s and f"{s.get('img', s['id'])}.png" not in have]))
        return
    sdir, out, want = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    story = json.loads((sdir / "story.json").read_text(encoding="utf-8"))
    i, s = next((i, s) for i, s in enumerate(story["scenes"]) if s["id"] == want)
    out.mkdir(parents=True, exist_ok=True)
    png = out / f"{s.get('img', want)}.png"
    model, llm, vae = fetch()
    t = time.time()
    subprocess.run([os.environ["SD_CLI"], "--diffusion-model", model, "--llm", llm, "--vae", vae, "-p", f"{s['prompt']}. {STYLE}",
                    "--cfg-scale", "1.0", "--steps", "4", "-W", W, "-H", H, "--seed", str(s.get("seed", 4100 + i)),
                    "--diffusion-fa", "--vae-tiling", "-t", str(os.cpu_count() or 4), "-o", str(png)], check=True)
    print(f"{png.name}: {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
