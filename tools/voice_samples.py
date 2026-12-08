"""Make short voice samples (free edge-tts) so the owner can pick a voice tune by ear.

Each line of VARIANTS is (file name, voice, rate, pitch). Output: out/voice/*.mp3
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from tts import _speak  # noqa: E402

TEXT = ("पापा का बर्थडे है, और गिफ़्ट फिर से वही घड़ी या शर्ट? "
        "इस बार दीजिए ऐसा हुडी, जो सिर्फ़ उन्हीं के लिए बना हो। "
        "अपनी फ़ोटो भेजिए, हम प्रिंट कर देंगे। ऑर्डर कीजिए alvax.in पर!")

VARIANTS = [
    ("1-madhur-now", "hi-IN-MadhurNeural", "+22%", "+0Hz"),
    ("2-madhur-bright", "hi-IN-MadhurNeural", "+25%", "+8Hz"),
    ("3-madhur-young", "hi-IN-MadhurNeural", "+28%", "+15Hz"),
    ("4-madhur-punchy", "hi-IN-MadhurNeural", "+32%", "+10Hz"),
    ("5-madhur-deep-fast", "hi-IN-MadhurNeural", "+28%", "-5Hz"),
]


def main():
    os.makedirs("out/voice", exist_ok=True)
    for name, voice, rate, pitch in VARIANTS:
        path = f"out/voice/{name}.mp3"
        for attempt in range(4):
            try:
                asyncio.run(_speak(TEXT, voice, rate, pitch, path))
                print("made", path, voice, rate, pitch)
                break
            except Exception as e:
                print("retry", name, str(e)[:100])
                import time
                time.sleep(10 * (attempt + 1))


if __name__ == "__main__":
    main()
