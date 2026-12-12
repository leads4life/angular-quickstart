"""Base class for scenes that show the live table (board state + camera + HUD)."""
from engine import gfx
from engine.gfx import Group, text
from engine.ease import prog, window
from millebornes import table as T
from millebornes.board import Board


class BoardScene:
    number = 0
    title = ""
    show_tracker = True
    target = 700

    def __init__(self, tl):
        self.tl = tl
        self.cam = T.Camera()
        self.turns = []           # (t, player)
        self.tags = []            # (t0, t1, player, text, colour)
        self.floats = []          # (t0, x, y, text, colour)
        self.extra_sfx = []
        self.board = Board({p: dict(battle=[], speed=[], dist=[], safety=[], miles=0) for p in T.TURN_ORDER})
        self.build()

    # subclasses
    def build(self):
        pass

    def world(self, c, t, st):
        pass

    def hud(self, c, t, st):
        pass

    def highlight(self, player, zone, t):
        return 0.0

    def tracker_alpha(self, t):
        return 1.0

    # helpers
    def w(self, pid, word, nth=0):
        return self.tl.word(pid, word, nth)

    def active(self, t):
        cur = None
        for t0, p in self.turns:
            if t >= t0:
                cur = p
        return cur

    def sfx(self):
        return self.board.sfx() + self.extra_sfx

    def draw(self, c, t):
        self.cam.apply(c, t)
        T.background(c)
        st = self.board.draw_table(c, t, highlight=self.highlight)
        act = self.active(t)
        for pl in T.TURN_ORDER:
            on = 1.0 if pl == act else 0.0
            if on:
                t0 = max(t0 for t0, p in self.turns if p == pl and t0 <= t)
                on = prog(t, t0, 0.35, "out")
            T.plate(c, pl, glow=on, tag="TURN" if pl == act else None, tag_a=on)
        T.dealer_chip(c)
        for t0, t1, pl, s, col in self.tags:
            a = window(t, t0 + 0.15, t1 - 0.15, 0.15)
            if a > 0:
                x, y = T.PLAYERS[pl]["plate"]
                dy = -110 if pl == "Maya" else -64
                T.caption_tag(c, x, y + dy, s, a=a, col=col, fg="#1f2433", size=24)
        self.world(c, t, st)
        T.Camera.restore(c)
        T.step_chip(c, t, self.number, self.title)
        if self.show_tracker:
            T.tracker(c, st, t, a=self.tracker_alpha(t), target=self.target,
                      miles_override=self.board.miles_display(t), shake=self.board.hazard_hits(t))
        for t0, x, y, s, col in self.floats:
            if t0 <= t <= t0 + 2.2:
                p = (t - t0) / 2.2
                a = min(1, (t - t0) / 0.15) * (1 - prog(t, t0 + 1.6, 0.6))
                with Group(c, x, y - 70 * p, 0, 0.8 + 0.3 * prog(t, t0, 0.3, "back"), a=a):
                    text(c, s, 0, 0, 54, col, "black", shadow=0.7)
        self.hud(c, t, st)
