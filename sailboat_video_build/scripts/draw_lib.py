import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, K = 1344, 756, 2
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OL = (32, 28, 40)
SKIN = (240, 200, 165); SKIN_D = (215, 168, 135)
WOOD = (139, 90, 43); WOODL = (176, 125, 70); WOODD = (95, 62, 32)
NAVY = (0, 48, 73); AMBER = (252, 191, 73); RED = (214, 40, 40); GREEN = (46, 160, 90)
YEL = (245, 200, 40)

def font(sz): return ImageFont.truetype(FB, int(sz * K))

class C:
    def __init__(s, bg=(0, 0, 0)):
        s.im = Image.new('RGB', (W * K, H * K), bg)
        s.d = ImageDraw.Draw(s.im, 'RGBA')
    def _p(s, pts): return [(x * K, y * K) for x, y in pts]
    def poly(s, pts, fill, ol=OL, w=3):
        s.d.polygon(s._p(pts), fill=fill)
        if ol: s.d.line(s._p(list(pts) + [pts[0]]), fill=ol, width=int(w * K), joint='curve')
    def ell(s, x0, y0, x1, y1, fill, ol=OL, w=3):
        s.d.ellipse([x0 * K, y0 * K, x1 * K, y1 * K], fill=fill, outline=ol, width=int(w * K) if ol else 0)
    def rect(s, x0, y0, x1, y1, fill, ol=OL, w=3, r=0):
        if r: s.d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], radius=r * K, fill=fill, outline=ol, width=int(w * K) if ol else 0)
        else: s.d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=fill, outline=ol, width=int(w * K) if ol else 0)
    def line(s, pts, fill, w=3):
        s.d.line(s._p(pts), fill=fill, width=int(w * K), joint='curve')
    def text(s, x, y, t, sz, fill=(255, 255, 255), anchor='la'):
        s.d.text((x * K, y * K), t, font=font(sz), fill=fill, anchor=anchor)
    def grad(s, x0, y0, x1, y1, c0, c1):
        h = int((y1 - y0) * K); w = int((x1 - x0) * K)
        t = np.linspace(0, 1, h)[:, None, None]
        a = np.array(c0, float)[None, None, :] * (1 - t) + np.array(c1, float)[None, None, :] * t
        a = np.repeat(a, w, axis=1).astype('uint8')
        s.im.paste(Image.fromarray(a), (int(x0 * K), int(y0 * K)))
    def glow(s, x, y, r, col, a=150, blur=None):
        lay = Image.new('RGBA', s.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=col + (a,))
        lay = lay.filter(ImageFilter.GaussianBlur((blur or r / 2) * K))
        s.im.paste(lay, (0, 0), lay)
    def beam(s, pts, col=(255, 250, 200), a=90, blur=10):
        lay = Image.new('RGBA', s.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(s._p(pts), fill=col + (a,))
        lay = lay.filter(ImageFilter.GaussianBlur(blur * K))
        s.im.paste(lay, (0, 0), lay)
    def rain(s, n=500, col=(200, 215, 235), a=140, seed=1, ln=60, slant=22, w=2):
        r = random.Random(seed)
        for _ in range(n):
            x = r.uniform(-50, W); y = r.uniform(-50, H); L = r.uniform(ln * .5, ln)
            s.d.line([(x * K, y * K), ((x - slant * L / 60) * K, (y + L) * K)], fill=col + (a,), width=int(w * K))
    def tint(s, col, a):
        lay = Image.new('RGBA', s.im.size, col + (a,)); s.im.paste(lay, (0, 0), lay)
    def vignette(s, a=110):
        lay = Image.new('L', s.im.size, 0)
        ImageDraw.Draw(lay).ellipse([-W * .1 * K, -H * .1 * K, W * 1.1 * K, H * 1.1 * K], fill=255)
        lay = lay.filter(ImageFilter.GaussianBlur(160 * K))
        blk = Image.new('RGB', s.im.size, (0, 0, 0))
        inv = Image.eval(lay, lambda v: int((255 - v) * a / 255))
        s.im.paste(blk, (0, 0), inv)
    def save(s, path):
        s.im.resize((W, H), Image.LANCZOS).save(path)

def water(c, y0, y1, c0, c1, seed=3, wave=(255, 255, 255), n=40):
    c.grad(0, y0, W, y1, c0, c1)
    r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(0, W); y = r.uniform(y0 + 10, y1 - 5); L = r.uniform(30, 110)
        c.line([(x, y), (x + L * .3, y - 3), (x + L * .6, y), (x + L, y - 3)], wave + (70,), 3)

def dock(c, y0, dark=False):
    top = WOODL if not dark else (92, 66, 44); body = WOOD if not dark else (66, 46, 32)
    c.poly([(0, y0), (W, y0 - 14), (W, H), (0, H)], body, ol=OL, w=3)
    c.poly([(0, y0), (W, y0 - 14), (W, y0 + 22), (0, y0 + 36)], top, ol=None)
    x = -40
    while x < W + 100:
        c.line([(x, y0 + 36), (x - 30, H)], OL + (150,), 2); x += 130
    for i in range(1, 5):
        yy = y0 + 36 + i * (H - y0 - 36) / 5
        c.line([(0, yy), (W, yy - 8)], OL + (120,), 2)

def post(c, x, y0, y1, w=34):
    c.rect(x, y0, x + w, y1, WOODD, w=3); c.ell(x - 2, y0 - 8, x + w + 2, y0 + 10, WOOD)

def boat(c, x, y, sc=1.0, heel=0, hull=(244, 242, 235), stripe=(60, 120, 190), sails=True, fenders=False):
    a = math.radians(heel)
    def T(px, py):
        X = px * math.cos(a) - py * math.sin(a); Y = px * math.sin(a) + py * math.cos(a)
        return (x + X * sc, y + Y * sc)
    P = lambda pts: [T(*p) for p in pts]
    c.line(P([(40, -70), (40, -430)]), (95, 95, 100), max(3, 7 * sc))
    if sails:
        c.poly(P([(36, -420), (36, -125), (-200, -125)]), (235, 230, 215), w=2)
        c.poly(P([(48, -410), (48, -95), (235, -84)]), (246, 242, 228), w=2)
    c.poly(P([(-215, -140), (36, -143), (36, -120), (-215, -118)]), (40, 90, 160), w=2)
    c.poly(P([(-250, -60), (272, -80), (215, 18), (-200, 18)]), hull)
    c.poly(P([(-247, -42), (264, -60), (259, -48), (-244, -30)]), stripe, ol=None)
    c.poly(P([(-200, 8), (212, 8), (215, 18), (-200, 18)]), (30, 80, 140), ol=None)
    c.poly(P([(-90, -62), (60, -66), (20, -118), (-70, -118)]), (250, 248, 240))
    for k in range(3):
        bx = -62 + k * 38
        c.poly(P([(bx, -78), (bx + 26, -79), (bx + 20, -104), (bx + 2, -104)]), (50, 90, 130), w=2)
    c.line(P([(-250, -70), (272, -90)]), (150, 150, 155), max(2, 3 * sc))
    if fenders:
        for fx in (-140, -20, 120):
            c.ell(*(lambda p: (p[0] - 9 * sc, p[1] - 4 * sc, p[0] + 9 * sc, p[1] + 36 * sc))(T(fx, -52)), (250, 250, 250), w=2)
    return T

def face(c, cx, cy, s, mood='worried', look=(0, 0)):
    for ex in (-26, 26):
        c.ell(cx + ex * s - 13 * s, cy - 12 * s, cx + ex * s + 13 * s, cy + 14 * s, (255, 255, 255), w=2)
        c.ell(cx + ex * s - 6 * s + look[0] * 6 * s, cy - 3 * s + look[1] * 6 * s, cx + ex * s + 6 * s + look[0] * 6 * s, cy + 9 * s + look[1] * 6 * s, (30, 25, 25), ol=None)
    if mood == 'worried':
        c.line([(cx - 40 * s, cy - 30 * s), (cx - 14 * s, cy - 38 * s)], OL, 4 * s); c.line([(cx + 14 * s, cy - 38 * s), (cx + 40 * s, cy - 30 * s)], OL, 4 * s)
        c.line([(cx - 20 * s, cy + 44 * s), (cx, cy + 36 * s), (cx + 20 * s, cy + 44 * s)], OL, 4 * s)
    elif mood == 'tired':
        c.line([(cx - 40 * s, cy - 24 * s), (cx - 14 * s, cy - 26 * s)], OL, 4 * s); c.line([(cx + 14 * s, cy - 26 * s), (cx + 40 * s, cy - 24 * s)], OL, 4 * s)
        c.line([(cx - 38 * s, cy + 20 * s), (cx - 14 * s, cy + 22 * s)], SKIN_D, 4 * s); c.line([(cx + 14 * s, cy + 22 * s), (cx + 38 * s, cy + 20 * s)], SKIN_D, 4 * s)
        c.line([(cx - 16 * s, cy + 44 * s), (cx + 16 * s, cy + 44 * s)], OL, 4 * s)
    elif mood == 'calm':
        c.line([(cx - 40 * s, cy - 30 * s), (cx - 14 * s, cy - 30 * s)], OL, 4 * s); c.line([(cx + 14 * s, cy - 30 * s), (cx + 40 * s, cy - 30 * s)], OL, 4 * s)
        c.line([(cx - 18 * s, cy + 42 * s), (cx, cy + 46 * s), (cx + 18 * s, cy + 42 * s)], OL, 4 * s)
    elif mood == 'smile':
        c.line([(cx - 40 * s, cy - 32 * s), (cx - 14 * s, cy - 34 * s)], OL, 4 * s); c.line([(cx + 14 * s, cy - 34 * s), (cx + 40 * s, cy - 32 * s)], OL, 4 * s)
        c.line([(cx - 24 * s, cy + 36 * s), (cx - 10 * s, cy + 50 * s), (cx + 10 * s, cy + 50 * s), (cx + 24 * s, cy + 36 * s)], OL, 4 * s)
    elif mood == 'shock':
        c.line([(cx - 40 * s, cy - 40 * s), (cx - 14 * s, cy - 44 * s)], OL, 4 * s); c.line([(cx + 14 * s, cy - 44 * s), (cx + 40 * s, cy - 40 * s)], OL, 4 * s)
        c.ell(cx - 10 * s, cy + 34 * s, cx + 10 * s, cy + 58 * s, (90, 30, 40), w=3)

def bust(c, cx, cy, s=1.0, who='p', mood='worried', look=(0, 0), shirt=(70, 105, 160), lamp=False, slicker=False):
    ray = who == 'ray'
    sh = (190, 55, 50) if ray else shirt
    if slicker: sh = YEL
    c.poly([(cx - 150 * s, cy + 250 * s), (cx - 120 * s, cy + 90 * s), (cx - 40 * s, cy + 60 * s), (cx + 40 * s, cy + 60 * s), (cx + 120 * s, cy + 90 * s), (cx + 150 * s, cy + 250 * s)], sh)
    if ray:
        for k in range(-3, 4):
            c.line([(cx + k * 40 * s, cy + 80 * s), (cx + k * 40 * s, cy + 250 * s)], (130, 30, 30), 4 * s)
        for k in range(0, 4):
            c.line([(cx - 140 * s, cy + (110 + k * 40) * s), (cx + 140 * s, cy + (110 + k * 40) * s)], (130, 30, 30), 4 * s)
    c.rect(cx - 28 * s, cy + 40 * s, cx + 28 * s, cy + 90 * s, SKIN_D, w=3)
    c.ell(cx - 78 * s, cy - 88 * s, cx + 78 * s, cy + 78 * s, SKIN)
    if ray:
        c.poly([(cx - 80 * s, cy - 10 * s), (cx - 70 * s, cy + 70 * s), (cx, cy + 112 * s), (cx + 70 * s, cy + 70 * s), (cx + 80 * s, cy - 10 * s), (cx + 50 * s, cy + 30 * s), (cx, cy + 28 * s), (cx - 50 * s, cy + 30 * s)], (240, 240, 238))
        c.poly([(cx - 82 * s, cy - 20 * s), (cx - 70 * s, cy - 100 * s), (cx, cy - 118 * s), (cx + 70 * s, cy - 100 * s), (cx + 82 * s, cy - 20 * s), (cx + 60 * s, cy - 56 * s), (cx - 60 * s, cy - 56 * s)], (240, 240, 238))
    else:
        c.poly([(cx - 82 * s, cy - 14 * s), (cx - 74 * s, cy - 96 * s), (cx - 30 * s, cy - 120 * s), (cx + 10 * s, cy - 104 * s), (cx + 50 * s, cy - 124 * s), (cx + 80 * s, cy - 92 * s), (cx + 84 * s, cy - 14 * s), (cx + 58 * s, cy - 60 * s), (cx - 10 * s, cy - 70 * s), (cx - 56 * s, cy - 52 * s)], (92, 62, 40))
    face(c, cx, cy - 6 * s, s, mood, look)
    if lamp:
        c.ell(cx - 22 * s, cy - 78 * s, cx + 22 * s, cy - 56 * s, (255, 250, 210), w=3)

def figure(c, x, y, h, who='p', pose='stand', shirt=(70, 105, 160), pants=(60, 70, 95), slicker=False, lamp=False, arms=None, flip=False, mood=None):
    d = -1 if flip else 1
    ray = who == 'ray'
    top = YEL if slicker else ((190, 55, 50) if ray else shirt)
    hr = h * .12
    hy = y - h + hr
    by0 = hy + hr * 1.2; by1 = y - h * .42
    if pose == 'sit':
        by1 = y - h * .30
    c.poly([(x - h * .17, by1 + 4), (x - h * .15, by0), (x + h * .15, by0), (x + h * .17, by1 + 4)], top)
    if pose == 'sit':
        c.poly([(x - h * .14, by1), (x + d * h * .40, by1 + h * .02), (x + d * h * .42, by1 + h * .14), (x + d * h * .20, by1 + h * .14), (x - h * .12, by1 + h * .12)], pants)
        c.poly([(x + d * h * .36, by1 + h * .10), (x + d * h * .46, by1 + h * .10), (x + d * h * .46, y), (x + d * h * .36, y)], pants)
    else:
        c.rect(x - h * .15, by1, x - h * .01, y, pants, w=3); c.rect(x + h * .01, by1, x + h * .15, y, pants, w=3)
        c.ell(x - h * .19, y - h * .03, x - h * .0, y + h * .01, (40, 36, 44)); c.ell(x + h * .0, y - h * .03, x + h * .19, y + h * .01, (40, 36, 44))
    sh = (x + d * h * .12, by0 + h * .05)
    ar = arms or [(d * .16, .16), (d * .02, .20)]
    for dx, dy in ar:
        hp = (sh[0] + dx * h, sh[1] + dy * h)
        c.line([sh, hp], top, h * .07); c.ell(hp[0] - h * .035, hp[1] - h * .035, hp[0] + h * .035, hp[1] + h * .035, SKIN, w=2)
    c.ell(x - hr, hy - hr, x + hr, hy + hr, SKIN)
    if ray:
        c.poly([(x - hr, hy), (x - hr * 1.05, hy - hr * .9), (x, hy - hr * 1.2), (x + hr * 1.05, hy - hr * .9), (x + hr, hy)], (240, 240, 238))
        c.poly([(x - hr * .9, hy + hr * .2), (x, hy + hr * 1.5), (x + hr * .9, hy + hr * .2), (x, hy + hr * .55)], (240, 240, 238))
    else:
        c.poly([(x - hr * 1.05, hy), (x - hr, hy - hr * .95), (x, hy - hr * 1.25), (x + hr * 1.05, hy - hr * .9), (x + hr * 1.02, hy)], (92, 62, 40))
    ex = x + d * hr * .4
    c.ell(ex - hr * .12, hy - hr * .1, ex + hr * .12, hy + hr * .22, (30, 25, 25), ol=None)
    if lamp:
        c.ell(x + d * hr * .6 - hr * .35, hy - hr * .75, x + d * hr * .6 + hr * .35, hy - hr * .35, (255, 250, 210), w=2)
    return (x, hy, hr)

def panel(c, x0, y0, x1, y1, fill=(14, 20, 30, 235), ol=(120, 140, 160), r=22):
    c.d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], radius=r * K, fill=fill, outline=ol, width=3 * K)

def phone(c, x, y, w, h, screen=(240, 244, 250)):
    c.rect(x, y, x + w, y + h, (24, 24, 30), r=int(w * .12), w=4)
    c.rect(x + w * .06, y + h * .04, x + w * .94, y + h * .96, screen, ol=None, r=int(w * .08))

def hand(c, x, y, s=1.0, ang=0, col=SKIN):
    a = math.radians(ang)
    def T(px, py): return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    c.poly([T(-40, -30), T(40, -34), T(48, 40), T(-46, 44)], col)
    for i, fx in enumerate((-34, -12, 10, 32)):
        c.poly([T(fx - 9, -30), T(fx + 9, -30), T(fx + 8, -96 + (i % 2) * 6), T(fx - 8, -96 + (i % 2) * 6)], col)
    c.poly([T(40, 0), T(86, -22), T(92, -4), T(44, 28)], col)
