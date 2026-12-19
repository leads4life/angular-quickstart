# Level 6 animated scenes, v2: toon rig, faces, comedy beats. Each f(t, dur) -> canvas.
import math
from anim_lib import *
from toon import *

def hp(res, h, tgt, lean=0.0, flip=False):
    d = -1 if flip else 1; cl, sl = math.cos(lean), math.sin(lean); ux, uy = tgt
    return (res['hip'][0] + d * (ux * cl - uy * sl) * h, res['hip'][1] + (ux * sl + uy * cl) * h)

def night_sky(c, hz=430): c.grad(0, 0, W, hz, (6, 16, 32), (0, 48, 73))

def f39(t, dur):
    c = C(); night_sky(c)
    for i in range(40):                                             # stars, twinkling
        x = (i * 211) % W; y = (i * 97) % 330; a = 120 + 100 * sinp(t, 1.5 + (i % 5) * .3, i); c.ell(x, y, x + 3, y + 3, (255, 255, 235, int(a)), ol=None)
    water_anim(c, 430, H, (0, 40, 62), (4, 18, 34), t, wave=(120, 170, 200), seed=3)
    for x in (140, 1180): glow_fast(c, x, 120, 140, AMBER, 60)
    bx = 830 + 4 * sinp(t, 3.4)
    boat(c, bx, 500 + 3 * sinp(t, 3.0), .85, heel=1.6 * sinp(t, 3.4), fenders=True)
    dock(c, 610, dark=True); post(c, 90, 520, 640); post(c, 1230, 520, 640); glow_fast(c, 107, 505, 80, AMBER, 120 + 15 * sinp(t, .9))
    # radar screen with a red storm cell that grows
    c.rect(180, 520, 380, 700, (30, 30, 38), r=14, w=3); c.rect(190, 532, 370, 688, (8, 18, 20), ol=None, r=8)
    k = D.K; cx, cy = 280, 612
    for r_ in (20, 40, 62): c.d.ellipse([(cx - r_) * k, (cy - r_) * k, (cx + r_) * k, (cy + r_) * k], outline=(120, 220, 120, 190), width=2 * k)
    ang = t * 2.6; c.line([(cx, cy), (cx + 62 * math.cos(ang), cy + 62 * math.sin(ang))], (150, 255, 150, 230), 3)
    g = .5 + .5 * clamp(t / dur)
    for ox, oy, rr in ((24, -16, 22), (34, -4, 15), (14, -26, 12)): c.ell(cx + ox - rr * g, cy + oy - rr * g, cx + ox + rr * g, cy + oy + rr * g, (230, 60, 50, 190), ol=None)
    glow_fast(c, cx + 24, cy - 12, 40 * g, RED, 110 + 60 * sinp(t, .8))
    # Danny hauling lines: alternating pull, leaning back
    pull = sinp(t, 1.4); h = 400
    res = person(c, 470 + 10 * pull, 650, h, t, who='p', mood='strain' if pull > .3 else 'worried', slicker=True, lamp=True, lean=-.10 + .04 * pull,
                 look=(1, 0), sweat=True, talk=0, arms=((.30 + .06 * pull, -.14 + .05 * pull), (.22 - .06 * pull, -.20 - .05 * pull)))
    rope_hand = hp(res, h, (.30 + .06 * pull, -.14 + .05 * pull), -.10 + .04 * pull)
    c.line([rope_hand, (640, 590), (bx - 90, 540)], (214, 202, 170), 5)
    beam_fast(c, [(res['head'][0] + 20, res['head'][1] - 55), (820 + 10 * sinp(t, 2.5), 400), (840, 560)], a=60 + 12 * sinp(t, 1.7))
    rain_anim(c, t, 240, a=70, seed=4, speed=900); vignette_fast(c, 100); return c

