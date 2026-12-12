"""Scene 3 — Shuffle, deal six each, draw pile, personal play areas, first player."""
import math
from engine import gfx
from engine.gfx import Group, text
from engine.ease import prog, window, lerp, Track
from engine.cards import CardActor, draw_card
from millebornes import table as T, faces, deck
from millebornes.scenes.s02 import DECK_POS, DECK_SCALE

ZONE_ORDER = ["battle", "speed", "distance", "safety"]
SPOKEN = {"battle": "battle pile", "speed": "speed pile", "distance": "distance row", "safety": "safety area"}


class Scene:
    def __init__(self, tl):
        self.tl = tl
        self.t_shuffle = tl.word("a", "shuffle")
        self.t_deal0 = tl.word("a", "deal")
        self.t_deal1 = tl.end("a") + 0.35
        self.t_draw = tl.word("b", "draw pile")
        self.t_zone = {z: tl.word("c", SPOKEN[z]) for z in ZONE_ORDER}
        self.t_each = tl.start("c")
        self.t_left = tl.word("d", "dealer's left")
        self.t_first = tl.word("d", "first")
        n = 3 * deck.HAND_SIZE
        self.gap = (self.t_deal1 - self.t_deal0) / n
        self.dealt = []
        for k in range(n):
            player = T.TURN_ORDER[k % 3]          # dealer (Sam) deals to his left first: Maya
            (hx, hy), rot = T.hand_slot(player, k // 3)
            t0 = self.t_deal0 + k * self.gap
            act = CardActor(None, *T.DRAW_PILE, scale=T.HAND_SCALE, flip=0)
            act.move(t0, 0.38, (hx, hy), rot_to=rot + 360 * 0 , ease="out", lift_peak=0.5)
            self.dealt.append((t0, act))

    def deck_n(self, t):
        return deck.three_player_deck() - sum(1 for t0, _ in self.dealt if t >= t0)

    def sfx(self):
        ev = [(self.t_shuffle - 0.05, "riffle", -3, 9)]
        for i, (t0, _) in enumerate(self.dealt):
            ev.append((t0, "deal", -7, 100 + i))
        ev.append((self.t_draw - 0.05, "pop", -9))
        for i, z in enumerate(ZONE_ORDER):
            ev.append((self.t_zone[z] - 0.05, "tick", -4, 200 + i))
        ev.append((self.t_left - 0.1, "whoosh", -9, 300))
        ev.append((self.t_first - 0.05, "ding", -7))
        return ev

    def draw(self, c, t):
        tl = self.tl
        T.background(c)
        # personal play areas (drawn under everything else)
        for pl in T.TURN_ORDER:
            for z in ZONE_ORDER:
                tz = self.t_zone[z]
                a = prog(t, tz - 0.1, 0.35, "out")
                if pl != "Maya":
                    a = min(a, 0.85)
                if a <= 0:
                    continue
                lx, ly, wc = T.TAB_SLOTS[z]
                x, y = T.to_world(pl, lx, ly)
                p = T.PLAYERS[pl]
                hi = T.pulse(t, tz - 0.05, 0.7) if pl == "Maya" else 0.0
                T.zone(c, x, y, wc, None, rot=p["tab_rot"], scale=p["tab_scale"] * (0.9 + 0.1 * a), a=a,
                       col=gfx.mix("#f2e6b8", p["color"], 0.45), hi=hi)
        # Maya's zone labels (readable size, alternating above/below)
        for z in ZONE_ORDER:
            a = prog(t, self.t_zone[z] - 0.05, 0.3, "out")
            lx, ly, wc = T.TAB_SLOTS[z]
            x, y = T.to_world("Maya", lx, ly)
            dy = -90 if z == "speed" else 92
            T.caption_tag(c, x, y + dy, T.TAB_LABELS[z], a=a, size=20,
                          col="#ffd54a" if T.pulse(t, self.t_zone[z] - 0.05, 0.7) > 0.2 else "#fbf7ee")
        # turn order & first player
        fa = prog(t, self.t_first - 0.1, 0.4, "back")
        for i, pl in enumerate(T.TURN_ORDER):
            glow = T.pulse(t, self.t_first - 0.1, 1.2) if pl == "Maya" else 0.0
            T.plate(c, pl, glow=max(glow, 0.6 * fa if pl == "Maya" else 0),
                    tag="GOES FIRST" if pl == "Maya" else None, tag_a=fa)
            px, py = T.PLAYERS[pl]["plate"]
            if fa > 0:
                with Group(c, px + 118, py - 22, 0, fa, a=min(1, fa)):
                    gfx.circle(c, 0, 0, 18, T.PLAYERS[pl]["color"])
                    gfx.circle(c, 0, 0, 18, "#1f2433", stroke=3)
                    text(c, str(i + 1), 0, 0, 20, "#1f2433", "black")
        T.dealer_chip(c, a=prog(t, 0.2, 0.4, "back"))
        T.step_chip(c, t, 2, "Set up the table")
        # arrow: dealer -> his left (Maya)
        ap = prog(t, self.t_left - 0.15, 0.7, "inout")
        aa = window(t, self.t_left - 0.15, tl.duration - 0.3, 0.2)
        sx, sy = T.PLAYERS["Sam"]["plate"]
        mx, my = T.PLAYERS["Maya"]["plate"]
        gfx.arrow(c, [(sx - 40, sy + 40), (sx - 60, my + 20), (mx + 120, my - 6)], "#ffd54a", 8, aa, 26, ap)
        # deck: glide from scene-2 position into the centre and shrink to table size, riffle shuffle
        gp = prog(t, 0.0, 0.55, "inout")
        x = lerp(DECK_POS[0], T.DRAW_PILE[0], gp)
        y = lerp(DECK_POS[1], T.DRAW_PILE[1], gp)
        sc = lerp(DECK_SCALE, T.TABLE_SCALE, gp)
        n = self.deck_n(t)
        sh = math.sin(math.pi * prog(t, self.t_shuffle - 0.05, 1.0, "linear"))
        if sh > 0.001:
            half = n // 2
            T.stack(c, x - 75 * sh, y + 6 * sh, half, scale=sc, rot=-10 * sh)
            T.stack(c, x + 75 * sh, y + 6 * sh, n - half, scale=sc, rot=10 * sh)
            # cards interleaving in the middle
            for k in range(6):
                ph = (t - self.t_shuffle) * 7 - k
                if 0 < ph < 1:
                    side = -1 if k % 2 else 1
                    draw_card(c, x + side * 60 * sh * (1 - ph), y - 20 * math.sin(math.pi * ph), T.FACE, T.BACK,
                              None, rot=side * 8 * (1 - ph), scale=sc, flip=0)
        else:
            T.stack(c, x, y, n, scale=sc)
        # draw-pile labelling + discard spot
        da = prog(t, self.t_draw - 0.1, 0.4, "out")
        T.zone(c, T.DISCARD[0], T.DISCARD[1], 1, "DISCARD", scale=1.0, a=da, label_a=da)
        T.count_badge(c, T.DRAW_PILE[0], T.DRAW_PILE[1] - 150, n, "draw pile" if t >= self.t_draw - 0.1 else "cards",
                      a=prog(t, self.t_deal0 - 0.2, 0.3), pulse=T.pulse(t, self.t_draw - 0.1, 0.5))
        # dealt cards (on top)
        for t0, act in self.dealt:
            if t >= t0:
                act.draw(c, t, T.FACE, T.BACK)
        # deal tally per player while dealing
        ta = window(t, self.t_deal0 + 0.3, self.t_draw + 0.4, 0.3)
        if ta > 0:
            for i, pl in enumerate(T.TURN_ORDER):
                got = sum(1 for k, (t0, _) in enumerate(self.dealt) if k % 3 == i and t >= t0 + 0.3)
                (hx, hy), _ = T.hand_slot(pl, 2.5)
                ox, oy = {"Maya": (0, -112), "Leo": (100, 0), "Sam": (-100, 0)}[pl]
                T.caption_tag(c, hx + ox, hy + oy, f"{got} / 6", a=ta, size=22)
