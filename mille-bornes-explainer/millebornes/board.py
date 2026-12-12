"""Persistent, rules-aware board state with timed actions.

A scene creates a Board from a snapshot (the state at scene start), schedules actions (draw, play,
discard, move-to-discard), and the Board renders the state at any time t: landed cards become part of
the tableau, in-flight cards are drawn on top, and sound effects are derived from the actions.
"""
import copy
import math
from engine.cards import CardActor
from engine.ease import prog
from . import table as T, faces

PILE_LOCAL = {"battle": (-75, 0), "speed": (-235, 0)}
SAFETY_LOCAL = [(-530, 0), (-410, 0), (-530, 0), (-410, 0)]
HAZARDS = {"Stop", "Out of Gas", "Flat Tire", "Accident", "Speed Limit"}
REMEDIES = {"Roll", "Gasoline", "Spare Tire", "Repairs", "End of Limit"}
SAFETIES = {"Extra Tank", "Puncture-Proof", "Driving Ace", "Right of Way"}


def empty_player():
    return dict(battle=[], speed=[], dist=[], safety=[], miles=0)


def snapshot(**players):
    """snapshot(Maya=dict(battle=[...], dist=[...], safety=[(name, crosswise)]), ...) + draw/discard."""
    s = {p: empty_player() for p in T.TURN_ORDER}
    for p, d in players.items():
        if p in s:
            s[p].update(copy.deepcopy(d))
            s[p]["miles"] = sum(s[p]["dist"])
    return s


def card_scale(player):
    return T.TABLE_SCALE * T.PLAYERS[player]["tab_scale"]


def dist_pos(player, i, n):
    step = 48 if n <= 8 else 330 / max(1, n - 1)
    return T.to_world(player, 28 + 62 + i * step, 0)


