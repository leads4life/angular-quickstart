#!/usr/bin/env python3
"""Spitfire preview build: tts | frame --t X | render [--preview]. Reuses the Mille Bornes engine."""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
os.chdir(HERE)
import soundfile as sf
from engine import tts, mix, music, sfx, captions, video
from engine.align import SceneTimeline
import script
import scene as scene_mod

MAN = "audio/manifest.json"


def load():
    with open(MAN) as f:
        return json.load(f)


class Factory:
    def __call__(self):
        sc = scene_mod.Scene(SceneTimeline(load()["sp01"]))
        return sc.draw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tts", "frame", "render"])
    ap.add_argument("--t", type=float, default=0.0)
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    if a.cmd == "tts":
        os.makedirs("audio", exist_ok=True)
        m = tts.build_scene(script.SCENE, "audio/narration", voice="af_heart", speed=1.0)
        json.dump({"sp01": m}, open(MAN, "w"), indent=1)
        print(m["duration"], [(p["id"], p["start"], p["end"], p["estimated"]) for p in m["phrases"]])
        return
    tl = SceneTimeline(load()["sp01"])
    if a.cmd == "frame":
        os.makedirs("out", exist_ok=True)
        video.render_frame_png(Factory(), a.t, f"out/frame_{a.t:.2f}.png", scale=0.5 if a.preview else 1.0)
        return
    sc = scene_mod.Scene(tl)
    os.makedirs("out", exist_ok=True)
    sfx_ev = []
    for (t, name, gain, *rest) in sc.sfx():
        sfx_ev.append((t, sfx.render(name, rest[0] if rest else None), gain))
    voice = [(0.0, mix.load_24k_as_48k("audio/narration/sp01.wav"))]
    bed = music.render(tl.duration + 1.0)
    st = mix.mix(tl.duration, voice, sfx_ev, bed)
    sf.write("out/raw.wav", st, mix.SR, subtype="FLOAT")
    mix.loudnorm("out/raw.wav", "out/soundtrack.wav", tp=-1.8)
    os.remove("out/raw.wav")
    print("audio", mix.measure("out/soundtrack.wav"))
    cues = []
    for p in tl.m["phrases"]:
        cues += captions.split_phrase(p["text"], p["start"], p["end"], words=p.get("words"))
    captions.write_srt(cues, "out/spitfire_preview.srt")
    out = "out/spitfire_preview_lo.mp4" if a.preview else "out/spitfire_preview.mp4"
    video.render_video(Factory(), tl.duration, out, audio_path="out/soundtrack.wav", fps=30,
                       scale=(1 / 3 if a.preview else 1.0), crf=(23 if a.preview else 18))
    print("wrote", out, mix.measure(out))


if __name__ == "__main__":
    main()
