#!/usr/bin/env python3
"""Mille Bornes explainer build pipeline.

  python build.py tts      [--scenes s02 s03]     # synthesise narration + word alignment -> audio/manifest.json
  python build.py frame    --scene s02 --t 5.0     # render one PNG for inspection
  python build.py sample   [--preview]             # narrated sample (SAMPLE_SCENES)
  python build.py full     [--preview]             # all built scenes

--preview renders 640x360 (fast); default is 1920x1080 production.
"""
import argparse
import importlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import numpy as np
import soundfile as sf

from engine import tts, mix, music, sfx, captions, video
from engine.align import SceneTimeline
from millebornes import script

MANIFEST = "audio/manifest.json"
FPS = 30


def scene_spec(sid):
    return next(s for s in script.SCENES if s["id"] == sid)


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST) as f:
            return json.load(f)
    return {}


def cmd_tts(scenes, voice, speed):
    man = load_manifest()
    for sid in scenes:
        sp = scene_spec(sid)
        m = tts.build_scene(sp, "audio/narration", voice=voice, speed=speed)
        m["title"] = sp["title"]
        man[sid] = m
        est = [p["id"] for p in m["phrases"] if p["estimated"]]
        print(f"{sid}: {m['duration']:.2f}s, {len(m['phrases'])} phrases"
              + (f" (alignment estimated for {est})" if est else ""))
    man["_voice"] = dict(engine="Kokoro-82M v1.0 (kokoro-onnx)", voice=voice, speed=speed)
    with open(MANIFEST, "w") as f:
        json.dump(man, f, indent=1)


def scene_module(sid):
    return importlib.import_module(f"millebornes.scenes.{sid}")


class Program:
    """Concatenation of scenes on one timeline. Picklable via module-level factory."""

    def __init__(self, scene_ids):
        man = load_manifest()
        self.items = []
        t = 0.0
        for sid in scene_ids:
            tl = SceneTimeline(man[sid])
            sc = scene_module(sid).Scene(tl)
            self.items.append((t, sid, sc, tl))
            t += tl.duration
        self.duration = t

    def draw(self, c, t):
        for i, (t0, sid, sc, tl) in enumerate(self.items):
            last = i == len(self.items) - 1
            if t0 <= t < t0 + tl.duration or (last and t >= t0):
                sc.draw(c, t - t0)
                return

    def sfx_events(self):
        out = []
        for t0, sid, sc, tl in self.items:
            for (t, name, gain, *rest) in sc.sfx():
                seed = rest[0] if rest else None
                out.append((t0 + t, sfx.render(name, seed), gain))
        return out

    def voice_events(self):
        out = []
        for t0, sid, sc, tl in self.items:
            x = mix.load_24k_as_48k(f"audio/narration/{sid}.wav")
            out.append((t0, x))
        return out

    def caption_cues(self):
        cues = []
        for t0, sid, sc, tl in self.items:
            for p in tl.m["phrases"]:
                cues += [(t0 + a, t0 + b, txt) for a, b, txt in captions.split_phrase(p["text"], p["start"], p["end"], words=p.get("words"))]
        return cues


_PROGRAM_IDS = None


def _factory():
    prog = Program(_PROGRAM_IDS)
    return prog.draw


class Factory:
    def __init__(self, ids):
        self.ids = ids

    def __call__(self):
        return Program(self.ids).draw


def build_audio(prog, name):
    os.makedirs("out", exist_ok=True)
    bed = music.render(prog.duration + 1.0)
    st = mix.mix(prog.duration, prog.voice_events(), prog.sfx_events(), bed)
    raw = f"out/{name}_mix_raw.wav"
    sf.write(raw, st, mix.SR, subtype="FLOAT")
    final = f"out/{name}_soundtrack.wav"
    mix.loudnorm(raw, final, tp=-1.8)   # headroom: AAC encoding adds ~0.4-0.6 dB of inter-sample peak
    os.remove(raw)
    stats = mix.measure(final)
    print(f"soundtrack: {stats}")
    return final, stats


def cmd_render(ids, name, preview):
    prog = Program(ids)
    print(f"{name}: {prog.duration:.2f}s, scenes {ids}")
    audio, stats = build_audio(prog, name)
    captions.write_srt(prog.caption_cues(), f"out/{name}.srt")
    suffix = "_preview" if preview else ""
    out = f"out/{name}{suffix}.mp4"
    video.render_video(Factory(ids), prog.duration, out, audio_path=audio, fps=FPS,
                       scale=(1 / 3 if preview else 1.0), crf=(23 if preview else 18))
    print("wrote", out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tts", "frame", "sample", "full", "remux"])
    ap.add_argument("--scenes", nargs="*")
    ap.add_argument("--scene")
    ap.add_argument("--t", type=float, default=0.0)
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    if a.cmd == "tts":
        cmd_tts(a.scenes or [s["id"] for s in script.SCENES], a.voice, a.speed)
    elif a.cmd == "frame":
        out = a.out or f"out/frame_{a.scene}_{a.t:.2f}.png"
        video.render_frame_png(Factory([a.scene]), a.t, out, scale=0.5 if a.preview else 1.0)
        print(out)
    elif a.cmd == "sample":
        cmd_render(script.SAMPLE_SCENES, "sample", a.preview)
    elif a.cmd == "remux":
        # rebuild only the soundtrack + captions and swap them into an existing render (video stream copied)
        man = load_manifest()
        ids = [s["id"] for s in script.SCENES
               if s["id"] in man and os.path.exists(f"millebornes/scenes/{s['id']}.py")]
        name = "mille_bornes_3p"
        prog = Program(ids)
        audio, _ = build_audio(prog, name)
        captions.write_srt(prog.caption_cues(), f"out/{name}.srt")
        src = f"out/{name}.mp4"
        tmp = f"out/{name}_remux.mp4"
        import subprocess
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-i", audio, "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                        "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, src)
        print("remuxed", src, mix.measure(src))
    elif a.cmd == "full":
        man = load_manifest()
        ids = [s["id"] for s in script.SCENES
               if s["id"] in man and os.path.exists(f"millebornes/scenes/{s['id']}.py")]
        cmd_render(ids, "mille_bornes_3p", a.preview)


if __name__ == "__main__":
    main()
