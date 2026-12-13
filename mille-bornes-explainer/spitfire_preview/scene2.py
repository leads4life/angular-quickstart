"""Intro, steps 4-5 and outro scenes (original vector art)."""
import math
import skia
from engine import gfx
from engine.gfx import Group, text, rrect, circle, paint, line, poly, W, H
from engine.ease import prog, window, clamp, lerp, Track
from scene import (mat, part, paths, draw_base, draw_wing, seat_plan, label, chip, ring, check, footer, tip, pulse,
                   PANEL, PANEL_HI, BASE, INK, ACCENT, GOOD, CX, CY, S)

FUS = "#8f9bb0"
FUS_HI = "#c5cfdd"
CANOPY = "#9fd3f2"


# ------------------------------------------------------------------ shared shapes
def fuselage_plan_path():
    p = skia.Path()
    p.moveTo(0, -225)
    p.quadTo(26, -215, 32, -170); p.lineTo(34, -60); p.lineTo(30, 60); p.lineTo(14, 250)
    p.quadTo(0, 264, -14, 250); p.lineTo(-30, 60); p.lineTo(-34, -60); p.lineTo(-32, -170)
    p.quadTo(-26, -215, 0, -225); p.close()
    return p


def draw_fuselage_plan(c, a=1.0, shadow=0.0, tail=True):
    if tail:
        for sg in (-1, 1):
            e = skia.Path(); e.addOval(skia.Rect.MakeXYWH(sg * 70 - 55, 200, 110, 40))
            part(c, e, PANEL, PANEL_HI, a, shadow=shadow * 0.5)
    part(c, fuselage_plan_path(), FUS, FUS_HI, a, shadow=shadow)
    rrect(c, -19, -72, 38, 108, 16, CANOPY, 0.9 * a)
    rrect(c, -19, -72, 38, 108, 16, "#10151f", 0.85 * a, stroke=3)
    line(c, -19, -20, 19, -20, "#10151f", 3, 0.6 * a); line(c, -19, 14, 19, 14, "#10151f", 3, 0.6 * a)
    circle(c, 0, -228, 15, "#2b3140", a)


def _half(side):
    r = skia.Path(); r.addRect(skia.Rect.MakeXYWH(-100 if side == "L" else 0, -300, 100, 700))
    return skia.Op(fuselage_plan_path(), r, skia.PathOp.kIntersect_PathOp)


def draw_half(c, side, fill, hi, a=1.0, shadow=0.0, canopy=True):
    hp = _half(side)
    part(c, hp, fill, hi, a, shadow=shadow)
    if canopy:
        c.save(); c.clipPath(hp, doAntiAlias=True)
        rrect(c, -19, -72, 38, 108, 16, CANOPY, 0.9 * a)
        rrect(c, -19, -72, 38, 108, 16, "#10151f", 0.85 * a, stroke=3)
        line(c, -19, -20, 19, -20, "#10151f", 3, 0.6 * a); line(c, -19, 14, 19, 14, "#10151f", 3, 0.6 * a)
        c.restore()
    c.drawPath(hp, paint("#10151f", 0.85 * a, stroke=3))


def side_path(flip=False):
    top = [(-450, -8), (-380, -14), (-250, -30), (-130, -52), (-40, -78), (40, -84), (100, -60), (180, -52),
           (300, -48), (400, -40), (450, -14)]
    bot = [(450, 16), (400, 38), (300, 54), (150, 60), (0, 58), (-150, 40), (-300, 12), (-400, 2), (-450, 2)]
    pts = top + bot
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        p.quadTo(pts[i][0], pts[i][1], mx, my)
    p.lineTo(*pts[-1]); p.close()
    fin = poly([(-455, -6), (-478, -150), (-405, -138), (-352, -22)])
    return skia.Op(p, fin, skia.PathOp.kUnion_PathOp)


