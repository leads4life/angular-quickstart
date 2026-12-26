"""render.py WORK OUT.mp4            full video
   render.py WORK --stills [keys]    check frames (PNG) without encoding"""
import sys, json, math, subprocess, wave
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
from art import *
from scenes import *
from sound import mix, SR
import os, importlib
VIDEO = os.environ.get("VIDEO", "")   # "_strategy" builds the follow-up
if VIDEO: BUILD = importlib.import_module("scenes" + VIDEO).BUILD
TITLE = "Catan Strategy" if VIDEO else "How to Play Catan"

WORK = Path(sys.argv[1])
TL = json.loads((WORK / "timeline.json").read_text())

def sea():
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array((34, 108, 160)); b = np.array((12, 52, 94))
    im = np.repeat(a * (1 - y) + b * y, W, axis=1)
    xx = np.linspace(-1, 1, W)[None, :, None]; yy = np.linspace(-1, 1, H)[:, None, None]
    return Image.fromarray(np.clip(im * (1 - .16 * (xx ** 2 + yy ** 2)), 0, 255).astype(np.uint8), "RGB")

def wave_sprite():
    c = C(70, 22); c.d.arc([3 * SS, 3 * SS, 35 * SS, 30 * SS], 200, 340, (210, 238, 250, 85), 3 * SS)
    c.d.arc([35 * SS, 3 * SS, 67 * SS, 30 * SS], 200, 340, (210, 238, 250, 85), 3 * SS); return c.done()

def wrap(t, size, maxw):
    f = font(size, "b"); out, cur = [], ""
    for w in t.split():
        if f.getlength((cur + " " + w).strip()) > maxw and cur: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return "\n".join(out + [cur])

def caption(t):
    ts = text(wrap(t, 38, 1560), 38, (255, 255, 255), "b", 2, spacing=6)
    im = panel(ts.width + 56, ts.height + 22, (8, 16, 28, 215), (8, 16, 28, 215), 18).copy(); im.alpha_composite(ts, (28, 11)); return im

def build(i):
    S = Scene(TL[i]); BUILD[S.key](S)
    S.actors.sort(key=lambda a: a.z)
    return S

class Renderer:
    def __init__(s, i):
        s.i, s.S = i, build(i)
        s.bg, s.wave = sea(), wave_sprite()
        s.caps = [caption(l[0]) for l in s.S.lines]
        s.head = pill(f"{i}. {s.S.title}" if 0 < i else s.S.title, 40) if i else None
    def frame(s, t):
        S = s.S; cv = s.bg.copy(); g = t + sum(x["len"] for x in TL[:s.i])
        for row in range(7):
            for col in range(8):
                x = col * 270 + (row % 2) * 135 + 24 * math.sin(g * .7 + row); y = 90 + row * 155 + 7 * math.sin(g * 1.3 + col * 1.7)
                paste(cv, s.wave, x, y)
        for a in S.actors: a.draw(cv, t)
        if s.head: paste(cv, s.head, W / 2, 62, 1, min(1, t / .4))
        for k, (line, a, b) in enumerate(S.lines):
            nxt = S.lines[k + 1][1] if k + 1 < len(S.lines) else b + .8
            if a - .05 <= t < min(nxt - .05, b + .6): paste(cv, s.caps[k], W / 2, H - 20 - s.caps[k].height / 2)
        d = ImageDraw.Draw(cv); done = (g) / sum(x["len"] for x in TL)
        d.rectangle([0, H - 8, int(W * done), H], fill=GOLD)
        fade = min(1, t / .3, (S.L - t) / .3)
        if fade < 1: cv = Image.blend(Image.new("RGB", (W, H), (8, 22, 40)), cv, max(0, fade))
        return cv

def encode(i):
    r = Renderer(i); out = WORK / f"scene_{i:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-threads", "1", str(out)], stdin=subprocess.PIPE)
    for f in range(TL[i]["frames"]): p.stdin.write(r.frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    print("scene", i, TL[i]["key"], "done", flush=True); return r.S.sfx

def main():
    if sys.argv[2] == "--stills":
        keys = sys.argv[3:]
        for i, info in enumerate(TL):
            if keys and info["key"] not in keys: continue
            r = Renderer(i); L = info["lines"]
            picks = [L[len(L) // 2][2], L[-1][2] + .3]
            for k, t in enumerate(picks): r.frame(min(t, info["len"] - .35)).resize((960, 540)).save(WORK / f"still_{i:02d}_{k}.png")
        return
    with Pool(4) as pool: cues = pool.map(encode, range(len(TL)), chunksize=1)
    start, all_cues, voice = 0.0, [], []
    for i, info in enumerate(TL):
        all_cues += [(start + t, n, v) for t, n, v in cues[i]] + ([(start, "whoosh", .7)] if i else [])
        voice.append(np.load(WORK / f"voice_{i:02d}.npy")); start += info["len"]
    audio = mix(np.concatenate(voice), all_cues, start)
    with wave.open(str(WORK / "audio.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    (WORK / "list.txt").write_text("".join(f"file 'scene_{i:02d}.mp4'\n" for i in range(len(TL))))
    meta, s = f";FFMETADATA1\ntitle={TITLE}\n", 0.0
    for info in TL:
        meta += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(s * 1000)}\nEND={int((s + info['len']) * 1000)}\ntitle={info['title']}\n"; s += info["len"]
    (WORK / "chapters.txt").write_text(meta)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(WORK / "list.txt"), "-i", str(WORK / "audio.wav"),
                    "-i", str(WORK / "chapters.txt"), "-map", "0:v", "-map", "1:a", "-map_metadata", "2", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", sys.argv[2]], check=True)

if __name__ == "__main__": main()