def bolt(c, x, y):
    pts = [(x, y), (x + 30, y + 90), (x - 10, y + 100), (x + 40, y + 220), (x - 25, y + 190), (x - 5, y + 270)]
    c.line(pts, (255, 255, 255), 14); c.line(pts, (255, 244, 170), 6)

def f40(t, dur):
    fl = [2.0, 2.3, 6.4, 11.0, 11.25]
    lit = any(0 <= t - x < .22 for x in fl)
    sky0, sky1 = ((40, 52, 66), (86, 100, 116)) if not lit else ((170, 186, 210), (220, 228, 240))
    c = C(); c.grad(0, 0, W, 360, sky0, sky1); glow_fast(c, 900, 120, 260, (230, 235, 245), 60)
    for i in range(5):                                                # drifting storm clouds
        x = (i * 330 + t * 40) % (W + 400) - 200; c.ell(x, 40 + (i % 3) * 50, x + 360, 140 + (i % 3) * 50, (36, 44, 58, 150 if not lit else 60), ol=None)
    water_anim(c, 360, H, (50, 76, 96), (22, 40, 58), t, n=70, wave=(235, 240, 245), drift=90, amp=7)
    wavy(c, 440, t, 18, 340, 2.8, (66, 100, 124, 200), ph=.5); wavy(c, 480, t, 16, 260, -3.6, (52, 82, 108, 200), ph=1.2)
    heel = -13 + 6 * sinp(t, 1.9); boat(c, 700, 540 + 12 * sinp(t, 1.9), .95, heel=heel)
    for i in range(9):                                                # foam caps riding the front waves
        x = (i * 160 + t * 120) % (W + 100) - 50; y = 480 + 16 * sinp(t, 2.8, x * .02); c.ell(x, y, x + 60, y + 14, (245, 248, 252, 210), ol=None)
    wavy(c, 540, t, 22, 300, 3.4, (40, 66, 90, 215), ph=2.2, ol=(170, 200, 225))   # big wave in front of the boat
    for i in range(16):                                               # spray from the thru-hull
        u = ((t * 1.3 + i / 16.0) % 1.0); x = 1000 + 190 * u; y = 470 - 90 * math.sin(math.pi * u) * (1 + .3 * sinp(t, 1.1, i))
        c.ell(x, y, x + 11, y + 11, (240, 245, 250, 220), ol=None)
    splashes(c, t, 560, 740, 36)
    post(c, 80, 330, 700, 46); post(c, 1230, 330, 700, 46)
    rain_anim(c, t, 900, a=170, seed=5, ln=90, slant=30, w=3, speed=1500)
    for x in fl:
        if 0 <= t - x < .22: bolt(c, 540 + 90 * (x % 3 - 1), 30); c.tint((235, 242, 255), int(110 * (1 - (t - x) / .22)))
    shake(c, 3 + (9 if lit else 0), t); c.tint((220, 230, 255), 18); vignette_fast(c, 90); return c

