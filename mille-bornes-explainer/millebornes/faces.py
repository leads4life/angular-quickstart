"""Original card artwork for the explainer (drawn from code; not derived from the published card art)."""
import math
import skia
from engine import gfx
from engine.gfx import rrect, circle, text, paint, poly, Group

INK = "#1f2433"
CAT = {
    "hazard": ("#e5484d", "HAZARD"),
    "remedy": ("#2a9d63", "REMEDY"),
    "safety": ("#e0a21b", "SAFETY"),
    "distance": ("#2e6fe0", "DISTANCE"),
    "aside": ("#8a93a6", "NOT IN PLAY"),
}
MILE_COL = {25: "#22b3a6", 50: "#2e8de0", 75: "#5b5ce0", 100: "#9b4fd6", 200: "#ef6b2c"}
KIND = {
    "Stop": "hazard", "Out of Gas": "hazard", "Flat Tire": "hazard", "Accident": "hazard", "Speed Limit": "hazard",
    "Roll": "remedy", "Gasoline": "remedy", "Spare Tire": "remedy", "Repairs": "remedy", "End of Limit": "remedy",
    "Extra Tank": "safety", "Puncture-Proof": "safety", "Driving Ace": "safety", "Right of Way": "safety",
}


def spec(name):
    """Build a card spec from a name ('Stop', 'Roll', 75, 'Score', ...)."""
    if isinstance(name, int):
        return dict(kind="distance", name=f"{name} MILES", value=name)
    if name in KIND:
        return dict(kind=KIND[name], name=name)
    return dict(kind="aside", name=name)


# ---------------------------------------------------------------- icons (drawn around 0,0, ~90 px box)
def _traffic_light(c, lit):
    rrect(c, -20, -44, 40, 88, 12, "#2b2f3a")
    rrect(c, -20, -44, 40, 88, 12, "#11141b", stroke=2)
    for i, y in enumerate((-26, 0, 26)):
        on = (lit == "red" and i == 0) or (lit == "green" and i == 2)
        col = "#ff4a3d" if i == 0 else ("#ffc53d" if i == 1 else "#2fd07a")
        if on:
            circle(c, 0, y, 17, col, 0.35)
            c.drawCircle(0, y, 15, paint(col, 0.6, blur=6))
        circle(c, 0, y, 10, col if on else "#4a4f5c")
        if on:
            circle(c, -3, y - 3, 3.5, "#ffffff", 0.7)


def _gauge(c):
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(-38, -30, 76, 76), 200, 140)
    c.drawPath(p, paint(INK, 1, stroke=8))
    for k in range(5):
        a = math.radians(200 + k * 35)
        c.drawLine(math.cos(a) * 28, 8 + math.sin(a) * 28, math.cos(a) * 36, 8 + math.sin(a) * 36,
                   paint(INK, 1, stroke=3))
    text(c, "E", -34, 22, 16, "#e5484d", "black")
    text(c, "F", 34, 22, 16, INK, "black")
    a = math.radians(205)
    c.drawLine(0, 8, math.cos(a) * 30, 8 + math.sin(a) * 30, paint("#e5484d", 1, stroke=5))
    circle(c, 0, 8, 6, INK)
    # little pump glyph
    rrect(c, -9, 26, 18, 18, 3, INK)
    rrect(c, -6, 29, 12, 6, 1, "#ffffff")


def _gas_can(c, col):
    rrect(c, -10, -40, 20, 10, 3, "#3a3f4d")                       # cap neck
    c.drawPath(poly([(-30, -26), (18, -26), (30, -14), (30, 38), (-30, 38)]), paint(col))
    c.drawPath(poly([(-30, -26), (18, -26), (30, -14), (30, 38), (-30, 38)]), paint("#000000", 0.25, stroke=3))
    rrect(c, -22, -20, 24, 9, 4, "#ffffff", 0.85)                  # handle slot
    # drop
    d = skia.Path()
    d.moveTo(0, -4)
    d.cubicTo(10, 10, 14, 16, 14, 22)
    d.cubicTo(14, 30, 7, 34, 0, 34)
    d.cubicTo(-7, 34, -14, 30, -14, 22)
    d.cubicTo(-14, 16, -10, 10, 0, -4)
    c.drawPath(d, paint("#ffffff", 0.95))


