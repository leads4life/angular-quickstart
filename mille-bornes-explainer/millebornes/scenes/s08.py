"""Scene 8 — Finish exactly at 700; the Extension decision and its bonuses."""
import math
from engine import gfx
from engine.gfx import Group, text, rrect, circle
from engine.ease import prog, window
from millebornes import table as T
from millebornes.board import snapshot
from millebornes.scenes.base import BoardScene

MAYA_FOCUS = (900, 700, 1.35)
WIDE = (960, 540, 1.0)

SNAP = dict(Maya=dict(battle=["Roll", "Flat Tire", "Spare Tire"], dist=[75, 100, 100, 75, 50, 100, 100],
                      safety=[("Right of Way", False)]),
            Leo=dict(battle=["Roll"], dist=[100, 200, 75, 100, 50], safety=[("Driving Ace", True)]),
            Sam=dict(battle=["Roll"], dist=[100, 100, 50, 75, 75, 50]))


def confetti(c, t, t0, x, y, n=40):
    if not (t0 <= t <= t0 + 1.6):
        return
    p = (t - t0) / 1.6
    cols = ["#ff6b5b", "#3ab0ff", "#ffc23d", "#2fd07a", "#ffffff"]
    for k in range(n):
        ang = (k * 137.5) % 360
        sp = 220 + (k * 53) % 180
        dx = math.cos(math.radians(ang)) * sp * p
        dy = math.sin(math.radians(ang)) * sp * p + 260 * p * p
        with Group(c, x + dx, y + dy, ang + 600 * p, 1.0, a=1 - p):
            rrect(c, -6, -3, 12, 6, 2, cols[k % 5])


