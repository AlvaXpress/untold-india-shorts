"""Soft cinematic background pad, generated from scratch with ffmpeg.

Made entirely by math (sine waves + filtered noise), so it is 100% copyright-free.
Each video gets a different key and chord pair (seeded by the script id).
"""
import random

from common import run

# (root chord, second chord) as frequencies in Hz — calm minor-key moods
MOODS = [
    ([146.83, 220.00, 293.66, 349.23], [116.54, 174.61, 233.08, 293.66]),  # Dm -> Bb
    ([130.81, 196.00, 261.63, 311.13], [103.83, 155.56, 207.65, 261.63]),  # Cm -> Ab
    ([110.00, 164.81, 220.00, 261.63], [87.31, 130.81, 174.61, 220.00]),   # Am -> F
    ([123.47, 185.00, 246.94, 293.66], [98.00, 146.83, 196.00, 246.94]),   # Bm -> G
    ([164.81, 246.94, 329.63, 392.00], [130.81, 196.00, 261.63, 329.63]),  # Em -> C
]


def _chord(freqs, rnd):
    parts = []
    for f in freqs:
        lfo = rnd.uniform(0.05, 0.12)
        ph = rnd.uniform(0, 6.28)
        detune = f * 1.003  # slight chorus
        parts.append(f"(sin(2*PI*{f:.2f}*t)+0.6*sin(2*PI*{detune:.2f}*t))"
                     f"*(0.6+0.4*sin(2*PI*{lfo:.3f}*t+{ph:.2f}))")
    return "(" + "+".join(parts) + ")"


def make_ambient(seconds, seed, out_path):
    rnd = random.Random(seed)
    a, b = rnd.choice(MOODS)
    cycle = rnd.choice([14, 16, 18])
    w = f"(0.5+0.5*cos(2*PI*t/{cycle}))"  # smooth crossfade between the 2 chords
    expr = f"0.05*({_chord(a, rnd)}*{w}+{_chord(b, rnd)}*(1-{w}))"
    dur = seconds + 1
    fc = (f"aevalsrc='{expr}':s=44100:d={dur:.2f},"
          f"lowpass=f=1400,aecho=0.8:0.6:180|420:0.35|0.2,"
          f"afade=t=in:d=2,afade=t=out:st={max(0, dur - 2.5):.2f}:d=2.5[pad];"
          f"anoisesrc=c=pink:a=0.02:d={dur:.2f},lowpass=f=600,highpass=f=80[air];"
          f"[pad][air]amix=inputs=2:normalize=0,aformat=channel_layouts=stereo,"
          f"loudnorm=I=-20:TP=-2[out]")
    run(["ffmpeg", "-y", "-filter_complex", fc, "-map", "[out]", "-ar", "44100",
         "-c:a", "libmp3lame", "-q:a", "4", str(out_path)])
    return out_path