def dots(c, t, dones):
    for i in range(5):
        on = t >= dones[i]
        circle(c, W - 250 + i * 44, 74, 13, GOOD if on else "#ffffff", 1.0 if on else 0.25)


# ------------------------------------------------------------------ intro
def plane_plan(c, a=1.0, shadow=0.0):
    P = paths()
    part(c, P["base"], BASE, "#7a869b", a, shadow=shadow)
    part(c, P["wingL"], PANEL, PANEL_HI, a); part(c, P["wingR"], PANEL, PANEL_HI, a)
    draw_fuselage_plan(c, a)


def icon_cutters(c, a):
    for sg in (-1, 1):
        with Group(c, 0, 0, sg * 16, a=a):
            rrect(c, -9, 0, 18, 120, 8, "#d94f4f"); rrect(c, -9, 0, 18, 120, 8, "#10151f", 0.8, stroke=3)
            rrect(c, -6, -80, 12, 84, 4, "#c9d1dc"); rrect(c, -6, -80, 12, 84, 4, "#10151f", 0.8, stroke=3)
    circle(c, 0, 0, 10, "#10151f")


def icon_knife(c, a):
    with Group(c, 0, 0, 30, a=a):
        rrect(c, -16, -10, 32, 130, 12, "#e9a23b"); rrect(c, -16, -10, 32, 130, 12, "#10151f", 0.8, stroke=3)
        c.drawPath(poly([(-12, -10), (12, -10), (0, -110)]), paint("#d5dce6"))
        c.drawPath(poly([(-12, -10), (12, -10), (0, -110)]), paint("#10151f", 0.9, stroke=3))


def icon_cement(c, a):
    with Group(c, 0, 0, -18, a=a):
        rrect(c, -34, -70, 68, 150, 14, "#2f7fd1"); rrect(c, -34, -70, 68, 150, 14, "#10151f", 0.8, stroke=3)
        rrect(c, -16, -100, 32, 36, 8, "#e5484d"); rrect(c, -16, -100, 32, 36, 8, "#10151f", 0.8, stroke=3)
        rrect(c, -34, 62, 68, 18, 6, "#1d5da3")


