"""Amazing-facts reel, step 1: AI pictures, depth maps and Hindi voice with word timings.

  python tools/facts_reel/assets.py content/facts/<id> out/facts/<id>
Pictures: Cloudflare FLUX.2 [klein] 4B at 1072x1904 (just under 2 megapixels), about 210 neurons each.
The account's free allowance is 10,000 neurons a day, shared with the daily Short; see free_room().
Files that already exist in the output folder are kept, so a re-run only makes what is missing.
"""
import asyncio
import base64
import json
import os
import sys
import time
from pathlib import Path

import requests
from PIL import Image

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
STYLE = ("Photorealistic documentary film still, vertical 9:16, tack sharp focus everywhere, crisp fine detail, "
         "rich natural colours, clean realistic light, 35mm lens. No text, no letters, no watermark, no logo")


MAX_CALLS = int(os.environ.get("MAX_PICTURES") or 16)  # hard stop per run: 16 = about 3,400 of the 10,000 free neurons a day; the @alvax.in reel uses 10
calls = 0


def picture(prompt, path, seed, source=None):
    global calls
    acc = "".join(c for c in os.environ["CF_ACCOUNT_ID"] if c.isalnum())
    url = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}"
    hdr = {"Authorization": f"Bearer {os.environ['CF_AI_TOKEN'].strip()}"}
    for wait in (0, 6, 20):
        time.sleep(wait)
        form = {"prompt": (None, prompt), "width": (None, "1072"), "height": (None, "1904"), "seed": (None, str(seed))}
        if source:
            small = path.with_suffix(".src.jpg")  # input pictures must be under 512x512
            im = Image.open(source).convert("RGB")
            im.thumbnail((504, 504))
            im.save(small, quality=95)
            form["input_image_0"] = (small.name, small.read_bytes(), "image/jpeg")
        calls += 1
        if calls > MAX_CALLS:
            raise SystemExit("picture limit for one run reached (keeps the job free)")
        try:
            r = requests.post(url, headers=hdr, files=form, timeout=240)
        except requests.RequestException as e:
            print("  network:", type(e).__name__)
            continue
        if r.status_code == 200:
            path.write_bytes(base64.b64decode(r.json()["result"]["image"]))
            print(" ", path.name, Image.open(path).size, flush=True)
            return
        print(" ", path.name, r.status_code, r.text[:300], flush=True)
        if r.status_code in (400, 401, 403, 404):
            break
    raise SystemExit(f"picture failed: {path.name}")


def free_room():
    """Owner rule: nothing may ever be billed. If Cloudflare reports today's use, stop before the free allowance is near."""
    acc = "".join(c for c in os.environ["CF_ACCOUNT_ID"] if c.isalnum())
    day = time.strftime("%Y-%m-%d", time.gmtime())
    q = ("query($a:String!,$d:Date!){viewer{accounts(filter:{accountTag:$a}){aiInferenceAdaptiveGroups(limit:100,"
         "filter:{date:$d}){sum{totalNeurons} dimensions{modelId}}}}}")
    try:
        r = requests.post("https://api.cloudflare.com/client/v4/graphql", timeout=30,
                          headers={"Authorization": f"Bearer {os.environ['CF_AI_TOKEN'].strip()}"},
                          json={"query": q, "variables": {"a": acc, "d": day}}).json()
        rows = r["data"]["viewer"]["accounts"][0]["aiInferenceAdaptiveGroups"]
    except (requests.RequestException, KeyError, TypeError, IndexError, ValueError):
        print("  Cloudflare does not show today's use to this token; the per-run limit applies.")
        return
    used = sum(x["sum"]["totalNeurons"] for x in rows)
    print(f"  Cloudflare neurons used today: {used:.0f} of 10,000 free")
    for x in rows:
        print(f"    {x['dimensions']['modelId']}: {x['sum']['totalNeurons']:.0f}")
    if used > 6000:
        raise SystemExit("Not enough free Cloudflare allowance left today; the next timer tries again.")


async def speak(text, voice, rate, path):
    import edge_tts
    words = []
    with open(path, "wb") as f:
        async for c in edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary").stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"word": c["text"], "start": c["offset"] / 1e7, "end": (c["offset"] + c["duration"]) / 1e7})
    return words


def depth(paths):
    """Depth map per picture (Depth Anything V2 small, Apache-2.0), used for the moving-camera look."""
    todo = [p for p in paths if not p.with_name(p.stem + "_depth.png").exists()]
    if not todo:
        return
    from transformers import pipeline
    pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf")
    for p in todo:
        pipe(Image.open(p).convert("RGB"))["depth"].convert("L").save(p.with_name(p.stem + "_depth.png"))
        print("  depth", p.stem, flush=True)


def main(story_dir, out):
    out.mkdir(parents=True, exist_ok=True)
    story = json.loads((story_dir / "story.json").read_text(encoding="utf-8"))
    pics = []
    free_room()
    for i, s in enumerate(story["scenes"]):
        if "prompt" in s:
            name = s.get("img", s["id"])  # change "img" to get a new picture
            p = out / f"{name}.png"
            if not p.exists():
                picture(f"{s['prompt']}. {STYLE}", p, s.get("seed", 4100 + i))
            pics.append(p)
            if "edit" in s and not (out / f"{name}_edit.png").exists():
                picture(s["edit"], out / f"{name}_edit.png", 4100 + i, source=p)
        for k in range(6):
            try:
                words = asyncio.run(speak(s["vo"], story["voice"], story["rate"], out / f"{s['id']}.mp3"))
                break
            except Exception as e:  # the free voice service drops out now and then
                print("  voice retry", k, type(e).__name__)
                time.sleep(10 * (k + 1))
        else:
            raise SystemExit("voice failed")
        (out / f"{s['id']}.words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
        n = len(s["cap"].split())
        print(f"  voice {s['id']}: {len(words)} timed words, {n} caption words", flush=True)
    depth(pics)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
