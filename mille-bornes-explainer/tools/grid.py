"""Render a grid of preview frames for one scene: python tools/grid.py s04 1.0 5.0 ..."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
import build
from engine import video
sid, ts = sys.argv[1], [float(x) for x in sys.argv[2:]]
f = build.Factory([sid])
ims = []
for t in ts:
    p = f"out/_g_{sid}_{t}.png"
    video.render_frame_png(f, t, p, scale=1 / 3)
    ims.append(Image.open(p)); os.remove(p)
w, h = ims[0].size
cols = 2
g = Image.new("RGB", (w * cols, h * ((len(ims) + 1) // cols)), "white")
for i, im in enumerate(ims):
    g.paste(im, ((i % cols) * w, (i // cols) * h))
g.save(f"out/grid_{sid}.png"); print(f"out/grid_{sid}.png")