class Intro:
    def __init__(self, tl):
        self.tl, w = tl, tl.word
        self.dur = tl.duration
        self.T = dict(a0=tl.start("a"), tool=tl.start("b"), cut=w("b", "cutters"), knife=w("b", "knife"),
                      cem=w("b", "cement"), paints=tl.start("c"), p1=w("c", "light"), p2=w("c", "olive"),
                      p3=w("c", "earth"))

    def sfx(self):
        T = self.T
        return [(0.25, "chime", -3), (T["a0"] + 0.1, "whoosh", -5), (T["cut"], "pop", -4), (T["knife"], "pop", -4),
                (T["cem"], "pop", -4), (T["p1"], "pop", -4), (T["p2"], "pop", -4), (T["p3"], "pop", -4)]

    def draw(self, c, t):
        T = self.T
        mat(c)
        # plane flies in, then settles small at top while tools/paints show
        fly = prog(t, 0.1, 1.4, "out")
        settle = prog(t, T["tool"] - 0.1, 0.8, "inout")
        y = lerp(CY + 120, 330, settle)
        sc = lerp(1.0, 0.55, settle)
        x = lerp(-300, CX, fly)
        bob = math.sin(t * 2.2) * 6
        with Group(c, x, y + bob, 90 if settle < 0.01 and False else 0, S * sc * (0.9 + 0.1 * fly)):
            plane_plan(c, 1.0, shadow=24)
        # title
        ta = window(t, 0.0, T["tool"] - 0.1, 0.35) * prog(t, 0.2, 0.6, "out")
        if ta > 0.01:
            with Group(c, 0, 0, a=ta):
                c.drawRect(skia.Rect.MakeXYWH(0, 150, W, 180), paint("#0b0f18", 0.5))
                text(c, "SUPERMARINE SPITFIRE Mk II", W / 2, 215, 84, "#ffffff", "black", shadow=0.8, tracking=3)
                text(c, "BEGINNER BUILD GUIDE  ·  REVELL KIT H-50", W / 2, 290, 36, ACCENT, "extrabold", tracking=5)
        # tools
        ya = window(t, T["tool"], T["paints"] - 0.1, 0.3)
        if ya > 0.01:
            for x0, name, fn, t0 in ((CX - 380, "HOBBY CUTTERS", icon_cutters, T["cut"]),
                                     (CX, "CRAFT KNIFE", icon_knife, T["knife"]),
                                     (CX + 380, "PLASTIC CEMENT", icon_cement, T["cem"])):
                p = prog(t, t0, 0.4, "back")
                if p > 0.01:
                    with Group(c, x0, 700, 0, 1.15 * p, a=min(1, p) * ya):
                        rrect(c, -150, -170, 300, 340, 30, "#0e1a16", 0.35)
                        with Group(c, 0, -10):
                            fn(c, 1.0)
                    text(c, name, x0, 905, 34, "#ffffff", "extrabold", a=min(1, p) * ya, tracking=3, shadow=0.6)
        # paints
        pa = window(t, T["paints"] + 0.1, self.dur - 0.05, 0.3)
        if pa > 0.01:
            for x0, name, col, t0 in ((CX - 380, "LIGHT BLUE", "#8fb7d8", T["p1"]),
                                      (CX, "MATT OLIVE GREEN", "#556b3a", T["p2"]),
                                      (CX + 380, "MATT EARTH", "#a58d63", T["p3"])):
                p = prog(t, t0, 0.4, "back")
                if p > 0.01:
                    with Group(c, x0, 700, 0, p, a=min(1, p) * pa):
                        gfx.shadow_rrect(c, -130, -130, 260, 260, 36, 0.4, 14, 8)
                        rrect(c, -130, -130, 260, 260, 36, col)
                        rrect(c, -130, -130, 260, 260, 36, "#10151f", 0.8, stroke=4)
                        rrect(c, -100, -105, 90, 26, 13, "#ffffff", 0.35)
                    text(c, name, x0, 905, 32, "#ffffff", "extrabold", a=min(1, p) * pa, tracking=3, shadow=0.6)
        footer(c)


