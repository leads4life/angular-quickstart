"""Shared tabletop, player seats, HUD and layout for every Mille Bornes scene (keeps visual continuity)."""
import math
import skia
from engine import gfx
from engine.gfx import rrect, circle, text, paint, Group, W, H
from engine.ease import prog, window, clamp, lerp
from engine.cards import draw_card, CARD_W, CARD_H
from . import faces

TABLE_SCALE = 0.75          # cards lying on the table
HAND_SCALE = 0.68

PLAYERS = {
    # name: colour, seat plate position, hand centre, hand rotation (deg), tableau origin, tableau rotation, scale
    "Maya": dict(color="#ff6b5b", plate=(1290, 1000), hand=(960, 965), hand_rot=0,
                 tab=(960, 760), tab_rot=0, tab_scale=0.72),
    "Leo": dict(color="#3ab0ff", plate=(150, 860), hand=(122, 540), hand_rot=90,
                tab=(395, 540), tab_rot=90, tab_scale=0.56),
    "Sam": dict(color="#ffc23d", plate=(1770, 860), hand=(1798, 540), hand_rot=-90,
                tab=(1525, 540), tab_rot=-90, tab_scale=0.56),
}
TURN_ORDER = ["Maya", "Leo", "Sam"]   # clockwise; Sam deals, so Maya (dealer's left) starts
DEALER = "Sam"
DRAW_PILE = (885, 430)
DISCARD = (1035, 430)

# tableau slots relative to tableau origin (player facing 'up'), in table-card units
TAB_SLOTS = {
    "safety": (-470, 0, 2.0),     # x, y, width in cards
    "speed": (-235, 0, 1.0),
    "battle": (-75, 0, 1.0),
    "distance": (250, 0, 3.8),
}
TAB_LABELS = {"safety": "SAFETY AREA", "speed": "SPEED PILE", "battle": "BATTLE PILE", "distance": "DISTANCE ROW"}

FACE, BACK = faces.face, faces.back_painter


def to_world(player, lx, ly):
    """Tableau-local point -> screen point."""
    p = PLAYERS[player]
    ox, oy = p["tab"]
    s = p["tab_scale"]
    a = math.radians(p["tab_rot"])
    x, y = lx * s, ly * s
    return ox + x * math.cos(a) - y * math.sin(a), oy + x * math.sin(a) + y * math.cos(a)


def hand_slot(player, i, n=6, spread=58):
    """Screen position + rotation of the i-th card in a player's face-down hand fan."""
    p = PLAYERS[player]
    hx, hy = p["hand"]
    off = (i - (n - 1) / 2) * spread
    fan = (i - (n - 1) / 2) * 4.0
    a = math.radians(p["hand_rot"])
    return (hx + off * math.cos(a), hy + off * math.sin(a)), p["hand_rot"] + fan


# ------------------------------------------------------------------------------------------- background
def background(c):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#2a1d17", shader=gfx.linear_grad(0, 0, 0, H, ["#3b2a22", "#21160f"])))
    m = 26
    # felt
    felt = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(m, m, W - 2 * m, H - 2 * m), 46, 46)
    c.drawRRect(felt, paint("#1d5a4d", shader=gfx.radial_grad(W / 2, H / 2 - 40, 1150, ["#2b7c69", "#1c5a4c", "#123d34"], [0, 0.6, 1])))
    c.drawRRect(felt, paint("#0c2a24", 0.9, stroke=6))
    inner = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(m + 14, m + 14, W - 2 * m - 28, H - 2 * m - 28), 36, 36)
    c.drawRRect(inner, paint("#d9b86c", 0.22, stroke=2))
    # faint decorative road loop around the table centre
    road = skia.Path()
    road.addOval(skia.Rect.MakeXYWH(W / 2 - 560, H / 2 - 330, 1120, 610))
    c.drawPath(road, paint("#000000", 0.07, stroke=60))
    d = paint("#f2e6b8", 0.08, stroke=4)
    d.setPathEffect(skia.DashPathEffect.Make([26, 22], 0))
    c.drawPath(road, d)


