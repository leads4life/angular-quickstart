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


def _sp02(tl):
    w, s = tl.word, tl.start
    return dict(dur=tl.duration, s4=s("a"), halves=w("a", "halves"), tip0=s("b"), tip1=tl.end("b"), fit=w("b", "fit"),
                edges=w("b", "edges"), brush=w("b2", "brush"), cement=w("b2", "cement"), edge2=w("b2", "edge"), press=w("b2", "press"),
                s5=s("c"), lower=w("c", "lower"), seat=w("c", "seat"), down=w("d", "press"), gently=w("d", "gently"))


def _o3d(tl):
    w, s = tl.word, tl.start
    a = tl.ph["a"]
    T = dict(dur=tl.duration, a0=a["start"], a1=a["end"], nxt=s("b"), wheels=w("b", "wheels"),
             prop=w("b", "propeller"), dec=w("b", "decals"), thanks=s("c"))
    try:
        T["fus"] = w("b", "fuselage")
    except KeyError:
        pass
    return T


def _W(tl, ph, words, fallback):
    """First spoken word from `words` found in phrase `ph`; otherwise a fraction of the phrase (fallback in 0..1)."""
    for w in ([words] if isinstance(words, str) else words):
        try:
            return tl.word(ph, w)
        except KeyError:
            pass
    return tl.start(ph) + fallback * (tl.end(ph) - tl.start(ph))


def _c03(tl):
    w = lambda p, x, f=0.5: _W(tl, p, x, f); s = tl.start
    return dict(dur=tl.duration, s6=s("a"), tpl=w("a", "tailplanes", .2), l14=w("a", "fourteen", .5), l15=w("a", "fifteen", .6), rest=w("a", "rest", .7),
                s6b=s("b"), l19=w("b", "nineteen", .5), l20=w("b", "twenty", .6), settle=w("b", "settle", .75),
                tip0=s("c"), tip1=tl.end("c"), sprue=w("c", "sprue", .5), knife=w("c", "knife", .8), nub=w("c", "nub", .75),
                s7=s("d"), flip=w("d", "over", .3), l17=w("d", "seventeen", .5), under=w("d", "under", .55), l21=w("d", ["twenty-one", "twenty"], .7), beneath=w("d", "beneath", .85),
                s8=s("e"), l26=w("e", ["twenty-six", "twenty"], .3), l16=w("e", "sixteen", .5), l18=w("e", "eighteen", .6), one=w("e", "one", .85),
                s9=s("f"), choice=w("f", "choice", .25), down=w("f", "down", .4), up=w("f", "up", .6), right=w("f", "right", .9))


def _c04(tl):
    w = lambda p, x, f=0.5: _W(tl, p, x, f); s = tl.start
    return dict(dur=tl.duration, s10=s("a"), l1=w("a", "one", .25), l2=w("a", "two", .3), l3=w("a", "three", .35), leg=w("a", "leg", .5),
                tire=w("a", "tire", .6), hub=w("a", "hub", .7), nocem=w("a", "cement", .85),
                roll=w("b", "roll", .6), s11=s("c"), slide=w("c", "slides", .5), sock=w("c", "socket", .8),
                s12=s("d"), l4=w("d", "four", .5), l5=w("d", "five", .6), l6=w("d", "six", .7),
                s13=s("e"), slide2=w("e", "slides", .35), match=w("e", "match", .7),
                s14=s("f"), up=w("f", "wheels", .4), tuck=w("f", "tucked", .75))


def _c05(tl):
    w = lambda p, x, f=0.5: _W(tl, p, x, f); s = tl.start
    return dict(dur=tl.duration, s15=s("a"), canopy=w("a", "canopy", .2), l22=w("a", ["twenty-two", "twenty"], .35), mast=w("a", "mast", .7),
                l25=w("a", ["twenty-five", "twenty"], .8), tip0=s("b"), tip1=tl.end("b"), dab=w("b", "dab", .5),
                s16=s("c"), spin=w("c", "spinner", .3), l30=w("c", "thirty", .5), prop=w("c", "propeller", .7), l27=w("c", ["twenty-seven"], .85),
                s17=s("d"), l28=w("d", ["twenty-eight"], .3), l29=w("d", ["twenty-nine"], .45), slide=w("d", "slide", .55), spin2=w("d", "spin", .85),
                s18=s("e"), nose=w("e", "nose", .6), done=s("f"))


def _c06(tl):
    w = lambda p, x, f=0.5: _W(tl, p, x, f); s = tl.start
    return dict(dur=tl.duration, a0=s("a"), light=w("a", "light", .3), b0=s("b"), olive=w("b", "olive", .5), earth=w("b", "earth", .8),
                tip0=s("c"), tip1=tl.end("c"), c_sprue=w("c", "sprue", .8),
                d0=s("d"), cut=w("d", "cut", .15), dip=w("d", "dip", .45), slide=w("d", "slide", .7),
                e0=s("e"), press=w("e", "press", .1), blot=w("e", "blot", .4), done=w("e", "finished", .8))


def _o3dr(tl):
    a = tl.ph["a"]
    return dict(dur=tl.duration, a0=a["start"], a1=a["end"], thanks=tl.start("b"), there=_W(tl, "a", "there", .1))


def load_all():
    calm = os.environ.get("SPIT_AUDIO")            # e.g. "audio_calm": calm narration set (all three scenes)
    if calm:
        d = os.path.join(HERE, calm); m2 = m3 = json.load(open(os.path.join(d, "manifest.json")))
        n2 = n3 = os.path.join(d, "narration")
    else:
        m2 = json.load(open(MAN2D)); m3 = json.load(open(MAN3D)); n2, n3 = NARR2D, NARR3D
    spec = [("sp00", SceneTimeline(m2["sp00"]), _sp00, n2), ("sp01", SceneTimeline(m2["sp01"]), _sp01, n2)]
    if "sp02" in m2:
        spec.append(("sp02", SceneTimeline(m2["sp02"]), _sp02, n2))
    if "c06" in m2:       # full video: steps 6-18, paint and decals, reveal outro
        for sid, fn in (("c03", _c03), ("c04", _c04), ("c05", _c05), ("c06", _c06)):
            spec.append((sid, SceneTimeline(m2[sid]), fn, n2))
        spec.append(("o3d", SceneTimeline(m3["o3d"]), _o3dr, n3))
    else:
        spec.append(("o3d", SceneTimeline(m3["o3d"]), _o3d, n3))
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

