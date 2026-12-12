"""Generic playing-card actor: position/rotation/scale/flip/lift with pluggable face & back painters.

Reusable for any card game: supply `face(c, w, h, spec)` and `back(c, w, h)` callables that draw
in local card space with the card's top-left corner at (-w/2, -h/2).
"""
import math
from . import gfx
from .ease import Track, arc_point, prog, lerp

CARD_W, CARD_H = 150, 210


def draw_card(c, x, y, face, back, spec=None, rot=0.0, scale=1.0, flip=1.0, lift=0.0,
              alpha=1.0, glow=None, glow_a=0.0, w=CARD_W, h=CARD_H):
    """flip: 0 shows back, 1 shows face; the card squashes horizontally through the turn.
    lift: 0..1 raises the card (bigger, softer shadow)."""
    if alpha <= 0.003:
        return
    sx = abs(math.cos(math.pi * flip))
    s = scale * (1 + 0.08 * lift)
    showing_face = flip >= 0.5
    # shadow (drawn unsquashed in rotation space, offset grows with lift)
    with gfx.Group(c, x + 4 + 14 * lift, y + 6 + 22 * lift, rot, s * max(sx, 0.15), s, a=alpha):
        gfx.rrect(c, -w / 2, -h / 2, w, h, 14, "#000000", 0.28 - 0.08 * lift)
    with gfx.Group(c, x, y, rot, s * max(sx, 0.02), s, a=alpha):
        if glow and glow_a > 0:
            p = gfx.paint(glow, glow_a, blur=16)
            c.drawRRect(gfx.skia.RRect.MakeRectXY(gfx.skia.Rect.MakeXYWH(-w / 2 - 10, -h / 2 - 10, w + 20, h + 20), 22, 22), p)
            gfx.rrect(c, -w / 2 - 6, -h / 2 - 6, w + 12, h + 12, 18, glow, glow_a, stroke=6)
        if showing_face:
            face(c, w, h, spec)
        else:
            back(c, w, h)


class CardActor:
    """A card whose properties are keyframed. Any property may be a constant or a Track."""

    def __init__(self, spec, x, y, rot=0.0, scale=1.0, flip=0.0, lift=0.0, alpha=1.0, z=0):
        self.spec = spec
        self.props = dict(x=x, y=y, rot=rot, scale=scale, flip=flip, lift=lift, alpha=alpha)
        self.z = z
        self.moves = []  # (t0, dur, (x0,y0), (x1,y1), arc_lift, ease)
        self.glows = []  # (t0, t1, color)

    def set(self, **kw):
        self.props.update(kw)
        return self

    def move(self, t0, dur, to, frm=None, arc=0.0, ease="inout", rot_to=None, rot_from=None,
             flip_to=None, flip_from=None, lift_peak=0.6):
        self.moves.append(dict(t0=t0, dur=dur, to=to, frm=frm, arc=arc, ease=ease, rot_to=rot_to,
                               rot_from=rot_from, flip_to=flip_to, flip_from=flip_from, lift_peak=lift_peak))
        self.moves.sort(key=lambda m: m["t0"])
        return self

    def glow(self, t0, t1, color="#ffd54a"):
        self.glows.append((t0, t1, color))
        return self

    def _p(self, name, t):
        v = self.props[name]
        return v(t) if callable(v) else v

    def state(self, t):
        x, y = self._p("x", t), self._p("y", t)
        rot, flip, lift = self._p("rot", t), self._p("flip", t), self._p("lift", t)
        # resolve chained moves: each move starts from where the previous one ended
        cur = (x, y)
        cur_rot, cur_flip = rot, flip
        for m in self.moves:
            frm = m["frm"] or cur
            rfrom = cur_rot if m["rot_from"] is None else m["rot_from"]
            ffrom = cur_flip if m["flip_from"] is None else m["flip_from"]
            if t < m["t0"]:
                break
            p = prog(t, m["t0"], m["dur"], m["ease"])
            cur = arc_point(frm, m["to"], p, m["arc"])
            if m["rot_to"] is not None:
                cur_rot = lerp(rfrom, m["rot_to"], p)
            if m["flip_to"] is not None:
                cur_flip = lerp(ffrom, m["flip_to"], p)
            raw = min(1.0, max(0.0, (t - m["t0"]) / max(m["dur"], 1e-6)))
            lift = max(lift, math.sin(math.pi * raw) * m["lift_peak"])
        glow_a, glow_c = 0.0, None
        for (g0, g1, col) in self.glows:
            from .ease import window
            a = window(t, g0, g1, 0.2)
            if a > glow_a:
                glow_a, glow_c = a, col
        return dict(x=cur[0], y=cur[1], rot=cur_rot, flip=cur_flip, lift=lift,
                    scale=self._p("scale", t), alpha=self._p("alpha", t), glow=glow_c, glow_a=glow_a)

    def draw(self, c, t, face, back):
        s = self.state(t)
        draw_card(c, s["x"], s["y"], face, back, self.spec, rot=s["rot"], scale=s["scale"],
                  flip=s["flip"], lift=s["lift"], alpha=s["alpha"], glow=s["glow"], glow_a=s["glow_a"])
