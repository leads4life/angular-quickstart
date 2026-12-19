# Character rig + cartoon FX. Units: canvas coords (1344x756). Characters use a big-head cartoon proportion with jointed limbs.
import math
from anim_lib import *

def chain(c, pts, w, col, ol=OL):
    for p, q in zip(pts, pts[1:]): c.line([p, q], ol, w + 7)
    for p in pts: c.ell(p[0] - w / 2 - 3.5, p[1] - w / 2 - 3.5, p[0] + w / 2 + 3.5, p[1] + w / 2 + 3.5, ol, ol=None)
    for p, q in zip(pts, pts[1:]): c.line([p, q], col, w)
    for p in pts: c.ell(p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2, col, ol=None)

def ik(sh, tg, l1, l2, bend):
    dx, dy = tg[0] - sh[0], tg[1] - sh[1]; d = math.hypot(dx, dy); d = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, d)); a = math.atan2(dy, dx)
    A = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); ang = a + bend * A
    return (sh[0] + l1 * math.cos(ang), sh[1] + l1 * math.sin(ang)), (sh[0] + d * math.cos(a), sh[1] + d * math.sin(a))

SK = (244, 206, 170); SKD = (222, 176, 140); WHITE = (252, 252, 250)
def E(c, a, b, fill, w=3, ol=True):
    x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1]))
    if ol: c.ell(x0, y0, x1, y1, fill, w=w)
    else: c.ell(x0, y0, x1, y1, fill, ol=None)

def dark(col, f=.78): return tuple(int(v * f) for v in col)

