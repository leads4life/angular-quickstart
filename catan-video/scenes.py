"""One function per scene. Each places actors and sound cues on the narration's sentence times."""
import math, random
from PIL import Image
from art import *
from board import Board

W, H, FPS = 1920, 1080, 30
PLAYERS = [("Red", RED), ("Blue", BLUE), ("White", WHITE), ("Orange", ORANGE)]

def back(p): c = 1.9; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def smooth(p): return p * p * (3 - 2 * p)

def paste(canvas, spr, x, y, scale=1.0, alpha=1.0):
    if scale <= .02 or alpha <= .01: return
    if abs(scale - 1) > .004: spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if alpha < .995:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.paste(spr, (int(round(x - spr.width / 2)), int(round(y - spr.height / 2))), spr)

class A:
    def __init__(s, spr, x, y, t0, t1=1e9, kind="pop", dur=.45, frm=None, z=0, pulse=0, scale=1.0):
        s.spr, s.x, s.y, s.t0, s.t1, s.kind, s.dur, s.frm, s.z, s.pulse, s.scale = spr, x, y, t0, t1, kind, dur, frm, z, pulse, scale
    def draw(s, cv, t):
        if t < s.t0 or t > s.t1 + .25: return
        p = min(1, (t - s.t0) / s.dur) if s.dur else 1
        a = 1 if t <= s.t1 else 1 - (t - s.t1) / .25
        x, y, sc = s.x, s.y, s.scale
        if s.kind == "pop": sc *= max(0, back(p)); a *= min(1, p * 3)
        elif s.kind == "fade": a *= p
        elif s.kind == "drop": y -= (1 - min(1, back(p))) * 160; a *= min(1, p * 3)
        elif s.kind == "rise": y += (1 - smooth(p)) * 60; a *= p
        elif s.kind == "fly":
            q = smooth(p); x = s.frm[0] + (x - s.frm[0]) * q; y = s.frm[1] + (y - s.frm[1]) * q - math.sin(math.pi * q) * 90; sc *= .5 + .5 * q
        if s.pulse and p >= 1: sc *= 1 + s.pulse * math.sin((t - s.t0) * 5)
        paste(cv, s.spr, x, y, sc, max(0, a))

class Fn:
    def __init__(s, f, z=0): s.f, s.z = f, z
    def draw(s, cv, t): s.f(cv, t)

class Scene:
    def __init__(s, info):
        s.lines, s.L, s.title, s.key = info["lines"], info["len"], info["title"], info["key"]
        s.actors, s.sfx = [], []
    def at(s, i, frac=0.0):
        _, a, b = s.lines[i]; return a + (b - a) * frac
    def add(s, spr, x, y, t0, sound=None, vol=1.0, **kw):
        a = A(spr, x, y, t0, **kw); s.actors.append(a)
        if sound: s.sfx.append((t0 + (a.dur * .8 if a.kind in ("drop", "fly") else 0), sound, vol))
        return a
    def fn(s, f, z=0): s.actors.append(Fn(f, z))
    def snd(s, t, name, vol=1.0): s.sfx.append((t, name, vol))
    def dice(s, x, y, a, b, t0, settle, t1=1e9, seed=1):
        def f(cv, t):
            if not (t0 <= t <= t1): return
            for k, (val, dx) in enumerate(((a, -95), (b, 95))):
                if t < settle:
                    r = random.Random(int(t * 12) * 7 + k + seed)
                    paste(cv, die(r.randint(1, 6)).rotate(r.uniform(-35, 35), Image.BICUBIC, expand=True), x + dx + r.uniform(-12, 12), y - abs(math.sin((t - t0) * 9 + k)) * 45)
                else:
                    p = min(1, (t - settle) / .3); paste(cv, die(val), x + dx, y, 1 + .25 * (1 - p))
        s.fn(f, 5)
        s.snd(t0, "dice"); 
        if settle - t0 > 1.6: s.snd(t0 + 1.2, "dice", .6)
        s.snd(max(t0, settle - .35), "dice", .8); s.snd(settle, "place")
    def confetti(s, t0, n=170):
        r = random.Random(3)
        cols = [RED, BLUE, ORANGE, GOLD, (80, 190, 100), (240, 240, 240)]
        bits = []
        for _ in range(n):
            c = C(22, 14); c.rr(1, 1, 21, 13, 3, r.choice(cols))
            bits.append((c.done().rotate(r.uniform(0, 180), Image.BICUBIC, expand=True), r.uniform(0, W), r.uniform(-700, -20), r.uniform(220, 420), r.uniform(0, 6)))
        def f(cv, t):
            if t < t0: return
            for spr, x, y0, v, ph in bits:
                y = y0 + v * (t - t0)
                if -20 < y < H: paste(cv, spr, x + 30 * math.sin((t - t0) * 3 + ph), y)
        s.fn(f, 20)

def frame_sprite(R):
    Rf = R * 5.28; c = C(Rf * 2 + 20, Rf * 1.8 + 20); m, n = c.w / 2, c.h / 2
    p = [(m + Rf * math.cos(math.radians(60 * i)), n + Rf * math.sin(math.radians(60 * i))) for i in range(6)]
    c.poly(p, (58, 142, 190), (226, 198, 138), 12)
    for x, y in p: c.line([(m + (x - m) * .9, n + (y - n) * .9), (x, y)], (226, 198, 138), 5)
    return c.done()

