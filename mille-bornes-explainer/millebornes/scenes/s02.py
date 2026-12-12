"""Scene 2 — Prepare the deck (three-player removals)."""
import math
from engine import gfx
from engine.gfx import Group, rrect, text, paint
from engine.ease import prog, window, lerp, clamp, arc_point
from engine.cards import CardActor, draw_card
from millebornes import table as T, faces, deck

DECK_POS = (760, 470)
BOX = (1430, 760)
REMOVED_ROW_Y = 430
REMOVED_X = [1100, 1265, 1430, 1595, 1760]
DECK_SCALE = 1.0


class Scene:
    def __init__(self, tl):
        self.tl = tl
        a, b, c_, d = (tl.start(k) for k in "abcd")
        self.t_deck = a
        self.t_aside = tl.word("b", "set aside")
        self.t_banner = tl.word("c", "remove")
        self.t_box = tl.word("c", "hazards")
        names = deck.THREE_PLAYER_REMOVE
        self.t_names = [tl.word("c", n) for n in ["stop", "accident", "out of gas", "flat tire", "speed limit"]]
        self.t_leaves = tl.start("d")
        self.t_101 = tl.word("d", "hundred")
        self.t_close = self.t_leaves + 0.05
        S = T.TABLE_SCALE
        # six not-in-play cards fan out to the left
        self.aside = []
        for i in range(6):
            nm = "Score Card" if i < 3 else "Card Guide"
            act = CardActor(faces.spec(nm), *DECK_POS, scale=S, flip=0)
            t0 = self.t_aside + 0.1 + i * 0.12
            to = (205 + (i % 3) * 52, 380 + (i // 3) * 170)
            act.move(t0, 0.55, to, arc=-40, rot_to=-6 + (i % 3) * 6, flip_to=1)
            # exit stage left at the end
            act.move(self.t_leaves + 0.3 + i * 0.03, 0.6, (to[0] - 520, to[1]), ease="in")
            self.aside.append(act)
        # five removed hazards: pop out of deck -> row -> into box
        self.hazards = []
        for i, nm in enumerate(names):
            tn = self.t_names[i]
            act = CardActor(faces.spec(nm), *DECK_POS, scale=1.0, flip=0, z=i)
            act.move(tn - 0.12, 0.6, (REMOVED_X[i], REMOVED_ROW_Y), arc=-90, rot_to=0, flip_to=1, lift_peak=0.8)
            act.glow(tn + 0.35, tn + 0.9, "#ff6b5b")
            drop = self.t_close + i * 0.07
            act.move(drop, 0.45, (BOX[0] - 70 + i * 35, BOX[1] - 10), rot_to=-8 + i * 4, ease="in")
            self.hazards.append(act)

    def deck_count(self, t):
        n = 112
        k = int(clamp((t - (self.t_aside + 0.1)) / 0.12 + 1, 0, 6)) if t >= self.t_aside + 0.1 else 0
        n -= k
        for tn in self.t_names:
            if t >= tn - 0.12:
                n -= 1
        return n

    def sfx(self):
        ev = [(self.t_deck - 0.05, "whoosh", -6)]
        for i in range(6):
            ev.append((self.t_aside + 0.1 + i * 0.12, "deal", -4, 20 + i))
        ev.append((self.t_banner - 0.05, "pop", -8))
        for i, tn in enumerate(self.t_names):
            ev.append((tn - 0.12, "swish", -2, 40 + i))
            ev.append((tn + 0.42, "flick", -6, 50 + i))
        ev.append((self.t_close + 0.4, "thud", -3))
        ev.append((self.t_101 - 0.05, "ding", -6))
        ev.append((self.t_leaves + 0.3, "whoosh", -10, 61))
        return ev

    def draw(self, c, t):
        tl = self.tl
        T.background(c)
        for n in T.TURN_ORDER:
            T.plate(c, n, a=1.0)
        T.step_chip(c, t, 1, "Prepare the deck")
        # deck drops in
        dp = prog(t, self.t_deck - 0.4, 0.6, "back")
        n = self.deck_count(t)
        if dp > 0:
            dy = (1 - dp) * -120
            T.stack(c, DECK_POS[0], DECK_POS[1] + dy, n, scale=DECK_SCALE, a=min(1, dp * 2))
        # count badge
        pulse = 0.0
        for tn in [self.t_aside + 0.8] + [x - 0.1 for x in self.t_names] + [self.t_101]:
            pulse = max(pulse, T.pulse(t, tn, 0.4))
        big = prog(t, self.t_101 - 0.1, 0.4, "back") * (1 - prog(t, tl.duration - 0.6, 0.5))
        T.count_badge(c, DECK_POS[0], DECK_POS[1] + 175 + 20 * big, n, "cards in deck",
                      a=prog(t, self.t_deck, 0.4), pulse=max(pulse, big * 0.25),
                      col="#2a9d63" if t >= self.t_101 - 0.1 else "#1f2433")
        # not-in-play label
        la = window(t, self.t_aside + 0.6, self.t_leaves + 0.2, 0.3)
        T.caption_tag(c, 262, 270, "NOT USED IN PLAY", a=la)
        for act in self.aside:
            act.draw(c, t, T.FACE, T.BACK)
        # box (behind falling cards' front lip)
        ba = prog(t, self.t_box - 0.2, 0.5, "back") * (1 - prog(t, tl.duration - 0.9, 0.6, "in"))
        box_y = BOX[1] + (1 - ba) * 200
        if ba > 0:
            self._box_back(c, BOX[0], box_y, ba)
        # hazard cards: clip into box once dropping
        for i, act in enumerate(self.hazards):
            st = act.state(t)
            if t > self.t_close + 0.1:
                c.save()
                c.clipRect(gfx.skia.Rect.MakeXYWH(0, 0, gfx.W, box_y + 10))
                act.draw(c, t, T.FACE, T.BACK)
                c.restore()
            else:
                act.draw(c, t, T.FACE, T.BACK)
            # name tag under each card while in the row
            ta = window(t, self.t_names[i] + 0.35, self.t_close - 0.1, 0.2)
            if ta > 0:
                text(c, "−1", REMOVED_X[i], REMOVED_ROW_Y - 135, 32, "#ff6b5b", "black", a=ta, shadow=0.6)
        if ba > 0:
            self._box_front(c, BOX[0], box_y, ba, t)
        # banner
        T.banner(c, t, self.t_banner - 0.2, self.t_leaves - 0.1, "3 PLAYERS: REMOVE 5 HAZARDS",
                 "one each of Stop, Accident, Out of Gas, Flat Tire, Speed Limit", y=165)
        # final summary tag
        fa = window(t, self.t_101 + 0.2, tl.duration - 0.4, 0.3)
        T.caption_tag(c, DECK_POS[0], DECK_POS[1] - 150, "READY TO SHUFFLE", a=fa, col="#2a9d63", fg="#ffffff")

    def _box_back(self, c, x, y, a):
        with Group(c, x, y, a=a):
            rrect(c, -190, -60, 380, 130, 18, "#6b4a2e")
            rrect(c, -180, -52, 360, 40, 10, "#3e2a19")

    def _box_front(self, c, x, y, a, t):
        with Group(c, x, y, a=a):
            gfx.shadow_rrect(c, -200, -10, 400, 110, 18, 0.4, 12, 8)
            rrect(c, -200, -10, 400, 110, 18, "#a8773f")
            rrect(c, -200, -10, 400, 110, 18, "#6b4a2e", stroke=4)
            text(c, "BACK IN THE BOX", 0, 45, 28, "#fff4e0", "black", tracking=1.5)
