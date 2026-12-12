"""Scene 5 — Hazards and remedies (Flat Tire on Maya, Spare Tire, still needs Roll; reference; Speed Limit)."""
import math
from engine import gfx
from engine.gfx import Group, text, rrect, circle
from engine.ease import prog, window
from millebornes import table as T
from millebornes.board import snapshot
from millebornes.scenes.base import BoardScene

MAYA_FOCUS = (860, 690, 1.45)
WIDE = (960, 540, 1.0)

S04_END = dict(Maya=dict(battle=["Roll"], dist=[75]), Leo=dict(battle=["Roll"]))


class Scene(BoardScene):
    number, title = 4, "Hazards & remedies"

    def build(self):
        tl, b = self.tl, self.board
        b.__init__(snapshot(**S04_END), draw_n=79, discard=["Repairs"])
        t_leo = self.w("a", "leo")
        b.draw(t_leo - 0.15, "Leo")
        b.play(self.w("a", "flat tire") - 0.3, "Leo", "Flat Tire", "battle", target="Maya", glow="#ff6b5b")
        self.t_stopped = self.w("a", "stopped")
        ta = tl.end("a")
        b.draw(ta + 0.15, "Sam")
        b.play(ta + 0.65, "Sam", "Roll", "battle")
        tb = tl.start("b")
        b.draw(tb - 0.05, "Maya")
        b.play(self.w("b", "spare tire") - 0.3, "Maya", "Spare Tire", "battle", glow="#2fd07a")
        self.turns = [(t_leo - 0.3, "Leo"), (ta + 0.05, "Sam"), (tb - 0.2, "Maya")]
        self.tags = [(ta + 0.6, ta + 1.7, "Sam", "SAM: ROLL", "#fbf7ee")]
        self.t_fresh = self.w("c", "fresh roll")
        self.t_c = tl.start("c")
        self.t_d = tl.start("d")
        self.pairs = [(self.w("d", "out of gas"), self.w("d", "gasoline"), "Out of Gas", "Gasoline"),
                      (self.w("d", "flat tire"), self.w("d", "spare tire"), "Flat Tire", "Spare Tire"),
                      (self.w("d", "accident"), self.w("d", "repairs"), "Accident", "Repairs"),
                      (self.w("d", "stop"), self.w("d", "roll"), "Stop", "Roll")]
        self.t_e = tl.start("e")
        self.t_sep = self.w("e", "separate")
        self.t_slow = self.w("e", "only slows")
        self.t_25 = self.w("e", "twenty fives")
        self.t_50 = self.w("e", "fifties")
        self.t_eol = self.w("e", "end of limit")
        self.cam = T.Camera([(0, WIDE), (t_leo - 0.1, WIDE), (t_leo + 0.9, MAYA_FOCUS), (ta - 0.1, MAYA_FOCUS),
                             (ta + 0.5, WIDE), (tb - 0.3, WIDE), (tb + 0.5, MAYA_FOCUS),
                             (self.t_d - 0.4, MAYA_FOCUS), (self.t_d + 0.4, WIDE)])
        ev = []
        for th, tr, _, _ in self.pairs:
            ev += [(th - 0.05, "flick", -6, 11), (tr - 0.05, "pop", -9)]
        ev += [(self.t_sep - 0.1, "swish", -6, 12), (self.t_slow, "thud", -10), (self.t_25, "pop", -9),
               (self.t_50, "pop", -9), (self.t_eol - 0.1, "swish", -6, 13), (self.t_eol + 0.4, "ding", -9)]
        self.extra_sfx = ev

    def world(self, c, t, st):
        x, y = self.board.pile_pos("Maya", "battle")
        a = window(t, self.t_stopped - 0.1, self.t_stopped + 1.3, 0.2)
        if a > 0:
            T.caption_tag(c, x, y - 92, "CAR STOPPED!", a=a, col="#e5484d", fg="#ffffff", size=20)
        a = window(t, self.t_c, self.t_d - 0.5, 0.25)
        if a > 0:
            T.caption_tag(c, x, y - 92, "STILL STOPPED", a=a, col="#8a93a6", fg="#ffffff", size=20)
            ga = prog(t, self.t_fresh - 0.2, 0.4, "out") * a
            if ga > 0:
                bob = math.sin(t * 4) * 4
                T.card_at(c, x + 118, y - 10 + bob, "Roll", 0.54, a=0.85 * ga, glow="#2fd07a", glow_a=0.8 * ga)
                T.caption_tag(c, x + 118, y + 78, "NEXT TURN", a=ga, col="#2fd07a", size=18)

    def hud(self, c, t, st):
        tl = self.tl
        pd = window(t, self.t_d - 0.1, self.t_e - 0.4, 0.35)
        if pd > 0:
            T.dim(c, pd * 0.8)
            T.panel(c, 960, 560, 1440, 720, a=pd, title="EACH HAZARD HAS ONE REMEDY", tag="QUICK REFERENCE")
            for i, (th, tr, hz, rm) in enumerate(self.pairs):
                x = 495 + i * 310
                ha = prog(t, th - 0.1, 0.35, "back") * pd
                ra = prog(t, tr - 0.1, 0.35, "back") * pd
                if ha > 0:
                    T.card_at(c, x, 470, hz, 0.92, a=min(1, ha))
                if ra > 0:
                    gfx.arrow(c, [(x, 580), (x, 610), (x, 650)], "#1f2433", 7, min(1, ra), 22, min(1, ra * 1.5))
                    T.card_at(c, x, 770, rm, 0.92, a=min(1, ra))
        pe = window(t, self.t_e - 0.1, tl.duration - 0.35, 0.35)
        if pe > 0:
            T.dim(c, pe * 0.8)
            T.panel(c, 960, 560, 1440, 720, a=pe, title="SPEED LIMIT GOES ON THE SPEED PILE", tag="EXAMPLE")
            # speed pile slot
            T.zone(c, 470, 560, 1, None, scale=1.25, a=pe, col="#8a93a6")
            text(c, "SPEED PILE", 470, 700, 24, "#5b6271", "black", a=pe, tracking=1)
            sa = prog(t, self.t_sep - 0.15, 0.5, "out") * pe
            if sa > 0:
                T.card_at(c, 470, 560 - 120 * (1 - sa), "Speed Limit", 0.95, a=min(1, sa * 1.5))
            ea = prog(t, self.t_eol - 0.15, 0.5, "out") * pe
            if ea > 0:
                T.card_at(c, 470 + 140 * (1 - ea), 560 + 8, "End of Limit", 0.95, rot=4 * (1 - ea), a=min(1, ea * 1.5))
            limited = sa > 0.5 and ea < 0.5
            for i, v in enumerate([25, 50, 75, 100, 200]):
                x = 740 + i * 170
                T.card_at(c, x, 560, v, 0.85, a=pe)
                if v >= 75:
                    ga = prog(t, self.t_slow, 0.35) * (1 - prog(t, self.t_eol + 0.2, 0.35)) * pe
                    if ga > 0:
                        rrect(c, x - 66, 560 - 92, 132, 184, 12, "#3a3f4d", 0.6 * ga)
                        gfx.line(c, x - 40, 520, x + 40, 600, "#e5484d", 10, ga)
                        gfx.line(c, x + 40, 520, x - 40, 600, "#e5484d", 10, ga)
                else:
                    ta = prog(t, self.t_25 if v == 25 else self.t_50, 0.3, "back") * pe
                    if ta > 0 and limited:
                        circle(c, x + 50, 470, 24, "#2a9d63", ta)
                        p = gfx.poly([(x + 38, 470), (x + 47, 480), (x + 63, 460)], close=False)
                        c.drawPath(p, gfx.paint("#ffffff", ta, stroke=5))
            if limited:
                T.caption_tag(c, 1080, 740, "ONLY 25s AND 50s WHILE LIMITED", a=prog(t, self.t_slow, 0.3) * pe,
                              col="#e0a21b", size=24)
            elif ea > 0.5:
                T.caption_tag(c, 1080, 740, "LIMIT LIFTED: ANY DISTANCE AGAIN", a=ea * pe, col="#2a9d63",
                              fg="#ffffff", size=24)
