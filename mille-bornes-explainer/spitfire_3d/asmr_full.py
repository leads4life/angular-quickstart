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


def c03_events(T):
    ev = []
    for sx, k in ((-1, "l14"), (1, "l15")):
        t0 = T[k] - 0.2
        ev += [(t0, slide(0.6, 300 + sx), sx * 0.5, 0.45), (t0 + 0.95, click(301 + sx, 0.7), sx * 0.5, 0.85), (t0 + 1.0, tap(302 + sx), sx * 0.5, 0.5)]
    for sx, k in ((-1, "l19"), (1, "l20")):
        t0 = T[k] - 0.2
        ev += [(t0, slide(0.5, 310 + sx), sx * 0.45, 0.4), (t0 + 0.85, tink(311 + sx, 3300 + 200 * sx), sx * 0.45, 0.6), (t0 + 0.86, tap(312 + sx), sx * 0.45, 0.35)]
    ev += [(T["tip0"] + 0.2 + 0.5, tap(320), -0.7, 0.7), (T["sprue"] + 0.9, snip(321), -0.6, 0.9), (T["sprue"] + 1.0, tink(322, 3600), -0.6, 0.35),
           (T["knife"] - 0.5 + 0.5, tap(323), -0.45, 0.6), (T["knife"] + 0.3, brush(0.5, 324), -0.5, 0.45)]
    ev += [(T["s7"] + 0.2, slide(1.2, 325), 0.0, 0.4), (T["flip"] - 1.0, slide(2.4, 326), 0.0, 0.5), (T["flip"] + 1.35, thud_soft(327), 0.0, 0.55), (T["flip"] + 1.4, click(328, 0.6), 0.0, 0.5)]
    for k, p in (("l17", 0.0), ("l21", 0.0), ("l26", -0.5), ("l16", -0.4), ("l18", 0.4)):
        t0 = T[k] - 0.3
        ev += [(t0, slide(0.5, 330 + int(T[k])), p, 0.35), (t0 + 0.85, click(331 + int(T[k]), 0.8), p, 0.8), (t0 + 0.9, tap(332 + int(T[k])), p, 0.45)]
    ev += [(T["s9"] + 0.9, slide(2.3, 340), 0.0, 0.5), (T["s9"] + 3.15, thud_soft(341), 0.0, 0.4), (T["s9"] + 2.6, slide(1.3, 342), 0.0, 0.3),
           (T["down"], tink(343, 2600), -0.3, 0.3), (T["up"], tink(344, 3000), 0.3, 0.3)]
    return ev


def c04_events(T):
    ev = []
    for sx, k, ti in ((-1, "l1", T["slide"] - 0.6), (1, "l4", T["slide2"] - 0.6)):
        t0 = T[k] - 0.3
        ev += [(t0 + 0.6, tap(350 + sx), 0.5, 0.7), (t0 + 0.9, slide(0.7, 351 + sx), 0.5, 0.4), (t0 + 1.55, click(352 + sx, 0.7), 0.5, 0.8),
               (t0 + 1.9, slide(0.8, 353 + sx), 0.5, 0.35), (t0 + 2.65, click(354 + sx, 0.9), 0.5, 0.9), (t0 + 2.7, tink(355 + sx, 2900), 0.5, 0.4),
               (ti, slide(1.3, 356 + sx), 0.0, 0.4), (ti + 1.28, click(357 + sx, 1.0), -sx * 0.25, 1.0), (ti + 1.33, tap(358 + sx), -sx * 0.25, 0.6)]
    ev += [(T["roll"], rustle(1.4, 360), 0.5, 0.3)]
    ev += [(T["s11"] - 1.8, slide(1.2, 361), 0.0, 0.4), (T["s11"] - 1.6, slide(2.3, 362), 0.0, 0.5), (T["s11"] + 0.65, thud_soft(363), 0.0, 0.55)]
    ev += [(T["s14"] + 0.3, slide(2.2, 364), 0.0, 0.5), (T["s14"] + 2.55, thud_soft(365), 0.0, 0.45), (T["s14"] + 2.2, slide(1.3, 366), 0.0, 0.3)]
    ev += [(T["tuck"] - 0.3, slide(1.3, 367), 0.0, 0.45), (T["tuck"] + 0.95, click(368, 0.6), 0.0, 0.7),
           (T["tuck"] + 1.2, slide(1.2, 369), 0.0, 0.45), (T["tuck"] + 2.35, click(370, 0.9), 0.0, 0.8), (T["tuck"] + 2.4, tap(371), 0.0, 0.5)]
    return ev


