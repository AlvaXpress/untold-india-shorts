"""Music bed and sound effects for the facts reel, all synthesised here (no copyright)."""
import numpy as np

SR = 44100
rng = np.random.default_rng(5)


def _lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def whoosh(d=0.5):
    n = int(SR * d)
    t = np.linspace(0, 1, n)
    x = rng.normal(size=n)
    x = _lp(x, 9) - _lp(x, 60)
    return x * np.sin(np.pi * t) ** 2 * 0.9


def clack():
    n = int(SR * 0.035)
    t = np.arange(n) / SR
    return (rng.normal(size=n) * 0.5 + np.sin(2 * np.pi * 1900 * t)) * np.exp(-t * 190) * 0.45


def boom(d=2.6):
    t = np.arange(int(SR * d)) / SR
    f = 34 + 60 * np.exp(-t * 7)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.9)
    return x * 1.3 + _lp(rng.normal(size=len(t)), 40) * np.exp(-t * 3.2) * 2.2


def ping():
    t = np.arange(int(SR * 0.9)) / SR
    return (np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-t * 6) * 0.3


def rain(d):
    n = int(SR * d)
    x = rng.normal(size=n)
    x = (x - _lp(x, 6)) * 0.12
    f = int(SR * 0.4)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    return x


SFX = {"whoosh": whoosh, "clack": clack, "boom": boom, "ping": ping}


def music(total):
    """Curious, steady documentary pulse in A minor, 104 bpm."""
    n = int(SR * total)
    out = np.zeros((n + SR * 4, 2))
    beat = 60 / 104
    chords = [(110.0, (220, 261.63, 329.63, 493.88)), (87.31, (174.61, 220, 261.63, 392)),
              (130.81, (196, 261.63, 329.63, 493.88)), (98.0, (196, 246.94, 293.66, 440))]
    bar = 4 * beat
    for b in range(int(total / bar) + 1):
        root, ch = chords[b % 4]
        i0 = int(b * bar * SR)
        t = np.arange(int(SR * (bar + 0.8))) / SR
        env = np.clip(np.minimum(t / 0.5, (bar + 0.8 - t) / 0.8), 0, 1)
        for k, f in enumerate(ch):
            p = sum(np.sin(2 * np.pi * f * d * t + k) for d in (0.997, 1.003)) * env * 0.035
            m = min(len(t), len(out) - i0)
            out[i0:i0 + m, k % 2] += p[:m]
            out[i0:i0 + m, 1 - k % 2] += p[:m] * 0.55
        for s in range(16):  # plucked sixteenths, thin at first and fuller later
            if b < 2 and s % 2:
                continue
            f = ch[(s * 3 + b) % 4] * (2 if s % 4 == 2 else 1)
            tt = np.arange(int(SR * 0.4)) / SR
            p = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 11) * (0.10 if s % 4 else 0.15)
            j = i0 + int(s * beat / 4 * SR)
            m = min(len(p), len(out) - j)
            pan = 0.5 + 0.3 * np.sin(s * 1.7)
            out[j:j + m, 0] += p[:m] * pan
            out[j:j + m, 1] += p[:m] * (1 - pan)
        for q in range(4):
            tt = np.arange(int(SR * 0.45)) / SR
            p = np.sin(2 * np.pi * np.cumsum(root / 2 + 50 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 6) * 0.32
            j = i0 + int(q * beat * SR)
            m = min(len(p), len(out) - j)
            out[j:j + m] += p[:m, None]
    out = out[:n]
    d = int(0.29 * SR)
    out[d:] += out[:-d, ::-1] * 0.28
    f = int(SR * 1.6)
    out[-f:] *= np.linspace(1, 0, f)[:, None]
    return out / np.abs(out).max()