def f41(t, dur):
    c = C((40, 12, 14)); c.grad(0, 0, W, H, (62, 16, 18), (20, 6, 10))
    c.rect(80, 60, 1264, 700, (24, 10, 12), w=6, r=30); c.grad(100, 380, 1244, 690, (40, 36, 60), (14, 14, 28))
    stuck = t > dur * .38; wob = 0 if stuck else 5 * math.sin(t * 18) * (1 - t / (dur * .38))
    wavy(c, 395 - (6 * t / dur), t, 8, 400, 2.4, (36, 50, 74, 235), ol=(120, 150, 190), bottom=690, x0=100, x1=1244)
    bx = 590 + wob; c.rect(bx - 110, 300, bx + 110, 560, (170, 175, 185), r=28, w=4); c.rect(bx - 70, 250, bx + 70, 310, RED, r=14, w=4)
    # pump's face: eyes squeeze while working, X_X when stalled
    for s in (-1, 1):
        ex = bx + s * 42; ey = 395
        if not stuck:
            c.line([(ex - 20 * -s * 0 - 18, ey - 14 * s * -1 * 0 - 14), (ex + 18, ey)] if s < 0 else [(ex + 18, ey - 14), (ex - 18, ey)], OL, 7)
            c.line([(ex - 18, ey + 14), (ex + 18, ey)] if s < 0 else [(ex + 18, ey + 14), (ex - 18, ey)], OL, 7)
        else:
            c.line([(ex - 16, ey - 16), (ex + 16, ey + 16)], OL, 7); c.line([(ex - 16, ey + 16), (ex + 16, ey - 16)], OL, 7)
    if not stuck:
        c.rect(bx - 40, 452, bx + 40, 482, WHITE, w=4); [c.line([(bx - 40 + i * 20, 452), (bx - 40 + i * 20, 482)], OL, 3) for i in (1, 2, 3)]
        u = (t * 1.1) % 1.0; sx, sy = bx + 118, 330 + 80 * u; c.poly([(sx, sy - 22), (sx + 10, sy), (sx - 10, sy)], (170, 215, 245, int(255 * (1 - u))), ol=None)
    else:
        c.ell(bx - 36, 450, bx + 36, 500, (210, 70, 90), w=4); c.line([(bx, 452), (bx, 492)], (150, 40, 60), 3)      # tongue out
        for i in range(3):
            u = (t * .6 + i * .33) % 1.0; sx = bx + 30 + i * 22 + 10 * sinp(t, 1.5, i); sy = 240 - 90 * u; c.ell(sx - 18 * u - 10, sy - 18 * u - 10, sx + 18 * u + 10, sy + 18 * u + 10, (120, 120, 126, int(170 * (1 - u))), ol=None)
    a = .91 + (0 if stuck else .28 * math.sin(t * 11) * (1 - t / (dur * .38)))
    tip = (900 + 150 * math.cos(a), 500 - 150 * math.sin(a))
    c.line([(700, 400), (860, 380), (940, 300)], OL, 7); c.line([(700, 440), (880, 470), (960, 520)], (200, 170, 40), 7)
    c.line([(900, 500), tip], (230, 230, 235), 18); c.rect(tip[0] - 40, tip[1] - 30, tip[0] + 40, tip[1] + 30, (232, 232, 238), r=10, w=4)
    c.ell(tip[0] - 14, tip[1] - 10, tip[0] - 4, tip[1] + 2, (200, 60, 60), ol=None)
    c.line([(tip[0], tip[1] + 20), (tip[0] + 40, tip[1] + 50), (tip[0] - 10, tip[1] + 70), (tip[0] + 50, tip[1] + 100), (tip[0], tip[1] + 120)], (190, 150, 85), 6)
    glow_fast(c, 900, 360, 180, (255, 60, 60), (50 if not stuck else 40 + 40 * (1 if int(t * 2) % 2 == 0 else 0)))
    for i in range(7):
        u = (t * .22 + i * .14) % 1.0; x = 200 + i * 150 + 12 * sinp(t, 1.5, i); y = 680 - 280 * u; c.ell(x, y, x + 14, y + 14, (150, 175, 210, 150), ol=None)
    if int(t * 2) % 2 == 0 or not stuck:
        c.text(120, 90, "BILGE", 26, (255, 120, 110)); c.text(120, 124, "pump stalled" if stuck else "pump working", 22, (255, 150, 140))
    if not stuck: shake(c, 2, t)
    vignette_fast(c, 130); return c

