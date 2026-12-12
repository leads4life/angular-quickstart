"""Easing curves and keyframe tracks (deterministic, pure functions of time)."""
import math


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


def linear(t):
    return t


def in_out_cubic(t):
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def out_cubic(t):
    return 1 - (1 - t) ** 3


def in_cubic(t):
    return t * t * t


def out_back(t, s=1.70158):
    t -= 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def out_elastic(t):
    if t <= 0 or t >= 1:
        return clamp(t)
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1


def in_out_sine(t):
    return -(math.cos(math.pi * t) - 1) / 2


EASES = {
    "linear": linear, "inout": in_out_cubic, "out": out_cubic, "in": in_cubic,
    "back": out_back, "elastic": out_elastic, "sine": in_out_sine,
}


def prog(t, start, dur, ease="inout"):
    """Eased 0..1 progress of an animation that starts at `start` and lasts `dur` seconds."""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    p = clamp((t - start) / dur)
    return EASES[ease](p) if isinstance(ease, str) else ease(p)


def window(t, start, end, fade=0.25):
    """1 inside [start, end], with linear fades of `fade` seconds on both sides."""
    if t < start - fade or t > end + fade:
        return 0.0
    a = clamp((t - (start - fade)) / fade) if fade > 0 else 1.0
    b = clamp(((end + fade) - t) / fade) if fade > 0 else 1.0
    return min(a, b)


class Track:
    """Piecewise keyframe track.

    keys: list of (time, value) or (time, value, ease) — ease applies to the
    segment that ENDS at that key. Values may be numbers or tuples of numbers.
    """

    def __init__(self, keys):
        self.keys = sorted(keys, key=lambda k: k[0])

    def __call__(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1]
        for i in range(1, len(ks)):
            if t <= ks[i][0]:
                t0, v0 = ks[i - 1][0], ks[i - 1][1]
                t1, v1 = ks[i][0], ks[i][1]
                e = ks[i][2] if len(ks[i]) > 2 else "inout"
                p = prog(t, t0, t1 - t0, e)
                if isinstance(v0, tuple):
                    return tuple(lerp(a, b, p) for a, b in zip(v0, v1))
                return lerp(v0, v1, p)
        return ks[-1][1]


def arc_point(p0, p1, t, lift=0.0):
    """Point on a gentle arc from p0 to p1 (lift = perpendicular bulge in px)."""
    x = lerp(p0[0], p1[0], t)
    y = lerp(p0[1], p1[1], t)
    if lift:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy) or 1.0
        b = math.sin(math.pi * t) * lift
        x += -dy / n * b
        y += dx / n * b
    return x, y
