"""Scenes for the strategy follow-up. Uses the same actors, art and example board as scenes.py."""
from scenes import *

FIRST, TWIN, SECOND = 2, 43, 24   # board corners used as examples

def base(S, **kw):
    B = big_board(); add_board(S, B, t_tok=0, t_harbor=0, kind="fade"); return B

def dots(S, B, v, t, t1=1e9):
    total = 0
    for i, h in enumerate(B.land(v)):
        if B.num[h]:
            p = 6 - abs(7 - B.num[h]); total += p
            S.add(hexring(B.R), *B.hex[h], t + i * .35, t1=t1, z=2, sound="pop", vol=.5)
            S.add(badge(str(p), GOLD, 58), B.hex[h][0], B.hex[h][1] + 44, t + i * .35, t1=t1, z=6)
    return total

def card_row(S, names, x, y, t, t1=1e9, w=130, h=190, step=160, **kw):
    for i, r in enumerate(names):
        S.add(res_card(r, w, h), x + (i - (len(names) - 1) / 2) * step, y, t + i * .18, t1=t1, z=8, sound="card", vol=.6, **kw)

def rows(S, items, y0=250, gap=150, x=960, w=1500):
    """items: (time, ok|None, text)"""
    for k, (t, ok, msg) in enumerate(items):
        y = y0 + k * gap
        S.add(panel(w, 120), x, y, t, z=3, sound="whoosh", vol=.5)
        if ok is None: S.add(badge(str(k + 1), GOLD, 80), x - w / 2 + 80, y, t, z=4)
        else: S.add(mark(ok, 76), x - w / 2 + 80, y, t + .25, z=4, sound="chime" if ok else "wrong", vol=.4)
        S.add(text(msg, 46), x + 40, y, t + .1, z=4)

def intro(S):
    B = Board(960, 560, 84)
    add_board(S, B, 0, .2, .07, t_tok=1.6, tok_step=.03)
    S.snd(.1, "splash")
    S.add(panel(1120, 400, (14, 30, 50, 238)), 960, 500, .8, z=9, sound="fanfare", vol=.8)
    S.add(text("CATAN", 110, CREAM, "t"), 960, 390, 1.0, z=10)
    S.add(text("STRATEGY", 180, GOLD, "t", 8), 960, 540, 1.3, z=10, pulse=.015)
    S.add(text("how to put the odds on your side", 44, CREAM, "r"), 960, 650, S.at(1), z=10, kind="fade")

def odds(S):
    S.add(panel(1760, 660), 960, 480, .2, kind="rise")
    S.add(text("Ways to roll each number, out of 36", 46, GOLD), 960, 200, .4, z=2)
    hot = {S.at(1): (6, 8), S.at(2): (5, 9), S.at(3): (2, 12)}
    for i, n in enumerate(range(2, 13)):
        ways = 6 - abs(7 - n); x = 210 + i * 150; hh = ways * 62
        if n != 7: S.add(token(n, 46), x, 735, S.at(0) + i * .08, z=3, sound="pop", vol=.35)
        else: S.add(text("7", 60, (255, 150, 130), "t"), x, 735, S.at(0) + i * .08, z=3)
        c = C(96, hh); c.rr(1, 1, 95, hh - 1, 12, (110, 120, 140) if n == 7 else (120, 180, 220), INK, 2.5)
        S.add(c.done(), x, 665 - hh / 2, S.at(0, .4) + i * .08, z=2, kind="rise")
        for t, ns in hot.items():
            if n in ns:
                c2 = C(96, hh); c2.rr(1, 1, 95, hh - 1, 12, (255, 196, 60), INK, 2.5)
                S.add(c2.done(), x, 665 - hh / 2, t, z=4, sound="coin", vol=.6)
                S.add(text(str(ways), 56, CREAM, "t"), x, 665 - hh - 36, t, z=5)
    side(S, 870, S.at(4), "Spot score = the dots of every tile touching that corner", 46, x=960, w=1500)

