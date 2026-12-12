"""Render a contact sheet of every card design (QA / reference)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, skia
from PIL import Image
from engine import gfx
from engine.cards import draw_card
from millebornes import faces

names = ["Stop", "Out of Gas", "Flat Tire", "Accident", "Speed Limit",
         "Roll", "Gasoline", "Spare Tire", "Repairs", "End of Limit",
         "Extra Tank", "Puncture-Proof", "Driving Ace", "Right of Way", "Score Card",
         25, 50, 75, 100, 200]
buf = np.zeros((1080, 1920, 4), np.uint8)
with skia.Surface(buf) as c:
    c.clear(gfx.rgb("#17463c"))
    for i, n in enumerate(names):
        x = 150 + (i % 10) * 180
        y = 200 + (i // 10) * 260
        draw_card(c, x, y, faces.face, faces.back_painter, faces.spec(n))
    for j in range(3):
        draw_card(c, 150 + j * 180, 780, faces.face, faces.back_painter, None, flip=0)
    draw_card(c, 750, 780, faces.face, faces.back_painter, faces.spec("Roll"), flip=0.35, lift=0.5)
    draw_card(c, 930, 780, faces.face, faces.back_painter, faces.spec("Stop"), flip=0.7, rot=12, glow="#ffd54a", glow_a=1)
out = sys.argv[1] if len(sys.argv) > 1 else "out/card_sheet.png"
Image.fromarray(buf[:, :, :3]).save(out)
print(out)