def add_board(S, B, t_frame=0.0, t_hex=0.0, hex_step=.0, t_tok=None, tok_step=.0, t_harbor=None, quiet=True, kind="pop"):
    R = B.R
    S.add(frame_sprite(R), B.cx, B.cy, t_frame, kind="fade" if t_frame < .1 else "pop", dur=.5, sound=None if quiet else "whoosh")
    for i, (x, y) in enumerate(B.hex):
        S.add(hex_tile(B.kind[i], R, i), x, y, t_hex + i * hex_step, kind=kind, sound=None if quiet else "place", vol=.45)
    if t_tok is not None:
        k = 0
        for i, n in enumerate(B.num):
            if n: S.add(token(n, int(R * .36)), *B.hex[i], t_tok + k * tok_step, kind="pop", z=1, sound=None if quiet else "pop", vol=.5); k += 1
    if t_harbor is not None:
        for j, (e, typ) in enumerate(B.harbors):
            p = B.harbor_pos(e)
            t = t_harbor + (0 if quiet else j * .18)
            for v in e:
                S.add(road((150, 108, 66), p, B.verts[v], 6)[0], *road((150, 108, 66), p, B.verts[v], 6)[1], t, kind="fade", z=1)
            S.add(harbor(typ, int(R * .76)), *p, t, z=2, sound=None if quiet else "pop", vol=.6)

def put_settle(S, B, v, col, t, **kw): x, y = B.verts[v]; return S.add(settlement(col, int(B.R * .56)), x, y - 4, t, kind="drop", z=4, sound="place", **kw)
def put_city(S, B, v, col, t, **kw): x, y = B.verts[v]; return S.add(city(col, int(B.R * .56)), x, y - 4, t, kind="drop", z=4, sound="place", **kw)
def put_road(S, B, a, b, col, t, **kw):
    spr, c = road(col, B.verts[a], B.verts[b], B.R * .14); return S.add(spr, *c, t, z=3, sound="place", vol=.6, **kw)

def pips(B, v): return sum(6 - abs(7 - B.num[h]) for h in B.land(v) if B.num[h])

def big_board(): return Board(660, 540, 84)

def side(S, y, t, msg, size=40, t1=1e9, x=1500, w=700, sound="pop", color=CREAM):
    ts = text(msg, size, color, "b", 0); h = ts.height + 50
    S.add(panel(w, h), x, y, t, t1=t1, z=6, sound=sound, vol=.5)
    S.add(ts, x, y, t, t1=t1, z=7)

# ------------------------------------------------------------------ scenes
def intro(S):
    B = Board(960, 560, 84)
    add_board(S, B, 0, .2, .09, t_tok=2.0, tok_step=.04)
    for i in range(0, 19, 2): S.snd(.3 + i * .09, "place", .5)
    S.snd(.1, "splash")
    S.add(panel(1120, 420, (14, 30, 50, 238)), 960, 500, .9, t1=S.at(1) - .2, z=9, sound="fanfare", vol=.8)
    S.add(text("HOW TO PLAY", 76, CREAM, "t"), 960, 390, 1.1, t1=S.at(1) - .2, z=10)
    S.add(text("CATAN", 230, GOLD, "t", 8), 960, 560, 1.4, t1=S.at(1) - .2, z=10, pulse=.015)
    S.add(text("the complete beginner's guide", 44, CREAM, "r"), 960, 672, 1.9, t1=S.at(1) - .2, z=10, kind="fade")
    for i, res in enumerate(("lumber", "wool", "grain", "ore")):
        t = S.at(1, .25 + i * .2)
        S.add(res_card(res), 230 if i < 2 else 1690, 370 if i % 2 == 0 else 700, t, t1=S.at(2) + .3, z=8, sound="card")
    used = []
    order = sorted(range(len(B.verts)), key=lambda v: -pips(B, v) - random.Random(v).random())
    for v in order:
        if len(B.land(v)) == 3 and B.apart(v, used): used.append(v)
        if len(used) == 4: break
    for i, v in enumerate(used): put_settle(S, B, v, PLAYERS[i][1], S.at(2, i * .22))
    S.add(pill("Everything you need to know to play", 52), 960, 130, S.at(3), z=9, sound="chime")

def goal(S):
    S.add(panel(500, 250), 960, 300, S.at(0), t1=S.at(1) - .3, sound="pop")
    for i, (_, col) in enumerate(PLAYERS): S.add(settlement(col, 90), 780 + i * 120, 320, S.at(0, .2 + i * .1), t1=S.at(1) - .3, sound="pop", vol=.5)
    S.add(text("3 or 4 players", 46), 960, 225, S.at(0), t1=S.at(1) - .3)
    S.add(panel(500, 250), 960, 300, S.at(1), z=1)
    S.add(text("10", 170, GOLD, "t", 6), 870, 300, S.at(1), z=2, sound="chime", pulse=.03)
    S.add(text("victory\npoints\nto win", 46), 1070, 300, S.at(1, .2), z=2)
    for x in (480, 1440):
        S.add(panel(620, 380), x, 660, S.at(2 if x < 960 else 3) - .1, kind="rise")
    S.add(settlement(RED, 180), 480, 610, S.at(2), kind="drop", sound="place", z=2)
    S.add(text("Settlement = 1 point", 50), 480, 790, S.at(2, .3), z=2, sound="coin")
    S.add(city(RED, 170), 1440, 610, S.at(3), kind="drop", sound="place", z=2)
    S.add(text("City = 2 points", 50), 1440, 790, S.at(3, .3), z=2, sound="coin")
    S.add(dev_card("vp", "Victory Point", "+1 point", 150, 250) if False else emblem_sprite("vp", 150), 960, 600, S.at(4), z=2, sound="magic", pulse=.05)
    S.add(text("Bonus\npoints", 40), 960, 750, S.at(4, .2), z=2)

