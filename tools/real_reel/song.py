"""Cuts a freely licensed track for a reel: starts on the beat, loud (about -9.5 LUFS), 60 seconds long.

  python tools/real_reel/song.py <track.mp3> <start second> <out.mp3>
"""
import json
import re
import subprocess
import sys

src, start, out = sys.argv[1:]
cut = ["ffmpeg", "-y", "-hide_banner", "-ss", start, "-t", "60", "-i", src]
gain = 0
for _ in range(4):  # a limiter eats a little loudness, so measure and correct
    chain = f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled"
    log = subprocess.run([*cut, "-af", chain + ",ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain += -9.5 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
subprocess.run([*cut, "-v", "error", "-map_metadata", "0", "-af", chain, "-ar", "44100", "-ac", "2", "-b:a", "256k", out], check=True)
print(json.dumps({"gain": round(gain, 2)}), re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
