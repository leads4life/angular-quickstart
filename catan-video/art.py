"""Original vector art, drawn with PIL at 3x and downsampled. Nothing is taken from the published game."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SS = 3
INK = (43, 30, 22)
CREAM = (250, 240, 214)
GOLD = (244, 190, 66)
RED = (214, 52, 46); BLUE = (42, 102, 204); WHITE = (238, 238, 232); ORANGE = (238, 134, 32)
RES = {"lumber": ((45, 110, 55), "Lumber"), "brick": ((186, 85, 48), "Brick"), "wool": ((132, 184, 68), "Wool"),
       "grain": ((226, 173, 40), "Grain"), "ore": ((110, 120, 138), "Ore"), "desert": ((217, 190, 130), "Desert")}
LAND = {"lumber": "Forest", "brick": "Hills", "wool": "Pasture", "grain": "Fields", "ore": "Mountains", "desert": "Desert"}

@lru_cache(None)
def font(size, kind="b"):
    f = {"b": "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf", "r": "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf",
         "t": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"}[kind]
    try: return ImageFont.truetype(f, size)
    except OSError:
        import subprocess
        fam = {"b": "Carlito:bold", "r": "Carlito", "t": "Liberation Serif:bold"}[kind]
        return ImageFont.truetype(subprocess.check_output(["fc-match", "-f", "%{file}", fam], text=True), size)

class C:
    """Canvas that takes logical coordinates and draws supersampled."""
    def __init__(s, w, h):
        s.w, s.h = int(w), int(h)
        s.im = Image.new("RGBA", (s.w * SS, s.h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def _p(s, pts): return [(x * SS, y * SS) for x, y in pts]
    def poly(s, pts, fill, out=None, width=0):
        p = s._p(pts); s.d.polygon(p, fill=fill)
        if out: s.d.line(p + p[:2], fill=out, width=int(width * SS), joint="curve")
    def ell(s, x0, y0, x1, y1, fill=None, out=None, width=0):
        s.d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill, outline=out, width=int(width * SS))
    def rr(s, x0, y0, x1, y1, r, fill=None, out=None, width=0):
        s.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill=fill, outline=out, width=int(width * SS))
    def line(s, pts, fill, width): s.d.line(s._p(pts), fill=fill, width=int(width * SS), joint="curve")
    def text(s, x, y, t, size, fill, kind="b", anchor="mm"):
        s.d.text((x * SS, y * SS), t, font=font(int(size * SS), kind), fill=fill, anchor=anchor)
    def paste(s, spr, cx, cy):
        big = spr.resize((spr.width * SS, spr.height * SS), Image.LANCZOS)
        s.im.alpha_composite(big, (int(cx * SS - big.width / 2), int(cy * SS - big.height / 2)))
    def done(s): return s.im.resize((s.w, s.h), Image.LANCZOS)

def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)

# ---------- terrain ----------
def tree(c, x, y, s):
    c.ell(x - s * .5, y + s * .42, x + s * .5, y + s * .62, (0, 0, 0, 60))
    c.poly([(x - s * .08, y + s * .3), (x + s * .08, y + s * .3), (x + s * .08, y + s * .55), (x - s * .08, y + s * .55)], (92, 58, 34))
    for i, w in enumerate((.52, .42, .3)):
        b = y + s * (.36 - i * .26)
        c.poly([(x - s * w, b), (x, b - s * .46), (x + s * w, b)], (24 + i * 9, 78 + i * 14, 42 + i * 6))

def sheep(c, x, y, s):
    c.ell(x - s * .55, y + s * .25, x + s * .6, y + s * .48, (0, 0, 0, 45))
    for dx in (-.25, 0, .2): c.line([(x + s * dx, y + s * .15), (x + s * dx, y + s * .4)], (50, 40, 36), s * .08)
    fluff = ((-.25, 0, .25), (0, -.1, .3), (.25, 0, .25), (0, .08, .28))
    for dx, dy, r in fluff:
        c.ell(x + s * (dx - r - .045), y + s * (dy - r - .045), x + s * (dx + r + .045), y + s * (dy + r + .045), (70, 62, 52))
    for dx, dy, r in fluff:
        c.ell(x + s * (dx - r), y + s * (dy - r), x + s * (dx + r), y + s * (dy + r), (248, 246, 238))
    c.ell(x + s * .3, y - s * .25, x + s * .62, y + s * .1, (52, 42, 38))
    c.ell(x + s * .46, y - s * .15, x + s * .52, y - s * .09, (255, 255, 255))

def wheat(c, x, y, s):
    c.line([(x, y + s * .5), (x, y - s * .2)], (140, 100, 20), s * .08)
    for i in range(4):
        yy = y - s * .25 + i * s * .14
        for sg in (-1, 1): c.ell(x + sg * s * .14 - s * .08, yy - s * .14, x + sg * s * .14 + s * .08, yy + s * .08, (252, 219, 96), (150, 105, 20), s * .025)
    c.ell(x - s * .07, y - s * .55, x + s * .07, y - s * .28, (252, 219, 96), (150, 105, 20), s * .025)

def bricks(c, x, y, s):
    for row, offs in enumerate(((-.5, 0.02), (-.25,))):
        for o in offs:
            x0, y0 = x + o * s, y + s * (.08 - row * .27)
            c.rr(x0, y0, x0 + s * .48, y0 + s * .24, s * .04, (178, 70, 38), (96, 34, 18), s * .035)
            c.line([(x0 + s * .06, y0 + s * .06), (x0 + s * .36, y0 + s * .06)], (222, 122, 84), s * .03)

def mountain(c, x, y, s):
    c.poly([(x - s * .7, y + s * .4), (x - s * .08, y - s * .55), (x + s * .55, y + s * .4)], (112, 118, 132), INK, s * .03)
    c.poly([(x - s * .3, y - s * .21), (x - s * .08, y - s * .55), (x + s * .15, y - s * .2), (x + s * .03, y - s * .26), (x - s * .08, y - s * .15), (x - s * .18, y - s * .27)], (245, 248, 252))
    c.poly([(x, y + s * .4), (x + s * .38, y - s * .18), (x + s * .76, y + s * .4)], (84, 90, 106), INK, s * .03)

def cactus(c, x, y, s):
    g = (70, 128, 66)
    c.line([(x, y + s * .5), (x, y - s * .45)], g, s * .2); c.ell(x - s * .1, y - s * .56, x + s * .1, y - s * .36, g)
    c.line([(x - s * .02, y + s * .1), (x - s * .3, y + s * .1), (x - s * .3, y - s * .2)], g, s * .12)
    c.line([(x + s * .02, y - s * .02), (x + s * .3, y - s * .02), (x + s * .3, y - s * .3)], g, s * .12)

def hexpts(cx, cy, r): return [(cx + r * math.cos(math.radians(60 * i - 90)), cy + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]

@lru_cache(None)
def hex_tile(kind, R, seed=0):
    rnd = random.Random(seed * 31 + len(kind))
    W, H = int(R * 1.8), int(R * 2.08); c = C(W, H); cx, cy = W / 2, H / 2
    base = {"lumber": (66, 134, 66), "brick": (196, 112, 70), "wool": (150, 198, 84), "grain": (232, 190, 64), "ore": (150, 156, 164), "desert": (224, 198, 140)}[kind]
    c.poly(hexpts(cx, cy, R * 1.01), (236, 216, 166), (120, 92, 56), 2)
    c.poly(hexpts(cx, cy, R * .93), base)
    for _ in range(26):
        a, d = rnd.random() * 6.3, rnd.random() * R * .72; x, y = cx + d * math.cos(a), cy + d * math.sin(a); r = rnd.uniform(.02, .06) * R
        c.ell(x - r * 1.6, y - r, x + r * 1.6, y + r, shade(base, rnd.choice((.9, 1.09))))
    top = [(-.34, -.46), (.02, -.6), (.36, -.44), (-.56, -.06), (.57, -.04), (-.34, .46), (.02, .58), (.35, .45)]
    if kind == "lumber":
        for dx, dy in sorted(top, key=lambda p: p[1]): tree(c, cx + dx * R, cy + dy * R - R * .05, R * .34)
    elif kind == "wool":
        for dx, dy in ((-.28, -.5), (.3, -.48), (-.54, .02), (.5, .1), (-.2, .52), (.28, .46)): sheep(c, cx + dx * R, cy + dy * R, R * .3)
    elif kind == "grain":
        for dx, dy in top: wheat(c, cx + dx * R, cy + dy * R, R * .32)
    elif kind == "brick":
        for dx, dy in ((-.3, -.45), (.34, -.42), (-.48, .16), (.46, .18), (0, .56)): bricks(c, cx + dx * R, cy + dy * R, R * .46)
    elif kind == "ore":
        for dx, dy, s in ((-.22, -.38, .46), (.36, -.3, .34), (-.4, .34, .34), (.26, .4, .42)): mountain(c, cx + dx * R, cy + dy * R, R * s)
    else:
        for dx, dy, s in ((-.42, -.2, .42), (.45, .12, .36), (-.1, .46, .28)): cactus(c, cx + dx * R, cy + dy * R, R * s)
        c.ell(cx + R * .1, cy - R * .62, cx + R * .42, cy - R * .3, (252, 210, 80))
    return c.done()

@lru_cache(None)
def token(n, R):
    d = int(R * 2.3); c = C(d, d); m = d / 2
    c.ell(m - R + 2, m - R + 5, m + R + 2, m + R + 5, (0, 0, 0, 80))
    c.ell(m - R, m - R, m + R, m + R, CREAM, (130, 100, 60), R * .1)
    col = (196, 30, 24) if n in (6, 8) else INK
    c.text(m, m - R * .16, str(n), R * 1.15, col, "t")
    pips = 6 - abs(7 - n)
    for i in range(pips):
        x = m + (i - (pips - 1) / 2) * R * .23; y = m + R * .55
        c.ell(x - R * .08, y - R * .08, x + R * .08, y + R * .08, col)
    return c.done()

# ---------- pieces ----------
@lru_cache(None)
def settlement(col, s):
    c = C(s * 1.5, s * 1.5); m = s * .75
    pts = [(m - s * .42, m + s * .42), (m - s * .42, m - s * .08), (m, m - s * .5), (m + s * .42, m - s * .08), (m + s * .42, m + s * .42)]
    c.poly([(x + s * .08, y + s * .1) for x, y in pts], (0, 0, 0, 90))
    c.poly(pts, col, INK, s * .07)
    c.line([(m - s * .42, m - s * .08), (m, m - s * .5), (m + s * .42, m - s * .08)], shade(col, .7), s * .09)
    c.rr(m - s * .11, m + s * .12, m + s * .11, m + s * .4, s * .04, shade(col, .55))
    return c.done()

@lru_cache(None)
def city(col, s):
    c = C(s * 1.8, s * 1.7); mx, my = s * .9, s * .85
    pts = [(mx - s * .7, my + s * .46), (mx - s * .7, my - s * .34), (mx - s * .35, my - s * .7), (mx, my - s * .34), (mx, my - s * .02),
           (mx + s * .66, my - s * .02), (mx + s * .66, my + s * .46)]
    c.poly([(x + s * .08, y + s * .1) for x, y in pts], (0, 0, 0, 90))
    c.poly(pts, col, INK, s * .08)
    for dx, dy in ((-.45, -.18), (-.45, .16), (.14, .16), (.42, .16)):
        c.rr(mx + s * dx, my + s * dy, mx + s * (dx + .15), my + s * (dy + .17), s * .02, shade(col, .5))
    return c.done()

def road(col, p1, p2, width):
    """returns (sprite, centre) for a road along an edge"""
    (x1, y1), (x2, y2) = p1, p2
    a = (x1 + (x2 - x1) * .16, y1 + (y2 - y1) * .16); b = (x1 + (x2 - x1) * .84, y1 + (y2 - y1) * .84)
    W = abs(b[0] - a[0]) + width * 3; H = abs(b[1] - a[1]) + width * 3
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    c = C(W, H); ox, oy = cx - c.w / 2, cy - c.h / 2
    q = [(a[0] - ox, a[1] - oy), (b[0] - ox, b[1] - oy)]
    for col2, w in ((INK, width * 1.55), (col, width)):
        c.line(q, col2, w)
        for x, y in q: c.ell(x - w / 2, y - w / 2, x + w / 2, y + w / 2, col2)
    return c.done(), (cx, cy)

@lru_cache(None)
def robber(s):
    c = C(s * 1.4, s * 2); m = s * .7
    c.ell(m - s * .55, s * 1.62, m + s * .65, s * 1.92, (0, 0, 0, 90))
    body = (52, 52, 60)
    c.poly([(m - s * .46, s * 1.75), (m - s * .24, s * .7), (m + s * .24, s * .7), (m + s * .46, s * 1.75)], body, (15, 15, 18), s * .08)
    c.ell(m - s * .36, s * .14, m + s * .36, s * .86, body, (15, 15, 18), s * .08)
    c.rr(m - s * .3, s * .36, m + s * .3, s * .58, s * .09, (20, 20, 24))
    for dx in (-.13, .13): c.ell(m + s * (dx - .06), s * .42, m + s * (dx + .06), s * .52, (255, 208, 70))
    return c.done()

@lru_cache(None)
def die(n, s=150):
    c = C(s * 1.2, s * 1.2); o = s * .1
    c.rr(o + 8, o + 12, o + s + 8, o + s + 12, s * .18, (0, 0, 0, 80))
    c.rr(o, o, o + s, o + s, s * .18, (253, 249, 238), INK, s * .03)
    P = {1: [(2, 2)], 2: [(1, 1), (3, 3)], 3: [(1, 1), (2, 2), (3, 3)], 4: [(1, 1), (3, 1), (1, 3), (3, 3)],
         5: [(1, 1), (3, 1), (2, 2), (1, 3), (3, 3)], 6: [(1, 1), (3, 1), (1, 2), (3, 2), (1, 3), (3, 3)]}
    for i, j in P[n]:
        x, y = o + s * i / 4, o + s * j / 4; r = s * .085
        c.ell(x - r, y - r, x + r, y + r, (170, 30, 30) if n == 1 else INK)
    return c.done()

@lru_cache(None)
def icon(res, s):
    c = C(s, s); m = s / 2
    if res == "lumber":
        for dx, dy in ((-.22, .2), (.22, .2), (0, -.16)):
            x, y, r = m + dx * s, m + dy * s, s * .23
            c.ell(x - r, y - r, x + r, y + r, (128, 80, 42), INK, s * .03)
            for k, col in ((.68, (214, 170, 112)), (.4, (176, 128, 76)), (.16, (214, 170, 112))): c.ell(x - r * k, y - r * k, x + r * k, y + r * k, col)
    elif res == "brick": bricks(c, m, m + s * .04, s * .9)
    elif res == "wool": sheep(c, m - s * .02, m, s * .8)
    elif res == "grain":
        for dx in (-.22, .22): wheat(c, m + dx * s, m + s * .08, s * .66)
        wheat(c, m, m, s * .8)
    elif res == "ore":
        for pts, col in (([(.1, .78), (.22, .42), (.44, .3), (.56, .6), (.48, .82)], (122, 132, 150)),
                         ([(.42, .82), (.5, .34), (.72, .18), (.92, .5), (.82, .82)], (150, 160, 178))):
            c.poly([(x * s, y * s) for x, y in pts], col, INK, s * .03)
        c.poly([(s * .56, s * .38), (s * .72, s * .24), (s * .7, s * .46)], (220, 228, 240))
    else: cactus(c, m, m, s * .8)
    return c.done()

# ---------- cards and panels ----------
@lru_cache(None)
def res_card(res, w=130, h=190, label=True):
    c = C(w + 14, h + 14); col = RES[res][0]
    c.rr(8, 10, w + 8, h + 10, w * .11, (0, 0, 0, 90))
    c.rr(2, 2, w + 2, h + 2, w * .11, CREAM, INK, 2)
    c.rr(w * .07 + 2, w * .07 + 2, w * .93 + 2, h - w * .07 + 2, w * .07, shade(col, 1.12))
    cy = h * (.43 if label else .5)
    c.ell(w * .14 + 2, cy - w * .36, w * .86 + 2, cy + w * .36, (255, 248, 228))
    c.paste(icon(res, int(w * .66)), w / 2 + 2, cy)
    if label: c.text(w / 2 + 2, h * .83, RES[res][1], w * .21, (255, 255, 255))
    return c.done()

def emblem(c, kind, x, y, s):
    if kind == "knight":
        c.poly([(x - s * .34, y + s * .4), (x - s * .38, y - s * .1), (x - s * .2, y - s * .38), (x + s * .2, y - s * .38), (x + s * .38, y - s * .1), (x + s * .34, y + s * .4)], (170, 178, 192), INK, s * .04)
        c.line([(x - s * .25, y - s * .04), (x + s * .25, y - s * .04)], INK, s * .08); c.line([(x, y - s * .04), (x, y + s * .26)], INK, s * .06)
        c.poly([(x - s * .04, y - s * .38), (x + s * .3, y - s * .62), (x + s * .14, y - s * .34)], RED, INK, s * .025)
    elif kind == "road":
        for p in (((-.42, .34), (-.08, .02)), ((-.08, .02), (.4, -.3))):
            a, b = [(x + px * s, y + py * s) for px, py in p]
            c.line([a, b], INK, s * .2); c.line([a, b], ORANGE, s * .13)
    elif kind == "plenty":
        c.paste(res_card("grain", int(s * .42), int(s * .6), False), x - s * .18, y)
        c.paste(res_card("ore", int(s * .42), int(s * .6), False), x + s * .2, y + s * .04)
    elif kind == "monopoly":
        c.poly([(x - s * .4, y + s * .28), (x - s * .44, y - s * .26), (x - s * .18, y - s * .02), (x, y - s * .38), (x + s * .18, y - s * .02), (x + s * .44, y - s * .26), (x + s * .4, y + s * .28)], GOLD, INK, s * .04)
    else:
        pts = [(x + (s * .42 if i % 2 == 0 else s * .18) * math.cos(math.radians(36 * i - 90)), y + (s * .42 if i % 2 == 0 else s * .18) * math.sin(math.radians(36 * i - 90))) for i in range(10)]
        c.poly(pts, GOLD, INK, s * .035)

@lru_cache(None)
def emblem_sprite(kind, s):
    c = C(s * 1.4, s * 1.4); emblem(c, kind, s * .7, s * .7, s); return c.done()

@lru_cache(None)
def dev_card(kind, title, sub, w=250, h=380):
    if (w, h) != (250, 380):
        return dev_card(kind, title, sub).resize((int(w * 266 / 250), int(h * 396 / 380)), Image.LANCZOS)
    c = C(w + 16, h + 16)
    c.rr(9, 12, w + 9, h + 12, 22, (0, 0, 0, 90))
    c.rr(2, 2, w + 2, h + 2, 22, CREAM, INK, 2.5)
    c.rr(14, 14, w - 10, h - 10, 14, (112, 62, 134))
    c.rr(24, 66, w - 20, 240, 12, (238, 226, 250))
    c.text(w / 2 + 2, 42, title, 31 if len(title) < 14 else 27, (255, 255, 255))
    emblem(c, kind, w / 2 + 2, 154, 130)
    for i, ln in enumerate(sub.split("\n")): c.text(w / 2 + 2, 274 + i * 36, ln, 28, (255, 255, 255), "r")
    return c.done()

@lru_cache(None)
def text(t, size=44, fill=CREAM, kind="b", stroke=3, stroke_fill=(20, 16, 14), spacing=10):
    f = font(size, kind); tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    b = tmp.multiline_textbbox((0, 0), t, font=f, stroke_width=stroke, spacing=spacing, align="center")
    im = Image.new("RGBA", (int(b[2] - b[0]) + 16, int(b[3] - b[1]) + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).multiline_text((8 - b[0], 8 - b[1]), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, spacing=spacing, align="center")
    return im

@lru_cache(None)
def panel(w, h, fill=(18, 40, 62, 225), edge=GOLD, r=28):
    c = C(w, h); c.rr(3, 3, w - 3, h - 3, r, fill, edge, 4); return c.done()

@lru_cache(None)
def pill(t, size=40, fill=(18, 40, 62, 235), color=CREAM, edge=GOLD):
    ts = text(t, size, color, "b", 0)
    w, h = ts.width + 56, ts.height + 26
    im = panel(w, h, fill, edge, int(h / 2) - 4).copy(); im.alpha_composite(ts, (28, 13)); return im

@lru_cache(None)
def badge(label, col, s=110):
    c = C(s, s); c.ell(5, 8, s - 1, s - 2, (0, 0, 0, 80)); c.ell(3, 3, s - 5, s - 5, col, INK, 4)
    c.text(s / 2 - 1, s / 2 - 1, label, s * .5, INK if col == WHITE else (255, 255, 255))
    return c.done()

@lru_cache(None)
def mark(ok, s=80):
    c = C(s, s); col = (50, 170, 80) if ok else (208, 44, 40)
    c.ell(2, 2, s - 2, s - 2, col, (255, 255, 255), 4)
    if ok: c.line([(s * .26, s * .52), (s * .43, s * .69), (s * .75, s * .33)], (255, 255, 255), s * .11)
    else:
        for a, b in (((.3, .3), (.7, .7)), ((.7, .3), (.3, .7))): c.line([(a[0] * s, a[1] * s), (b[0] * s, b[1] * s)], (255, 255, 255), s * .11)
    return c.done()

@lru_cache(None)
def arrow(length=150, col=GOLD, h=70):
    c = C(length, h); m = h / 2
    c.poly([(4, m - h * .16), (length - h * .6, m - h * .16), (length - h * .6, 4), (length - 4, m), (length - h * .6, h - 4), (length - h * .6, m + h * .16), (4, m + h * .16)], col, INK, 3)
    return c.done()

@lru_cache(None)
def ring(r, col=(255, 236, 120), width=9):
    d = int(r * 2 + 30); c = C(d, d); m = d / 2
    c.ell(m - r - 6, m - r - 6, m + r + 6, m + r + 6, None, col[:3] + (90,), width + 10)
    c.ell(m - r, m - r, m + r, m + r, None, col[:3] + (255,), width)
    return c.done()

@lru_cache(None)
def hexring(R):
    W, H = int(R * 2), int(R * 2.3); c = C(W, H); p = hexpts(W / 2, H / 2, R)
    c.line(p + p[:2], (255, 236, 120, 110), 20); c.line(p + p[:2], (255, 236, 120, 255), 8); return c.done()

@lru_cache(None)
def harbor(kind, s=74):
    c = C(s, s); c.ell(2, 2, s - 2, s - 2, CREAM, (110, 72, 40), 5)
    if kind == "any": c.text(s / 2, s / 2, "3:1", s * .38, INK)
    else:
        c.paste(icon(kind, int(s * .52)), s / 2, s * .37); c.text(s / 2, s * .74, "2:1", s * .28, INK)
    return c.done()
