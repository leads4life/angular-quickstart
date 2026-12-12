"""Scene 4 — Taking a turn: draw → play/discard; Roll to start; first distance card; distance rules."""
from engine import gfx
from engine.gfx import Group, text, rrect, circle
from engine.ease import prog, window, Track
from millebornes import table as T
from millebornes.board import snapshot
from millebornes.scenes.base import BoardScene

MAYA_FOCUS = (860, 690, 1.45)
WIDE = (960, 540, 1.0)


class Scene(BoardScene):
    number, title = 3, "Taking a turn"

    def build(self):
        tl, b = self.tl, self.board
        b.__init__(snapshot(), draw_n=83)
        # (a) turn structure overlay
        self.t_draw = self.w("a", "draw")
        self.t_play = self.w("a", "play")
        self.t_disc = self.w("a", "discard")
        self.t_six = self.w("a", "six")
        self.t_a_end = tl.end("a")
        # (b) Maya: draw, Roll
        tb = tl.start("b")
        self.t_stopped = self.w("b", "stopped")
        t_m = self.w("b", "maya")
        b.draw(t_m - 0.3, "Maya")
        b.play(self.w("b", "roll") - 0.2, "Maya", "Roll", "battle", glow="#2fd07a")
        self.t_roll = self.w("b", "roll") + 0.4
        # (c) Leo Roll, Sam draws & discards
        t_leo = self.w("c", "leo")
        b.draw(t_leo - 0.05, "Leo")
        b.play(self.w("c", "roll") - 0.3, "Leo", "Roll", "battle")
        t_sam = self.w("c", "sam")
        b.draw(t_sam - 0.05, "Sam")
        b.discard(self.w("c", "discards") - 0.1, "Sam", "Repairs")
        # (d) Maya 75
        t_back = self.w("d", "back")
        b.draw(t_back + 0.2, "Maya")
        b.play(self.w("d", "seventy") - 0.25, "Maya", 75, "dist")
        self.turns = [(tb + 1.5, "Maya"), (t_leo - 0.2, "Leo"), (t_sam - 0.2, "Sam"), (t_back - 0.1, "Maya")]
        # (e) distance cards panel
        self.t_e = tl.start("e")
        self.t_vals = [self.w("e", "twenty five"), self.w("e", "fifty"), self.w("e", "seventy five"),
                       self.w("e", "one hundred"), self.w("e", "two hundred")]
        self.t_max = self.w("e", "two hundreds")
        self.t_past = self.w("e", "never")
        self.cam = T.Camera([
            (0, WIDE), (tb + 0.5, WIDE), (tb + 1.6, MAYA_FOCUS),
            (t_leo - 0.6, MAYA_FOCUS), (t_leo + 0.4, WIDE),
            (t_back - 0.2, WIDE), (t_back + 0.8, MAYA_FOCUS), (self.t_e - 0.3, MAYA_FOCUS), (self.t_e + 0.6, WIDE),
        ])
        self.extra_sfx = [(self.t_draw - 0.05, "pop", -10), (self.t_play - 0.05, "pop", -10),
                          (self.t_disc - 0.05, "pop", -10), (self.t_six - 0.05, "ding", -10)]
        self.extra_sfx += [(tv - 0.05, "flick", -6, 40 + i) for i, tv in enumerate(self.t_vals)]
        self.extra_sfx += [(self.t_max, "thud", -8), (self.t_past, "horn", -14)]

    def world(self, c, t, st):
        # "green light" callout above Maya's battle pile
        a = window(t, self.t_roll, self.t_roll + 2.0, 0.25)
        if a > 0:
            x, y = self.board.pile_pos("Maya", "battle")
            T.caption_tag(c, x, y - 95, "GREEN LIGHT = GO", a=a, col="#2fd07a", size=18)

    def hud(self, c, t, st):
        tl = self.tl
        # (a) turn loop panel
        pa = window(t, self.t_draw - 0.4, self.t_a_end + 0.1, 0.35)
        if pa > 0:
            T.dim(c, pa * 0.8)
            T.panel(c, 960, 560, 1280, 420, a=pa, title="EVERY TURN")
            steps = [("1", "DRAW 1", "from the draw pile", self.t_draw, "#2e6fe0"),
                     ("2", "PLAY 1", "onto the table", self.t_play, "#2a9d63"),
                     ("", "or DISCARD 1", "face up", self.t_disc, "#8a93a6")]
            xs = [640, 960, 1280]
            for (n, big, small, ts, col), x in zip(steps, xs):
                sa = prog(t, ts - 0.1, 0.35, "back") * pa
                if sa <= 0:
                    continue
                with Group(c, x, 560, 0, 0.8 + 0.2 * sa, a=min(1, sa)):
                    rrect(c, -150, -95, 300, 190, 24, col, 0.12)
                    rrect(c, -150, -95, 300, 190, 24, col, stroke=4)
                    if x == 960 or x == 640:
                        T.card_at(c, 0, -20, None if x == 640 else "Roll", 0.55)
                    else:
                        T.card_at(c, 0, -20, "Repairs", 0.55, rot=8)
                    text(c, big, 0, 48, 34, "#1f2433", "black")
                    text(c, small, 0, 82, 20, "#5b6271", "bold")
            if t > self.t_play:
                text(c, "→", 800, 545, 60, "#1f2433", "black", a=pa)
            if t > self.t_disc:
                text(c, "/", 1120, 545, 60, "#1f2433", "black", a=pa)
            sa = prog(t, self.t_six - 0.1, 0.35, "back") * pa
            if sa > 0:
                T.caption_tag(c, 960, 712, "END YOUR TURN WITH 6 CARDS", a=sa, col="#ffd54a", size=26)
        # (b) everyone starts stopped
        sa = window(t, self.t_stopped - 0.2, self.t_stopped + 1.4, 0.2)
        T.banner(c, t, self.t_stopped - 0.25, self.t_stopped + 1.6, "EVERY CAR STARTS STOPPED",
                 "play a Roll (green light) to get going", y=180, col="#1f2433")
        # (e) distance cards
        pe = window(t, self.t_e - 0.1, tl.duration - 0.35, 0.35)
        if pe > 0:
            T.dim(c, pe * 0.8)
            T.panel(c, 960, 560, 1400, 640, a=pe, title="DISTANCE CARDS", tag="RULES")
            for i, (v, tv) in enumerate(zip([25, 50, 75, 100, 200], self.t_vals)):
                ca = prog(t, tv - 0.1, 0.4, "back") * pe
                if ca > 0:
                    T.card_at(c, 520 + i * 220, 500 - 30 * (1 - ca), v, 1.05, a=min(1, ca))
            ma = prog(t, self.t_max - 0.1, 0.4, "back") * pe
            if ma > 0:
                with Group(c, 1400, 360, -12, 0.7 + 0.3 * ma, a=min(1, ma)):
                    rrect(c, -130, -34, 260, 68, 14, "#e5484d")
                    text(c, "MAX TWO 200s", 0, 0, 30, "#ffffff", "black")
            pa = prog(t, self.t_past - 0.1, 0.4, "out") * pe
            if pa > 0:
                with Group(c, 960, 770, a=pa):
                    rrect(c, -520, -50, 1040, 100, 20, "#1f2433")
                    text(c, "Land EXACTLY on the target —", -20, -14, 30, "#ffffff", "black")
                    text(c, "a card that would go past it can't be played", 0, 24, 24, "#ffd54a", "bold")
