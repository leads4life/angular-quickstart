"""Shared timing for the 3D preview (steps 1-3 + tip). Pure python: usable from Blender's python and the audio builder."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from engine.align import SceneTimeline

MAN = os.path.join(ROOT, "spitfire_preview", "audio", "manifest.json")


def load():
    tl = SceneTimeline(json.load(open(MAN))["sp01"])
    w, s = tl.word, tl.start
    T = dict(dur=tl.duration, lift=s("b"), l13=w("b", "thirteen"), l12=w("b", "twelve"), l7=w("c", "base"),
             drop1=w("c", "onto"), step2=s("d") - 0.2, drop2=w("d", "into"), tip0=s("d2"), tip1=tl.end("d2"),
             step3=s("e") - 0.15, seatup=w("e", "drop"), slot=w("e", "slot"), drop3=w("e", "middle") - 0.25)
    T["land1"] = T["drop1"] + 0.85
    T["land2"] = T["drop2"] + 0.8
    T["land3"] = T["drop3"] + 0.8
    return tl, T