# ------------------------------------------------------------------ steps 4-5
class Fuse:
    def __init__(self, tl):
        self.tl, w, s = tl, tl.word, tl.start
        self.dur = tl.duration
        T = {}
        T["l10"] = w("a", "ten"); T["l11"] = w("a", "eleven")
        T["dry"] = w("b", "test"); T["dryout"] = w("b", "cleanly") + 0.1
        T["tip0"] = s("b"); T["tip1"] = tl.end("b")
        T["brush"] = w("b2", "brush"); T["edge"] = w("b2", "edge"); T["press"] = w("b2", "press")
        T["join"] = T["press"] + 0.1; T["joined"] = T["join"] + 0.7
        T["step5"] = s("c") - 0.2
        T["drop"] = w("c", "lower") + 0.3; T["land"] = T["drop"] + 1.0
        T["end"] = self.dur
        self.T = T

    def sfx(self):
        T = self.T
        return [(0.2, "whoosh", -6), (T["l10"], "pop", -4), (T["l11"], "pop", -4),
                (T["dry"] + 0.55, "tick", -2), (T["dry"] + 0.7, "ding", -8), (T["dryout"], "swish", -6, 23),
                (T["brush"], "swish", -6, 21), (T["join"] + 0.55, "thud", -3), (T["joined"] + 0.1, "ding", -6),
                (T["step5"] + 0.1, "whoosh", -6), (T["drop"], "swish", -5, 22), (T["land"], "thud", -2),
                (T["land"] + 0.4, "ding", -3)]

    def draw(self, c, t):
        T = self.T
        mat(c)
        z = 1.0 + 0.02 * (t / self.dur)
        c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
        # ---------- step 4: top-down, the two halves slide together left-to-right
        a4 = window(t, 0.15, T["step5"] - 0.05, 0.3)
        if a4 > 0.01:
            F = 1.5
            gk = Track([(0.2, 330.0), (0.9, 250.0, "out"), (T["dry"], 250.0), (T["dry"] + 0.7, 0.0, "inout"),
                        (T["dryout"], 0.0), (T["dryout"] + 0.6, 250.0, "inout"), (T["join"], 250.0),
                        (T["join"] + 0.7, 0.0, "in")])
            g = gk(t)
            bob = math.sin(t * 2.4) * 5 if g > 150 else 0
            pl = 1 + pulse(t, T["join"] + 0.7)
            with Group(c, CX, CY - 5, 0, F * pl, a=a4):
                with Group(c, -g, bob):
                    draw_half(c, "L", FUS, FUS_HI, 1.0, shadow=min(g, 120) * 0.12 + 6)
                with Group(c, g, -bob):
                    draw_half(c, "R", "#707c93", "#a8b4c7", 1.0, shadow=min(g, 120) * 0.12 + 6)
                # tailplane appears once joined
                # cement bead along the left half's inner edge
                cp = prog(t, T["brush"], T["edge"] - T["brush"] + 0.2, "linear")
                if cp > 0.01 and t < T["join"] + 0.7:
                    fade = window(t, T["brush"], T["join"] + 0.45, 0.1)
                    for k in range(int(26 * cp)):
                        y = -215 + k * 18
                        circle(c, -g + 2, y, 3.6, "#fff3a8", 0.95 * fade)
                # dry-fit glow on the seam
                dg = window(t, T["dry"] + 0.6, T["dryout"] - 0.1, 0.12) * (1 - prog(t, T["dryout"] - 0.1, 0.1))
                if dg > 0.01 and g < 4:
                    line(c, 0, -222, 0, 248, GOOD, 8, 0.9 * dg)
                # glue-contact flash when the halves close
                fl = (t - (T["join"] + 0.7)) / 0.6
                if 0 <= fl <= 1:
                    line(c, 0, -225, 0, 250, "#ffffff", 12 * (1 - fl) + 2, 0.95 * (1 - fl))
                    for k in range(9):
                        yy = -200 + k * 52
                        circle(c, 0, yy, 4 + 22 * fl, "#fff3a8", 0.7 * (1 - fl), stroke=3)
                if t >= T["join"] + 0.7:
                    line(c, 0, -225, 0, 250, "#10151f", 2, 0.35)
                    for sg in (-1, 1):
                        e = skia.Path(); e.addOval(skia.Rect.MakeXYWH(sg * 70 - 55, 200, 110, 40))
                        part(c, e, PANEL, PANEL_HI, 1.0)
                    draw_half(c, "L", FUS, FUS_HI, 1.0); draw_half(c, "R", "#707c93", "#a8b4c7", 1.0)
                    line(c, 0, -225, 0, 250, "#10151f", 2, 0.35)
            # inward arrows while apart
            if g > 120:
                ga = clamp((g - 120) / 60) * window(t, 0.9, T["join"] + 0.2, 0.2)
                for sg in (-1, 1):
                    xs = CX + sg * 250
                    line(c, xs, CY, xs - sg * 120, CY, ACCENT, 7, ga * 0.9)
                    c.drawPath(poly([(xs - sg * 120, CY - 20), (xs - sg * 120, CY + 20), (xs - sg * 152, CY)]), paint(ACCENT, ga))
            la = window(t, T["l10"], T["join"] + 0.2, 0.2)
            label(c, CX - g * F - 25, CY + 150, CX - 520, CY + 330, "10", prog(t, T["l10"], 0.3, "back") * la)
            label(c, CX + g * F + 25, CY + 150, CX + 520, CY + 330, "11", prog(t, T["l11"], 0.3, "back") * la)
            ring(c, CX, CY, t, T["join"] + 0.7, "#ffffff", 60, 380)
            if T["joined"] < t < T["step5"]:
                check(c, CX + 330, CY - 250, t, T["joined"] + 0.1)
        # ---------- step 5: plan view, fuselage lowers onto wing assembly
        a5 = prog(t, T["step5"] + 0.1, 0.5, "out")
        if a5 > 0.01:
            h = Track([(T["step5"] + 0.3, 220.0), (T["step5"] + 0.9, 220.0), (T["drop"], 220.0), (T["land"], 0.0, "in")])(t)
            with Group(c, CX, CY, 0, S * (1 + pulse(t, T["land"])), a=a5):
                draw_base(c)
                with Group(c, 0, -21):
                    seat_plan(c, 1.0, 1.0)
                draw_wing(c, "L"); draw_wing(c, "R")
                with Group(c, 0, -h * 0.25 + (math.sin(t * 2.4) * 5 if h > 100 else 0), 0, 1 + 0.18 * h / 220):
                    draw_fuselage_plan(c, 1.0, shadow=h * 0.5)
                if h > 90:
                    ga = clamp((h - 90) / 60) * window(t, T["step5"] + 0.9, T["land"] - 0.1, 0.2)
                    line(c, 190, -80, 190, 50, ACCENT, 6, ga * 0.9)
                    c.drawPath(poly([(172, 40), (208, 40), (190, 72)]), paint(ACCENT, ga))
                    line(c, -190, -80, -190, 50, ACCENT, 6, ga * 0.9)
                    c.drawPath(poly([(-208, 40), (-172, 40), (-190, 72)]), paint(ACCENT, ga))
            ring(c, CX, CY, t, T["land"], ACCENT, 40, 260)
            if t > T["land"] + 0.3:
                check(c, CX + 330, CY - 250, t, T["land"] + 0.35)
        c.restore()
        tip(c, window(t, T["tip0"], T["tip1"], 0.25), "Test-fit first, glue second")
        chip(c, window(t, 0.2, T["step5"], 0.25), 4, "Join the fuselage halves")
        chip(c, window(t, T["step5"] + 0.3, self.dur - 0.1, 0.25), 5, "Fuselage onto the wings")
        dots(c, t, [-1, -1, -1, T["joined"] + 0.1, T["land"]])
        footer(c)


