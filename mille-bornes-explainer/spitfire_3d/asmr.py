"""ASMR-style soundtrack for the 3D preview: soft close-mic narration + synthesised plastic/foley sounds
(clicks, slides, cloth rustle, paintbrush strokes) panned to where the parts are. No music, quiet room tone.
All sounds are generated here from noise and sine partials (no samples)."""
import os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import timeline
from engine import mix

SR = 48000
rng = np.random.default_rng(11)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def noise(n, seed=None):
    return (np.random.default_rng(seed).standard_normal(n) if seed is not None else rng.standard_normal(n)).astype(np.float64)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-t / d)


def click(seed=1, size=1.0):
    """Plastic part seating: crisp transient + ringing resonances + soft body thump."""
    n = int(0.22 * SR); t = np.arange(n) / SR
    tr = bp(noise(n, seed), 2500, 8000) * env(n, 0.0004, 0.004) * 1.4
    ring = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in ((2310, .35, 0), (3720, .25, 1), (5150, .12, 2))) * np.exp(-t / 0.02)
    body = np.sin(2 * np.pi * (150 + 90 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.035) * 0.6
    x = (tr + ring * 0.7 + body) * size
    return (x / np.max(np.abs(x)) * 0.9).astype(np.float32)


def tap(seed=2):
    n = int(0.12 * SR); t = np.arange(n) / SR
    x = lp(noise(n, seed), 900) * env(n, 0.001, 0.02) + np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.03) * 0.5
    return (x / np.max(np.abs(x)) * 0.6).astype(np.float32)


def slide(dur=0.6, seed=3):
    """Plastic gliding over a rubber mat: band noise with friction texture."""
    n = int(dur * SR); t = np.arange(n) / SR
    base = bp(noise(n, seed), 1200, 5200)
    tex = 0.6 + 0.4 * np.abs(lp(noise(n, seed + 1), 90, 1)) * 6
    win = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6
    x = base * tex * win
    return (x / np.max(np.abs(x)) * 0.45).astype(np.float32)


def rustle(dur=0.9, seed=4):
    """Soft cloth / small-part handling."""
    n = int(dur * SR)
    gate = lp(np.abs(noise(n, seed + 1)) ** 3, 25, 1)
    gate = gate / gate.max()
    x = bp(noise(n, seed), 700, 6500) * gate * np.sin(np.pi * np.arange(n) / n) ** 0.7
    return (x / np.max(np.abs(x)) * 0.45).astype(np.float32)


def brush(dur=0.55, seed=5):
    """Soft paintbrush stroke: airy high noise with bristle crackle."""
    n = int(dur * SR); t = np.arange(n) / SR
    air = bp(noise(n, seed), 3000, 11000) * (np.sin(np.pi * t / dur) ** 1.4)
    crack = (np.random.default_rng(seed + 9).random(n) > 0.9985).astype(float)
    crack = hp(lp(np.convolve(crack, np.hanning(40), "same"), 9000), 1500) * 6 * np.sin(np.pi * t / dur)
    x = air * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) + crack
    return (x / np.max(np.abs(x)) * 0.5).astype(np.float32)


def pan(x, p, itd=0.0005):
    """Equal-power pan with a small inter-aural delay and head-shadow dulling on the far ear. p in [-1, 1]."""
    th = (p + 1) * np.pi / 4
    gl, gr = np.cos(th), np.sin(th)
    d = int(abs(p) * itd * SR)
    far_dull = lp(x, 7000 + 5000 * (1 - abs(p)), 1)
    L, R = x * gl, x * gr
    if p > 0:
        L = np.concatenate([np.zeros(d), far_dull * gl])[: len(x)]
    elif p < 0:
        R = np.concatenate([np.zeros(d), far_dull * gr])[: len(x)]
    return np.stack([L, R], axis=1).astype(np.float32)


def put(buf, st, at):
    a = int(round(at * SR))
    n = min(len(st), len(buf) - a)
    if n > 0 and a >= 0:
        buf[a:a + n] += st[:n]


def build(out_path="out/asmr_soundtrack.wav"):
    tl, T = timeline.load()
    n = int((T["dur"] + 0.3) * SR)
    foley = np.zeros((n, 2), np.float32)
    ev = []  # (time, mono sound, pan, gain)
    # step 1: panels lift, hover, then lower and seat (left/right)
    for sg, s in ((-1, 10), (1, 20)):
        ev += [(T["lift"] + 0.15 + (0.05 if sg > 0 else 0), slide(0.55, s), sg * 0.6, 0.6)]
        ev += [(T["drop1"] + 0.02 + (0.06 if sg > 0 else 0), slide(0.7, s + 1), sg * 0.6, 0.55)]
    ev += [(T["land1"] - 0.02, click(1, 1.0), -0.6, 0.95), (T["land1"] + 0.07, click(2, 0.95), 0.6, 0.95)]
    # step 2: pilot handled (rustle), set onto the seat on the right
    ev += [(T["step2"] + 0.45, rustle(0.9, 31), 0.6, 0.8), (T["step2"] + 0.5, tap(32), 0.6, 0.5)]
    ev += [(T["drop2"] + 0.0, slide(0.6, 33), 0.65, 0.4), (T["land2"] - 0.02, click(3, 0.7), 0.65, 0.8), (T["land2"] + 0.03, tap(34), 0.65, 0.6)]
    # tip: paintbrush strokes on the pilot while the tip is spoken
    k = 0
    t0 = T["tip0"] + 0.5
    while t0 < T["tip1"] - 0.2:
        ev += [(t0, brush(0.5 + 0.1 * (k % 2), 40 + k), 0.55 + 0.1 * (k % 3), 0.55)]
        t0 += 0.7; k += 1
    # step 3: seat carried across to the slot, set down
    ev += [(T["seatup"] + 0.0, tap(50), 0.6, 0.5), (T["seatup"] + 0.1, slide(0.8, 51), 0.2, 0.5)]
    ev += [(T["land3"] - 0.02, click(4, 1.0), 0.0, 1.0), (T["land3"] + 0.04, tap(52), 0.0, 0.7)]
    for t, snd, p, g in ev:
        put(foley, pan(snd * g, p), t)
    # room tone: very quiet pink-ish noise with a slow breath-like swell
    rt = lp(noise(n, 77), 2500, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(n) / SR / 7.0 + 1.0))
    room = np.stack([rt, np.roll(rt, 240)], axis=1).astype(np.float32) * 0.0055
    # voice: soft, close-mic feel (proximity warmth, tamed sibilance)
    v = mix.load_24k_as_48k(os.path.join(os.path.dirname(HERE), "spitfire_preview", "audio", "narration", "sp01.wav")).astype(np.float64)
    v = v + 0.45 * lp(v, 220) - 0.15 * hp(v, 6500)
    v = lp(v, 11000)
    vst = np.zeros((n, 2), np.float32)
    put(vst, np.stack([v, v], axis=1).astype(np.float32) * 0.9, 0.0)
    out = vst + foley * 0.55 + room
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    sf.write("out/asmr_raw.wav", out, SR, subtype="FLOAT")
    mix.loudnorm("out/asmr_raw.wav", out_path, target=-16.0, tp=-1.5)
    os.remove("out/asmr_raw.wav")
    print("asmr soundtrack", mix.measure(out_path))
    return out_path


if __name__ == "__main__":
    build()
