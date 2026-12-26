"""Kokoro narration (am_michael) -> WORK/voice_<scene>.wav and timeline.json with exact sentence times."""
import sys, json, wave, re
from pathlib import Path
import numpy as np
from kokoro_onnx import Kokoro
import os, importlib
SCENES = importlib.import_module("script" + os.environ.get("VIDEO", "")).SCENES   # VIDEO=_strategy for the follow-up
W = Path(sys.argv[1]); W.mkdir(exist_ok=True)
H = Path.home() / ".cache/perfect-video/kokoro"
SR, FPS, GAP = 48000, 30, .34
k = Kokoro(str(H / "kokoro-v1.0.onnx"), str(H / "voices-v1.0.bin"))
FIX = {"Catan": "kətˈæn"}
def phon(s):
    out = ""
    for i, part in enumerate(re.split(r"(Catan)", s)):
        if part in FIX: out += " " + FIX[part]
        elif re.fullmatch(r"\W*", part): out += part.strip()
        else:
            out += ("" if part[0] in ".,!?;:'" else " ") + k.tokenizer.phonemize(part, "en-us").strip()
    return out.strip()
tl = []
for n, (key, title, lines) in enumerate(SCENES):
    pos = 1.0 if n else 2.6
    clips, rows = [], []
    for t in lines:
        a, r = k.create(phon(t), voice="am_michael", speed=.98, lang="en-us", is_phonemes=True)
        a = np.interp(np.arange(0, len(a) * SR / r) * r / SR, np.arange(len(a)), a)
        clips.append((pos, a)); rows.append([t, round(pos, 3), round(pos + len(a) / SR, 3)])
        pos += len(a) / SR + GAP
    tail = 4.0 if key in ("outro", "win") else 1.2
    frames = int(round((pos + tail) * FPS)); L = frames / FPS
    x = np.zeros(int(round(L * SR)), np.float32)
    for t, a in clips:
        i = int(t * SR); x[i:i + len(a)] += a[:len(x) - i]
    np.save(W / f"voice_{n:02d}.npy", x)
    tl.append({"key": key, "title": title, "frames": frames, "len": L, "lines": rows})
    print(f"{key:10s} {L:6.1f}s", flush=True)
(W / "timeline.json").write_text(json.dumps(tl, indent=1))
print("total", sum(s["len"] for s in tl))