def _tire(c, flat=False):
    if flat:
        rrect(c, -40, -26, 80, 64, 30, "#2b2f3a")
        rrect(c, -40, 30, 80, 10, 5, "#2b2f3a")
        circle(c, 0, 4, 14, "#aeb6c4")
        circle(c, 0, 4, 5, "#5b6271")
        # puncture burst
        pts = []
        for k in range(16):
            r = 16 if k % 2 == 0 else 7
            a = math.pi * 2 * k / 16
            pts.append((26 + math.cos(a) * r, -24 + math.sin(a) * r))
        c.drawPath(poly(pts), paint("#ffcf33"))
        c.drawPath(poly(pts), paint("#e5484d", 1, stroke=2.5))
    else:
        circle(c, 0, 0, 38, "#2b2f3a")
        for k in range(12):
            a = math.pi * 2 * k / 12
            c.drawLine(math.cos(a) * 30, math.sin(a) * 30, math.cos(a) * 37, math.sin(a) * 37,
                       paint("#4a5060", 1, stroke=4))
        circle(c, 0, 0, 17, "#aeb6c4")
        circle(c, 0, 0, 6, "#5b6271")


def _car(c, col, x, y, rot):
    with Group(c, x, y, rot):
        rrect(c, -22, -12, 44, 24, 8, col)
        rrect(c, -8, -9, 16, 18, 4, "#ffffff", 0.75)
        for dx in (-14, 14):
            for dy in (-13, 13):
                rrect(c, dx - 5, dy - 3, 10, 6, 2, "#22252e")


def _accident(c):
    _car(c, "#3b82f6", -22, 10, 35)
    _car(c, "#f59e0b", 22, 10, -35)
    pts = []
    for k in range(18):
        r = 22 if k % 2 == 0 else 10
        a = math.pi * 2 * k / 18
        pts.append((math.cos(a) * r, -14 + math.sin(a) * r))
    c.drawPath(poly(pts), paint("#ffcf33"))
    c.drawPath(poly(pts), paint("#e5484d", 1, stroke=3))


def _wrench(c, col=INK):
    with Group(c, 0, 0, -45):
        rrect(c, -8, -6, 16, 52, 8, col)
        circle(c, 0, -22, 20, col)
        rrect(c, -7, -46, 14, 26, 3, "#ffffff")
        circle(c, 0, 36, 4, "#ffffff")


def _speed_sign(c, ended=False):
    circle(c, 0, 0, 40, "#ffffff")
    circle(c, 0, 0, 35, "#9aa1ad" if ended else "#e5484d", stroke=10)
    text(c, "50", 0, 0, 30, "#9aa1ad" if ended else INK, "black")
    if ended:
        for off in (-8, 0, 8):
            c.drawLine(-26 + off, 26 + off, 26 + off, -26 + off, paint(INK, 1, stroke=3.5))


def _wheel(c):
    circle(c, 0, 0, 34, INK, stroke=10)
    circle(c, 0, 0, 10, INK)
    for a in (90, 210, 330):
        r = math.radians(a)
        c.drawLine(0, 0, math.cos(r) * 32, math.sin(r) * 32, paint(INK, 1, stroke=8))


def _priority_sign(c):
    d = poly([(0, -42), (42, 0), (0, 42), (-42, 0)])
    c.drawPath(d, paint("#ffffff"))
    c.drawPath(d, paint(INK, 1, stroke=4))
    c.drawPath(poly([(0, -26), (26, 0), (0, 26), (-26, 0)]), paint("#ffc53d"))


def _shield(c, x, y, s=1.0, col="#e0a21b"):
    with Group(c, x, y, 0, s):
        p = skia.Path()
        p.moveTo(0, -20)
        p.lineTo(17, -13)
        p.cubicTo(17, 4, 10, 14, 0, 21)
        p.cubicTo(-10, 14, -17, 4, -17, -13)
        p.close()
        c.drawPath(p, paint(col))
        c.drawPath(p, paint("#ffffff", 1, stroke=3))
        c.drawPath(poly([(-7, 0), (-2, 6), (8, -6)], close=False), paint("#ffffff", 1, stroke=3.5))


def _plus_badge(c, x, y, col):
    circle(c, x, y, 14, col)
    circle(c, x, y, 14, "#ffffff", stroke=3)
    rrect(c, x - 7, y - 2, 14, 4, 2, "#ffffff")
    rrect(c, x - 2, y - 7, 4, 14, 2, "#ffffff")


