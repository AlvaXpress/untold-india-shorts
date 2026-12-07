"""AI pictures for story videos, made with Cloudflare Workers AI (free daily allowance).

Turned on when the repo has the secrets CF_ACCOUNT_ID and CF_AI_TOKEN and a script has "ai": true.
Each scene uses its "ai_prompt" (English). A shared style keeps all pictures looking like one film.
Real people are never shown as realistic faces: prompts describe places, objects, silhouettes, people from behind.
"""
import base64
import os
import time

import requests

MODEL = os.environ.get("CF_AI_MODEL", "@cf/black-forest-labs/flux-1-schnell")
STYLE = ("cinematic film still, vertical 9:16 composition, main subject in the centre, realistic, "
         "warm dramatic light, shallow depth of field, rich colour, highly detailed, no text, no watermark, "
         "no logos, no brand marks, no signs or lettering anywhere, faces not visible or in shadow")


def available():
    return bool(os.environ.get("CF_ACCOUNT_ID")) and bool(os.environ.get("CF_AI_TOKEN"))


def enabled(script):
    """Whole video in AI pictures (story scripts)."""
    return bool(script.get("ai")) and available()


def one(scene, i, workdir):
    """AI picture for a single scene, or None."""
    p = workdir / f"ai_{i:02d}.jpg"
    ok = generate(scene["ai_prompt"], p)
    print(f"   scene {i + 1}: AI picture {'made' if ok else 'failed'}")
    return (p, {"title": f"AI scene {i + 1}", "author": "AI-generated", "licence": "Cloudflare Workers AI (FLUX.1)",
                "page": "", "ai": True}) if ok else None


def _call(prompt, seed, size):
    acc = "".join(ch for ch in os.environ["CF_ACCOUNT_ID"] if ch.isalnum())  # tolerate spaces/new lines from copy-paste
    url = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}"
    body = {"prompt": prompt, "steps": 8}  # flux-1-schnell takes only prompt + steps (square 1024 picture)
    if size:
        body.update(width=size[0], height=size[1])
    r = requests.post(url, headers={"Authorization": f"Bearer {os.environ['CF_AI_TOKEN'].strip()}"}, json=body, timeout=120)
    return r


def generate(prompt, path, seed=1, style=None):
    """Make one picture. Returns True on success."""
    full = f"{prompt.strip().rstrip('.')}. {style or STYLE}"
    for size in ((None,) if "schnell" in MODEL else ((768, 1344), None)):  # ask for portrait; if the model refuses the size, take its default
        for wait in (0, 4, 12):
            if wait:
                time.sleep(wait)
            try:
                r = _call(full[:2000], seed, size)
            except requests.RequestException:
                continue
            if r.status_code == 200:
                res = (r.json() or {}).get("result") or {}
                img = res.get("image") if isinstance(res, dict) else None
                if img:
                    path.write_bytes(base64.b64decode(img))
                    return True
            if r.status_code == 400:
                print("   AI picture: request not accepted:", r.text[:300])
                break
            if r.status_code in (401, 403):
                print("   AI picture: Cloudflare key not accepted:", r.text[:160])
                return False
            print("   AI picture: try again,", r.status_code, r.text[:400])
    return False


def fetch(script, workdir):
    """One AI picture per scene. Returns [(path, credit)] or None where a scene failed."""
    out = []
    for i, scene in enumerate(script["scenes"]):
        prompt = scene.get("ai_prompt") or ", ".join(scene.get("image_queries", [])[:2])
        p = workdir / f"ai_{i:02d}.jpg"
        ok = generate(prompt, p, seed=1000 + i)
        print(f"   scene {i + 1}: AI picture {'made' if ok else 'failed'}")
        out.append((p, {"title": f"AI scene {i + 1}", "author": "AI-generated", "licence": "Cloudflare Workers AI (FLUX.1)",
                        "page": "", "ai": True}) if ok else None)
    return out
