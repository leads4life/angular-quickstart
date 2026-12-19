# Draws the two extra Level 6 placeholders: S59 (Ray's lantern) and S60 (voltmeter + logbook). Run with system python3 -I.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw_lib import *
from PIL import Image
VB = '/tmp/claude-0/s/650815323670/scratchpad/vb'

def s59():   # storm night, Ray holds a lantern on the dock
    c = C((10, 18, 32)); c.grad(0, 0, W, 470, (16, 28, 48), (36, 56, 78))
    water(c, 470, H, (30, 52, 74), (16, 30, 46), n=30, wave=(160, 190, 215))
    boat(c, 340, 520, 1.15, heel=4, hull=(226, 228, 228), fenders=True)
    dock(c, 540, dark=True)
    post(c, 120, 440, 720); post(c, 1230, 440, 720)
    x, y, h = 900, 660, 330
    c.glow(867, 456, 230, (255, 200, 90), 120)
    c.beam([(867, 440), (560, 700), (1180, 700)], col=(255, 215, 120), a=40, blur=30)
    figure(c, x, y, h, 'ray', pose='stand', arms=[(-.22, .02), (-.02, .20)], mood='calm')
    c.line([(867, 405), (867, 432)], (60, 50, 40), 4)                       # handle
    c.rect(849, 432, 885, 480, (255, 214, 100), r=6, w=3); c.rect(857, 440, 877, 472, (255, 246, 190), ol=None)
    c.rain(n=620, col=(190, 210, 235), a=120, seed=7, ln=70, slant=24)
    c.vignette(130); return c

def s60():   # voltmeter dips then recovers; logbook beside it (readable numbers -> static frame in the video)
    c = C((52, 36, 24)); c.grad(0, 0, W, H, (74, 50, 32), (40, 28, 20))
    c.glow(520, 380, 420, (255, 190, 90), 70)
    cx, cy, R = 470, 390, 250
    c.ell(cx - R - 18, cy - R - 18, cx + R + 18, cy + R + 18, (58, 58, 64), w=5)
    c.ell(cx - R, cy - R, cx + R, cy + R, (238, 234, 218), w=4)
    for i in range(0, 11):
        a = math.radians(200 - i * 22); ca, sa = math.cos(a), math.sin(a)
        c.line([(cx + .80 * R * ca, cy - .80 * R * sa), (cx + .94 * R * ca, cy - .94 * R * sa)], OL, 5 if i % 2 == 0 else 3)
        if i % 2 == 0: c.text(cx + .64 * R * ca, cy - .64 * R * sa, str(11 + i // 2), 30, OL, 'mm')
    pts = [(cx + .72 * R * math.cos(math.radians(200 - t * 2.2)), cy - .72 * R * math.sin(math.radians(200 - t * 2.2))) for t in range(0, 30)]
    c.line(pts, (205, 60, 50), 12)                                           # low-voltage zone
    a = math.radians(200 - 2.4 * 22)                                         # needle at ~12.2 V
    c.line([(cx, cy), (cx + .80 * R * math.cos(a), cy - .80 * R * math.sin(a))], (200, 40, 40), 9)
    c.ell(cx - 16, cy - 16, cx + 16, cy + 16, (60, 60, 66)); c.text(cx, cy + 120, "VOLTS", 30, OL, 'mm')
    c.poly([(880, 250), (1230, 235), (1250, 600), (895, 620)], (246, 238, 214))   # logbook page
    for i in range(7): c.line([(910, 310 + i * 44), (1225, 298 + i * 44)], (150, 160, 190), 3)
    c.text(1060, 276, "LOG", 30, (90, 70, 60), 'mm')
    c.line([(930, 560), (1180, 540)], (30, 40, 90), 6); c.line([(1020, 640), (1200, 668)], (30, 30, 36), 10)   # pen
    c.vignette(100); return c

for n, f in ((59, s59), (60, s60)):
    c = f(); c.save(f'{VB}/frames/S{n}.png'); im = Image.open(f'{VB}/frames/S{n}.png').convert('RGB')
    im.save(f'{VB}/stills/S{n}.png'); im.resize((2688, 1512), Image.LANCZOS).save(f'{VB}/big/S{n}.png'); print('drew', n)