def spots(S):
    B = base(S)
    S.add(ring(48), *B.verts[FIRST], S.at(0), z=5, pulse=.08)
    put_settle(S, B, FIRST, RED, S.at(0))
    dots(S, B, FIRST, S.at(0, .3), t1=S.at(1) - .2)
    side(S, 280, S.at(0, .75), "Corner A: 5 + 3 + 4 = 12", 48)
    put_settle(S, B, TWIN, BLUE, S.at(1))
    S.add(ring(48, (130, 190, 255)), *B.verts[TWIN], S.at(1), z=5, pulse=.08)
    dots(S, B, TWIN, S.at(1, .25))
    side(S, 420, S.at(1, .75), "Corner B: 5 + 4 + 3 = 12", 48)
    side(S, 640, S.at(2), "10+ = a very good spot", 46, color=(150, 235, 160))
    side(S, 780, S.at(2, .6), "Same odds. Which is better?", 48, color=GOLD)

def variety(S):
    for y, name, cards, ln in ((300, "Corner A", ("lumber", "ore", "grain"), 0), (600, "Corner B", ("lumber", "lumber", "ore"), 1)):
        S.add(panel(1500, 260), 960, y, S.at(ln) - .1, kind="rise")
        S.add(text(name, 60, GOLD, "t"), 420, y, S.at(ln), z=2)
        card_row(S, cards, 960, y, S.at(ln, .35), w=140, h=205, step=180)
    S.add(mark(True, 130), 1500, 300, S.at(2), z=9, sound="chime")
    S.add(mark(False, 130), 1500, 600, S.at(2, .3), z=9, sound="wrong")
    side(S, 850, S.at(3), "Spread your numbers: don't rely on one roll", 46, x=960, w=1500)