def c05_events(T):
    ev = []
    t0 = T["canopy"] - 0.4
    ev += [(t0, slide(1.0, 380), 0.0, 0.4), (t0 + 1.1, tink(381, 2300), 0.0, 0.55), (t0 + 1.1, click(382, 0.6), 0.0, 0.6)]
    t0 = T["mast"] - 0.3
    ev += [(t0, slide(0.8, 383), 0.2, 0.35), (t0 + 0.85, tink(384, 4200), 0.2, 0.55), (t0 + 0.88, tap(385), 0.2, 0.4)]
    ev += [(T["dab"], rustle(0.3, 386), 0.0, 0.35)]
    ev += [(T["s16"] - 0.3 + 0.8, tap(387), 0.5, 0.7), (T["spin"] - 0.3, slide(1.2, 388), 0.5, 0.4), (T["spin"] + 0.95, click(389, 0.8), 0.5, 0.9), (T["spin"] + 1.0, tink(390, 3300), 0.5, 0.4)]
    for k in ("l28", "l29"):
        t0 = T[k] - 0.3
        ev += [(t0, slide(0.8, 391 + int(T[k])), 0.2, 0.35), (t0 + 0.9, click(392 + int(T[k]), 0.7), 0.2, 0.8), (t0 + 0.92, tink(393 + int(T[k]), 3700), 0.2, 0.4)]
    ev += [(T["s18"] + 0.2, slide(2.6, 395), 0.0, 0.45), (T["nose"] + 0.3 + 0.9, click(396, 1.0), 0.0, 1.0), (T["nose"] + 1.25, thud_soft(397), 0.0, 0.4),
           (T["nose"] + 1.2, rustle(1.4, 398), 0.0, 0.25), (T["done"], bell(784, 1.6), 0.0, 0.5)]
    return ev


def c06_events(T):
    ev = []
    for k, f in (("light", 2600), ("olive", 3000), ("earth", 3400)):
        ev += [(T[k] - 0.5 + 0.5, tap(400 + f), 0.3, 0.7), (T[k] - 0.5 + 0.52, tink(401 + f, f), 0.3, 0.6)]
    ev += [(T["tip0"] + 0.2 + 0.5, tap(405), -0.6, 0.6), (T["tip0"] + 1.2, brush(0.5, 406), -0.4, 0.4), (T["tip0"] + 2.6, brush(0.5, 407), -0.4, 0.4)]
    ev += [(T["d0"], rustle(0.5, 408), -0.4, 0.4), (T["cut"], snip(409), -0.4, 0.8), (T["cut"] + 0.3, snip(410), -0.4, 0.7)]
    for i, dt in enumerate((0.4, 2.4, 4.4)):
        t0 = T["cut"] + dt
        ev += [(t0, slide(0.6, 411 + i), -0.3, 0.35), (t0 + 0.8, rustle(0.25, 414 + i), -0.7, 0.45), (t0 + 1.4, slide(1.0, 417 + i), 0.0, 0.3), (t0 + 2.4, tap(420 + i), 0.0, 0.5)]
    ev += [(T["press"] + 0.2, tap(423), 0.0, 0.4), (T["press"] + 1.2, tap(424), 0.0, 0.4), (T["blot"], rustle(0.5, 425), 0.0, 0.35), (T["done"], bell(880, 1.6), 0.0, 0.5)]
    return ev


def o3dr_events(T):
    return [(0.3, slide(6.5, 430), 0.0, 0.18), (T["there"] + 0.1, bell(784, 1.8), 0.0, 0.6), (T["there"] + 0.25, bell(1175, 1.5), 0.0, 0.35),
            (T["thanks"] + 0.05, bell(660, 2.2), 0.0, 0.5)]


def voice(path):
    v = mix.load_24k_as_48k(path).astype(np.float64)
    v = v + 0.45 * lp(v, 220) - 0.15 * hp(v, 6500)
    return lp(v, 11000).astype(np.float32)


def build(out_path="out/asmr_full_soundtrack.wav"):
    G = timeline.load_all()
    dur = G["total"] / G["fps"]
    n = int((dur + 0.3) * SR)
    foley = np.zeros((n, 2), np.float32); vst = np.zeros((n, 2), np.float32)
    fn = {"sp00": intro_events, "sp01": sp01_events, "sp02": sp02_events, "c03": c03_events, "c04": c04_events, "c05": c05_events,
          "c06": c06_events, "o3d": outro_events}
    if any(sc["id"] == "c06" for sc in G["scenes"]):
        fn["o3d"] = o3dr_events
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
