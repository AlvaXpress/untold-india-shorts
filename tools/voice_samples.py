"""Make short voice samples so the owner can pick a voice by ear. Nothing is posted.

- edge-tts (free, no key): Hindi voices and Microsoft "multilingual" male voices.
- Gemini TTS (free tier, uses the GEMINI_API_KEY secret, about 10 requests a day):
  voices that can be told HOW to speak, e.g. like a playful desi best friend.
Output: out/voice/*.mp3
"""
import asyncio
import base64
import os
import subprocess
import sys
import time

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from tts import _speak  # noqa: E402

TEXT = ("पापा का बर्थडे है, और गिफ़्ट फिर से वही घड़ी या शर्ट? "
        "इस बार दीजिए ऐसा हुडी, जो सिर्फ़ उन्हीं के लिए बना हो। "
        "अपनी फ़ोटो भेजिए, हम प्रिंट कर देंगे। ऑर्डर कीजिए alvax.in पर!")

EDGE = [
    ("e1-madhur-punchy", "hi-IN-MadhurNeural", "+32%", "+10Hz"),
    ("e2-andrew-multi", "en-US-AndrewMultilingualNeural", "+15%", "+0Hz"),
    ("e3-brian-multi", "en-US-BrianMultilingualNeural", "+15%", "+0Hz"),
    ("e4-william-multi", "en-AU-WilliamMultilingualNeural", "+15%", "+0Hz"),
]

STYLE = ("Read this Hindi Instagram reel line like a funny, witty young Indian guy talking to his "
         "best friend: playful, energetic, warm desi tone, quick pace, natural Hindi pronunciation: ")
GEMINI = [("g1-gemini-puck", "Puck"), ("g2-gemini-fenrir", "Fenrir"), ("g3-gemini-orus", "Orus")]


def edge_samples():
    for name, voice, rate, pitch in EDGE:
        for attempt in range(4):
            try:
                words = asyncio.run(_speak(TEXT, voice, rate, pitch, f"out/voice/{name}.mp3"))
                print("made", name, voice, "| word timings:", len(words))
                break
            except Exception as e:
                print("retry", name, str(e)[:100])
                time.sleep(10 * (attempt + 1))


def gemini_model(key):
    r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                     params={"key": key, "pageSize": 1000}, timeout=30)
    r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", []) if "tts" in m["name"]]
    print("TTS models:", names)
    flash = [n for n in names if "flash" in n] or names
    return sorted(flash)[-1] if flash else None


def gemini_samples():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("No GEMINI_API_KEY; skipping Gemini samples")
        return
    model = gemini_model(key)
    print("Gemini TTS model:", model)
    if not model:
        return
    for name, voice in GEMINI:
        body = {"contents": [{"parts": [{"text": STYLE + TEXT}]}],
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                          params={"key": key}, json=body, timeout=180)
        if r.status_code != 200:
            print("gemini failed", name, r.status_code, r.text[:300])
        else:
            pcm = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            raw = f"out/voice/{name}.pcm"
            open(raw, "wb").write(pcm)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1",
                            "-i", raw, "-b:a", "128k", f"out/voice/{name}.mp3"], check=True)
            os.remove(raw)
            print("made", name, voice)
        time.sleep(25)  # free tier: about 3 requests a minute


def main():
    os.makedirs("out/voice", exist_ok=True)
    edge_samples()
    gemini_samples()


if __name__ == "__main__":
    main()