# ------------------------------------------------------------------------------------------- seats
def plate(c, name, a=1.0, glow=0.0, tag=None, tag_a=0.0):
    if a <= 0.003:
        return
    p = PLAYERS[name]
    x, y = p["plate"]
    col = p["color"]
    w = 210
    with Group(c, 0, 0, a=a):
        if glow > 0:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2 - 8, y - 38, w + 16, 76), 38, 38),
                        paint(col, 0.55 * glow, blur=14))
        gfx.shadow_rrect(c, x - w / 2, y - 30, w, 60, 30, 0.35, 8, 4)
        rrect(c, x - w / 2, y - 30, w, 60, 30, "#fbf7ee")
        rrect(c, x - w / 2, y - 30, w, 60, 30, col, stroke=4)
        circle(c, x - w / 2 + 32, y, 22, col)
        _car_glyph(c, x - w / 2 + 32, y, 0.55)
        text(c, name, x + 18, y, 28, "#1f2433", "extrabold")
        if tag and tag_a > 0:
            with Group(c, x, y - 52, 0, 0.8 + 0.2 * tag_a, a=tag_a):
                tw = gfx.text_width(tag, 20, "black") + 30
                rrect(c, -tw / 2, -17, tw, 34, 17, col)
                text(c, tag, 0, 0, 20, "#1f2433", "black", tracking=1)


def _car_glyph(c, x, y, s):
    with Group(c, x, y, 0, s):
        rrect(c, -26, -6, 52, 20, 8, "#ffffff")
        rrect(c, -14, -18, 28, 16, 7, "#ffffff")
        circle(c, -14, 15, 7, "#1f2433")
        circle(c, 14, 15, 7, "#1f2433")


def dealer_chip(c, a=1.0):
    if a <= 0.003:
        return
    x, y = PLAYERS[DEALER]["plate"]
    x -= 70
    y -= 70
    with Group(c, x, y, 0, 0.7 + 0.3 * a, a=a):
        circle(c, 0, 4, 30, "#000000", 0.3)
        circle(c, 0, 0, 30, "#fbf7ee")
        circle(c, 0, 0, 30, "#1f2433", stroke=4)
        text(c, "DEALER", 0, 0, 11.5, "#1f2433", "black", tracking=0.6)


# ------------------------------------------------------------------------------------------- piles & zones
def stack(c, x, y, n, scale=TABLE_SCALE, rot=0.0, a=1.0, top_face=None):
    """Draw a squared-up face-down pile with visible thickness."""
    if a <= 0.003 or n <= 0:
        return
    layers = min(12, max(1, n // 8 + 1))
    for i in range(layers):
        off = (layers - 1 - i) * 2.2
        draw_card(c, x + off * 0.4, y + off, FACE, BACK, None, rot=rot, scale=scale, flip=0, alpha=a)
    if top_face is not None:
        draw_card(c, x, y, FACE, BACK, top_face, rot=rot, scale=scale, flip=1, alpha=a)


def zone(c, x, y, w_cards, label, rot=0.0, scale=1.0, a=1.0, col="#f2e6b8", label_a=None, hi=0.0):
    if a <= 0.003:
        return
    w = CARD_W * TABLE_SCALE * w_cards + 16
    h = CARD_H * TABLE_SCALE + 16
    with Group(c, x, y, rot, scale, a=a):
        if hi > 0:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 - 6, -h / 2 - 6, w + 12, h + 12), 18, 18),
                        paint("#ffd54a", 0.5 * hi, blur=12))
        rrect(c, -w / 2, -h / 2, w, h, 14, "#000000", 0.16)
        p = paint(col, 0.75, stroke=3)
        p.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 14, 14), p)
        la = a if label_a is None else label_a
        if label and la > 0:
            text(c, label, 0, 0, 22, col, "black", a=la, tracking=1.2, max_w=w - 16)


# ------------------------------------------------------------------------------------------- HUD
def step_chip(c, t, number, title, t_in=0.15, t_out=None):
    a = prog(t, t_in, 0.5, "out")
    if t_out is not None:
        a *= 1 - prog(t, t_out, 0.4)
    if a <= 0.003:
        return
    x = 60 - 30 * (1 - a)
    with Group(c, x, 62, a=a):
        w = gfx.text_width(title, 30, "extrabold") + 110
        gfx.shadow_rrect(c, 0, -32, w, 64, 32, 0.4, 10, 5)
        rrect(c, 0, -32, w, 64, 32, "#fbf7ee")
        circle(c, 32, 0, 24, "#e5484d")
        text(c, str(number), 32, 0, 26, "#ffffff", "black")
        text(c, title, 70, 0, 30, "#1f2433", "extrabold", align="left")


