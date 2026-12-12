"""Original procedurally synthesised sound effects (no samples, no third-party audio).

Every effect is a deterministic function returning mono float32 at 48 kHz, peak ~0.9.
"""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _band(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return sosfilt(sos, x)


def _lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def _norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1.0
    return (x / m * peak).astype(np.float32)


def flick(seed=1, dur=0.07):
    t = _t(dur)
    x = _band(_noise(len(t), seed), 1800, 7000) * np.exp(-t * 70)
    click = _band(_noise(len(t), seed + 99), 300, 1500) * np.exp(-t * 300) * 0.6
    return _norm(x + click)


def swish(seed=2, dur=0.22):
    """Card sliding through the air / across felt."""
    t = _t(dur)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    n = _noise(len(t), seed)
    # two bands crossfaded to suggest a sweep
    lo = _band(n, 900, 3000)
    hi = _band(n, 3000, 8000)
    sweep = t / dur
    x = (lo * (1 - sweep) + hi * sweep) * env
    tail = np.zeros_like(x)
    f = flick(seed + 7, 0.05)
    tail[-len(f):] += f * 0.5
    return _norm(x + tail, 0.8)


def deal(seed=3):
    return swish(seed, 0.16)


def riffle(seed=4, dur=1.0, n=34):
    """Riffle shuffle: accelerating train of tiny flicks, then a bridge 'brrrp'."""
    out = np.zeros(int(dur * SR) + SR // 10, np.float32)
    rng = np.random.default_rng(seed)
    for i in range(n):
        p = i / n
        when = (p ** 0.8) * dur * 0.75
        f = flick(seed * 100 + i, 0.03) * (0.5 + 0.5 * rng.random())
        a = int(when * SR)
        out[a:a + len(f)] += f
    bridge = _t(0.22)
    b = _band(_noise(len(bridge), seed + 5), 500, 4000) * np.exp(-bridge * 9)
    a = int(dur * 0.78 * SR)
    out[a:a + len(b)] += b * 0.8
    return _norm(out, 0.85)


def whoosh(seed=5, dur=0.45):
    t = _t(dur)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    n = _noise(len(t), seed)
    x = _band(n, 300, 2500) * env
    return _norm(x, 0.7)


def pop(f0=520, f1=880, dur=0.11):
    t = _t(dur)
    f = f0 + (f1 - f0) * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 30)
    return _norm(x, 0.8)


def chime(freq=880.0, dur=1.2):
    t = _t(dur)
    x = np.zeros_like(t)
    for k, a in ((1, 1.0), (2.01, 0.35), (3.02, 0.15), (4.2, 0.07)):
        x += a * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (3 + k * 1.5))
    att = np.clip(t / 0.004, 0, 1)
    return _norm(x * att, 0.7)


def ding_up(dur=0.9):
    """Two-note rising confirmation."""
    a = chime(784.0, dur)
    b = chime(1046.5, dur)
    out = np.zeros(len(a) + int(0.09 * SR), np.float32)
    out[: len(a)] += a
    out[int(0.09 * SR):] += b
    return _norm(out, 0.7)


def thud(dur=0.35):
    t = _t(dur)
    x = np.sin(2 * np.pi * (95 - 30 * t / dur) * t) * np.exp(-t * 14)
    x += _lp(_noise(len(t), 11), 600) * np.exp(-t * 30) * 0.5
    return _norm(x, 0.85)


def tick(seed=6):
    t = _t(0.02)
    return _norm(_band(_noise(len(t), seed), 2000, 9000) * np.exp(-t * 400), 0.5)


def tally(n=8, gap=0.05):
    out = np.zeros(int((n * gap + 0.1) * SR), np.float32)
    for i in range(n):
        p = pop(700 + 40 * i, 900 + 40 * i, 0.05) * 0.6
        a = int(i * gap * SR)
        out[a:a + len(p)] += p
    return _norm(out, 0.7)


def engine(dur=1.6, f=62.0, seed=8):
    """Small cartoon car engine pulling away."""
    t = _t(dur)
    freq = f * (1 + 0.5 * np.clip(t / dur, 0, 1))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.3
    x = _lp(x, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    env = np.clip(t / 0.1, 0, 1) * np.clip((dur - t) / 0.5, 0, 1)
    return _norm(x * env, 0.6)


def horn(dur=0.5):
    t = _t(dur)
    x = np.sign(np.sin(2 * np.pi * 415 * t)) + np.sign(np.sin(2 * np.pi * 523 * t))
    x = _lp(x, 2500) * np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.05, 0, 1)
    return _norm(x, 0.5)


def shield(dur=1.1):
    """Bright protective shimmer (arpeggiated major chord)."""
    out = np.zeros(int(dur * SR), np.float32)
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        c = chime(f, dur - i * 0.06)
        a = int(i * 0.06 * SR)
        n = min(len(c), len(out) - a)
        out[a:a + n] += c[:n] * 0.7
    return _norm(out, 0.75)


LIBRARY = {
    "flick": flick, "swish": swish, "deal": deal, "riffle": riffle, "whoosh": whoosh,
    "pop": pop, "chime": chime, "ding": ding_up, "thud": thud, "tick": tick, "tally": tally,
    "engine": engine, "horn": horn, "shield": shield,
}


def render(name, seed=None):
    fn = LIBRARY[name]
    if seed is not None:
        try:
            return fn(seed=seed)
        except TypeError:
            return fn()
    return fn()
