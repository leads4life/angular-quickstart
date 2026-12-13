#!/usr/bin/env python3
"""One-minute Spitfire guide: tts | frame --scene X --t T | render [--preview]. Reuses the Mille Bornes engine."""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
os.chdir(HERE)
import skia
import soundfile as sf
from engine import tts, mix, music, sfx, captions, video
from engine.align import SceneTimeline
from engine.gfx import W, H, paint
import script
import scene as sc1
import scene2

MAN = "audio/manifest.json"
CLASSES = {"sp00": scene2.Intro, "sp01": sc1.Scene, "sp02": scene2.Fuse, "sp03": scene2.Outro}
DIP = 0.3


def load():
    with open(MAN) as f:
        return json.load(f)


class Program:
    def __init__(self, ids):
        man = load()
        self.items, t = [], 0.0
        for sid in ids:
            tl = SceneTimeline(man[sid])
            self.items.append((t, sid, CLASSES[sid](tl), tl))
            t += tl.duration
        self.duration = t

    def draw(self, c, t):
        n = len(self.items)
        for i, (t0, sid, s, tl) in enumerate(self.items):
            if t0 <= t < t0 + tl.duration or (i == n - 1 and t >= t0):
                lt = t - t0
                s.draw(c, lt)
                a = 0.0
                if i > 0 or True:
                    a = max(a, 1 - lt / DIP) if lt < DIP else a
                if lt > tl.duration - DIP:
                    a = max(a, (lt - (tl.duration - DIP)) / DIP)
                if a > 0.003:
                    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0b0f18", min(1.0, a)))
                return

    def sfx_events(self):
        out = []
        for t0, sid, s, tl in self.items:
            for (t, name, gain, *rest) in s.sfx():
                out.append((t0 + t, sfx.render(name, rest[0] if rest else None), gain))
        return out

    def voice_events(self):
        return [(t0, mix.load_24k_as_48k(f"audio/narration/{sid}.wav")) for t0, sid, s, tl in self.items]

    def cues(self):
        cues = []
        for t0, sid, s, tl in self.items:
            for p in tl.m["phrases"]:
                cues += [(t0 + a, t0 + b, txt) for a, b, txt in
                         captions.split_phrase(p["text"], p["start"], p["end"], words=p.get("words"))]
        return cues


IDS = [s["id"] for s in script.SCENES]


class Factory:
    def __init__(self, ids=None):
        self.ids = ids or IDS

    def __call__(self):
        return Program(self.ids).draw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tts", "frame", "render"])
    ap.add_argument("--scene")
    ap.add_argument("--t", type=float, default=0.0)
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    os.makedirs("out", exist_ok=True)
    if a.cmd == "tts":
        man = {}
        for sp in script.SCENES:
            m = tts.build_scene(sp, "audio/narration", voice="af_heart", speed=1.0)
            man[sp["id"]] = m
            print(sp["id"], m["duration"], [p["id"] for p in m["phrases"] if p["estimated"]])
        json.dump(man, open(MAN, "w"), indent=1)
        return
    if a.cmd == "frame":
        video.render_frame_png(Factory([a.scene]), a.t, f"out/frame_{a.scene}_{a.t:.2f}.png", scale=0.5 if a.preview else 1.0)
        return
    prog = Program(IDS)
    print("duration", prog.duration)
    bed = music.render(prog.duration + 1.0)
    st = mix.mix(prog.duration, prog.voice_events(), prog.sfx_events(), bed)
    sf.write("out/raw.wav", st, mix.SR, subtype="FLOAT")
    mix.loudnorm("out/raw.wav", "out/soundtrack.wav", tp=-1.8)
    os.remove("out/raw.wav")
    print("audio", mix.measure("out/soundtrack.wav"))
    captions.write_srt(prog.cues(), "out/spitfire_guide.srt")
    out = "out/spitfire_guide_lo.mp4" if a.preview else "out/spitfire_guide.mp4"
    video.render_video(Factory(), prog.duration, out, audio_path="out/soundtrack.wav", fps=30,
                       scale=(1 / 3 if a.preview else 1.0), crf=(23 if a.preview else 18))
    print("wrote", out, mix.measure(out))


if __name__ == "__main__":
    main()
