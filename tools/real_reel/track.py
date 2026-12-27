"""Our own catchy instrumental for lyric reels: dhol, claps, bass, santoor and flute, written here note by note (no samples, no copyright).

make(bpm, lines, hits, tail) -> stereo float array. Each lyric line lasts 2 bars; hits = seconds of every sung word, which the santoor accents.
"""
import numpy as np

SR = 44100
CHORDS = [(50, (62, 66, 69)), (47, (62, 66, 71)), (43, (62, 67, 71)), (45, (61, 64, 69))]  # D, Bm, G, A
VERSE = [[74, 0, 78, 76, 74, 0, 71, 0, 74, 0, 76, 78, 76, 0, 0, 0], [74, 0, 78, 76, 74, 0, 71, 69, 71, 0, 74, 76, 74, 0, 0, 0]]
HOOK = [[81, 0, 81, 78, 0, 78, 76, 78, 79, 0, 78, 76, 73, 0, 76, 0], [81, 0, 83, 81, 0, 78, 76, 74, 76, 0, 78, 76, 74, 0, 0, 0]]  # eighth notes, 0 = rest


SHIFT = 0  # semitones up or down, set by make()


def hz(m):
    return 440 * 2 ** ((m + SHIFT - 69) / 12)


def make(bpm, lines, hits, tail, shift=0):
    global SHIFT
    SHIFT = shift
    rng, beat = np.random.default_rng(7), 60 / bpm
    n = int(SR * (lines * 8 * beat + tail))
    dry, wet, drums = (np.zeros((n + 4 * SR, 2), np.float32) for _ in range(3))

    def add(bus, t, x, g, pan=0.0):
        i = int(t * SR)
        bus[i:i + len(x), 0] += x * g * (1 - pan)
        bus[i:i + len(x), 1] += x * g * (1 + pan)

    def sec(d):
        return np.arange(int(SR * d)) / SR

    def santoor(m, d=1.1):
        t, f = sec(d), hz(m)
        return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 2.2 * k)) for k, a in ((1, 1), (2.003, .5), (3.01, .28), (4.02, .14), (5.4, .06))) * np.minimum(1, t * 700)

    def flute(m, d):
        t, f = sec(d + .12), hz(m)
        ph = 2 * np.pi * np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t * 4 - .4, 0, 1) - .03 * np.exp(-t * 45))) / SR
        breath = np.convolve(rng.normal(size=len(t)), np.ones(9) / 9, "same") * .05
        return (np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph) + breath) * np.minimum(1, t * 28) * np.clip((d + .12 - t) / .12, 0, 1)

    t = sec(.42)
    dha = np.sin(2 * np.pi * np.cumsum(62 + 85 * np.exp(-t * 26)) / SR) * np.exp(-t * 8)  # low side of the dhol
    kick = np.sin(2 * np.pi * np.cumsum(46 + 120 * np.exp(-t * 38)) / SR) * np.exp(-t * 10)
    t = sec(.13)
    tin = (np.sin(2 * np.pi * 415 * t) + .6 * np.sin(2 * np.pi * 668 * t) + .5 * np.diff(rng.normal(size=len(t) + 1))) * np.exp(-t * 46)  # stick side
    t = sec(.28)
    clap = np.diff(rng.normal(size=len(t) + 1)) * (np.exp(-t * 26) + .7 * np.exp(-np.abs(t - .012) * 300))
    shake = np.diff(rng.normal(size=int(SR * .06) + 1)) * np.exp(-sec(.06) * 70)
    for bar in range(lines * 2):
        t0, line, hook = bar * 4 * beat, bar // 2, bar >= lines  # the second half of the song is the hook
        root, chord = CHORDS[bar % 4]
        full = bar >= 2
        for b in range(4):
            add(drums, t0 + b * beat, kick, .62 if full or b % 2 == 0 else 0)
            if b % 2:
                add(drums, t0 + b * beat, clap, .13 if full else .08)
        for step, side, g in ((0, dha, .4), (1.5, dha, .32), (2.5, dha, .36), (.5, tin, .16), (1, tin, .2), (1.75, tin, .12), (2, tin, .2), (3, tin, .2), (3.25, tin, .12), (3.5, tin, .18)):
            if full:
                add(drums, t0 + (step + (.04 if step % .5 else 0)) * beat, side, g * (1.15 if hook else 1), .25 if side is tin else 0)
        for k in range(8):
            add(drums, t0 + (k + .5) * beat / 2, shake, .05, -.35)
        if bar % 4 == 3:  # roll into the next part
            for k in range(6):
                add(drums, t0 + (3 + k / 6) * beat, tin, .08 + .03 * k, .1)
        for k, d in ((0, .8), (1.5, .5), (2.5, .5), (3.5, .4)):
            x = sec(d * beat)
            f = hz(root - 12 if root > 47 else root)
            add(dry, t0 + k * beat, np.tanh(1.6 * (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x))) * np.minimum(1, x * 150) * np.clip((d * beat - x) / .05, 0, 1), .26)
        x = sec(4 * beat + .3)
        for m, p in zip(chord, (-.5, 0, .5)):
            pad = sum(np.sin(2 * np.pi * hz(m) * r * x + r * 40) for r in (.997, 1, 1.004)) / 3
            add(wet, t0, pad * np.minimum(1, x * 3) * np.clip((x[-1] - x) / .3, 0, 1), .07, p)
        for k in (.5, 1.5, 2.5, 3.5):  # off-beat plucks keep it moving
            for m in chord:
                add(wet, t0 + k * beat, santoor(m, .5), .03, .3)
        tune = (HOOK if hook else VERSE)[line % 2][bar % 2 * 8:][:8]
        for k, m in enumerate(tune):
            if m:
                add(wet, t0 + k * beat / 2, santoor(m), .17, -.12)
                if hook:
                    rest = next((j for j in range(k + 1, 8) if tune[j]), 8) - k
                    add(wet, t0 + k * beat / 2, flute(m, rest * beat / 2 * .95), .13, .12)
    for h in hits:
        add(wet, h, santoor(86, .5), .05, .4)
    end = lines * 8 * beat
    for k, m in enumerate((62, 66, 69, 74, 78)):  # last chord rings out
        add(wet, end + k * .035, santoor(m, 2.2), .16, (k - 2) * .2)
    add(drums, end, kick, .6), add(drums, end, clap, .12)
    room = sec(1.3)
    for c in (0, 1):  # small bright hall
        ir = rng.normal(size=len(room)) * np.exp(-room * 5.5)
        size = 1 << int(np.ceil(np.log2(len(wet) + len(ir))))
        tailing = np.fft.irfft(np.fft.rfft(wet[:, c], size) * np.fft.rfft(ir, size), size)[:len(wet)]
        wet[:, c] += .012 * tailing.astype(np.float32)
    pump = np.ones(len(dry), np.float32)  # music breathes with the kick
    if beat:
        phase = (np.arange(len(dry)) / SR % beat) / beat
        pump = (.62 + .38 * np.minimum(1, phase * 2.6)).astype(np.float32)
    out = ((dry * .8 + wet * 1.9) * pump[:, None] + drums * .85)[:n]  # tune in front, so it carries on phone speakers
    f = int(SR * .8)
    out[-f:] *= np.linspace(1, 0, f)[:, None]
    out = np.tanh(out / np.abs(out).max() * 1.9)
    return out / np.abs(out).max() * .62  # about -14 LUFS, the level Instagram plays at
