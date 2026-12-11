"""Soft music-box + string pad arrangement of "Silent Night" (Franz Gruber, 1818: public domain).

Synthesised from scratch with numpy, so the recording is original and copyright-free.
Usage: python music.py out.wav [seconds]
"""
import sys
import wave

import numpy as np

SR = 44100
BEAT = 0.5  # seconds per quarter note

N = {"C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
     "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46}

MELODY = [("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3), ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
          ("D5", 2), ("D5", 1), ("B4", 3), ("C5", 2), ("C5", 1), ("G4", 3),
          ("A4", 2), ("A4", 1), ("C5", 1.5), ("B4", .5), ("A4", 1), ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
          ("A4", 2), ("A4", 1), ("C5", 1.5), ("B4", .5), ("A4", 1), ("G4", 1.5), ("A4", .5), ("G4", 1), ("E4", 3),
          ("D5", 2), ("D5", 1), ("F5", 1.5), ("D5", .5), ("B4", 1), ("C5", 3), ("E5", 3),
          ("C5", 1), ("G4", 1), ("E4", 1), ("G4", 1.5), ("F4", .5), ("D4", 1), ("C4", 6)]
# one chord per bar (3 beats)
CHORDS = ["C", "C", "C", "C", "G", "G", "C", "C", "F", "F", "C", "C", "F", "F", "C", "C", "G", "G", "C", "C",
          "C", "G", "C", "C"]
CH = {"C": [130.81, 196.00, 261.63, 329.63], "G": [98.00, 146.83, 196.00, 246.94], "F": [87.31, 174.61, 220.00, 261.63]}


def bell(f, dur):
    t = np.arange(int(SR * (dur + 1.8))) / SR
    env = np.exp(-t * 2.2) * np.minimum(1, t / 0.006)
    tone = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
            + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 5) + 0.05 * np.sin(2 * np.pi * 4.2 * f * t) * np.exp(-t * 8))
    return tone * env


def pad(freqs, dur):
    t = np.arange(int(SR * dur)) / SR
    x = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
            for f in freqs)
    a = min(0.8, dur / 3)
    env = np.minimum(1, np.minimum(t / a, (dur - t) / a))
    return x * np.clip(env, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t))


def reverb(x):
    out = x.copy()
    for d, g in ((0.031, .35), (0.047, .3), (0.083, .25), (0.127, .2), (0.211, .15), (0.293, .12), (0.41, .08)):
        n = int(d * SR)
        out[n:] += g * x[:-n]
    return out


def make(seconds=None):
    global BEAT, MELODY, CHORDS
    beats = sum(d for _, d in MELODY)
    if seconds and seconds > beats * 0.62 + 2:  # long video: play the carol twice
        MELODY, CHORDS, beats = MELODY * 2, CHORDS * 2, beats * 2
    if seconds:
        BEAT = min(0.62, max(0.42, (seconds - 2) / beats))
    total = sum(d for _, d in MELODY) * BEAT + 3
    L = int(SR * total)
    mel = np.zeros(L)
    t0 = 0.0
    for note, d in MELODY:
        s = bell(N[note], d * BEAT)
        i = int(t0 * SR)
        mel[i:i + len(s)] += s[:L - i]
        t0 += d * BEAT
    pads = np.zeros(L)
    for k, c in enumerate(CHORDS):
        s = pad(CH[c], 3 * BEAT + 0.6)
        i = int(k * 3 * BEAT * SR)
        pads[i:i + len(s)] += s[:L - i]
    mix = 0.55 * mel / np.abs(mel).max() + 0.22 * pads / np.abs(pads).max()
    mix = reverb(mix)
    if seconds:
        mix = mix[:int(SR * seconds)]
        f = int(SR * 2.5)
        mix[-f:] *= np.linspace(1, 0, f)
    mix = mix / np.abs(mix).max() * 0.8
    st = np.stack([mix, np.roll(mix, int(0.012 * SR)) * 0.95], 1)
    return (st * 32767).astype(np.int16)


if __name__ == "__main__":
    data = make(float(sys.argv[2]) if len(sys.argv) > 2 else None)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
    print("music", len(data) / SR, "s")