# ------------------------------------------------------------------ outro
class Outro:
    ROWS = ["Upper wing panels", "Pilot into seat", "Seat into wing base", "Join the fuselage halves", "Fuselage onto the wings"]

    def __init__(self, tl):
        self.tl, w, s = tl, tl.word, tl.start
        self.dur = tl.duration
        a = tl.ph["a"]
        t0, t1 = a["start"] + 0.2, a["end"] - 0.3
        self.T = dict(rows=[lerp(t0, t1, i / 5) for i in range(5)], nxt=s("b"), wheels=w("b", "wheels"),
                      prop=w("b", "propeller"), dec=w("b", "decals"), thanks=s("c"))

    def sfx(self):
        T = self.T
        out = [(t, "tick", -3) for t in T["rows"]]
        out += [(T["wheels"], "pop", -4), (T["prop"], "pop", -4), (T["dec"], "pop", -4),
                (T["thanks"], "chime", -3), (T["thanks"] + 0.15, "ding", -6)]
        return out

    def draw(self, c, t):
        T = self.T
        mat(c)
        # recap list
        la = window(t, 0.1, T["nxt"] - 0.15, 0.3)
        if la > 0.01:
            with Group(c, 0, 0, a=la):
                text(c, "WHAT YOU'VE BUILT", 560, 240, 40, ACCENT, "black", tracking=6)
                for i, (name, t0) in enumerate(zip(self.ROWS, T["rows"])):
                    p = prog(t, t0, 0.35, "back")
                    if p <= 0.01:
                        continue
                    y = 340 + i * 110
                    with Group(c, 560 - 40 * (1 - p), y, 0, 1, a=min(1, p)):
                        gfx.shadow_rrect(c, -330, -42, 660, 84, 42, 0.35, 10, 5)
                        rrect(c, -330, -42, 660, 84, 42, "#fbf7ee")
                        circle(c, -280, 0, 28, GOOD)
                        pth = skia.Path(); pth.moveTo(-292, 2); pth.lineTo(-282, 12); pth.lineTo(-266, -9)
                        c.drawPath(pth, paint("#ffffff", 1.0, stroke=7))
                        text(c, f"Step {i + 1}", -230, 0, 22, "#6b7385", "bold", align="left")
                        text(c, name, -130, 0, 32, INK, "extrabold", align="left")
                with Group(c, 1470, 560 + math.sin(t * 2.2) * 8, 0, 0.8):
                    plane_plan(c, 1.0, shadow=18)
        # up next
        na = window(t, T["nxt"], T["thanks"] - 0.1, 0.3)
        if na > 0.01:
            with Group(c, 0, 0, a=na):
                text(c, "UP NEXT", W / 2, 250, 64, "#ffffff", "black", tracking=8, shadow=0.7)
                for x0, name, t0, kind in ((CX - 380, "WHEELS", T["wheels"], "w"), (CX, "PROPELLER", T["prop"], "p"),
                                           (CX + 380, "DECALS", T["dec"], "d")):
                    p = prog(t, t0, 0.4, "back")
                    if p <= 0.01:
                        continue
                    with Group(c, x0, 560, 0, p, a=min(1, p)):
                        gfx.shadow_rrect(c, -150, -170, 300, 340, 36, 0.4, 14, 8)
                        rrect(c, -150, -170, 300, 340, 36, "#fbf7ee")
                        if kind == "w":
                            circle(c, 0, -10, 80, "#2b3140"); circle(c, 0, -10, 42, "#c9d1dc"); circle(c, 0, -10, 10, "#2b3140")
                        elif kind == "p":
                            with Group(c, 0, -10, t * 220):
                                for k in range(3):
                                    with Group(c, 0, 0, k * 120):
                                        c.drawOval(skia.Rect.MakeXYWH(-16, -100, 32, 100), paint("#4b5568"))
                            circle(c, 0, -10, 16, "#e9a23b")
                        else:
                            circle(c, 0, -10, 78, "#e5484d"); circle(c, 0, -10, 54, "#ffffff"); circle(c, 0, -10, 28, "#2f6bd1")
                    text(c, name, x0, 790, 34, "#ffffff", "extrabold", a=min(1, p), tracking=3, shadow=0.7)
        # thanks
        ta = prog(t, T["thanks"], 0.5, "out")
        if ta > 0.01:
            with Group(c, 0, 0, a=ta):
                c.drawRect(skia.Rect.MakeWH(W, H), paint("#0b0f18", 0.72 * ta))
                s = 0.9 + 0.1 * prog(t, T["thanks"], 0.5, "back")
                with Group(c, W / 2, 470, 0, s):
                    text(c, "THANKS FOR BUILDING ALONG!", 0, 0, 84, "#ffffff", "black", tracking=2, shadow=0.8)
                text(c, "Steps 6–18 coming next", W / 2, 570, 40, ACCENT, "extrabold", tracking=5, a=prog(t, T["thanks"] + 0.4, 0.5))
                fx = lerp(-300, W + 300, prog(t, T["thanks"] + 0.3, 2.6, "linear"))
                with Group(c, fx, 760, 0, 0.35):
                    plane_plan(c, 1.0)
                for k in range(5):
                    line(c, fx - 200 - k * 70, 760 + (k - 2) * 26, fx - 120 - k * 70, 760 + (k - 2) * 26, "#ffffff", 5, 0.25)
        footer(c)