def f42(t, dur):
    c = C(); c.grad(0, 0, W, 440, (120, 78, 40), (86, 54, 28))
    for x in range(0, W, 120): c.line([(x, 0), (x, 440)], WOODD + (200,), 3)
    c.rect(60, 120, 420, 360, (150, 100, 55), r=6, w=4); c.rect(80, 140, 400, 340, (125, 82, 44), r=4, w=3); c.rect(560, 80, 640, 470, (170, 175, 182), w=4)
    c.poly([(700, 470), (1344, 470), (1344, 756), (640, 756)], (60, 40, 22)); c.poly([(0, 470), (700, 470), (640, 756), (0, 756)], (70, 46, 26))
    c.rect(150, 180, 330, 300, (60, 60, 70), w=3); c.text(170, 200, "locker", 24, (210, 210, 220))
    lvl = lerp(570, 470, clamp(t / (dur * .9)))
    mood = 'shock' if t < dur * .45 else 'tired'
    tx = (700 + 25 * sinp(t, 2.2)); look = (-1, 0 if t < dur * .3 else .6)
    shiv = 2.5 * math.sin(t * 38) if t > dur * .45 else 0
    h = 430
    res = person(c, 1010 + shiv, 780, h, t, who='p', mood=mood, look=look, flip=True, lamp=True, arms=((.22, -.10 + .02 * sinp(t, 1.3)), (.28, -.16)), head_dip=.01 * sinp(t, 2.2),
                 talk=.35 + .35 * sinp(t, .9) if mood == 'shock' else 0)
    beam_fast(c, [(res['head'][0] - 40, res['head'][1] - 70), (680 + 25 * sinp(t, 2.2), 380), (740 + 25 * sinp(t, 2.2, 1), 560)], a=70)
    for ox, oy, col, nm in ((330, 600, (200, 60, 50), 'sneaker'), (500, 620, (240, 236, 220), 'binder'), (780, 650, (90, 60, 40), 'mug')):
        yy = oy - (570 - lvl) * .8 + 6 * sinp(t, 1.6, ox); xx = ox + 18 * sinp(t, 4.0, ox); rot = 6 * sinp(t, 2.0, ox)
        c.poly([(xx, yy + rot), (xx + 90, yy - 8 - rot), (xx + 105, yy + 28), (xx + 5, yy + 40)], col)
    dx = 190 + 40 * sinp(t, 5.0); dy = lvl - 4 + 5 * sinp(t, 1.3)                      # rubber duck, bobbing by like it owns the place
    c.ell(dx, dy - 26, dx + 64, dy + 20, (250, 215, 40), w=3); c.ell(dx + 36, dy - 50, dx + 72, dy - 14, (250, 215, 40), w=3); c.poly([(dx + 70, dy - 36), (dx + 94, dy - 30), (dx + 70, dy - 24)], (240, 130, 30)); c.ell(dx + 54, dy - 40, dx + 60, dy - 34, OL, ol=None)
    wavy(c, lvl, t, 7, 260, 2.6, (28, 54, 80, 215), ol=(110, 160, 200))
    for i in range(10): c.line([(60 + i * 130 + 30 * sinp(t, 3, i), lvl + 40 + (i % 3) * 30), (120 + i * 130 + 30 * sinp(t, 3, i), lvl + 36 + (i % 3) * 30)], (140, 190, 230, 150), 3)
    for i in range(6):
        u = (t * .35 + i * .17) % 1.0; c.ell(1000 - 100 + i * 40 - 6, lvl - 4 - 50 * u, 1000 - 100 + i * 40 + 6, lvl + 8 - 50 * u, (200, 225, 245, int(180 * (1 - u))), ol=None)
    vignette_fast(c, 100); return c