def icon(c, name):
    if name == "Stop":
        _traffic_light(c, "red")
    elif name == "Roll":
        _traffic_light(c, "green")
    elif name == "Out of Gas":
        _gauge(c)
    elif name == "Gasoline":
        _gas_can(c, "#2a9d63")
    elif name == "Flat Tire":
        _tire(c, flat=True)
    elif name == "Spare Tire":
        _tire(c)
        _plus_badge(c, 28, -28, "#2a9d63")
    elif name == "Accident":
        _accident(c)
    elif name == "Repairs":
        _wrench(c)
    elif name == "Speed Limit":
        _speed_sign(c)
    elif name == "End of Limit":
        _speed_sign(c, ended=True)
    elif name == "Extra Tank":
        _gas_can(c, "#e0a21b")
        _shield(c, 28, 28, 0.9)
    elif name == "Puncture-Proof":
        _tire(c)
        _shield(c, 28, 28, 0.9)
    elif name == "Driving Ace":
        _wheel(c)
        _shield(c, 28, 28, 0.9)
    elif name == "Right of Way":
        _priority_sign(c)
        _shield(c, 28, 28, 0.9)


# ---------------------------------------------------------------- faces
def face(c, w, h, sp):
    kind = sp["kind"]
    col, label = CAT[kind]
    x0, y0 = -w / 2, -h / 2
    rrect(c, x0, y0, w, h, 14, "#fffdf7")
    rrect(c, x0 + 1, y0 + 1, w - 2, h - 2, 13, col, stroke=3 if kind != "safety" else 5)
    # category band
    band = skia.Path()
    band.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, 34), 14, 14))
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x0, y0, w, 34))
    c.drawPath(gfx.rrect_path(x0, y0, w, 48, 14), paint(col))
    c.restore()
    text(c, label, 0, y0 + 17, 13, "#ffffff", "black", tracking=1.6)
    if kind == "distance":
        v = sp["value"]
        mc = MILE_COL.get(v, col)
        # milestone: rounded top stone
        p = skia.Path()
        p.moveTo(-36, 50)
        p.lineTo(-36, -18)
        p.cubicTo(-36, -52, 36, -52, 36, -18)
        p.lineTo(36, 50)
        p.close()
        c.drawPath(p, paint("#ffffff"))
        c.save()
        c.clipPath(p, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(-40, -60, 80, 40), paint(mc))
        c.restore()
        c.drawPath(p, paint(INK, 1, stroke=3))
        text(c, str(v), 0, 14, 34 if v < 100 else 28, INK, "black")
        rrect(c, -46, 50, 92, 6, 3, "#c9c2ad")
        text(c, "MILES", 0, 76, 18, col, "black", tracking=1.5)
        return
    if kind == "aside":
        # score card / card guide: ruled sheet
        rrect(c, -42, -48, 84, 100, 6, "#eef0f4")
        for k in range(7):
            gfx.line(c, -32, -34 + k * 13, 32, -34 + k * 13, "#b8bfcc", 2)
        text(c, sp["name"].upper(), 0, 76, 17, "#5b6271", "black", max_w=w - 22)
        return
    circle(c, 0, -10, 50, col, 0.12)
    with Group(c, 0, -10, 0, 0.92):
        icon(c, sp["name"])
    text(c, sp["name"].upper(), 0, 74, 18, INK, "black", max_w=w - 20)


def back(c, w, h, spec=None):
    x0, y0 = -w / 2, -h / 2
    rrect(c, x0, y0, w, h, 14, "#1d2b53")
    rrect(c, x0 + 7, y0 + 7, w - 14, h - 14, 10, "#f2b33d", stroke=2.5)
    # winding road
    road = skia.Path()
    road.moveTo(-40, 98)
    road.cubicTo(-70, 30, 60, 20, 10, -40)
    road.cubicTo(-20, -75, 30, -90, 40, -98)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 9, y0 + 9, w - 18, h - 18), 9, 9), True)
    c.drawPath(road, paint("#3a4c7d", 1, stroke=34))
    dash = paint("#f2b33d", 1, stroke=3)
    dash.setPathEffect(skia.DashPathEffect.Make([10, 9], 0))
    c.drawPath(road, dash)
    c.restore()
    # milestone emblem
    p = skia.Path()
    p.moveTo(-22, 22)
    p.lineTo(-22, -6)
    p.cubicTo(-22, -28, 22, -28, 22, -6)
    p.lineTo(22, 22)
    p.close()
    c.drawPath(p, paint("#fffdf7"))
    c.save()
    c.clipPath(p, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(-25, -30, 50, 20), paint("#e5484d"))
    c.restore()
    text(c, "1000", 0, 6, 13, INK, "black")


# draw_card passes (c, w, h); adapt back to accept spec-less signature
def back_painter(c, w, h):
    back(c, w, h)