def person(c, x, y, h, t, who='p', mood='worried', look=(0, 0), arms=None, lean=0.0, flip=False, slicker=False, lamp=False,
           walk=None, sit=False, talk=0.0, sweat=False, shirt=(78, 112, 168), sway=1.0, head_dip=0.0, eyes_closed=False):
    d = -1 if flip else 1; ray = who == 'ray'
    top = YEL if slicker else ((196, 58, 52) if ray else shirt); pants = (74, 80, 98) if ray else (62, 72, 100)
    hip = (x, y) if sit else (x, y - .30 * h)
    br = .009 * h * math.sin(2 * math.pi * t / 3.2); cl, sl = math.cos(lean), math.sin(lean)
    def P(ux, uy):
        rx = ux * cl - uy * sl; ry = ux * sl + uy * cl
        return (hip[0] + d * rx * h, hip[1] + ry * h + (br if uy < -.1 else 0))
    # legs
    if sit:
        chain(c, [(hip[0] - d * .02 * h, hip[1] - .02 * h), (hip[0] + d * .22 * h, hip[1] - .01 * h), (hip[0] + d * .27 * h, hip[1] + .17 * h)], .10 * h, pants)
        c.ell(hip[0] + d * .27 * h - .05 * h, hip[1] + .15 * h, hip[0] + d * .27 * h + .09 * h, hip[1] + .21 * h, (42, 38, 48))
    else:
        for s in (-1, 1):
            ph = (walk or 0.0) + (0 if s < 0 else math.pi); sw_ = math.sin(ph) if walk is not None else 0
            fx = x + s * .07 * h + d * sw_ * .08 * h; fy = y - (max(0, math.cos(ph)) * .05 * h if walk is not None else 0)
            chain(c, [(x + s * .05 * h, hip[1]), (fx, fy - .02 * h)], .10 * h, pants)
            c.ell(fx - .06 * h, fy - .04 * h, fx + .08 * h, fy + .03 * h, (42, 38, 48))
    # torso (cel shaded)
    torso = [P(-.14, -.01), P(-.16, -.19), P(-.11, -.29), P(.11, -.29), P(.16, -.19), P(.14, -.01)]
    c.poly(torso, top, w=4)
    c.poly([P(.05, -.01), P(.07, -.28), P(.11, -.29), P(.16, -.19), P(.14, -.01)], dark(top), ol=None)
    if ray:
        for k in range(3): c.line([P(-.15, -.07 - .07 * k), P(.15, -.07 - .07 * k)], dark(top, .6), 3)
        for k in range(-2, 3): c.line([P(.05 * k, -.29), P(.05 * k, -.01)], dark(top, .6), 3)
    if slicker: c.line([P(0, -.29), P(0, -.02)], (200, 150, 20), 3)
    # arms (2-bone IK)
    idle = ((-.21, -.04 + .01 * math.sin(t * 1.9)), (.21, -.04 + .01 * math.sin(t * 1.9 + 1)))
    for side, tgt in zip((-1, 1), arms or idle):
        sh = P(side * .14, -.26); el, hd = ik(sh, P(*tgt), .17 * h, .17 * h, (1 if side < 0 else -1) * d)
        chain(c, [sh, el, hd], .075 * h, top); c.ell(hd[0] - .045 * h, hd[1] - .045 * h, hd[0] + .045 * h, hd[1] + .045 * h, SK, w=3)
    # head
    hc = P(0, -.44 + head_dip); hr = .155 * h
    def Hh(ux, uy): return (hc[0] + d * ux * hr, hc[1] + uy * hr)
    for s in (-1, 1): E(c, Hh(s * 1.0 - .18, -.15), Hh(s * 1.0 + .18, .35), SK)
    c.ell(hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr, SK, w=4)
    c.poly([Hh(.55, -.8), Hh(.95, -.2), Hh(.9, .5), Hh(.6, .85), Hh(.75, .1)], SKD, ol=None)
    sw = sway * math.sin(t * 3.1)
    if ray:
        c.poly([Hh(-.98, .0), Hh(-.88, .95), Hh(0, 1.55), Hh(.88, .95), Hh(.98, .0), Hh(.55, .55), Hh(0, .5), Hh(-.55, .55)], WHITE, w=3)
        E(c, Hh(-1.45, -.72), Hh(1.45, -.25), (214, 190, 120)); c.poly([Hh(-.92, -.5), Hh(-.8, -1.35), Hh(.8, -1.35), Hh(.92, -.5)], (222, 198, 128), w=3)
        c.line([Hh(-.9, -.55), Hh(.9, -.55)], (150, 120, 60), 4)
    else:
        c.poly([Hh(-1.02, .0), Hh(-.98, -.85), Hh(-.35, -1.28 + .08 * sw), Hh(.15, -1.08), Hh(.7, -1.3 + .1 * sw), Hh(1.0, -.6), Hh(1.03, .0), Hh(.65, -.55), Hh(-.1, -.62), Hh(-.6, -.5)], (96, 64, 42), w=3)
        c.poly([Hh(.3, -1.1), Hh(.62, -1.3 + .1 * sw), Hh(.98, -.6), Hh(.8, -.6)], (120, 84, 56), ol=None)
    if lamp:
        E(c, Hh(-.28, -1.0), Hh(.28, -.68), (255, 246, 190)); glow_fast(c, *Hh(0, -.84), 40, (255, 240, 170), 120)
    # eyes
    blink = eyes_closed or (t % 3.7) < .13
    for s in (-1, 1):
        ex, ey = Hh(s * .42, -.08)
        if blink or mood == 'asleep':
            c.line([(ex - .24 * hr, ey), (ex + .24 * hr, ey + .03 * hr)], OL, 4)
        else:
            big = 1.18 if mood in ('shock', 'worried') else 1.0
            c.ell(ex - .27 * hr * big, ey - .36 * hr * big, ex + .27 * hr * big, ey + .36 * hr * big, WHITE, w=3)
            px, py = ex + d * look[0] * .09 * hr, ey + look[1] * .1 * hr
            c.ell(px - .13 * hr, py - .17 * hr, px + .13 * hr, py + .17 * hr, (36, 30, 34), ol=None); c.ell(px - .06 * hr, py - .13 * hr, px + .0 * hr, py - .05 * hr, WHITE, ol=None)
            if mood == 'tired': c.poly([(ex - .3 * hr, ey - .42 * hr), (ex + .3 * hr, ey - .42 * hr), (ex + .3 * hr, ey - .02 * hr), (ex - .3 * hr, ey - .02 * hr)], SK, ol=None); c.line([(ex - .3 * hr, ey - .02 * hr), (ex + .3 * hr, ey - .02 * hr)], OL, 4)
        by = ey - .55 * hr; tilt = {'worried': (-.28, .12), 'shock': (-.22, -.12), 'tired': (.0, .06), 'calm': (.0, .0), 'smile': (-.05, -.1), 'strain': (.3, .1), 'asleep': (.0, .05), 'relief': (.05, -.05)}.get(mood, (0, 0))
        inner, outer = tilt  # inner end height offset, outer end height offset (in head radii, negative=up)
        ix = ex - s * .3 * hr * -1  # inner end is toward the nose (x center)
        ox = ex + s * .3 * hr * -1
        # s=-1 is left eye: inner end is its right side
        a_in = (ex + (.3 if s < 0 else -.3) * hr, by + inner * hr); a_out = (ex + (-.3 if s < 0 else .3) * hr, by + outer * hr)
        c.line([a_out, a_in], OL, 5)
    mx, my = Hh(0, .58); op = clamp(talk, 0, 1)
    if mood == 'shock': c.ell(mx - .2 * hr, my - .12 * hr, mx + .2 * hr, my + .38 * hr, (96, 28, 40), w=3)
    elif op > .05: c.ell(mx - .24 * hr, my - .05 * hr, mx + .24 * hr, my + (.1 + .3 * op) * hr, (96, 28, 40), w=3)
    elif mood in ('smile', 'relief'): c.line([(mx - .3 * hr, my - .04 * hr), (mx, my + .12 * hr), (mx + .3 * hr, my - .04 * hr)], OL, 4)
    elif mood == 'worried': c.line([(mx - .26 * hr, my + .08 * hr), (mx - .08 * hr, my), (mx + .08 * hr, my + .08 * hr), (mx + .26 * hr, my)], OL, 4)
    elif mood == 'strain': c.rect(mx - .3 * hr, my - .06 * hr, mx + .3 * hr, my + .14 * hr, WHITE, w=3)
    else: c.line([(mx - .22 * hr, my + .04 * hr), (mx + .22 * hr, my + .04 * hr)], OL, 4)
    if sweat:
        u = (t * .8) % 1.0; sx_, sy_ = Hh(1.0, -.65 + 1.0 * u); c.poly([(sx_, sy_ - .2 * hr), (sx_ + .12 * hr, sy_ + .05 * hr), (sx_ - .12 * hr, sy_ + .05 * hr)], (170, 215, 245, int(255 * (1 - u))), ol=None)
    return dict(head=hc, hip=hip, hr=hr)

