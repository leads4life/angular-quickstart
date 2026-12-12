"""Scene 1 — Hook: three players, cars racing the table's road loop, title, what's different with 3, edition."""
import math
import skia
from engine import gfx
from engine.gfx import Group, text, rrect, circle, paint, W, H
from engine.ease import prog, window
from millebornes import table as T

LOOP = (W / 2, H / 2, 560, 305)


def car_top(c, x, y, ang, col, s=1.0):
    """Top-down cartoon car pointing along `ang` (degrees)."""
    with Group(c, x, y, ang, s):
        rrect(c, -34, -20, 68, 40, 14, "#000000", 0.25)
        rrect(c, -32, -18, 64, 36, 13, col)
        rrect(c, -6, -14, 22, 28, 7, "#ffffff", 0.8)       # windscreen
        rrect(c, -26, -14, 12, 28, 5, "#ffffff", 0.35)     # rear window
        for dx in (-20, 18):
            for dy in (-21, 17):
                rrect(c, dx - 7, dy, 14, 5, 2, "#1f2433")


def draw_cars(c, t, a=1.0, speed=0.35, t0=0.0, phase=None):
    """phase (radians travelled) overrides speed*(t-t0) when the speed varies over time."""
    if a <= 0.003:
        return
    cx, cy, rx, ry = LOOP
    ph = (t - t0) * speed if phase is None else phase
    with Group(c, 0, 0, a=a):
        for i, p in enumerate(T.TURN_ORDER):
            th = -math.pi / 2 + i * 0.35 + ph
            x, y = cx + rx * math.cos(th), cy + ry * math.sin(th)
            dx, dy = -rx * math.sin(th), ry * math.cos(th)
            car_top(c, x, y, math.degrees(math.atan2(dy, dx)), T.PLAYERS[p]["color"], 1.1)


def milestone(c, x, y, s=1.0):
    with Group(c, x, y, 0, s):
        p = skia.Path()
        p.moveTo(-60, 80)
        p.lineTo(-60, -20)
        p.cubicTo(-60, -95, 60, -95, 60, -20)
        p.lineTo(60, 80)
        p.close()
        c.drawPath(p, paint("#fffdf7"))
        c.save()
        c.clipPath(p, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(-70, -100, 140, 70), paint("#e5484d"))
        c.restore()
        c.drawPath(p, paint("#1f2433", 1, stroke=5))
        text(c, "1000", 0, 22, 40, "#1f2433", "black")
        rrect(c, -78, 80, 156, 14, 7, "#c9c2ad")


def title_card(c, t, a, sub=None):
    with Group(c, W / 2, 470, 0, 0.9 + 0.1 * a, a=a):
        gfx.shadow_rrect(c, -560, -150, 1120, 300, 40, 0.5, 20, 10)
        rrect(c, -560, -150, 1120, 300, 40, "#fbf7ee")
        milestone(c, -400, 0, 1.0)
        text(c, "MILLE BORNES", 90, -52, 92, "#1f2433", "display-black")
        text(c, "say it: “meel born”", 90, 24, 30, "#e5484d", "black")
        text(c, sub or "The classic French racing card game", 90, 84, 32, "#5b6271", "bold")