def banner(c, t, t0, t1, line1, line2=None, y=150, col="#e5484d"):
    a = window(t, t0 + 0.2, t1 - 0.2, 0.2)
    if a <= 0.003:
        return
    s = 0.85 + 0.15 * prog(t, t0, 0.35, "back")
    w = max(gfx.text_width(line1, 34, "black"), gfx.text_width(line2 or "", 26, "bold")) + 80
    h = 104 if line2 else 70
    with Group(c, W / 2, y, 0, s, a=a):
        gfx.shadow_rrect(c, -w / 2, -h / 2, w, h, 22, 0.45, 12, 6)
        rrect(c, -w / 2, -h / 2, w, h, 22, col)
        if line2:
            text(c, line1, 0, -18, 34, "#ffffff", "black", tracking=1)
            text(c, line2, 0, 24, 26, "#fff4e0", "bold")
        else:
            text(c, line1, 0, 0, 34, "#ffffff", "black", tracking=1)


def count_badge(c, x, y, value, label="cards", a=1.0, pulse=0.0, col="#1f2433"):
    if a <= 0.003:
        return
    s = 1 + 0.18 * pulse
    with Group(c, x, y, 0, s, a=a):
        gfx.shadow_rrect(c, -78, -40, 156, 80, 40, 0.4, 10, 5)
        rrect(c, -78, -40, 156, 80, 40, "#fbf7ee")
        rrect(c, -78, -40, 156, 80, 40, col, stroke=4)
        text(c, str(value), 0, -9, 40, col, "black")
        text(c, label.upper(), 0, 24, 15, "#5b6271", "black", tracking=1.5)


def caption_tag(c, x, y, s, a=1.0, col="#fbf7ee", fg="#1f2433", size=22):
    if a <= 0.003:
        return
    w = gfx.text_width(s, size, "black") + 34 + max(0, len(s) - 1)
    with Group(c, x, y, a=a):
        gfx.shadow_rrect(c, -w / 2, -21, w, 42, 21, 0.35, 8, 4)
        rrect(c, -w / 2, -21, w, 42, 21, col)
        text(c, s, 0, 0, size, fg, "black", tracking=1)


def pulse(t, t0, dur=0.45):
    """0->1->0 bump starting at t0."""
    if t < t0 or t > t0 + dur:
        return 0.0
    return math.sin(math.pi * (t - t0) / dur)


# ------------------------------------------------------------------------------------------- camera
class Camera:
    """World-space camera: centre (cx, cy) and zoom, keyframed. Use as context manager around world drawing."""

    def __init__(self, keys=None):
        from engine.ease import Track
        self.track = Track(keys or [(0, (W / 2, H / 2, 1.0))])

    def view(self, t):
        cx, cy, z = self.track(t)
        hw, hh = W / (2 * z), H / (2 * z)
        cx = min(max(cx, hw), W - hw)
        cy = min(max(cy, hh), H - hh)
        return cx, cy, z

    def apply(self, c, t):
        cx, cy, z = self.view(t)
        c.save()
        c.translate(W / 2, H / 2)
        c.scale(z, z)
        c.translate(-cx, -cy)

    @staticmethod
    def restore(c):
        c.restore()


# ------------------------------------------------------------------------------------------- overlays
def dim(c, a, col="#07130f"):
    if a > 0.003:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(col, 0.72 * a))


def panel(c, x, y, w, h, a=1.0, title=None, col="#fbf7ee", title_col="#1f2433", tag=None):
    if a <= 0.003:
        return
    s = 0.94 + 0.06 * a
    with Group(c, x, y, 0, s, a=a):
        gfx.shadow_rrect(c, -w / 2, -h / 2, w, h, 28, 0.5, 18, 10)
        rrect(c, -w / 2, -h / 2, w, h, 28, col)
        if title:
            text(c, title, 0, -h / 2 + 46, 38, title_col, "black", tracking=0.5)
        if tag:
            tw = gfx.text_width(tag, 18, "black") + 28
            rrect(c, w / 2 - tw - 24, -h / 2 + 28, tw, 36, 18, "#1f2433")
            text(c, tag, w / 2 - 24 - tw / 2, -h / 2 + 46, 18, "#ffd54a", "black", tracking=1)