def shake(c, amt, t, seed=0):
    if amt <= 0: return c
    from PIL import ImageChops
    k = D.K; dx = int(amt * k * math.sin(t * 61 + seed)); dy = int(amt * k * math.cos(t * 53 + seed))
    c.im = ImageChops.offset(c.im, dx, dy); return c

def splashes(c, t, y0, y1, n=40, seed=2, col=(230, 240, 250), a=170):
    r = random.Random(seed); k = D.K
    for i in range(n):
        x = r.uniform(0, W); y = r.uniform(y0, y1); ph = (t * 2.2 + r.uniform(0, 1)) % 1.0; rr = 3 + 16 * ph
        c.d.ellipse([(x - rr) * k, (y - rr * .35) * k, (x + rr) * k, (y + rr * .35) * k], outline=col + (int(a * (1 - ph)),), width=max(1, int(2 * k)))

def reflect(c, lx, ly, y0, y1, t, col=(255, 210, 120), a=120, w=70):
    for i in range(10):
        yy = y0 + (y1 - y0) * i / 10.0; ww = w * (1 - i / 14.0) * (.8 + .3 * math.sin(t * 2.2 + i)); xo = 14 * math.sin(t * 1.4 + i * .9)
        c.line([(lx - ww / 2 + xo, yy), (lx + ww / 2 + xo, yy)], col + (int(a * (1 - i / 12.0)),), 5)