def second(S):
    B = base(S)
    put_settle(S, B, FIRST, RED, .3)
    side(S, 210, S.at(0), "Fill the gaps", 56, t1=S.at(4) - .2)
    card_row(S, ("lumber", "ore", "grain"), 1500, 400, S.at(1), t1=S.at(4) - .2, w=115, h=170, step=135)
    put_settle(S, B, SECOND, RED, S.at(1, .55))
    S.add(ring(48), *B.verts[SECOND], S.at(1, .55), t1=S.at(4), z=5, pulse=.08)
    for h in B.land(SECOND): S.add(hexring(B.R), *B.hex[h], S.at(1, .7), t1=S.at(4), z=2)
    card_row(S, ("brick", "wool"), 1500, 600, S.at(1, .8), t1=S.at(4) - .2, w=115, h=170, step=135)
    side(S, 790, S.at(2), "All five resources!", 50, t1=S.at(4) - .2, color=(150, 235, 160))
    side(S, 890, S.at(3), "+ your starting cards", 38, t1=S.at(4) - .2)
    side(S, 250, S.at(4), "Picking 4th? You choose twice in a row", 36)
    order = (0, 1, 2, 3, 3, 2, 1, 0)
    for k, p in enumerate(order):
        x, y = 1270 + (k % 4) * 150, 430 + (k // 4) * 140
        S.add(badge(str(p + 1), PLAYERS[p][1], 100), x, y, S.at(4, .1) + k * .12, z=6, sound="pop", vol=.4, pulse=.06 if k in (3, 4) else 0)
    side(S, 720, S.at(4, .6), "Pick a pair that\nworks together", 46)

def plans(S):
    S.add(pill("Pick a game plan", 58), 960, 180, S.at(0), sound="chime")
    for x, title, cards, ln, col in ((520, "Expansion", ("brick", "lumber"), 1, ORANGE), (1400, "Cities", ("ore", "grain"), 2, BLUE)):
        t = S.at(ln)
        S.add(panel(800, 640, col + (110,)), x, 580, t, kind="rise", sound="whoosh")
        S.add(text(title, 76, GOLD, "t"), x, 325, t, z=2)
        card_row(S, cards, x, 500, t + .6, step=190, w=150, h=220)
    for i in range(3):
        spr, c = road(ORANGE, (270 + i * 130, 760 - i * 35), (400 + i * 130, 725 - i * 35), 28); S.add(spr, *c, S.at(1, .4) + i * .2, z=2, sound="place")
    S.add(settlement(ORANGE, 100), 730, 660, S.at(1, .6), kind="drop", z=3, sound="place")
    S.add(text("roads · new corners · Longest Road", 36), 520, 845, S.at(1, .75), z=2)
    S.add(city(BLUE, 110), 1270, 720, S.at(2, .25), kind="drop", z=2, sound="place")
    S.add(dev_card("knight", "Knight", "", 130, 198), 1520, 720, S.at(2, .6), z=2, sound="card")
    S.add(text("cities · development cards (+ wool)", 36), 1400, 845, S.at(2, .75), z=2)
    S.add(pill("Let your starting spots decide, and stay flexible", 44), 960, 938, S.at(3), z=9, sound="magic")

def path(B, a, b):
    seen, q = {a: None}, [a]
    while q:
        v = q.pop(0)
        for u in B.adj[v]:
            if u not in seen: seen[u] = v; q.append(u)
    out = [b]
    while seen[out[-1]] is not None: out.append(seen[out[-1]])
    return out[::-1]

def expand(S):
    B = base(S)
    put_settle(S, B, FIRST, RED, .3)
    free = [v for v in range(len(B.verts)) if len(B.land(v)) >= 2 and len(path(B, FIRST, v)) == 4]
    goal = max(free, key=lambda v: (pips(B, v), -v)); p = path(B, FIRST, goal)
    S.add(ring(50, (150, 235, 160)), *B.verts[goal], S.at(0), z=5, pulse=.09, sound="magic")
    side(S, 240, S.at(0), "Plan settlement #3 first", 46)
    for i in range(len(p) - 2): put_road(S, B, p[i], p[i + 1], RED, S.at(1, .2 + i * .3))
    side(S, 380, S.at(1), "Aim at good numbers\nor a useful harbor", 44)
    other, home = next((u, w) for u in B.adj[goal] if u not in p for w in B.adj[u]
                       if w != goal and w not in p and B.apart(w, [FIRST, goal]))
    put_settle(S, B, home, BLUE, .4)
    put_road(S, B, home, other, BLUE, .6)
    put_road(S, B, other, goal, BLUE, S.at(2, .45))
    side(S, 540, S.at(2), "Block your rivals", 46, color=(255, 160, 140))
    put_road(S, B, p[-2], p[-1], RED, S.at(3, .35))
    put_settle(S, B, goal, RED, S.at(3, .7))
    side(S, 680, S.at(3), "Get there first!", 52, color=(150, 235, 160))
    S.snd(S.at(3, .75), "fanfare", .6)

def cities(S):
    S.add(pill("Cities are your engine", 56), 960, 180, S.at(0), sound="chime")
    card_row(S, ("ore", "ore", "ore", "grain", "grain"), 960, 380, S.at(1), t1=S.at(3) - .2)
    S.add(settlement(RED, 160), 620, 680, S.at(1, .3), t1=S.at(1, .75), kind="drop", sound="place")
    S.add(arrow(220), 900, 680, S.at(1, .55), t1=S.at(3) - .2, sound="whoosh")
    S.add(city(RED, 170), 620, 670, S.at(1, .75), t1=S.at(3) - .2, sound="magic")
    card_row(S, ("lumber", "lumber"), 1320, 680, S.at(1, .8), t1=S.at(3) - .2)
    S.add(pill("+1 point · double cards", 46), 960, 875, S.at(1, .85), t1=S.at(2) - .1, sound="coin")
    S.add(pill("Most dots first", 54), 960, 875, S.at(2), t1=S.at(3) - .2, sound="pop")
    for x, label, ln in ((460, "More cards", 0), (960, "More building", .4), (1460, "Even more cards", .7)):
        S.add(pill(label, 56), x, 540, S.at(3, ln), z=9, sound="coin")
    S.add(arrow(110), 690, 540, S.at(3, .25), z=9); S.add(arrow(90), 1215, 540, S.at(3, .55), z=9)

def devcards(S):
    S.add(pill("Stronger than they look", 56), 960, 180, S.at(0), t1=S.at(2) - .35, sound="chime")
    for i in range(25):
        kind = "knight" if i < 14 else "vp" if i < 19 else "road"
        x, y = 390 + (i % 9) * 142, 350 + (i // 9) * 190
        S.add(dev_card(kind, "", "", 118, 180), x, y, S.at(0, .3) + i * .04, t1=S.at(2) - .2, z=2, sound="card" if i % 4 == 0 else None, vol=.5)
        if i < 14: S.add(hexring(70), x, y, S.at(1) + i * .05, t1=S.at(2) - .2, z=1)
    S.add(pill("14 of 25 are Knights = 56%", 52), 960, 890, S.at(1, .5), t1=S.at(2) - .2, z=9, sound="coin")
    B = Board(660, 560, 80)
    add_board(S, B, S.at(2) - .15, S.at(2) - .15, 0, t_tok=S.at(2), tok_step=0, kind="fade")
    h = B.num.index(8); d = B.kind.index("desert"); spr = robber(52); t0 = S.at(2, .45)
    def move(cv, t):
        if t < S.at(2): return
        q = smooth(max(0, min(1, (t - t0) / 1.2)))
        a, b = B.hex[h], B.hex[d]
        paste(cv, spr, a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q - math.sin(math.pi * q) * 140)
    S.fn(move, 6); S.snd(t0, "whoosh"); S.snd(t0 + 1.2, "thud")
    S.add(dev_card("knight", "Knight", "Play it before\nyou roll"), 1500, 500, S.at(2), t1=S.at(3) - .2, z=5, sound="card")
    for i in range(3): S.add(dev_card("knight", "Knight", "", 180, 274), 1300 + i * 200, 380, S.at(3) + i * .2, z=5, sound="card")
    side(S, 580, S.at(3, .5), "Largest Army  +2", 52, color=GOLD)
    for i in range(5): S.add(dev_card("vp", "", "", 100, 152), 1270 + i * 115, 750, S.at(4) + i * .15, z=5, sound="magic", vol=.35)
    side(S, 885, S.at(4, .5), "5 hidden victory points", 46)

def harbors(S):
    B = base(S)
    side(S, 220, S.at(0), "Turn surplus into\nanything you need", 46)
    put_settle(S, B, TWIN, RED, S.at(1, .15))
    e = next(e for e, t in B.harbors if t == "lumber")
    end = min(e, key=lambda v: len(path(B, TWIN, v))); p = path(B, TWIN, end)
    step = (S.at(1, 1) - S.at(1, .35)) / max(1, len(p))
    for i in range(len(p) - 1): put_road(S, B, p[i], p[i + 1], RED, S.at(1, .35) + i * step)
    put_settle(S, B, end, RED, S.at(1, 1))
    S.add(ring(52), *B.harbor_pos(e), S.at(1, .7), z=6, pulse=.09)
    card_row(S, ("lumber", "lumber"), 1360, 520, S.at(2), w=120, h=178, step=135)
    S.add(arrow(100), 1575, 520, S.at(2, .4), z=8)
    card_row(S, ("ore",), 1730, 520, S.at(2, .6), w=120, h=178)
    S.snd(S.at(2, .7), "coin")
    side(S, 780, S.at(3), "Only worth it if you\nproduce plenty of it", 46)

def robber_scene(S):
    S.add(pill("Seven: 6 ways out of 36  =  1 in 6", 52), 960, 190, S.at(0), sound="sting")
    S.dice(960, 370, 4, 3, S.at(0), S.at(0, .5), t1=S.at(2) - .2)
    S.add(panel(1300, 330), 960, 700, S.at(1), t1=S.at(2) - .2, kind="rise")
    S.add(text("Chance of a 7 in the next 4 rolls", 46, GOLD), 960, 590, S.at(1), t1=S.at(2) - .2, z=2)
    S.add(text("about 52%", 150, (255, 140, 110), "t", 6), 960, 725, S.at(1, .4), t1=S.at(2) - .2, z=2, sound="coin", pulse=.03)
    kinds = ["lumber", "brick", "wool", "grain", "ore", "wool", "grain", "brick", "ore"]
    for i, k in enumerate(kinds):
        extra = i >= 7
        S.add(res_card(k, 130, 190), 360 + i * 150, 480, S.at(2) + i * .07, t1=S.at(2, .65) if extra else S.at(3) - .2, z=3, sound="card" if i % 3 == 0 else None)
    S.add(pill("Spend down to 7 or fewer", 54), 960, 750, S.at(2, .65), t1=S.at(3) - .2, sound="chime")
    S.add(robber(190), 620, 590, S.at(3), kind="drop", sound="thud")
    side(S, 470, S.at(3, .3), "Block the leader", 60, x=1220, w=760)
    side(S, 640, S.at(3, .65), "on their most\nvaluable tile", 52, x=1220, w=760)

def trading(S):
    rows(S, [(S.at(0), True, "Trade to build something NOW"), (S.at(1), True, "Offer your surplus, ask for what you need"),
             (S.at(2), False, "Don't feed a player close to 10 points"), (S.at(3), False, "A fair swap that gives a rival a city is a bad swap")], 240, 185)

def timing(S):
    for y, ln, kind, title, sub, msg in ((270, 0, "monopoly", "Monopoly", "", "Wait until rivals are loaded with one resource"),
                                          (550, 1, "plenty", "Year of Plenty", "", "Finish a build you couldn't otherwise make"),
                                          (830, 2, "road", "Longest Road", "", "Don't chase it too early: it can be taken back")):
        t = S.at(ln)
        S.add(panel(1640, 245), 960, y, t, kind="rise", sound="whoosh")
        S.add(dev_card(kind, title, sub, 140, 213), 270, y, t + .2, z=3, sound="card")
        S.add(text(msg, 48), 1050, y, t + .3, z=2)

def endgame(S):
    S.add(pill("Count everyone's points, including yours", 52), 960, 180, S.at(0), sound="chime")
    for i, (nm, col) in enumerate(PLAYERS):
        x = 420 + i * 360
        S.add(badge(str((5, 8, 6, 4)[i]), col, 200), x, 400, S.at(0, .2) + i * .2, t1=S.at(3) - .2, sound="pop")
        S.add(text(nm, 46), x, 540, S.at(0, .2) + i * .2, t1=S.at(3) - .2)
    S.add(city(RED, 130), 520, 730, S.at(1), t1=S.at(2) - .2, kind="drop", sound="place")
    S.add(dev_card("knight", "Knight", "", 140, 213), 820, 730, S.at(1, .3), t1=S.at(2) - .2, sound="card")
    S.add(text("+1  and  +2  =  3 points in one turn", 54, GOLD), 1350, 730, S.at(1, .6), t1=S.at(2) - .2, sound="coin")
    side(S, 760, S.at(2), "Keep quiet, then do it all at once", 52, x=960, w=1200, t1=S.at(3) - .2)
    for i in range(2): S.add(dev_card("vp", "Victory Point", "+1 point"), 800 + i * 320, 520, S.at(3, .2) + i * .3, kind="fly", frm=(960, 900), dur=.7, sound="magic")
    S.add(text("Red: 5 + 1 (city) + 2 (army) + 2 (cards) = 10!", 66, GOLD, "t", 6), 960, 830, S.at(3, .7), sound="fanfare", pulse=.03)
    S.confetti(S.at(3, .7))

def outro(S):
    rows(S, [(S.at(0, .5), None, "Count the dots"), (S.at(1), None, "Get variety"), (S.at(2), None, "Have a plan"),
             (S.at(3), None, "Mind your hand"), (S.at(4), None, "Trade smart")], 210, 140, w=1000)
    S.add(panel(1500, 260, (14, 30, 50, 245)), 960, 500, S.at(5), z=29, sound="fanfare")
    S.add(text("Good luck!", 140, GOLD, "t", 8), 960, 455, S.at(5), z=30, pulse=.03)
    S.add(text("and may your sevens be rare", 56, CREAM, "r"), 960, 570, S.at(5, .4), z=30, kind="fade")
    S.confetti(S.at(5, .3))

BUILD = dict(intro=intro, odds=odds, spots=spots, variety=variety, second=second, plans=plans, expand=expand, cities=cities, devcards=devcards,
             harbors=harbors, robber=robber_scene, trading=trading, timing=timing, endgame=endgame, outro=outro)
