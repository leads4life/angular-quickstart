# Animation helpers on top of draw_lib. Import this BEFORE drawing; it sets the supersample factor.
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw_lib as D
D.K = 2           # supersample (anti-aliasing); lower is faster
from draw_lib import C, boat, figure, hand, post, dock, face, YEL, RED, AMBER, OL, SKIN, SKIN_D, WOOD, WOODL, WOODD, W, H
from PIL import Image, ImageDraw, ImageFilter
K = lambda: D.K

_vig = {}
def vignette_fast(c, a=110):
    key = (a, c.im.size)
    if key not in _vig:
        lay = Image.new('L', c.im.size, 0)
        ImageDraw.Draw(lay).ellipse([-W * .1 * D.K, -H * .1 * D.K, W * 1.1 * D.K, H * 1.1 * D.K], fill=255)
        lay = lay.filter(ImageFilter.GaussianBlur(160 * D.K))
        _vig[key] = Image.eval(lay, lambda v: int((255 - v) * a / 255))
    c.im.paste(Image.new('RGB', c.im.size, (0, 0, 0)), (0, 0), _vig[key])

def glow_fast(c, x, y, r, col, a=150):
    k = D.K; m = int(r * 2.2); x0, y0 = int(x - m), int(y - m); size = int(2 * m * k)
    lay = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([(m - r) * k, (m - r) * k, (m + r) * k, (m + r) * k], fill=tuple(col) + (int(a),))
    lay = lay.filter(ImageFilter.GaussianBlur(max(1, r / 2 * k)))
    c.im.paste(lay, (int(x0 * k), int(y0 * k)), lay)

def beam_fast(c, pts, col=(255, 250, 200), a=90, blur=10):
    k = D.K; xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; pad = blur * 3 + 4
    x0, y0 = min(xs) - pad, min(ys) - pad; w = int((max(xs) - min(xs) + 2 * pad) * k); h = int((max(ys) - min(ys) + 2 * pad) * k)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon([((px - x0) * k, (py - y0) * k) for px, py in pts], fill=tuple(col) + (int(a),))
    lay = lay.filter(ImageFilter.GaussianBlur(blur * k))
    c.im.paste(lay, (int(x0 * k), int(y0 * k)), lay)

def rain_anim(c, t, n=300, seed=1, col=(200, 215, 235), a=140, ln=60, slant=22, w=2, speed=1100):
    r = random.Random(seed); k = D.K
    for _ in range(n):
        x0 = r.uniform(-50, W + 50); y0 = r.uniform(0, H + 120); L = r.uniform(ln * .5, ln); v = speed * r.uniform(.8, 1.2)
        y = (y0 + v * t) % (H + 120) - 60
        x = (x0 - (slant / 60.0) * v * t) % (W + 120) - 60
        c.d.line([(x * k, y * k), ((x - slant * L / 60) * k, (y + L) * k)], fill=col + (int(a),), width=max(1, int(w * k)))

def wavy(c, y_base, t, amp, wl, spd, fill, ol=None, bottom=H, x0=0, x1=W, ph=0.0):
    pts = []; x = x0
    while x <= x1 + 24:
        pts.append((x, y_base + amp * math.sin(2 * math.pi * x / wl + spd * t + ph))); x += 24
    pts += [(x1 + 24, bottom), (x0, bottom)]
    c.poly(pts, fill, ol=ol, w=3)

def water_anim(c, y0, y1, c0, c1, t, n=40, seed=3, wave=(255, 255, 255), drift=40, amp=4):
    c.grad(0, y0, W, y1, c0, c1); r = random.Random(seed)
    for _ in range(n):
        x = (r.uniform(0, W) + drift * t * r.uniform(.5, 1.5)) % (W + 120) - 60; y = r.uniform(y0 + 10, y1 - 5) + amp * math.sin(t * 1.7 + x * .02); L = r.uniform(30, 110)
        c.line([(x, y), (x + L * .3, y - 3), (x + L * .6, y), (x + L, y - 3)], wave + (70,), 3)

def sinp(t, period, ph=0.0): return math.sin(2 * math.pi * t / period + ph)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u
def lerp3(c0, c1, u): return tuple(int(lerp(p, q, u)) for p, q in zip(c0, c1))
def flash(c, t, times, dur=0.18, a=120):
    for f in times:
        if 0 <= t - f < dur: c.tint((235, 242, 255), int(a * (1 - (t - f) / dur))); return True
    return False
