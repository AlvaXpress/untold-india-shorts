"""Turns one real alvax.in shop photo into a short moving clip with the free, open Wan 2.2 model (Apache-2.0).

  python tools/real_reel/animate.py <engine> <photo> <prompt file> <out.mp4> <frames>
Engines: turbo5b (704x1280, 24 fps) and a14b (480x832, 16 fps) run on this machine's own CPU with stable-diffusion.cpp;
         space asks a free public Hugging Face Space once and just fails when it is busy or out of free time.
SD_CLI = path of the stable-diffusion.cpp program, MODELS = folder for the model files.
"""
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

NEG = ("different outfit, changed print, changed border, walking, turning around, fast movement, motion blur, blurry, "
       "distorted face, distorted hands, extra fingers, extra limbs, text, watermark, cartoon, 3d render")
MODELS = Path(os.environ.get("MODELS", "/tmp/models"))


def get(repos, *patterns):
    """First file whose path matches all patterns, from the first repo that has one."""
    from huggingface_hub import HfApi, hf_hub_download
    for repo in repos:
        try:
            names = HfApi().list_repo_files(repo)
        except Exception as e:
            print("skip", repo, str(e)[:100], flush=True)
            continue
        hit = [n for n in names if all(re.search(p, n, re.I) for p in patterns)]
        if hit:
            print("file", repo, hit[0], flush=True)
            return hf_hub_download(repo, hit[0], local_dir=MODELS / repo.replace("/", "_"))
        print(repo, "has no", patterns, names[:40], flush=True)
    raise SystemExit(f"no file for {patterns}")


def fit(photo, w, h, out):
    im = Image.open(photo).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    im.crop((x, y, x + w, y + h)).save(out)


def local(engine, photo, prompt, out, frames):
    t5 = get(["city96/umt5-xxl-encoder-gguf"], r"Q8_0\.gguf$")
    if engine == "turbo5b":
        w, h, fps, shift = 704, 1280, 24, "5"
        model = ["--diffusion-model", get(["hum-ma/Wan2.2-TI2V-5B-Turbo-GGUF"], r"Q8_0.*\.gguf$"), "--steps", "4",
                 "--vae", get(["Comfy-Org/Wan_2.2_ComfyUI_Repackaged"], r"wan2\.2_vae\.safetensors$")]
    else:
        w, h, fps, shift = 480, 832, 16, "5"
        repos = ["jayn7/WAN2.2-I2V_A14B-DISTILL-LIGHTX2V-4STEP-GGUF"]
        model = ["--diffusion-model", get(repos, r"low", r"Q4_K_M.*\.gguf$"), "--high-noise-diffusion-model", get(repos, r"high", r"Q4_K_M.*\.gguf$"),
                 "--steps", "2", "--high-noise-steps", "2",
                 "--vae", get(["Comfy-Org/Wan_2.1_ComfyUI_repackaged"], r"wan_2\.1_vae\.safetensors$")]
    if os.environ.get("SIZE"):  # e.g. 480x832, quicker
        w, h = map(int, os.environ["SIZE"].split("x"))
    if os.environ.get("TAE") == "yes":  # small, much quicker picture decoder (taehv, MIT)
        tae = MODELS / ("taew2_2.safetensors" if engine == "turbo5b" else "taew2_1.safetensors")
        subprocess.run(["curl", "-sfL", "--create-dirs", "-o", str(tae), f"https://github.com/madebyollin/taehv/raw/refs/heads/main/safetensors/{tae.name}"], check=True)
        model = model[:model.index("--vae")] + ["--tae", str(tae)]
    work = Path(tempfile.mkdtemp())
    fit(photo, w, h, work / "first.png")
    t = time.time()
    subprocess.run([os.environ["SD_CLI"], "-M", "vid_gen", *model, "--t5xxl", t5, "-i", str(work / "first.png"), "-p", prompt, "-n", NEG,
                    "--cfg-scale", "1.0", "--sampling-method", os.environ.get("SAMPLER") or "euler", "--flow-shift", shift, "-W", str(w), "-H", str(h),
                    "--video-frames", str(frames), "--fps", str(fps), "--seed", os.environ.get("SEED", "7"), "--mmap",
                    "--attn-type", "off,diffusion=flash", "--vae-tiling", "--vae-tile-size", "256x256",
                    "-t", str(os.cpu_count() or 4), "-o", str(work / "f_%03d.png")], check=True)
    print(f"{engine}: {time.time() - t:.0f} s", flush=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", str(work / "f_%03d.png"),
                    "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", out], check=True)


def space(photo, prompt, out):
    import shutil
    from gradio_client import Client, handle_file
    for name in ("zerogpu-aoti/wan2-2-fp8da-aoti", "linoyts/wan2-2-i2v-rCM"):
        try:
            r = Client(name, verbose=False).predict(input_image=handle_file(photo), prompt=prompt, negative_prompt=NEG, api_name="/generate_video")
            v = r[0] if isinstance(r, (list, tuple)) else r
            v = v.get("video") or v.get("path") if isinstance(v, dict) else v
            v = v.get("path") if isinstance(v, dict) else v
            shutil.copy(v, out)
            print("clip from", name)
            return
        except Exception as e:
            print("failed", name, str(e)[:400], flush=True)
    raise SystemExit("no free Space answered")


if __name__ == "__main__":
    engine, photo, prompt, out, frames = sys.argv[1:6]
    prompt = Path(prompt).read_text(encoding="utf-8").strip()
    space(photo, prompt, out) if engine == "space" else local(engine, photo, prompt, out, int(frames))