class Scene:
    def __init__(self, tl):
        self.tl = tl
        w = tl.word
        self.t_players = w("a", "three players")
        self.t_trip = w("a", "road trip")
        self.t_flat = w("a", "flat tires")
        self.t_title = w("b", "this is")
        self.t_c = tl.start("c")
        self.t_b1 = w("c", "race on your own")
        self.t_b2 = w("d", "remove")
        self.t_b3 = w("d", "trip is shorter")
        self.t_twist = w("d", "twist")
        self.t_e = w("e", "following")
        self.t_check = w("e", "newer")

    def sfx(self):
        return [(self.t_players + i * 0.15, "pop", -10) for i in range(3)] + [
            (self.t_trip - 0.2, "engine", -8), (self.t_flat - 0.3, "whoosh", -8, 3), (self.t_flat, "thud", -2),
            (self.t_flat + 0.05, "horn", -10), (self.t_title - 0.1, "ding", -6), (self.t_b1, "pop", -8),
            (self.t_b2, "pop", -8), (self.t_b3, "pop", -8), (self.t_twist, "chime", -10), (self.t_e, "flick", -8, 4)]

    def draw(self, c, t):
        tl = self.tl
        # gentle camera push-in on the empty table
        z = 1.08 - 0.08 * prog(t, 0, 3.0, "out")
        c.save()
        c.translate(W / 2, H / 2)
        c.scale(z, z)
        c.translate(-W / 2, -H / 2)
        T.background(c)
        car_a = prog(t, self.t_trip - 0.4, 0.5) * (1 - prog(t, self.t_title - 0.3, 0.6) * 0.65) * (1 - prog(t, tl.duration - 1.2, 0.9))
        draw_cars(c, t, a=car_a, speed=0.9, t0=self.t_trip - 0.4)
        for i, p in enumerate(T.TURN_ORDER):
            pa = prog(t, self.t_players - 0.1 + i * 0.15, 0.4, "back")
            if pa > 0.01:
                x, y = T.PLAYERS[p]["plate"]
                with Group(c, x, y, 0, pa, a=min(1, pa)):
                    with Group(c, -x, -y):
                        T.plate(c, p)
        # flat tire slap
        fa = window(t, self.t_flat - 0.1, self.t_title - 0.3, 0.2)
        if fa > 0:
            s = 1.6 - 0.6 * prog(t, self.t_flat - 0.3, 0.35, "out")
            T.card_at(c, W / 2, H / 2, "Flat Tire", s, rot=-8, a=fa, glow="#ff6b5b", glow_a=fa)
        c.restore()
        # title
        ta = window(t, self.t_title - 0.1, self.t_c - 0.2, 0.35)
        if ta > 0:
            title_card(c, t, ta)
        # what's different with 3
        badges = [(self.t_b1, "RACE SOLO", "no partners", "#3ab0ff"),
                  (self.t_b2, "REMOVE 5", "hazard cards", "#e5484d"),
                  (self.t_b3, "700 MILES", "+ a twist: Extension", "#ffc23d")]
        ba = window(t, self.t_c - 0.1, tl.duration - 0.5, 0.3)
        if ba > 0:
            T.dim(c, 0.45 * ba)
            text(c, "WITH 3 PLAYERS", W / 2, 250, 48, "#fbf7ee", "display-black", a=ba, shadow=0.6)
            for i, (t0, big, small, col) in enumerate(badges):
                a = prog(t, t0 - 0.15, 0.4, "back") * ba
                if a <= 0.01:
                    continue
                x = W / 2 + (i - 1) * 420
                with Group(c, x, 470, 0, 0.7 + 0.3 * a, a=min(1, a)):
                    gfx.shadow_rrect(c, -180, -120, 360, 240, 30, 0.45, 14, 8)
                    rrect(c, -180, -120, 360, 240, 30, "#fbf7ee")
                    rrect(c, -180, -120, 360, 50, 30, col)
                    rrect(c, -180, -90, 360, 20, 0, col)
                    text(c, f"{i + 1}", 0, -95, 26, "#ffffff", "black")
                    text(c, big, 0, 10, 50, "#1f2433", "display-black")
                    text(c, small, 0, 70, 26, "#5b6271", "bold")
            ea = prog(t, self.t_e - 0.1, 0.4, "out") * ba
            if ea > 0:
                T.caption_tag(c, W / 2, 700, "RULES: PARKER BROTHERS RULEBOOK · 1988 REVISION", a=ea, col="#ffd54a", size=26)
            ca = prog(t, self.t_check - 0.1, 0.4, "out") * ba
            if ca > 0:
                T.caption_tag(c, W / 2, 770, "NEWER PRINTINGS CAN DIFFER — CHECK YOUR EDITION", a=ca, size=24)
