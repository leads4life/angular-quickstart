"""Scene 10 — Recap checklist and outro."""
import math
from engine import gfx
from engine.gfx import Group, text, rrect, circle, W, H
from engine.ease import prog, window
from millebornes import table as T, deck
from millebornes.scenes.s01 import draw_cars, title_card


class Scene:
    def __init__(self, tl):
        self.tl = tl
        w = tl.word
        self.t_rm = w("a", "remove")
        self.t_cards = [w("a", "stop"), w("a", "accident"), w("a", "out of gas"), w("a", "flat tire"),
                        w("a", "speed limit")]
        self.t_deal = w("b", "deal")
        self.t_race = w("b", "race")
        self.t_ext = w("b", "extend")
        self.t_c = tl.start("c")
        self.t_road = w("c", "hit the road")

    def sfx(self):
        ev = [(self.t_rm - 0.1, "pop", -8)]
        ev += [(t - 0.05, "flick", -6, 70 + i) for i, t in enumerate(self.t_cards)]
        ev += [(self.t_deal - 0.1, "riffle", -10, 71), (self.t_race - 0.1, "pop", -8), (self.t_ext - 0.1, "pop", -8),
               (self.t_c - 0.1, "whoosh", -6, 72), (self.t_road - 0.2, "engine", -6), (self.t_road + 0.6, "ding", -6)]
        return ev

    def draw(self, c, t):
        tl = self.tl
        T.background(c)
        for p in T.TURN_ORDER:
            T.plate(c, p)
        T.step_chip(c, t, 9, "Recap", t_out=self.t_c - 0.3)
        # cars cruise the loop under the recap, then take off at the end
        # integrate a speed ramp (0.25 -> 1.65 rad/s over 1.2 s) so the cars never jump
        ts, ramp = self.t_road - 0.3, 1.2
        extra = 0.0 if t < ts else (1.4 * (t - ts) ** 2 / (2 * ramp) if t < ts + ramp else 1.4 * (ramp / 2 + (t - ts - ramp)))
        draw_cars(c, t, a=1.0, phase=0.25 * t + extra)
        pa = window(t, 0.2, self.t_c - 0.2, 0.35)
        if pa > 0:
            T.dim(c, 0.6 * pa)
            T.panel(c, 960, 515, 1400, 700, a=pa, title="3-PLAYER CHECKLIST")
            items = [
                (self.t_rm, "1", "Remove 1 Stop, Accident, Out of Gas, Flat Tire, Speed Limit", "101 cards"),
                (self.t_deal, "2", "Deal 6 cards each · player left of the dealer starts", "83 to draw"),
                (self.t_race, "3", "Race to EXACTLY 700 miles · play your own piles", "700"),
                (self.t_ext, "4", "First to 700 may call Extension to 1,000", "+200?"),
            ]
            for i, (t0, n, s, badge) in enumerate(items):
                a = prog(t, t0 - 0.15, 0.35, "out") * pa
                if a <= 0:
                    continue
                y = 270 + i * 118 + (i > 0) * 120
                with Group(c, 960 + 30 * (1 - a), y, a=a):
                    circle(c, -600, 0, 30, "#e5484d")
                    text(c, n, -600, 0, 30, "#ffffff", "black")
                    text(c, s, -550, 0, 32, "#1f2433", "extrabold", align="left", max_w=980)
                    bw = gfx.text_width(badge, 24, "black") + 36
                    rrect(c, 640 - bw, -24, bw, 48, 24, "#1f2433")
                    text(c, badge, 640 - bw / 2, 0, 24, "#ffd54a", "black")
            # mini removed cards under item 1
            for i, (tc, name) in enumerate(zip(self.t_cards, deck.THREE_PLAYER_REMOVE)):
                a = prog(t, tc - 0.12, 0.35, "back") * pa
                if a > 0.01:
                    T.card_at(c, 470 + i * 120, 395, name, 0.62 * (0.8 + 0.2 * a), a=min(1, a), rot=-4 + 2 * i)
        # outro
        oa = prog(t, self.t_c - 0.1, 0.5, "out")
        if oa > 0:
            title_card(c, t, oa, sub="Now shuffle up and hit the road!")
        fade = prog(t, tl.duration - 0.8, 0.7)
        if fade > 0:
            c.drawRect(gfx.skia.Rect.MakeWH(W, H), gfx.paint("#000000", fade))
