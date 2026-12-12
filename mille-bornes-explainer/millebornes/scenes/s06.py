"""Scene 6 — Safety cards: one of each, what each blocks; Maya plays Right of Way and takes an extra turn."""
import math
from engine import gfx
from engine.gfx import Group, text, rrect, circle
from engine.ease import prog, window
from millebornes import table as T
from millebornes.board import snapshot
from millebornes.scenes.base import BoardScene
from millebornes.faces import _shield

MAYA_FOCUS = (820, 690, 1.4)
WIDE = (960, 540, 1.0)

S05_END = dict(Maya=dict(battle=["Roll", "Flat Tire", "Spare Tire"], dist=[75]),
               Leo=dict(battle=["Roll"]), Sam=dict(battle=["Roll"]))

SAFE_X = [480, 800, 1120, 1440]
LINKS = [("Extra Tank", ["Out of Gas"]), ("Puncture-Proof", ["Flat Tire"]), ("Driving Ace", ["Accident"]),
         ("Right of Way", ["Stop", "Speed Limit"])]


class Scene(BoardScene):
    number, title = 5, "Safety cards"

    def build(self):
        tl, b = self.tl, self.board
        b.__init__(snapshot(**S05_END), draw_n=75, discard=["Repairs"])
        self.t_a = tl.start("a")
        self.t_one = self.w("a", "only one")
        self.t_safe = [self.w("b", "extra tank"), self.w("b", "puncture proof"), self.w("b", "driving ace"),
                       self.w("b", "right of way")]
        self.t_haz = [[self.w("b", "out of gas")], [self.w("b", "flat tire")], [self.w("b", "accident")],
                      [self.w("b", "stop"), self.w("b", "speed limit")]]
        tb_end = tl.end("b")
        # silent turns for Leo and Sam while the panel clears (pause after b)
        b.draw(tb_end + 0.5, "Leo")
        b.play(tb_end + 0.9, "Leo", 100, "dist")
        b.draw(tb_end + 1.4, "Sam")
        b.play(tb_end + 1.8, "Sam", 100, "dist")
        self.tags = [(tb_end + 0.8, tb_end + 1.9, "Leo", "LEO: 100", "#fbf7ee"),
                     (tb_end + 1.7, tb_end + 2.8, "Sam", "SAM: 100", "#fbf7ee")]
        tc = tl.start("c")
        b.draw(tc + 0.1, "Maya")
        t_row = self.w("c", "right of way")
        b.play(t_row - 0.4, "Maya", "Right of Way", "safety", glow="#ffd54a")
        self.t_row_land = t_row + 0.2
        self.t_cures = self.w("c", "cures")
        self.t_never = self.w("c", "never")
        t_draw = self.w("d", "draw")
        b.draw(t_draw - 0.1, "Maya")
        b.play(self.w("d", "another turn") + 0.1, "Maya", 100, "dist")
        self.t_extra = self.w("d", "whenever")
        self.turns = [(tb_end + 0.3, "Leo"), (tb_end + 1.2, "Sam"), (tc - 0.1, "Maya")]
        self.cam = T.Camera([(0, WIDE), (tc + 0.2, WIDE), (tc + 1.2, MAYA_FOCUS), (tl.duration, MAYA_FOCUS)])
        ev = [(t - 0.05, "shield", -10) for t in self.t_safe]
        ev += [(t, "thud", -12) for ts in self.t_haz for t in ts]
        ev += [(self.t_extra + 0.3, "ding", -9)]
        self.extra_sfx = ev

    def world(self, c, t, st):
        x, y = T.to_world("Maya", -470, 0)
        a = prog(t, self.t_row_land, 0.4, "back")
        if t >= self.t_row_land:
            # shield burst
            r = 60 + 120 * prog(t, self.t_row_land, 0.8, "out")
            circle(c, x - 60, y, r, "#ffd54a", 0.5 * (1 - prog(t, self.t_row_land, 0.8)), stroke=8)
            ta = window(t, self.t_row_land, self.t_extra - 0.3, 0.3)
            T.caption_tag(c, x - 30, y - 98, "NO ROLL NEEDED NOW", a=ta, col="#ffd54a", size=20)
        ea = window(t, self.t_extra, self.tl.duration - 0.2, 0.3)
        if ea > 0:
            bx, by = self.board.pile_pos("Maya", "battle")
            T.caption_tag(c, bx + 120, by - 98, "EXTRA TURN!", a=ea, col="#2fd07a", size=20)

    def hud(self, c, t, st):
        pa = window(t, self.t_a, self.tl.end("b") + 0.35, 0.35)
        if pa <= 0:
            return
        T.dim(c, pa * 0.8)
        T.panel(c, 960, 560, 1440, 760, a=pa, title="FOUR SAFETIES · ONE OF EACH")
        for i, (sname, hz) in enumerate(LINKS):
            x = SAFE_X[i]
            sa = prog(t, self.t_a + 0.4 + i * 0.25, 0.45, "back") * pa
            hi = window(t, self.t_safe[i], self.t_safe[i] + 1.6, 0.2)
            if sa > 0:
                T.card_at(c, x, 410, sname, 0.95, a=min(1, sa), glow="#ffd54a", glow_a=hi * pa)
            for k, h in enumerate(hz):
                th = self.t_haz[i][k]
                ha = prog(t, th - 0.15, 0.4, "back") * pa
                if ha <= 0:
                    continue
                hx = x if len(hz) == 1 else x - 85 + 170 * k
                gfx.arrow(c, [(x, 520), ((x + hx) / 2, 560), (hx, 610)], "#e0a21b", 7, min(1, ha), 22, min(1, ha))
                T.card_at(c, hx, 720, h, 0.72, a=min(1, ha))
                # blocked stamp
                with Group(c, hx, 720, -14, 0.8 + 0.2 * ha, a=min(1, ha)):
                    rrect(c, -70, -20, 140, 40, 10, "#1f2433", 0.85)
                    text(c, "BLOCKED", 0, 0, 22, "#ffd54a", "black", tracking=1)
                with Group(c, hx + 44, 650, 0, 1.2 * min(1, ha)):
                    _shield(c, 0, 0, 1.0)
        oa = prog(t, self.t_one - 0.1, 0.4, "back") * pa
        if oa > 0:
            T.caption_tag(c, 960, 860, "ONLY ONE OF EACH IN THE DECK", a=oa, col="#ffd54a", size=24)