def resources(S):
    for i, res in enumerate(("lumber", "brick", "wool", "grain", "ore", "desert")):
        x = 210 + i * 300
        S.add(hex_tile(res, 118, i), x, 340, S.at(0, .1 + i * .1), sound="place", vol=.5)
        t = S.at(i + 1)
        S.add(ring(132), x, 340, t, t1=S.at(i + 1, 1) + .1, z=2, pulse=.03)
        S.add(pill(LAND[res], 38), x, 515, t, z=3, sound="pop")
        if res != "desert":
            S.add(res_card(res, 180, 265), x, 740, t + .35, kind="fly", frm=(x, 340), dur=.7, z=4, sound="card")
        else:
            S.add(mark(False, 150), x, 740, t + .3, z=4, sound="wrong", vol=.6)
            S.add(text("Nothing!", 44), x, 850, t + .5, z=4)

def pieces(S):
    S.add(panel(1760, 290), 960, 290, S.at(0) - .1, kind="rise")
    S.add(text("Each player", 46, GOLD), 210, 180, S.at(0), z=2)
    for i in range(5): S.add(settlement(BLUE, 72), 160 + i * 82, 310, S.at(0, .3) + i * .09, z=2, sound="pop", vol=.5)
    S.add(text("5 settlements", 36), 324, 390, S.at(0, .3), z=2)
    for i in range(4): S.add(city(BLUE, 70), 660 + i * 118, 305, S.at(0, .5) + i * .09, z=2, sound="pop", vol=.5)
    S.add(text("4 cities", 36), 835, 390, S.at(0, .5), z=2)
    for i in range(15):
        x, y = 1150 + (i % 5) * 76, 240 + (i // 5) * 50
        spr, c = road(BLUE, (x - 36, y), (x + 36, y), 18); S.add(spr, *c, S.at(0, .65) + i * .04, z=2, sound="place" if i % 3 == 0 else None, vol=.4)
    S.add(text("15 roads", 36), 1302, 390, S.at(0, .65), z=2)
    S.add(panel(230, 190, (250, 240, 214, 255)), 1690, 300, S.at(0, .85), z=2, sound="card")
    S.add(text("BUILDING\nCOSTS", 34, INK, "b", 0), 1690, 300, S.at(0, .85), z=3)
    S.add(panel(1760, 250), 960, 580, S.at(1) - .1, kind="rise")
    S.add(text("The bank", 46, GOLD), 210, 580, S.at(1), z=2)
    for i, res in enumerate(("lumber", "brick", "wool", "grain", "ore")):
        x = 480 + i * 270
        for k in range(3): S.add(res_card(res, 110, 165), x + k * 14, 580 - k * 8, S.at(1, .15) + i * .2 + k * .05, z=2 + k, sound="card" if k == 0 else None)
        S.add(text("× 19", 46), x + 130, 610, S.at(1, .15) + i * .2 + .2, z=8)
    S.add(panel(1760, 210), 960, 830, S.at(2) - .1, kind="rise")
    items = [(dev_card("vp", "?", "", 100, 150), 230, "25 development\ncards", .05), (emblem_sprite("road", 110), 640, "Longest\nRoad", .3),
             (emblem_sprite("knight", 110), 960, "Largest\nArmy", .45), (die(5, 100), 1290, "2 dice", .6), (robber(70), 1590, "1 robber", .8)]
    for spr, x, lab, f in items:
        t = S.at(2, f); S.add(spr, x, 830, t, z=2, sound="sting" if "robber" in lab else "pop", vol=.6)
        S.add(text(lab, 34), x + 170, 830, t + .1, z=2)

def board(S):
    B = big_board(); n = len(B.hex)
    S.add(frame_sprite(B.R), B.cx, B.cy, S.at(0, .35), kind="pop", dur=.8, sound="whoosh")
    step = (S.at(1, 1) - S.at(1) - .4) / n
    for i, (x, y) in enumerate(B.hex):
        S.add(hex_tile(B.kind[i], B.R, i), x, y, S.at(1) + .3 + i * step, kind="fly", frm=(1500, 540), dur=.5, sound="place", vol=.5)
    k, step = 0, (S.at(2, 1) - S.at(2) - .2) / 18
    for i, num in enumerate(B.num):
        if num: S.add(token(num, int(B.R * .36)), *B.hex[i], S.at(2) + k * step, z=1, sound="pop", vol=.5); k += 1
    side(S, 200, S.at(0), "1. Assemble the sea frame", 44)
    side(S, 310, S.at(1), "2. Lay the tiles: 3 · 4 · 5 · 4 · 3", 44)
    side(S, 420, S.at(2), "3. Add 18 number tokens", 44)
    side(S, 560, S.at(3), "Letter order, spiraling in...\nor random", 40)
    hot = [i for i, m in enumerate(B.num) if m in (6, 8)]
    for i in hot: S.add(ring(48, (255, 70, 60)), *B.hex[i], S.at(3, .65), t1=S.at(4), z=2, pulse=.07)
    side(S, 710, S.at(3, .65), "6 and 8 never side by side", 40, color=(255, 140, 120))
    d = B.kind.index("desert")
    S.add(robber(52), B.hex[d][0], B.hex[d][1], S.at(4), kind="drop", z=5, sound="thud")
    side(S, 820, S.at(4), "4. Robber starts in the desert", 42)
    add_harbors_t = S.at(5)
    for j, (e, typ) in enumerate(B.harbors):
        p = B.harbor_pos(e); t = add_harbors_t + j * .2
        for v in e:
            spr, c = road((150, 108, 66), p, B.verts[v], 6); S.add(spr, *c, t, kind="fade", z=1)
        S.add(harbor(typ, int(B.R * .76)), *p, t, z=2, sound="pop", vol=.7)
    side(S, 925, S.at(5), "5. Nine harbors", 42)

def placements(B):
    taken, out = [], []
    ranked = sorted(range(len(B.verts)), key=lambda v: (-pips(B, v), v))
    for k in range(8):
        cand = [v for v in ranked if len(B.land(v)) == 3 and B.apart(v, taken) and all(B.kind[h] != "desert" for h in B.land(v))]
        cand = cand or [v for v in ranked if B.apart(v, taken)]
        v = cand[(k * 2) % min(5, len(cand))]; taken.append(v)
        nb = sorted(B.adj[v], key=lambda u: math.dist(B.verts[u], (B.cx, B.cy)))
        out.append((v, nb[0]))
    return out

def setup(S):
    B = big_board(); add_board(S, B, t_tok=0, t_harbor=0, kind="fade")
    pl = placements(B); order = [0, 1, 2, 3, 3, 2, 1, 0]
    side(S, 190, S.at(0), "Highest roll starts", 46, t1=S.at(1) - .2)
    S.dice(1500, 400, 6, 5, S.at(0), S.at(0, .75), t1=S.at(1) - .1)
    side(S, 190, S.at(1), "Round 1: clockwise  1 → 2 → 3 → 4", 40, t1=S.at(2) - .2)
    side(S, 190, S.at(2), "Round 2: reverse  4 → 3 → 2 → 1", 40, t1=S.at(3) - .2)
    for i, (nm, col) in enumerate(PLAYERS):
        S.add(badge(str(i + 1), col, 90), 1270 + i * 152, 320, S.at(1) + i * .15, t1=S.at(3) - .2, z=6)
        S.add(text(nm, 34), 1270 + i * 152, 390, S.at(1) + i * .15, t1=S.at(3) - .2, z=6)
    for k, (v, u) in enumerate(pl):
        line = 1 if k < 4 else 2
        t = S.at(line, .12 + (k % 4) * .22); p = order[k]
        put_settle(S, B, v, PLAYERS[p][1], t); put_road(S, B, v, u, PLAYERS[p][1], t + .35)
        S.add(ring(52), 1270 + p * 152, 320, t, t1=t + .9, z=8)
    v0 = pl[0][0]
    side(S, 220, S.at(3), "The distance rule", 56, t1=S.at(4) - .2)
    S.add(ring(52), *B.verts[v0], S.at(3), t1=S.at(4) - .1, z=6, pulse=.08)
    for i, u in enumerate(B.adj[v0]):
        S.add(mark(False, 46), *B.verts[u], S.at(3, .35) + i * .2, t1=S.at(4) - .1, z=7, sound="wrong", vol=.45)
    taken = [v for v, _ in pl]
    free = sorted([v for v in range(len(B.verts)) if B.apart(v, taken)], key=lambda v: math.dist(B.verts[v], B.verts[v0]))
    if free:
        S.add(mark(True, 56), *B.verts[free[0]], S.at(3, .75), t1=S.at(4) - .1, z=7, sound="chime")
    side(S, 420, S.at(3, .35), "Never just one road apart", 42, t1=S.at(4) - .2, color=(255, 150, 130))
    side(S, 530, S.at(3, .75), "At least two road lengths", 42, t1=S.at(4) - .2, color=(150, 235, 160))
    v2 = pl[7][0]
    side(S, 220, S.at(4), "Red collects from the\nsecond settlement", 46)
    S.add(ring(52), *B.verts[v2], S.at(4), z=6, pulse=.08)
    got = [h for h in B.land(v2) if B.kind[h] != "desert"]
    for i, h in enumerate(got):
        t = S.at(4, .25 + i * .22)
        S.add(hexring(B.R), *B.hex[h], t, z=2)
        S.add(res_card(B.kind[h], 170, 250), 1500 + (i - (len(got) - 1) / 2) * 200, 540, t, kind="fly", frm=B.hex[h], dur=.8, z=8, sound="card")

def turn(S):
    S.add(pill("Every turn, three steps", 60), 960, 210, S.at(0), sound="chime")
    for i, (x, name) in enumerate(((380, "ROLL"), (960, "TRADE"), (1540, "BUILD"))):
        t = S.at(i + 1)
        S.add(panel(500, 500), x, 570, t, sound="whoosh")
        S.add(badge(str(i + 1), GOLD, 110), x - 180, 350, t + .15, z=3)
        S.add(text(name, 80, GOLD, "t"), x, 750, t + .1, z=3)
    S.dice(380, 540, 4, 5, S.at(1), S.at(1) + .8)
    S.add(res_card("wool", 130, 190), 870, 500, S.at(2) + .15, z=3, sound="card")
    S.add(res_card("brick", 130, 190), 1050, 580, S.at(2) + .35, z=3, sound="card")
    S.add(arrow(150), 1045, 410, S.at(2) + .4, z=4)
    S.add(arrow(150).rotate(180), 875, 680, S.at(2) + .5, z=4)
    S.add(city(RED, 120), 1600, 510, S.at(3) + .15, kind="drop", z=3, sound="place")
    S.add(settlement(RED, 110), 1450, 540, S.at(3) + .35, kind="drop", z=3, sound="place")
    spr, c = road(RED, (1420, 640), (1660, 640), 32); S.add(spr, *c, S.at(3) + .55, z=3, sound="place")
    S.add(pill("Trade and build can be mixed in any order", 44), 960, 885, S.at(4), sound="pop")

def eight_setup(B):
    h = B.num.index(8); vs = B.hv[h]
    other = [i for i, n in enumerate(B.num) if n == 8 and i != h]
    for a in range(6):
        va, vb = vs[a], vs[(a + 3) % 6]
        if all(va not in B.hv[o] and vb not in B.hv[o] for o in other): return h, va, vb
    return h, vs[0], vs[3]

def produce(S):
    B = big_board(); add_board(S, B, t_tok=0, t_harbor=0, kind="fade")
    h, va, vb = eight_setup(B); res = B.kind[h]
    put_settle(S, B, va, RED, .5); put_city(S, B, vb, BLUE, .7)
    S.dice(1500, 250, 5, 3, S.at(0), S.at(2, .45), seed=5)
    side(S, 400, S.at(1), "Matching tiles produce\nfor EVERY player", 44, t1=S.at(5) - .2)
    S.add(text("= 8", 90, GOLD, "t", 6), 1765, 250, S.at(2, .55), z=8, sound="chime")
    for i, n in enumerate(B.num):
        if n == 8: S.add(hexring(B.R), *B.hex[i], S.at(2, .6), z=2, pulse=.03, sound="magic", vol=.6)
    for x, nm, col, t in ((1320, "Red", RED, S.at(3)), (1680, "Blue", BLUE, S.at(4))):
        S.add(panel(330, 390), x, 700, S.at(1, .6), t1=S.at(5) - .2, kind="rise", z=5)
        S.add(text(nm, 46, col if col != BLUE else (130, 180, 255)), x, 545, S.at(1, .6), t1=S.at(5) - .2, z=6)
    S.add(settlement(RED, 70), 1320, 835, S.at(3), t1=S.at(5) - .2, z=6)
    S.add(city(BLUE, 66), 1680, 835, S.at(4), t1=S.at(5) - .2, z=6)
    S.add(res_card(res, 140, 205), 1320, 685, S.at(3, .3), kind="fly", frm=B.hex[h], dur=.8, t1=S.at(5) - .2, z=8, sound="card")
    for i in range(2):
        S.add(res_card(res, 140, 205), 1630 + i * 100, 685, S.at(4, .2) + i * .35, kind="fly", frm=B.hex[h], dur=.8, t1=S.at(5) - .2, z=8 + i, sound="card")
    side(S, 560, S.at(5), "Bank running short?", 52)
    side(S, 700, S.at(5, .3), "2 or more players owed:\nnobody gets that resource", 40)
    side(S, 860, S.at(5, .65), "Only 1 player owed:\nthey take what is left", 40)

def seven(S):
    B = big_board(); add_board(S, B, t_tok=0, t_harbor=0, kind="fade")
    h, va, vb = eight_setup(B); d = B.kind.index("desert")
    put_settle(S, B, va, RED, .3); put_city(S, B, vb, BLUE, .4)
    S.dice(1500, 240, 4, 3, .4, S.at(0, .9), seed=9)
    S.add(text("7!", 120, (255, 90, 70), "t", 7), 1765, 240, S.at(0, .9), z=8, sound="sting", pulse=.05)
    side(S, 390, S.at(1), "No one produces", 48, t1=S.at(3) - .2)
    side(S, 500, S.at(2), "8 or more cards? Discard half", 40, t1=S.at(3) - .2)
    kinds = ["lumber", "brick", "wool", "grain", "ore", "wool", "grain", "brick", "ore"]
    for i, k in enumerate(kinds):
        x = 1190 + i * 78; gone = i >= 5
        S.add(res_card(k, 100, 150), x, 660, S.at(2) + i * .07, t1=S.at(2, .6) if gone else S.at(3) - .2, z=6 + i, sound="card" if i % 3 == 0 else None)
        if gone: S.add(res_card(k, 100, 150), x + 40, 900, S.at(2, .6), kind="fly", frm=(x, 660), dur=.7, t1=S.at(2, 1), z=20, sound="card", vol=.6)
    side(S, 820, S.at(2, .6), "9 cards → discard 4", 40, t1=S.at(3) - .2)
    start, end = B.hex[d], (B.hex[h][0], B.hex[h][1])
    spr = robber(52); t0 = S.at(3, .35)
    def move(cv, t):
        q = smooth(max(0, min(1, (t - t0) / 1.1)))
        paste(cv, spr, start[0] + (end[0] - start[0]) * q, start[1] + (end[1] - start[1]) * q - math.sin(math.pi * q) * 150)
    S.fn(move, 6); S.snd(t0, "whoosh"); S.snd(t0 + 1.05, "thud"); S.snd(t0 + 1.1, "sting", .5)
    side(S, 420, S.at(3), "Roller MUST move the robber", 42, t1=S.at(5) - .2)
    side(S, 540, S.at(4), "Then steal 1 random card", 42, t1=S.at(5) - .2)
    S.add(badge("B", BLUE, 130), 1300, 750, S.at(4), t1=S.at(5) - .2, z=6)
    S.add(text("has a city here", 32), 1300, 845, S.at(4), t1=S.at(5) - .2, z=6)
    S.add(badge("W", WHITE, 130), 1710, 750, S.at(4), t1=S.at(5) - .2, z=6)
    S.add(text("rolled the 7", 32), 1710, 845, S.at(4), t1=S.at(5) - .2, z=6)
    S.add(res_card("lumber", 120, 180).point(lambda v: v), 1600, 700, S.at(4, .4), kind="fly", frm=(1360, 750), dur=1.0, t1=S.at(5) - .2, z=9, sound="coin")
    S.add(hexring(B.R), *B.hex[h], S.at(5), z=2)
    S.add(mark(False, 76), B.hex[h][0] + 50, B.hex[h][1] - 45, S.at(5, .5), z=9, sound="wrong")
    side(S, 520, S.at(5), "Blocked tile:\nno production while\nthe robber sits there", 46)

def trade(S):
    end = S.at(3) - .2
    for x, nm, col, lab in ((500, "R", RED, "Red's turn"), (1420, "B", BLUE, "Blue")):
        S.add(badge(nm, col, 200), x, 340, S.at(0), t1=end, sound="pop")
        S.add(text(lab, 48), x, 475, S.at(0), t1=end)
    S.add(res_card("brick", 160, 235), 1270, 670, S.at(1, .15), kind="fly", frm=(500, 520), dur=1.1, t1=end, z=3, sound="card")
    S.add(res_card("wool", 160, 235), 650, 670, S.at(1, .3), kind="fly", frm=(1420, 520), dur=1.1, t1=end, z=3, sound="card")
    S.add(arrow(300), 960, 280, S.at(1), t1=end); S.add(arrow(300).rotate(180), 960, 400, S.at(1, .1), t1=end)
    S.add(pill("Every trade includes the player whose turn it is", 44), 960, 170, S.at(1, .55), t1=end, z=5, sound="chime")
    S.add(mark(False, 70), 700, 880, S.at(2), t1=end, sound="wrong", vol=.6); S.add(text("No gifts", 46), 845, 880, S.at(2), t1=end)
    S.add(mark(False, 70), 1100, 880, S.at(2, .45), t1=end, sound="wrong", vol=.6); S.add(text("No wool for wool", 46), 1320, 880, S.at(2, .45), t1=end)
    rows = [(3, 270, 4, "wool", "ore", "The bank", "4 : 1"), (4, 540, 3, "grain", "brick", "General harbor", "3 : 1"), (5, 810, 2, "ore", "lumber", "Ore harbor", "2 : 1")]
    for ln, y, n, give, get, lab, ratio in rows:
        t = S.at(ln)
        S.add(panel(1760, 245), 960, y, t, kind="rise")
        S.add(text(lab, 48, GOLD), 290, y - 35, t, z=2, sound="whoosh", vol=.6)
        S.add(text(ratio, 70, CREAM, "t"), 290, y + 45, t, z=2)
        for i in range(n): S.add(res_card(give, 130, 190), 600 + i * 150, y, t + .25 + i * .18, z=2, sound="card", vol=.7)
        S.add(arrow(180), 1300, y, t + 1.1, z=2)
        S.add(res_card(get, 130, 190), 1580, y, t + 1.5, z=2, sound="coin")

def costs(S):
    S.add(pill("Building Costs", 48), 960, 170, S.at(0), sound="chime")
    rows = [("Road", ["brick", "lumber"], "road", "0 points"), ("Settlement", ["brick", "lumber", "wool", "grain"], "set", "1 point"),
            ("City", ["ore", "ore", "ore", "grain", "grain"], "city", "2 points"), ("Dev card", ["ore", "wool", "grain"], "dev", "surprise!")]
    for k, (name, cost, what, vp) in enumerate(rows):
        y = 310 + k * 185; t = S.at(k + 1)
        S.add(panel(1760, 172), 960, y, t - .1, kind="rise")
        S.add(text(name, 54, GOLD), 260, y, t, z=2)
        for i, c in enumerate(cost): S.add(res_card(c, 100, 145), 520 + i * 125, y, t + .2 + i * .28, z=2, sound="coin", vol=.6)
        S.add(arrow(130), 1210, y, t + .3 + len(cost) * .28, z=2)
        tb = t + .5 + len(cost) * .28
        if what == "road":
            spr, c = road(RED, (1340, y + 30), (1470, y - 30), 30); S.add(spr, *c, tb, z=2, sound="place")
        else:
            spr = {"set": settlement(RED, 100), "city": city(RED, 90), "dev": dev_card("vp", "?", "", 90, 135)}[what]
            S.add(spr, 1405, y, tb, z=2, sound="place")
        S.add(text(vp, 48), 1660, y, tb + .15, z=2)
    S.add(pill("replaces a settlement · collects 2", 30), 820, 310 + 2 * 185 - 92, S.at(3, .55), z=6, sound="pop")

def rules(S):
    B = big_board(); add_board(S, B, t_tok=0, t_harbor=0, kind="fade")
    def walk(p):
        if len(p) == 6: return p
        for u in sorted(B.adj[p[-1]], key=lambda u: (-B.verts[u][0], B.verts[u][1])):
            if u in p or any(u in B.adj[q] for q in p[:-1]): continue
            r = walk(p + [u])
            if r: return r
    start = min(range(len(B.verts)), key=lambda v: math.dist(B.verts[v], (B.cx - 2.2 * B.R, B.cy)))
    p = walk([start])
    put_settle(S, B, p[0], RED, .4)
    put_road(S, B, p[0], p[1], RED, S.at(0, .35)); put_road(S, B, p[1], p[2], RED, S.at(0, .65))
    side(S, 230, S.at(0), "Roads connect to YOUR\nroads and buildings", 44)
    S.add(mark(False, 50), *B.verts[p[1]], S.at(1, .65), t1=S.at(2), z=7, sound="wrong")
    put_settle(S, B, p[2], RED, S.at(1, .3))
    S.add(mark(True, 50), B.verts[p[2]][0] + 30, B.verts[p[2]][1] - 45, S.at(1, .45), t1=S.at(2), z=7, sound="chime")
    side(S, 400, S.at(1), "Settlements need your road\n+ the distance rule", 44)
    put_road(S, B, p[2], p[3], RED, S.at(2, .05)); put_road(S, B, p[3], p[4], RED, S.at(2, .2))
    put_settle(S, B, p[4], BLUE, S.at(2, .4))
    gspr, gc = road((255, 150, 140), B.verts[p[4]], B.verts[p[5]], B.R * .14)
    S.add(gspr, *gc, S.at(2, .6), z=3, pulse=.05)
    S.add(mark(False, 60), *gc, S.at(2, .7), z=7, sound="wrong")
    side(S, 570, S.at(2), "Opponents' buildings\nblock your road", 44)
    put_city(S, B, p[0], RED, S.at(3, .65))
    S.add(ring(55), *B.verts[p[0]], S.at(3, .65), z=6, pulse=.08, sound="magic")
    side(S, 780, S.at(3), "Limit: 15 roads, 5 settlements,\n4 cities. Upgrade to get a\nsettlement piece back.", 40)

def dev(S):
    for i in range(5): S.add(dev_card("vp", "?", ""), 930 + i * 14, 470 - i * 8, S.at(0) + i * .08, t1=S.at(1) - .15, z=i, sound="card", vol=.6)
    S.add(pill("25 cards, kept secret", 46), 960, 780, S.at(0, .3), t1=S.at(1) - .15, sound="pop")
    cards = [("knight", "Knight", "Move the robber\nand steal", "× 14"), ("road", "Road Building", "Place 2\nfree roads", "× 2"),
             ("plenty", "Year of Plenty", "Take any 2\nfrom the bank", "× 2"), ("monopoly", "Monopoly", "Take all of\none resource", "× 2"),
             ("vp", "Victory Point", "Worth\n1 point", "× 5")]
    for i, (k, title, sub, n) in enumerate(cards):
        x = 360 + i * 300; t = S.at(i + 1)
        S.add(dev_card(k, title, sub), x, 430, t, kind="fly", frm=(960, 470), dur=.6, z=3, sound="card")
        S.add(ring(20), x, 660, t, t1=t, z=1)
        S.add(pill(n, 40), x, 670, t + .4, z=4, sound="pop", vol=.5)
    side(S, 778, S.at(6), "Only ONE card per turn (before or after rolling)", 44, x=960, w=1400)
    side(S, 878, S.at(6, .5), "Not one you just bought  (except a winning point card)", 40, x=960, w=1400)

def awards(S):
    for x, title, ln in ((520, "Longest Road", 1), (1400, "Largest Army", 2)):
        S.add(panel(800, 560), x, 480, S.at(0, .1 if ln == 1 else .35), kind="rise", sound="whoosh", vol=.6)
        S.add(text(title, 64, GOLD, "t"), x, 265, S.at(0, .1 if ln == 1 else .35), z=2)
        S.add(badge("+2", GOLD, 130), x + 300, 260, S.at(0, .6), z=3, sound="coin")
    pts = [(230, 560), (340, 500), (450, 560), (560, 500), (670, 560), (780, 500)]
    for i in range(5):
        spr, c = road(ORANGE, pts[i], pts[i + 1], 28); S.add(spr, *c, S.at(1, .2 + i * .13), z=2, sound="place")
    S.add(text("5 or more connected roads", 40), 520, 680, S.at(1, .6), z=2)
    for i in range(3): S.add(dev_card("knight", "Knight", "", 180, 270), 1180 + i * 220, 510, S.at(2, .25 + i * .2), z=2, sound="card")
    S.add(text("first to play 3 knights", 40), 1400, 700, S.at(2, .6), z=2)
    side(S, 814, S.at(3), "Someone builds longer or plays more knights? The award moves.", 40, x=960, w=1600, t1=S.at(4) - .2)
    S.add(arrow(200), 960, 480, S.at(3, .3), t1=S.at(4), z=6, sound="whoosh", pulse=.08)
    side(S, 814, S.at(4), "A tie is not enough. You must BEAT the holder.", 44, x=960, w=1600)
    S.add(settlement(BLUE, 90), 450, 556, S.at(4, .6), kind="drop", z=5, sound="place")
    S.add(mark(False, 80), 450, 440, S.at(4, .75), z=6, sound="wrong")
    side(S, 903, S.at(4, .6), "An opponent's settlement can break a road", 36, x=960, w=1600)

def win(S):
    S.add(pill("10 points on YOUR turn = you win!", 56), 960, 185, S.at(0), sound="fanfare", vol=.7)
    S.add(panel(420, 420), 1530, 580, S.at(1) - .2)
    S.add(text("POINTS", 56, GOLD), 1530, 440, S.at(1) - .1, z=2)
    steps = [(S.at(1) - .1, 0), (S.at(1, .7), 4), (S.at(2, .5), 7), (S.at(3, .5), 9), (S.at(4, .7), 10)]
    for i, (t, n) in enumerate(steps):
        S.add(text(str(n), 220, CREAM, "t", 6), 1530, 620, t, t1=steps[i + 1][0] - .25 if i < 4 else 1e9, z=3, sound="coin" if n else None)
    for i in range(2): S.add(city(RED, 110), 300 + i * 210, 370, S.at(1, .2 + i * .25), kind="drop", sound="place")
    S.add(text("+4", 70, GOLD), 960, 370, S.at(1, .7))
    for i in range(3): S.add(settlement(RED, 100), 270 + i * 160, 540, S.at(2, .1 + i * .15), kind="drop", sound="place")
    S.add(text("+3", 70, GOLD), 960, 540, S.at(2, .5))
    for i in range(5):
        spr, c = road(RED, (230 + i * 110, 705), (340 + i * 110, 705), 26); S.add(spr, *c, S.at(3, .05) + i * .1, sound="place", vol=.5)
    S.add(text("+2", 70, GOLD), 960, 705, S.at(3, .5))
    S.add(dev_card("vp", "Victory Point", "", 170, 260) , 450, 890 - 30, S.at(4, .3), sound="magic")
    S.add(text("+1", 70, GOLD), 960, 860, S.at(4, .7))
    S.snd(S.at(4, 1), "fanfare"); S.confetti(S.at(4, .9))
    S.add(text("CATAN IS YOURS!", 130, GOLD, "t", 9), 960, 570, S.at(5), z=30, pulse=.03, sound="chime")
    S.add(panel(1300, 260, (14, 30, 50, 240)), 960, 570, S.at(5), z=29)

def tips(S):
    S.add(pill("Winning tips", 56), 960, 175, S.at(0), sound="chime")
    S.add(panel(820, 560), 500, 545, S.at(1) - .2, kind="rise")
    S.add(text("Ways to roll each number", 40), 500, 310, S.at(1), z=2)
    for i, n in enumerate(range(2, 13)):
        ways = 6 - abs(7 - n); hot = n in (6, 8); x = 160 + i * 68; hh = ways * 60
        c = C(54, hh); c.rr(1, 1, 53, hh - 1, 8, (255, 92, 70) if hot else (110, 120, 140) if n == 7 else (120, 180, 220), INK, 2)
        S.add(c.done(), x, 740 - hh / 2, S.at(1) + i * .09, kind="rise", z=2, sound="pop", vol=.35, pulse=.02 if hot else 0)
        S.add(text(str(n), 36, (255, 140, 120) if hot else CREAM), x, 775, S.at(1) + i * .09, z=2)
    for i, (ln, msg) in enumerate(((1, "Settle next to 6s and 8s"), (2, "Collect a variety"), (3, "Grain + ore build cities"),
                                   (4, "Small hand dodges the robber"), (5, "Trade often"))):
        y = 320 + i * 135; t = S.at(ln, .1)
        S.add(panel(800, 115), 1420, y, t, sound="whoosh", vol=.5)
        S.add(badge(str(i + 1), GOLD, 80), 1085, y, t, z=2)
        S.add(text(msg, 42), 1450, y, t + .1, z=2)
    for i, r in enumerate(("lumber", "brick", "wool", "grain", "ore")): S.add(res_card(r, 90, 130, False), 200 + i * 150, 900, S.at(2) + i * .1, t1=S.at(3) - .1, sound="card", vol=.5)
    for i, r in enumerate(("grain", "grain", "ore", "ore", "ore")): S.add(res_card(r, 90, 130, False), 180 + i * 105, 900, S.at(3) + i * .08, t1=S.at(4) - .1)
    S.add(city(RED, 100), 830, 900, S.at(3, .6), t1=S.at(4) - .1, sound="place")
    S.add(robber(70), 500, 895, S.at(4, .4), t1=S.at(5) - .1, kind="drop", sound="thud")
    S.add(res_card("wool", 90, 130, False), 320, 900, S.at(5, .3), sound="card"); S.add(res_card("ore", 90, 130, False), 680, 900, S.at(5, .45), sound="card")
    S.add(arrow(180), 500, 870, S.at(5, .5)); S.add(arrow(180).rotate(180), 500, 935, S.at(5, .55), sound="coin")

def outro(S):
    for i, (w, col) in enumerate((("ROLL", BLUE), ("TRADE", ORANGE), ("BUILD", RED))):
        t = S.at(0, .3 + i * .25)
        S.add(panel(430, 170, col + (245,)), 440 + i * 520, 240, t, t1=S.at(3) - .2, sound="place")
        S.add(text(w, 90, (255, 255, 255), "t", 5), 440 + i * 520, 240, t, t1=S.at(3) - .2, z=2)
    S.add(settlement(RED, 150), 480, 560, S.at(1, .05), t1=S.at(3) - .2, kind="drop", sound="place")
    S.add(arrow(200), 700, 560, S.at(1, .25), t1=S.at(3) - .2, sound="whoosh")
    S.add(city(RED, 160), 950, 550, S.at(1, .35), t1=S.at(3) - .2, kind="drop", sound="magic")
    S.add(robber(130), 1450, 550, S.at(1, .7), t1=S.at(3) - .2, kind="drop", sound="sting")
    S.add(text("10 points!", 150, GOLD, "t", 8), 960, 800, S.at(2, .1), t1=S.at(3) - .2, sound="chime", pulse=.04)
    B = Board(960, 560, 84)
    add_board(S, B, S.at(3) - .2, S.at(3) - .2, .03, t_tok=S.at(3) + .5, tok_step=.02)
    S.add(panel(1000, 320, (14, 30, 50, 238)), 960, 540, S.at(3, .7), z=9, sound="fanfare")
    S.add(text("Settle the island.", 80, CREAM, "t"), 960, 480, S.at(3, .7), z=10)
    S.add(text("Have fun!", 130, GOLD, "t", 7), 960, 610, S.at(3, .85), z=10, pulse=.03)
    S.confetti(S.at(3, .85))

BUILD = dict(intro=intro, goal=goal, resources=resources, pieces=pieces, board=board, setup=setup, turn=turn, produce=produce, seven=seven,
             trade=trade, costs=costs, rules=rules, dev=dev, awards=awards, win=win, tips=tips, outro=outro)
