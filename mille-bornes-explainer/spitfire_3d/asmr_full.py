"""Full ASMR soundtrack for the 3D preview: intro + steps 1-3 + outro. Reuses the synth in asmr.py."""
import os, sys
import numpy as np
import soundfile as sf
import asmr
from asmr import SR, put, pan, click, tap, slide, rustle, brush, noise, lp, hp, bp, env
import timeline
from engine import mix


def tink(seed=60, f=3100):
    n = int(0.35 * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * f * 2.76 * t) * 0.25) * np.exp(-t / 0.06)
    x += bp(noise(n, seed), 3000, 9000) * env(n, 0.0005, 0.004) * 0.6
    return (x / np.max(np.abs(x)) * 0.5).astype(np.float32)


def snip(seed=61):
    n = int(0.12 * SR); t = np.arange(n) / SR
    x = bp(noise(n, seed), 3500, 10000) * env(n, 0.0004, 0.012) + np.sin(2 * np.pi * 5200 * t) * np.exp(-t / 0.015) * 0.3
    return (x / np.max(np.abs(x)) * 0.55).astype(np.float32)


def thud_soft(seed=62):
    n = int(0.2 * SR); t = np.arange(n) / SR
    x = lp(noise(n, seed), 600) * env(n, 0.002, 0.03) + np.sin(2 * np.pi * 85 * t) * np.exp(-t / 0.05) * 0.7
    return (x / np.max(np.abs(x)) * 0.6).astype(np.float32)


def bell(f=880.0, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t) + 0.2 * np.sin(2 * np.pi * f * 3.02 * t)) * np.exp(-t / 0.5)
    return (x / np.max(np.abs(x)) * 0.35).astype(np.float32)


def xpan(x):
    return float(np.clip(x / 0.95, -1, 1)) * 0.75


def intro_events(T):
    ev = []
    land = lambda w: w + 0.05
    ev += [(T["tool"] - 0.2, slide(1.1, 70), 0.0, 0.35)]
    for key, w, x, kind in (("cut", T["cut"], -0.78, "snip"), ("knife", T["knife"], -0.52, "tap"), ("cem", T["cem"], -0.26, "squish"),
                            ("p1", T["p1"], 0.26, "tink"), ("p2", T["p2"], 0.52, "tink"), ("p3", T["p3"], 0.78, "tink")):
        t0 = land(w); p = xpan(x)
        ev += [(t0, tap(80 + int(w * 7)), p, 0.8)]
        if kind == "snip":
            ev += [(t0 + 0.28, snip(1), p, 0.9), (t0 + 0.44, snip(2), p, 0.8)]
        elif kind == "tink":
            ev += [(t0 + 0.01, tink(63 + int(x * 10), 2800 + 500 * (x > 0.4)), p, 0.7)]
        elif kind == "squish":
            ev += [(t0 + 0.06, rustle(0.25, 90), p, 0.35)]
    return ev


def sp01_events(T):
    ev = []
    for sg, s in ((-1, 10), (1, 20)):
        ev += [(T["lift"] + 0.15 + (0.05 if sg > 0 else 0), slide(0.55, s), sg * 0.6, 0.6)]
        ev += [(T["drop1"] + 0.02 + (0.06 if sg > 0 else 0), slide(0.7, s + 1), sg * 0.6, 0.55)]
    ev += [(T["land1"] - 0.02, click(1, 1.0), -0.6, 0.95), (T["land1"] + 0.07, click(2, 0.95), 0.6, 0.95)]
    ev += [(T["step2"] + 0.45, rustle(0.9, 31), 0.6, 0.8), (T["step2"] + 0.5, tap(32), 0.6, 0.5)]
    ev += [(T["drop2"], slide(0.6, 33), 0.65, 0.4), (T["land2"] - 0.02, click(3, 0.7), 0.65, 0.8), (T["land2"] + 0.03, tap(34), 0.65, 0.6)]
    k, t0 = 0, T["tip0"] + 0.5
    while t0 < T["tip1"] - 0.2:
        ev += [(t0, brush(0.5 + 0.1 * (k % 2), 40 + k), 0.55 + 0.1 * (k % 3), 0.55)]; t0 += 0.7; k += 1
    ev += [(T["seatup"], tap(50), 0.6, 0.5), (T["seatup"] + 0.1, slide(0.8, 51), 0.2, 0.5)]
    ev += [(T["land3"] - 0.02, click(4, 1.0), 0.0, 1.0), (T["land3"] + 0.04, tap(52), 0.0, 0.7)]
    return ev


