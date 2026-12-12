"""Original background music, synthesised from code (no samples): a light, bouncy road-trip loop.

96 BPM, I–vi–IV–V in F major with a soft pad, plucked arpeggio, sine bass and brushed percussion.
Deterministic: same parameters -> bit-identical output.
"""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
BPM = 96
BEAT = 60.0 / BPM
BAR = 4 * BEAT

# chord tones (MIDI) per bar: F, Dm, Bb, C  (then a variation bar set)
PROG = [
    [53, 57, 60, 65], [50, 57, 62, 65], [46, 58, 62, 65], [48, 55, 60, 64],
    [53, 57, 60, 65], [50, 57, 62, 65], [46, 58, 62, 65], [48, 55, 60, 67],
]
ROOTS = [41, 38, 34, 36, 41, 38, 34, 36]


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _lp(x, f):
    return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)


def _hp(x, f):
    return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)


def _add(buf, x, at):
    a = int(at * SR)
    if a >= len(buf):
        return
    n = min(len(x), len(buf) - a)
    buf[a:a + n] += x[:n]


def pluck(freq, dur=0.5, bright=1.0):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for k, a in ((1, 1.0), (2, 0.45 * bright), (3, 0.2 * bright), (4, 0.1 * bright)):
        x += a * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (5 + 3 * k))
    return x * np.clip(t / 0.003, 0, 1)


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            # soft saw approximation (first 6 harmonics)
            for k in range(1, 7):
                x += np.sin(2 * np.pi * ff * k * t + k) / k * 0.12
    env = np.clip(t / 0.35, 0, 1) * np.clip((dur - t) / 0.35, 0, 1)
    return _lp(x * env, 1400)


def bass(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
    return x * np.clip(t / 0.01, 0, 1) * np.exp(-t * 2.2)


def kick():
    t = np.arange(int(0.25 * SR)) / SR
    f = 50 + 70 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16)


def shaker(seed):
    t = np.arange(int(0.07 * SR)) / SR
    n = np.random.default_rng(seed).standard_normal(len(t))
    return _hp(n, 6000) * np.exp(-t * 60)


def snap(seed):
    t = np.arange(int(0.12 * SR)) / SR
    n = np.random.default_rng(seed).standard_normal(len(t))
    return sosfilt(butter(2, [1200, 5000], btype="band", fs=SR, output="sos"), n) * np.exp(-t * 35)


def render(duration, seed=7):
    """Render `duration` seconds of music; ends with a 2 s fade."""
    n_bars = int(np.ceil(duration / BAR)) + 1
    buf = np.zeros(int((n_bars * BAR + 2) * SR))
    arp_pattern = [0, 1, 2, 3, 2, 1, 2, 3]
    for b in range(n_bars):
        bt = b * BAR
        chord = PROG[b % 8]
        _add(buf, pad([mtof(m + 12) for m in chord[1:]], BAR + 0.3) * 0.22, bt)
        root = mtof(ROOTS[b % 8])
        _add(buf, bass(root, BEAT * 1.9) * 0.55, bt)
        _add(buf, bass(root, BEAT * 1.9) * 0.45, bt + 2 * BEAT)
        _add(buf, bass(root * 1.5, BEAT * 0.9) * 0.3, bt + 3.5 * BEAT)
        for i, idx in enumerate(arp_pattern):
            m = chord[idx] + 24
            vel = 0.22 if i % 2 == 0 else 0.15
            _add(buf, pluck(mtof(m), 0.45, 0.8) * vel, bt + i * BEAT / 2)
        for beat in range(4):
            if beat in (0, 2):
                _add(buf, kick() * 0.45, bt + beat * BEAT)
            if beat in (1, 3):
                _add(buf, snap(b * 10 + beat) * 0.12, bt + beat * BEAT)
            for half in (0, 1):
                _add(buf, shaker(b * 100 + beat * 2 + half) * (0.06 if half else 0.035),
                     bt + beat * BEAT + half * BEAT / 2)
    out = buf[: int(duration * SR)]
    fade = min(int(2.0 * SR), len(out))
    out[-fade:] *= np.linspace(1, 0, fade)
    fin = min(int(0.5 * SR), len(out))
    out[:fin] *= np.linspace(0, 1, fin)
    out = out / (np.max(np.abs(out)) or 1) * 0.8
    return out.astype(np.float32)