def f43(t, dur):
    c = C((18, 20, 26)); c.grad(0, 0, W, H, (28, 30, 38), (12, 14, 20)); c.rect(120, 90, 1100, 610, (62, 66, 74), r=24, w=6)
    sp = dur * .55; fixed = t > sp
    for r_ in range(2):
        for i in range(6):
            x = 190 + i * 150; y = 160 + r_ * 210; c.rect(x, y, x + 100, y + 150, (40, 42, 48), r=10, w=4)
            red = ((i + r_) % 3 == 0) and not (fixed and (i, r_) == (3, 0))
            c.rect(x + 28, y + 28, x + 72, y + 120, RED if red else (230, 190, 60), r=6, w=3)
            if red: glow_fast(c, x + 50, y + 75, 50, (255, 50, 40), 60 + 30 * sinp(t, .6, i))
    j = 0 if fixed else 7 * math.sin(t * 46)
    hand(c, 270 + j, 590, 1.7, ang=-25, col=(255, 210, 50)); hand(c, 960 - j, 570, 1.7, ang=22, col=(255, 210, 50))
    if not fixed:
        for i in range(4):
            u = (t * 3 + i * .25) % 1.0; sx = 300 + 300 * i + 30 * math.sin(i + t * 9); c.poly([(sx, 560 - 60 * u), (sx + 10, 560 - 60 * u + 22), (sx - 4, 560 - 60 * u + 22), (sx + 6, 560 - 60 * u + 46)], (255, 240, 120, int(255 * (1 - u))), ol=None)
    if abs(t - sp) < .35:
        u = 1 - abs(t - sp) / .35; glow_fast(c, 560, 350, 150 * u + 30, (255, 230, 120), 150)
        pts = [(560 + (70 if i % 2 == 0 else 28) * u * math.cos(i * math.pi / 8), 350 + (70 if i % 2 == 0 else 28) * u * math.sin(i * math.pi / 8)) for i in range(16)]
        c.poly(pts, (255, 245, 150), ol=(255, 255, 255), w=3)
    beam_fast(c, [(560, 10), (300, 600), (840, 600)], a=36 + 8 * sinp(t, 1.4), blur=40)
    mood = 'worried' if not fixed else 'relief'
    person(c, 1220, 790, 330, t, who='p', mood=mood, look=(-1, -.4) if not fixed else (0, 0), flip=True, sweat=not fixed, lean=.05, talk=0,
           arms=((.20, -.06), (.22, -.08)))
    vignette_fast(c, 150); return c

def f59(t, dur):
    c = C((10, 18, 32)); c.grad(0, 0, W, 470, (16, 28, 48), (36, 56, 78))
    water_anim(c, 470, H, (30, 52, 74), (16, 30, 46), t, n=30, wave=(160, 190, 215), drift=60, amp=6)
    boat(c, 340, 520 + 4 * sinp(t, 2.4), 1.15, heel=4 + 3 * sinp(t, 2.4), hull=(226, 228, 228), fenders=True)
    dock(c, 540, dark=True); post(c, 120, 440, 720); post(c, 1230, 440, 720)
    stop = dur * .45
    rx = lerp(1180, 860, clamp(t / stop)); walking = t < stop
    check = clamp((t - stop - .3) / .8) * (1 - clamp((t - dur * .85) / .6))          # leans over to check a fender, then straightens
    swing = sinp(t, 1.7)
    h = 400
    arms = ((.12, .02), (.30 + .03 * swing, -.12 + .12 * check))                       # lantern arm is the character's left (flip) -> index 1 holds it
    res = person(c, rx, 700 + (0), h, t, who='ray', mood='calm', flip=True, walk=(t * 6.0 if walking else None), lean=-.10 * check, head_dip=.05 * check,
                 look=(1, .4 * check), arms=arms, talk=0, sway=0)
    hand_ = hp(res, h, arms[1], -.10 * check, True)
    lx, ly = hand_[0] - 3 * swing, hand_[1] + 38
    glow_fast(c, lx, ly, 230, (255, 200, 90), 105 + 25 * sinp(t, .31, 2))
    beam_fast(c, [(lx, ly - 30), (560, 700), (1180, 700)], col=(255, 215, 120), a=34, blur=30)
    c.line([(hand_[0], hand_[1]), (lx, ly - 24)], (60, 50, 40), 4); c.rect(lx - 18, ly - 24, lx + 18, ly + 24, (255, 214, 100), r=6, w=3); c.rect(lx - 10, ly - 16, lx + 10, ly + 16, (255, 246, 190), ol=None)
    rain_anim(c, t, 620, col=(190, 210, 235), a=120, seed=7, ln=70, slant=24, speed=1200); vignette_fast(c, 130); return c

