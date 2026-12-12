"""Scene 9 — Scoring the hand (live scoreboard) and winning the game."""
from engine import gfx
from engine.gfx import Group, text, rrect, circle
from engine.ease import prog, window, lerp
from millebornes import table as T, deck
from millebornes.board import snapshot
from millebornes.scenes.base import BoardScene
from millebornes.scenes.s08 import SNAP as S08

SNAP = {k: dict(v) for k, v in S08.items()}
SNAP["Maya"] = dict(S08["Maya"], dist=S08["Maya"]["dist"] + [100])

COLS = {"Maya": 930, "Leo": 1200, "Sam": 1470}
ROWS = ["Miles", "Trip completed", "Safeties", "Coup Fourré", "Safe trip (no 200s)"]
ROW_Y = [370, 428, 486, 544, 602]
TOTAL_Y = 680
SC = deck.SCORING


class Scene(BoardScene):
    number, title = 8, "Scoring"

    def build(self):
        tl, b = self.tl, self.board
        b.__init__(snapshot(**SNAP), draw_n=30, discard=["Accident", "Repairs"])
        maya_miles = sum(SNAP["Maya"]["dist"])
        leo_miles = sum(SNAP["Leo"]["dist"])
        sam_miles = sum(SNAP["Sam"]["dist"])
        assert (maya_miles, leo_miles, sam_miles) == (700, 525, 450)
        self.t_end = self.w("a", "ends the hand")
        self.t_score = self.w("a", "let's score")
        w = self.w
        # (time, player, row index, value)
        self.cells = [
            (w("b", "seven hundred"), "Maya", 0, maya_miles),
            (w("b", "four hundred"), "Maya", 1, SC["trip"]),
            (w("b", "one hundred"), "Maya", 2, SC["safety"]),
            (w("b", "three hundred"), "Maya", 4, SC["safe_trip"]),
            (w("c", "five hundred"), "Leo", 0, leo_miles),
            (w("c", "four hundred"), "Leo", 2, SC["safety"]),
            (w("c", "coo foo ray"), "Leo", 3, SC["coup_fourre"]),
            (w("c", "fifty") - 0.5, "Sam", 0, sam_miles),
        ]
        self.totals = {"Maya": (w("b", "fifteen"), 1500), "Leo": (w("c", "nine hundred"), 925),
                       "Sam": (w("c", "fifty") + 0.4, 450)}
        for p, (_, v) in self.totals.items():
            assert v == sum(val for _, pl, _, val in self.cells if pl == p), p
        self.t_run = self.w("d", "running total")
        self.t_5000 = self.w("d", "five thousand")
        self.turns = []
        self.extra_sfx = [(self.t_end, "thud", -8), (self.t_score - 0.1, "whoosh", -8, 5)]
        self.extra_sfx += [(t0, "tally", -10) for t0, *_ in self.cells]
        self.extra_sfx += [(t0, "ding", -8) for t0, _ in self.totals.values()]
        self.extra_sfx += [(self.t_5000, "chime", -8)]

    def tracker_alpha(self, t):
        return 1 - prog(t, self.t_score - 0.2, 0.4)

    def hud(self, c, t, st):
        tl = self.tl
        T.banner(c, t, self.t_end - 0.2, self.t_score, "HAND OVER", "Maya completed the 700-mile trip", y=320,
                 col="#2a9d63")
        pa = window(t, self.t_score - 0.2, tl.duration - 0.3, 0.35)
        if pa <= 0:
            return
        T.dim(c, pa * 0.8)
        T.panel(c, 960, 555, 1480, 860, a=pa, title="SCORE THE HAND")
        with Group(c, 0, 0, a=pa):
            for p, x in COLS.items():
                circle(c, x - 52, 300, 16, T.PLAYERS[p]["color"])
                text(c, p, x + 10, 300, 30, "#1f2433", "black")
            for i, (r, y) in enumerate(zip(ROWS, ROW_Y)):
                rrect(c, 260, y - 25, 1400, 50, 12, "#eef0f4" if i % 2 == 0 else "#fbf7ee")
                text(c, r, 290, y, 28, "#1f2433", "bold", align="left")
                pts = {"Miles": "per mile", "Trip completed": f"{SC['trip']}", "Safeties": f"{SC['safety']} each",
                       "Coup Fourré": f"+{SC['coup_fourre']} each", "Safe trip (no 200s)": f"{SC['safe_trip']}"}[r]
                text(c, pts, 700, y, 20, "#8a93a6", "bold", align="right")
            gfx.line(c, 260, TOTAL_Y - 36, 1660, TOTAL_Y - 36, "#1f2433", 3)
            text(c, "TOTAL", 290, TOTAL_Y, 32, "#1f2433", "black", align="left")
            for t0, p, ri, v in self.cells:
                a = prog(t, t0 - 0.1, 0.3, "out")
                if a > 0:
                    shown = int(round(v * prog(t, t0 - 0.1, 0.45, "out")))
                    s = 1 + 0.25 * T.pulse(t, t0 - 0.1, 0.4)
                    with Group(c, COLS[p], ROW_Y[ri], 0, s, a=a):
                        text(c, f"{shown:,}", 0, 0, 32, "#1f2433", "black")
            for p, (t0, v) in self.totals.items():
                a = prog(t, t0 - 0.1, 0.35, "back")
                # dashes for empty cells once a column is totalled
                filled = {ri for _, pl, ri, _ in self.cells if pl == p}
                for ri in range(len(ROWS)):
                    if ri not in filled and a > 0.01:
                        text(c, "—", COLS[p], ROW_Y[ri], 26, "#b8bfcc", "bold", a=min(1, a))
                if a > 0.01:
                    with Group(c, COLS[p], TOTAL_Y, 0, 0.7 + 0.3 * a, a=min(1, a)):
                        rrect(c, -95, -30, 190, 60, 30, T.PLAYERS[p]["color"])
                        text(c, f"{v:,}", 0, 0, 36, "#1f2433", "black")
        # running total toward 5,000
        ra = prog(t, self.t_run - 0.1, 0.4, "out") * pa
        if ra > 0:
            with Group(c, 0, 0, a=ra):
                text(c, "RUNNING TOTAL · FIRST TO 5,000 WINS", 960, 760, 24, "#5b6271", "black", tracking=1)
                for i, p in enumerate(T.TURN_ORDER):
                    y = 800 + i * 38
                    v = self.totals[p][1]
                    text(c, p, 380, y, 22, "#1f2433", "extrabold", align="left")
                    rrect(c, 470, y - 9, 1000, 18, 9, "#dfe3ea")
                    rrect(c, 470, y - 9, max(18, 1000 * v / SC["game"] * ra), 18, 9, T.PLAYERS[p]["color"])
                    text(c, f"{v:,} / 5,000", 1500, y, 20, "#1f2433", "black", align="left")
            wa = prog(t, self.t_5000 - 0.1, 0.4, "back") * pa
            if wa > 0.01:
                with Group(c, 1590, 220, 8, 0.7 + 0.3 * wa, a=min(1, wa)):
                    rrect(c, -150, -36, 300, 72, 18, "#ffd54a")
                    text(c, "5,000 = WIN", 0, 0, 34, "#1f2433", "black")
