"""Original YouTube thumbnail (1280x720) built from the same engine and art."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, skia
from PIL import Image
from engine import gfx
from engine.gfx import Group, text, rrect, circle, paint
from millebornes import table as T
from millebornes.scenes.s01 import car_top, milestone

buf = np.zeros((1080, 1920, 4), np.uint8)
with skia.Surface(buf) as c:
    T.background(c)
    c.drawRect(skia.Rect.MakeWH(1920, 1080), paint("#000000", 0.25))
    # card fan
    for i, (name, rot, x, y) in enumerate([("Flat Tire", -16, 1210, 620), ("Right of Way", -4, 1420, 560),
                                           (200, 9, 1630, 600)]):
        T.card_at(c, x, y, name, 2.05, rot=rot, lift=0.4)
    # cars
    for i, p in enumerate(T.TURN_ORDER):
        car_top(c, 1180 + i * 230, 960, -6, T.PLAYERS[p]["color"], 2.4)
    # headline
    text(c, "MILLE BORNES", 70, 170, 132, "#fbf7ee", "display-black", align="left", shadow=0.8)
    with Group(c, 70, 270):
        rrect(c, 0, 0, 900, 210, 30, "#e5484d")
        text(c, "3 PLAYERS", 450, 105, 140, "#ffffff", "display-black", max_w=840)
    text(c, "Setup · Coup Fourré · Scoring", 70, 560, 58, "#ffd54a", "black", align="left", shadow=0.7)
    with Group(c, 70, 640):
        rrect(c, 0, 0, 640, 110, 26, "#fbf7ee")
        text(c, "Remove 5 cards", 320, 55, 60, "#1f2433", "display-black")
    with Group(c, 70, 780):
        rrect(c, 0, 0, 760, 110, 26, "#1f2433")
        text(c, "Race to 700 miles", 380, 55, 60, "#ffd54a", "display-black")
    milestone(c, 1720, 210, 1.3)
img = Image.fromarray(buf[:, :, :3]).resize((1280, 720), Image.LANCZOS)
img.save("out/thumbnail.png")
print("out/thumbnail.png")