def f60(t, dur):
    c = C((52, 36, 24)); c.grad(0, 0, W, H, (74, 50, 32), (40, 28, 20)); glow_fast(c, 520, 380, 420, (255, 190, 90), 70)
    cx, cy, R = 470, 390, 250
    c.ell(cx - R - 18, cy - R - 18, cx + R + 18, cy + R + 18, (58, 58, 64), w=5); c.ell(cx - R, cy - R, cx + R, cy + R, (238, 234, 218), w=4)
    for i in range(0, 11):
        a = math.radians(200 - i * 22); ca, sa = math.cos(a), math.sin(a)
        c.line([(cx + .80 * R * ca, cy - .80 * R * sa), (cx + .94 * R * ca, cy - .94 * R * sa)], OL, 5 if i % 2 == 0 else 3)
        if i % 2 == 0: c.text(cx + .64 * R * ca, cy - .64 * R * sa, str(11 + i // 2), 30, OL, 'mm')
    c.line([(cx + .72 * R * math.cos(math.radians(200 - q * 2.2)), cy - .72 * R * math.sin(math.radians(200 - q * 2.2))) for q in range(0, 30)], (205, 60, 50), 12)
    v = 12.9 if t < .6 else (lerp(12.9, 11.5, (t - .6) / 1.6) if t < 2.2 else lerp(11.5, 12.2, clamp((t - 2.2) / 2.8)))
    v += .03 * math.sin(t * 40) * math.exp(-t / 3)
    a = math.radians(200 - (v - 11) * 44)
    c.line([(cx, cy), (cx + .80 * R * math.cos(a), cy - .80 * R * math.sin(a))], (200, 40, 40), 9)
    c.ell(cx - 16, cy - 16, cx + 16, cy + 16, (60, 60, 66)); c.text(cx, cy + 120, "VOLTS", 30, OL, 'mm')
    c.poly([(880, 250), (1230, 235), (1250, 600), (895, 620)], (246, 238, 214)); c.text(1060, 276, "LOG", 30, (90, 70, 60), 'mm')
    for i in range(7): c.line([(910, 310 + i * 44), (1225, 298 + i * 44)], (150, 160, 190), 3)
    ex = 930 + 250 * clamp((t - 3.0) / (dur - 4.0)); c.line([(930, 560), (ex, 560 - 20 * (ex - 930) / 250)], (30, 40, 90), 6)
    px, py = ex, 560 - 20 * (ex - 930) / 250; c.line([(px, py), (px + 70, py + 90)], (30, 30, 36), 10)
    nod = .5 + .5 * sinp(t, 3.4)                                          # tired Danny dozing in the corner, nodding off then jerking awake
    person(c, 1110, 716, 210, t, who='p', mood='asleep', sit=True, head_dip=.03 + .05 * nod, eyes_closed=True, arms=((.0, -.03), (.05, -.05)))
    for i in range(3):
        u = (t * .4 + i * .33) % 1.0; c.text(1170 + 28 * i + 12 * u, 640 - 90 * u, "z", int(26 + 14 * i), (230, 230, 245, int(255 * (1 - u))), 'mm')
    vignette_fast(c, 100); return c

def f44(t, dur):
    u = t / dur; c = C(); c.grad(0, 0, W, 420, lerp3((150, 156, 170), (196, 196, 196), u), lerp3((196, 190, 190), (236, 214, 190), u))
    glow_fast(c, 1010, 430 - 40 * u, 200, (255, 214, 150), 30 + 90 * u)
    water_anim(c, 420, H, (140, 152, 160), (96, 108, 118), t, n=24, wave=(220, 226, 232), drift=12, amp=2)
    boat(c, 700, 560 + 2 * sinp(t, 4.0), 1.05, heel=.8 * sinp(t, 4.0), hull=(240, 240, 236))
    c.line([(820, 500), (940, 580), (1080, 640)], (210, 200, 170), 4); c.line([(480, 520), (300, 600), (180, 650)], (210, 200, 170), 4)
    post(c, 1080, 430, 700); post(c, 130, 430, 700)
    yawn = clamp(math.sin(math.pi * clamp((t - dur * .35) / (dur * .3))))               # big stretch + yawn in the middle
    arms = ((-.06 - .04 * yawn, -.08 - .42 * yawn), (.06 + .04 * yawn, -.08 - .42 * yawn)) if yawn > .02 else ((.15, -.04), (.20, -.06))
    res = person(c, 690, 620, 280, t, who='p', mood='tired', sit=True, talk=yawn, eyes_closed=yawn > .3, arms=arms, head_dip=.01 * sinp(t, 3.5) + .02 * yawn, lean=-.04 * yawn)
    mx, my = 820, 520; c.rect(mx, my, mx + 36, my + 40, (235, 235, 240), r=6, w=3)                  # coffee mug with steam
    for i in range(3):
        v = (t * .5 + i * .33) % 1.0; c.line([(mx + 8 + 10 * i + 4 * math.sin(v * 9), my - 6 - 40 * v), (mx + 8 + 10 * i - 4 * math.sin(v * 9), my - 22 - 40 * v)], (235, 235, 240, int(200 * (1 - v))), 3)
    dy = (t * 38) % 40; c.ell(868, 598 + dy, 892, 612 + dy, (150, 190, 220, 170), ol=None); c.line([(842, 540), (872, 560), (880, 598)], (150, 190, 220), 4)
    for i in range(3):
        bx = (140 + t * 70 + i * 330) % (W + 200) - 100; by = 90 + 30 * i + 8 * sinp(t, 1.2, i); fl = 8 * math.sin(t * 9 + i)
        c.line([(bx - 16, by + fl), (bx, by), (bx + 16, by + fl)], (60, 60, 70), 3)
    vignette_fast(c, 60); return c

def f45(t, dur):
    c = C(); c.grad(0, 0, W, 400, (190, 196, 206), (232, 220, 210)); water_anim(c, 400, H, (130, 146, 156), (94, 108, 118), t, n=24, wave=(220, 226, 232), drift=10, amp=2)
    boat(c, 980, 540 + 2 * sinp(t, 4.2), .9)
    dock(c, 600); post(c, 90, 430, 700); post(c, 1260, 430, 700)
    stop = dur * .30; go = dur * .62
    if t < stop: rx = lerp(150, 560, t / stop)
    elif t < go: rx = 560
    else: rx = lerp(560, 760, clamp((t - go) / (dur - go)))
    walking = t < stop or t >= go
    nod = clamp(math.sin(math.pi * clamp((t - stop - .4) / max(.1, go - stop - .8))))
    h = 400
    res = person(c, rx, 700, h, t, who='ray', mood='calm' if nod < .2 else 'smile', walk=(t * 5.5 if walking else None), head_dip=.04 * nod, look=(1, 0),
                 arms=((.10, .02), (.26, -.12 - .06 * nod)), talk=.5 * nod, sway=0)
    c.rect(rx + 62, 640, rx + 112, 690, (120, 84, 50), r=6, w=3) if False else None
    mug = hp(res, h, (.26, -.12 - .06 * nod)); c.rect(mug[0] - 12, mug[1] - 36, mug[0] + 16, mug[1] - 4, (226, 226, 230), r=5, w=3)
    ds = 2 * sinp(t, 3.2)
    person(c, 980, 560, 230, t, who='p', mood='tired' if t < dur * .7 else 'smile', sit=True, look=(-1, 0), head_dip=.004 * ds + (.02 if t < dur * .5 else 0), arms=((.1, -.03), (.16, -.06)), flip=True)
    vignette_fast(c, 70); return c

FUNCS = {39: f39, 40: f40, 41: f41, 42: f42, 43: f43, 59: f59, 60: f60, 44: f44, 45: f45}