class Board:
    def __init__(self, state, draw_n=83, discard=None):
        self.s0 = copy.deepcopy(state)
        self.draw_n0 = draw_n
        self.discard0 = list(discard or [])
        self.actions = []

    # ------------------------------------------------------------------ scheduling
    def draw(self, t0, player, dur=0.45):
        (hx, hy), rot = T.hand_slot(player, 2.5)
        self.actions.append(dict(kind="draw", t0=t0, dur=dur, player=player, frm=T.DRAW_PILE, to=(hx, hy),
                                 rot0=0, rot1=rot))
        return t0 + dur

    def play(self, t0, player, card, pile, target=None, crosswise=False, dur=0.6, glow=None):
        """player plays `card` from hand onto `pile` of `target` (default: own)."""
        target = target or player
        self.actions.append(dict(kind="play", t0=t0, dur=dur, player=player, target=target, card=card, pile=pile,
                                 crosswise=crosswise, glow=glow))
        return t0 + dur

    def discard(self, t0, player, card, dur=0.55):
        self.actions.append(dict(kind="discard", t0=t0, dur=dur, player=player, card=card))
        return t0 + dur

    def remove_top(self, t0, player, pile, dur=0.6):
        """Top card of a pile goes to the discard pile (e.g. hazard after a Coup Fourré)."""
        self.actions.append(dict(kind="remove", t0=t0, dur=dur, player=player, pile=pile))
        return t0 + dur

    # ------------------------------------------------------------------ state
    def _apply(self, st, a, disc, phase):
        """phase 'start' applies take-offs, 'land' applies arrivals."""
        if a["kind"] == "play" and phase == "land":
            p = st[a["target"]]
            if a["pile"] == "dist":
                p["dist"].append(a["card"])
                p["miles"] = sum(p["dist"])
            elif a["pile"] == "safety":
                p["safety"].append((a["card"], a["crosswise"]))
            else:
                p[a["pile"]].append(a["card"])
        elif a["kind"] == "discard" and phase == "land":
            disc.append(a["card"])
        elif a["kind"] == "remove":
            if phase == "start":
                a["_card"] = st[a["player"]][a["pile"]].pop()
            else:
                disc.append(a["_card"])

    def state(self, t):
        st = copy.deepcopy(self.s0)
        disc = list(self.discard0)
        draw_n = self.draw_n0
        flying = []
        for a in sorted(self.actions, key=lambda a: a["t0"]):
            if t < a["t0"]:
                continue
            if a["kind"] == "draw":
                draw_n -= 1
            self._apply(st, a, disc, "start")
            if t >= a["t0"] + a["dur"]:
                self._apply(st, a, disc, "land")
            else:
                flying.append(a)
        return st, disc, draw_n, flying

    # ------------------------------------------------------------------ geometry
    def dest(self, st, a):
        if a["kind"] == "discard" or a["kind"] == "remove":
            return T.DISCARD, 0.0, T.TABLE_SCALE
        tgt = a["target"]
        rot = T.PLAYERS[tgt]["tab_rot"]
        sc = card_scale(tgt)
        if a["pile"] == "dist":
            n = len(st[tgt]["dist"]) + 1
            return dist_pos(tgt, n - 1, n), rot, sc
        if a["pile"] == "safety":
            i = len(st[tgt]["safety"])
            lx, ly = SAFETY_LOCAL[i]
            return T.to_world(tgt, lx, ly), rot + (90 if a["crosswise"] else 0), sc
        lx, ly = PILE_LOCAL[a["pile"]]
        return T.to_world(tgt, lx, ly), rot, sc

    def pile_pos(self, player, pile):
        lx, ly = PILE_LOCAL[pile]
        return T.to_world(player, lx, ly)

    # ------------------------------------------------------------------ drawing
    def draw_table(self, c, t, hands=True, highlight=None):
        st, disc, draw_n, flying = self.state(t)
        # zones
        for pl in T.TURN_ORDER:
            p = T.PLAYERS[pl]
            for z, (lx, ly, wc) in T.TAB_SLOTS.items():
                x, y = T.to_world(pl, lx, ly)
                hi = highlight(pl, z, t) if highlight else 0.0
                T.zone(c, x, y, wc, None, rot=p["tab_rot"], scale=p["tab_scale"], a=0.85,
                       col=gfx_mix(p["color"]), hi=hi)
        # piles
        for pl in T.TURN_ORDER:
            ps = st[pl]
            rot = T.PLAYERS[pl]["tab_rot"]
            sc = card_scale(pl)
            for pile in ("speed", "battle"):
                x, y = self.pile_pos(pl, pile)
                cards = ps[pile]
                for k, name in enumerate(cards[-2:]):
                    off = (k - (len(cards[-2:]) - 1)) * 4
                    T.card_at(c, x + off, y + off, name, sc, rot)
            n = len(ps["dist"])
            for i, v in enumerate(ps["dist"]):
                (x, y) = dist_pos(pl, i, n)
                T.card_at(c, x, y, v, sc, rot)
            for i, (name, cross) in enumerate(ps["safety"]):
                lx, ly = SAFETY_LOCAL[i]
                x, y = T.to_world(pl, lx, ly)
                T.card_at(c, x, y, name, sc, rot + (90 if cross else 0))
        # draw & discard piles
        T.zone(c, T.DISCARD[0], T.DISCARD[1], 1, "DISCARD" if not disc else None, a=0.9, label_a=0.9)
        T.stack(c, T.DRAW_PILE[0], T.DRAW_PILE[1], draw_n)
        if disc:
            for k, name in enumerate(disc[-2:]):
                T.card_at(c, T.DISCARD[0] + k * 3, T.DISCARD[1] + k * 3, name, T.TABLE_SCALE, -4 + 6 * k)
        # hands
        if hands:
            for pl in T.TURN_ORDER:
                for i in range(6):
                    (hx, hy), r = T.hand_slot(pl, i)
                    T.card_at(c, hx, hy, None, T.HAND_SCALE, r)
        # flying cards
        for a in flying:
            self._draw_flying(c, t, st, a)
        return st

    def _draw_flying(self, c, t, st, a):
        p = prog(t, a["t0"], a["dur"], "inout")
        raw = min(1, max(0, (t - a["t0"]) / a["dur"]))
        lift = math.sin(math.pi * raw) * 0.7
        if a["kind"] == "draw":
            x = a["frm"][0] + (a["to"][0] - a["frm"][0]) * p
            y = a["frm"][1] + (a["to"][1] - a["frm"][1]) * p
            T.card_at(c, x, y, None, T.TABLE_SCALE + (T.HAND_SCALE - T.TABLE_SCALE) * p,
                      a["rot0"] + (a["rot1"] - a["rot0"]) * p, lift=lift)
            return
        if a["kind"] == "remove":
            frm = self.pile_pos(a["player"], a["pile"])
            r0 = T.PLAYERS[a["player"]]["tab_rot"]
            s0 = card_scale(a["player"])
            name = a["_card"]
        else:
            (frm, r0) = T.hand_slot(a["player"], 2.5)
            s0 = T.HAND_SCALE
            name = a["card"]
        (dx, dy), r1, s1 = self.dest(st, a)
        x = frm[0] + (dx - frm[0]) * p
        y = frm[1] + (dy - frm[1]) * p - math.sin(math.pi * raw) * 40
        flip = 1.0 if a["kind"] == "remove" else min(1.0, raw * 2.2)
        g = a.get("glow")
        T.card_at(c, x, y, name, s0 + (s1 - s0) * p, r0 + (r1 - r0) * p, flip=flip, lift=lift,
                  glow=g, glow_a=1.0 if g else 0.0)

    # ------------------------------------------------------------------ sound
    def sfx(self):
        ev = []
        for i, a in enumerate(self.actions):
            end = a["t0"] + a["dur"]
            if a["kind"] == "draw":
                ev.append((a["t0"], "deal", -9, 500 + i))
            elif a["kind"] in ("discard", "remove"):
                ev.append((a["t0"], "swish", -8, 600 + i))
                ev.append((end - 0.04, "flick", -8, 700 + i))
            elif a["kind"] == "play":
                ev.append((a["t0"], "swish", -6, 800 + i))
                card = a["card"]
                if card in HAZARDS:
                    ev.append((end - 0.05, "thud", -4))
                    ev.append((end, "horn", -12))
                elif card in SAFETIES:
                    ev.append((end - 0.05, "shield", -5))
                elif isinstance(card, int):
                    ev.append((end - 0.04, "flick", -6, 900 + i))
                    ev.append((end, "engine", -12))
                else:
                    ev.append((end - 0.04, "flick", -6, 900 + i))
                    ev.append((end, "pop", -10))
        return ev


def gfx_mix(col):
    from engine import gfx
    return gfx.mix("#f2e6b8", col, 0.45)


def _miles_display(self, t):
    m = {p: self.s0[p]["miles"] for p in T.TURN_ORDER}
    for a in sorted(self.actions, key=lambda a: a["t0"]):
        if a["kind"] == "play" and a["pile"] == "dist":
            land = a["t0"] + a["dur"]
            if t >= land:
                m[a["target"]] += a["card"] * prog(t, land, 0.7, "out")
    return m


def _hazard_hits(self, t):
    out = {}
    for a in self.actions:
        if a["kind"] == "play" and a["card"] in HAZARDS:
            land = a["t0"] + a["dur"]
            if land <= t <= land + 1.0:
                out[a["target"]] = 1 - (t - land)
    return out


Board.miles_display = _miles_display
Board.hazard_hits = _hazard_hits
