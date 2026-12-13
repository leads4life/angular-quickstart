"""Shared timing for the 3D preview: intro (sp00, from the 2D manifest) + steps 1-3 (sp01) + 3D outro (o3d)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from engine.align import SceneTimeline

MAN2D = os.path.join(ROOT, "spitfire_preview", "audio", "manifest.json")
MAN3D = os.path.join(HERE, "audio", "manifest.json")
NARR2D = os.path.join(ROOT, "spitfire_preview", "audio", "narration")
NARR3D = os.path.join(HERE, "audio", "narration")
FPS = 24


def _sp01(tl):
    w, s = tl.word, tl.start
    T = dict(dur=tl.duration, lift=s("b"), l13=w("b", "thirteen"), l12=w("b", "twelve"), l7=w("c", "base"),
             drop1=w("c", "onto"), step2=s("d") - 0.2, drop2=w("d", "into"), tip0=s("d2"), tip1=tl.end("d2"),
             step3=s("e") - 0.15, seatup=w("e", "drop"), slot=w("e", "slot"), drop3=w("e", "middle") - 0.25)
    T["l9"] = w("d", "seat"); T["l8"] = w("d", "eight")
    T["drop3"] += 0.5     # land on the end of "...middle of the wing base"
    T["land1"] = T["drop1"] + 0.85
    T["land2"] = T["drop2"] + 0.8
    T["land3"] = T["drop3"] + 0.8
    return T


def _sp00(tl):
    w, s = tl.word, tl.start
    return dict(dur=tl.duration, a0=s("a"), a1=tl.end("a"), tool=s("b"), cut=w("b", "cutters"), knife=w("b", "knife"),
                cem=w("b", "cement"), paints=s("c"), p1=w("c", "light"), p2=w("c", "olive"), p3=w("c", "earth"))


def _o3d(tl):
    w, s = tl.word, tl.start
    a = tl.ph["a"]
    return dict(dur=tl.duration, a0=a["start"], a1=a["end"], nxt=s("b"), fus=w("b", "fuselage"), wheels=w("b", "wheels"),
                prop=w("b", "propeller"), dec=w("b", "decals"), thanks=s("c"))


def load_all():
    calm = os.environ.get("SPIT_AUDIO")            # e.g. "audio_calm": calm narration set (all three scenes)
    if calm:
        d = os.path.join(HERE, calm); m2 = m3 = json.load(open(os.path.join(d, "manifest.json")))
        n2 = n3 = os.path.join(d, "narration")
    else:
        m2 = json.load(open(MAN2D)); m3 = json.load(open(MAN3D)); n2, n3 = NARR2D, NARR3D
    spec = [("sp00", SceneTimeline(m2["sp00"]), _sp00, n2), ("sp01", SceneTimeline(m2["sp01"]), _sp01, n2),
            ("o3d", SceneTimeline(m3["o3d"]), _o3d, n3)]
    out, f0 = [], 0
    for sid, tl, fn, nd in spec:
        n = int(round(tl.duration * FPS))
        out.append(dict(id=sid, tl=tl, T=fn(tl), n=n, f0=f0, start=f0 / FPS, wav=os.path.join(nd, sid + ".wav")))
        f0 += n
    return dict(scenes=out, total=f0, fps=FPS)


def locate(G, frame):
    """global frame -> (scene dict, local time seconds)."""
    for s in G["scenes"]:
        if s["f0"] <= frame < s["f0"] + s["n"]:
            return s, (frame - s["f0"]) / G["fps"]
    s = G["scenes"][-1]
    return s, (s["n"] - 1) / G["fps"]


def load():
    """Backward-compatible: steps 1-3 only."""
    G = load_all()
    s = G["scenes"][1]
    return s["tl"], s["T"]


def load_step45(audio="audio_calm_heart"):
    """Steps 4-5 scene (calm narration): (SceneTimeline, T). Not part of load_all() yet."""
    d = os.path.join(HERE, audio); m = json.load(open(os.path.join(d, "manifest.json")))
    tl = SceneTimeline(m["sp02"]); w, s = tl.word, tl.start
    T = dict(dur=tl.duration, s4=s("a"), halves=w("a", "halves"), tip0=s("b"), fit=w("b", "fit"), edges=w("b", "edges"),
             brush=w("b2", "brush"), cement=w("b2", "cement"), edge2=w("b2", "edge"), press=w("b2", "press"),
             s5=s("c"), lower=w("c", "lower"), seat=w("c", "seat"), down=w("d", "press"), gently=w("d", "gently"))
    return tl, T, os.path.join(d, "narration", "sp02.wav")