def sp02_events(T):
    """Steps 4-5: halves set down, dry-fit close and open, cement brush, press, wing slide, fuselage landing."""
    ev = []
    ev += [(0.55, tap(200), -0.45, 0.6), (0.68, tap(201), 0.45, 0.6)]                      # halves set down on the mat
    ev += [(T["halves"] + 0.1, rustle(0.5, 202), 0.0, 0.3)]                                 # picking them up
    ev += [(T["fit"] - 0.1, slide(0.9, 203), 0.0, 0.45)]                                    # halves swing together
    ev += [(T["fit"] + 0.82, click(204, 0.55), 0.0, 0.7), (T["fit"] + 0.88, tap(205), 0.0, 0.4)]   # edges meet: soft tck
    ev += [(T["edges"] + 0.25, slide(0.9, 206), 0.0, 0.4)]                                  # opened again
    k, t0 = 0, T["brush"] + 0.1
    while t0 < T["edge2"] + 0.2:                                                            # brush strokes along the seam
        ev += [(t0, brush(0.5 + 0.1 * (k % 2), 210 + k), 0.2 + 0.1 * (k % 3), 0.6)]; t0 += 0.62; k += 1
    ev += [(T["press"] - 0.1, slide(0.8, 220), 0.0, 0.45)]
    ev += [(T["press"] + 0.68, click(221, 0.9), 0.0, 0.95), (T["press"] + 0.72, tap(222), 0.0, 0.6), (T["press"] + 0.95, rustle(0.4, 223), 0.0, 0.25)]
    ev += [(T["s5"] + 0.1, slide(1.3, 224), 0.5, 0.45)]                                     # wing slides in
    ev += [(T["s5"] + 0.2, rustle(0.6, 225), 0.0, 0.3), (T["lower"] + 0.5, slide(1.8, 226), 0.0, 0.4)]   # fuselage rises, centres, lowers
    ev += [(T["seat"] - 0.02, click(227, 1.0), 0.0, 1.0), (T["seat"] + 0.04, tap(228), 0.0, 0.8), (T["seat"] + 0.1, thud_soft(229), 0.0, 0.5)]
    ev += [(T["down"] + 0.15, tap(230), 0.0, 0.35), (T["down"] + 0.5, click(231, 0.6), 0.0, 0.5)]
    return ev


def outro_events(T):
    ev = []
    for i in range(3):
        ev += [(T["a0"] + 0.3 + (T["a1"] - T["a0"] - 0.9) * i / 3 + 0.05, tap(120 + i), -0.6, 0.35)]
    ev += [(T["nxt"] - 0.3, slide(1.2, 71), 0.0, 0.35)]
    land = lambda w: w + 0.05
    if "fus" in T:
        ev += [(land(T["fus"]), thud_soft(1), xpan(-0.78), 0.8), (land(T["fus"]) + 0.02, click(7, 0.5), xpan(-0.78), 0.5)]
    ev += [(land(T["wheels"]), thud_soft(2), xpan(-0.26), 0.95), (land(T["wheels"]) + 0.16, thud_soft(3), xpan(-0.26), 0.35)]
    ev += [(land(T["prop"]), tap(130), xpan(0.26), 0.7)] + [(land(T["prop"]) + 0.07 * k, tink(140 + k, 3600 + 300 * k), xpan(0.26), 0.35) for k in (1, 2, 3)]
    ev += [(land(T["dec"]), rustle(0.35, 150), xpan(0.78), 0.55), (land(T["dec"]) + 0.02, tap(151), xpan(0.78), 0.3)]
    ev += [(T["thanks"] + 0.05, bell(784, 1.8), 0.0, 0.7), (T["thanks"] + 0.18, bell(1175, 1.5), 0.0, 0.35)]
    return ev


def voice(path):
    v = mix.load_24k_as_48k(path).astype(np.float64)
    v = v + 0.45 * lp(v, 220) - 0.15 * hp(v, 6500)
    return lp(v, 11000).astype(np.float32)


def build(out_path="out/asmr_full_soundtrack.wav"):
    G = timeline.load_all()
    dur = G["total"] / G["fps"]
    n = int((dur + 0.3) * SR)
    foley = np.zeros((n, 2), np.float32); vst = np.zeros((n, 2), np.float32)
    fn = {"sp00": intro_events, "sp01": sp01_events, "sp02": sp02_events, "o3d": outro_events}
    for sc in G["scenes"]:
        for t, snd, p, g in fn[sc["id"]](sc["T"]):
            put(foley, pan(snd * g, p), sc["start"] + t)
        v = voice(sc["wav"])
        put(vst, np.stack([v, v], axis=1) * 0.9, sc["start"])
    rt = lp(noise(n, 77), 2500, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(n) / SR / 7.0 + 1.0))
    room = np.stack([rt, np.roll(rt, 240)], axis=1).astype(np.float32) * 0.0055
    out = vst + foley * 0.55 + room
    # gentle fade in/out so the dips to black are matched by the sound
    f_in, f_out = int(0.3 * SR), int(0.5 * SR)
    out[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    end = int(dur * SR)
    out[end - f_out:end] *= np.linspace(1, 0, f_out)[:, None]
    out[end:] = 0
    sf.write("out/asmr_full_raw.wav", out, SR, subtype="FLOAT")
    mix.loudnorm("out/asmr_full_raw.wav", out_path, target=-16.0, tp=-1.5)
    os.remove("out/asmr_full_raw.wav")
    print("full soundtrack", dur, mix.measure(out_path))


if __name__ == "__main__":
    build()