def card_at(c, x, y, name, scale=1.0, rot=0.0, a=1.0, glow=None, glow_a=0.0, flip=1.0, lift=0.0):
    sp = faces.spec(name) if name is not None else None
    draw_card(c, x, y, FACE, BACK, sp, rot=rot, scale=scale, flip=flip if sp else 0, alpha=a,
              glow=glow, glow_a=glow_a, lift=lift)


# ------------------------------------------------------------------------------------------- trip tracker
STATUS_COL = {"ROLLING": "#2a9d63", "STOPPED": "#8a93a6"}


def status_of(st):
    """Derive a player's driving status from their tableau state (rulebook pp.6–8)."""
    hz = {"Stop", "Out of Gas", "Flat Tire", "Accident"}
    top = st["battle"][-1] if st["battle"] else None
    row = any(n == "Right of Way" for n, _ in st["safety"])
    limited = bool(st["speed"]) and st["speed"][-1] == "Speed Limit" and not row
    if top in hz:
        s = top.upper()
    elif top == "Roll" or row:
        s = "ROLLING"
    else:
        s = "STOPPED"
    return s, limited


def tracker(c, states, t, a=1.0, target=700, miles_override=None, shake=None, flags=None):
    """Top-right panel: one lane per player with a car that drives to its mileage."""
    if a <= 0.003:
        return
    x0, y0, w, lane = 1395, 34, 490, 56
    with Group(c, 0, 0, a=a):
        gfx.shadow_rrect(c, x0, y0, w, 3 * lane + 52, 22, 0.45, 12, 6)
        rrect(c, x0, y0, w, 3 * lane + 52, 22, "#fbf7ee")
        text(c, "TRIP", x0 + 22, y0 + 24, 17, "#5b6271", "black", align="left", tracking=1.5)
        text(c, f"TARGET {target}", x0 + w - 22, y0 + 24, 17, "#e5484d", "black", align="right", tracking=1)
        for i, pl in enumerate(TURN_ORDER):
            st = states[pl]
            miles = st["miles"] if miles_override is None else miles_override.get(pl, st["miles"])
            col = PLAYERS[pl]["color"]
            ly = y0 + 64 + i * lane
            text(c, pl, x0 + 22, ly, 20, "#1f2433", "extrabold", align="left")
            bx, bw = x0 + 108, 212
            rrect(c, bx, ly - 6, bw, 12, 6, "#dfe3ea")
            frac = min(1.0, miles / target)
            rrect(c, bx, ly - 6, max(12, bw * frac), 12, 6, col)
            # 700 flag
            gfx.line(c, bx + bw, ly - 16, bx + bw, ly + 12, "#1f2433", 3)
            cx = bx + bw * frac
            jit = 0.0
            if shake and pl in shake:
                jit = math.sin(t * 60) * 3 * shake[pl]
            with Group(c, cx + jit, ly - 2, 0, 0.62):
                rrect(c, -26, -6, 52, 20, 8, col)
                rrect(c, -14, -18, 28, 16, 7, col)
                rrect(c, -9, -14, 18, 9, 3, "#ffffff", 0.8)
                circle(c, -14, 15, 7, "#1f2433")
                circle(c, 14, 15, 7, "#1f2433")
            text(c, f"{int(round(miles))}", x0 + w - 108, ly, 22, "#1f2433", "black", align="right")
            s, lim = status_of(st)
            scol = STATUS_COL.get(s, "#e5484d")
            sw = 86
            rrect(c, x0 + w - 100, ly - 13, sw, 26, 13, scol)
            label = {"ROLLING": "GO", "STOPPED": "STOP"}.get(s, "HAZARD")
            if lim and s == "ROLLING":
                label = "≤ 50"
                rrect(c, x0 + w - 100, ly - 13, sw, 26, 13, "#e0a21b")
            text(c, label, x0 + w - 100 + sw / 2, ly, 15, "#ffffff", "black", tracking=1)