class Scene(BoardScene):
    number, title = 7, "Finish & extension"

    def build(self):
        tl, b = self.tl, self.board
        b.__init__(snapshot(**SNAP), draw_n=31, discard=["Accident", "Repairs"])
        self.t_exact = self.w("a", "exactly")
        tb = tl.start("b")
        b.draw(tb - 0.45, "Maya")
        b.play(self.w("b", "one hundred") - 0.35, "Maya", 100, "dist", glow="#ffd54a")
        self.t_700 = self.w("b", "seven hundred")
        self.t_dec = self.w("b", "now")
        self.t_end = self.w("b", "end the hand")
        self.t_ext = self.w("b", "extension")
        self.t_c1 = self.w("c", "if she extends")
        self.t_c1b = self.w("c", "earns")
        self.t_c2 = self.w("c", "if someone else")
        self.t_c2b = self.w("c", "each opponent")
        self.t_d = self.w("d", "and if extension")
        self.t_d2 = self.w("d", "nobody")
        self.turns = [(0.3, "Maya")]
        self.cam = T.Camera([(0, WIDE), (tb - 0.6, WIDE), (tb + 0.4, MAYA_FOCUS), (self.t_dec - 0.4, MAYA_FOCUS),
                             (self.t_dec + 0.4, WIDE)])
        self.extra_sfx = [(self.t_exact, "pop", -9), (self.t_700, "ding", -4), (self.t_700 + 0.05, "riffle", -16, 3),
                          (self.t_end - 0.05, "pop", -8), (self.t_ext - 0.05, "pop", -8),
                          (self.t_c1b, "tally", -9), (self.t_c2b, "tally", -9), (self.t_d2, "thud", -8)]

    def tracker_alpha(self, t):
        return 1.0

    def world(self, c, t, st):
        a = window(t, self.t_700 - 0.1, self.t_dec - 0.2, 0.25)
        if a > 0:
            x, y = T.to_world("Maya", 300, 0)
            T.caption_tag(c, x, y - 100, "EXACTLY 700 — TRIP COMPLETE!", a=a, col="#ffd54a", size=20)

    def hud(self, c, t, st):
        tl = self.tl
        T.banner(c, t, tl.start("a") - 0.1, tl.end("a") + 0.4, "3 PLAYERS: THE TRIP IS 700 MILES",
                 "you must land on it exactly", y=320, col="#1f2433")
        ma = window(t, self.t_exact - 0.1, tl.end("a") + 0.4, 0.25)
        if ma > 0:
            with Group(c, 960, 520, a=ma):
                gfx.shadow_rrect(c, -330, -90, 660, 180, 24, 0.45, 12, 6)
                rrect(c, -330, -90, 660, 180, 24, "#fbf7ee")
                text(c, "600 + 200 = 800", -60, -38, 38, "#8a93a6", "black")
                text(c, "TOO FAR ×", 220, -38, 28, "#e5484d", "black")
                text(c, "600 + 100 = 700", -60, 40, 38, "#1f2433", "black")
                text(c, "EXACT ✓", 220, 40, 28, "#2a9d63", "black")
        confetti(c, t, self.t_700, 1395 + 108 + 212, 34 + 64)
        # decision panel
        da = window(t, self.t_dec - 0.1, tl.duration - 0.3, 0.3)
        if da <= 0:
            return
        T.dim(c, da * 0.75)
        T.panel(c, 960, 560, 1480, 680, a=da, title="MAYA HIT 700 — HER CHOICE")
        ea = prog(t, self.t_end - 0.1, 0.35, "back") * da
        xa = prog(t, self.t_ext - 0.1, 0.35, "back") * da
        if ea > 0:
            with Group(c, 600, 370, 0, 0.8 + 0.2 * ea, a=min(1, ea)):
                rrect(c, -300, -52, 600, 104, 26, "#2a9d63")
                text(c, "END THE HAND", 0, -12, 38, "#ffffff", "black")
                text(c, "score now (trip bonus 400)", 0, 28, 22, "#dff5e8", "bold")
        if xa > 0:
            with Group(c, 1320, 370, 0, 0.8 + 0.2 * xa, a=min(1, xa)):
                rrect(c, -300, -52, 600, 104, 26, "#ef6b2c")
                text(c, "CALL EXTENSION", 0, -12, 38, "#ffffff", "black")
                text(c, "keep racing to 1,000 miles", 0, 28, 22, "#ffe6d6", "bold")
            gfx.arrow(c, [(1320, 432), (1320, 455), (1320, 482)], "#ef6b2c", 7, xa, 22, 1.0)
        rows = [
            (self.t_c1, self.t_c1b, "Maya is first to 1,000", "MAYA +200", "#ff6b5b"),
            (self.t_c2, self.t_c2b, "Leo or Sam gets there first", "+200 TO EACH OPPONENT", "#3ab0ff"),
            (self.t_d, self.t_d2, "Cards run out, nobody reaches 1,000", "NO TRIP BONUS", "#8a93a6"),
        ]
        for i, (t0, t1, cond, res, col) in enumerate(rows):
            ra = prog(t, t0 - 0.1, 0.35, "out") * da
            if ra <= 0:
                continue
            y = 555 + i * 112
            with Group(c, 960 + 40 * (1 - ra), y, a=ra):
                rrect(c, -660, -48, 1320, 96, 20, col, 0.13)
                rrect(c, -660, -48, 1320, 96, 20, col, stroke=3)
                text(c, "IF", -610, 0, 26, col, "black")
                text(c, cond, -560, 0, 32, "#1f2433", "extrabold", align="left")
                rb = prog(t, t1 - 0.1, 0.35, "back")
                if rb > 0.01:
                    w = gfx.text_width(res, 28, "black") + 44
                    with Group(c, 636 - w / 2, 0, 0, 0.7 + 0.3 * rb, a=min(1, rb)):
                        rrect(c, -w / 2, -28, w, 56, 28, col)
                        text(c, res, 0, 0, 28, "#ffffff", "black")
                if i == 1:
                    text(c, "(each of the caller's opponents gets 200)", -560, 34, 18, "#5b6271", "bold",
                         align="left", a=min(1, max(0, rb)))
