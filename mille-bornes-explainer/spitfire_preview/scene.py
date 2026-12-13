"""Spitfire Mk II steps 1-3: original 2D vector animation (plan view + side view), no Revell artwork."""
import math
import skia
from engine import gfx
from engine.gfx import Group, text, rrect, circle, paint, line, poly, W, H
from engine.ease import prog, window, clamp, lerp, Track

MAT = "#2e6a57"
INK = "#1d2330"
PANEL = "#b9c3d1"
PANEL_HI = "#e3e9f1"
BASE = "#59657a"
BASE_DK = "#3f495b"
ACCENT = "#ffb43a"
GOOD = "#47d17a"
CX, CY = 960, 520
S = 1.18          # plan-view scale


def _ellipse(): 
    p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(-500, -150, 1000, 300)); return p


def _rect(x, y, w, h):
    p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x, y, w, h)); return p


_P = {}


def paths():
    if _P:
        return _P
    e = _ellipse()
    _P["wingL"] = skia.Op(e, _rect(-600, -300, 410, 600), skia.PathOp.kIntersect_PathOp)
    _P["wingR"] = skia.Op(e, _rect(190, -300, 410, 600), skia.PathOp.kIntersect_PathOp)
    fus = skia.Path(); fus.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-42, -215, 84, 470), 40, 40))
    _P["base"] = skia.Op(e, fus, skia.PathOp.kUnion_PathOp)
    return _P


def mat(c):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#1b2230", shader=gfx.linear_grad(0, 0, 0, H, ["#262e3f", "#161c28"])))
    x, y, w, h = 56, 118, W - 112, H - 190
    gfx.shadow_rrect(c, x, y, w, h, 34, 0.5, 18, 10)
    rrect(c, x, y, w, h, 34, MAT, shader=gfx.radial_grad(W / 2, H / 2, 1100, ["#37806a", "#2e6a57", "#245646"], [0, 0.6, 1]))
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 34, 34), True)
    for gx in range(x, x + w, 60):
        line(c, gx, y, gx, y + h, "#ffffff", 1.2, 0.07)
    for gy in range(y, y + h, 60):
        line(c, x, gy, x + w, gy, "#ffffff", 1.2, 0.07)
    c.restore()
    rrect(c, x, y, w, h, 34, "#0e1a16", 0.8, stroke=5)


def part(c, path, fill, hi, a=1.0, shadow=0.0, lines=True):
    """Draw a moulded plastic part from a path, with soft drop shadow (shadow = lift height in px)."""
    if shadow > 0:
        c.save(); c.translate(0, shadow * 0.6 + 8)
        c.drawPath(path, paint("#000000", 0.30 * a, blur=6 + shadow * 0.18)); c.restore()
    b = path.getBounds()
    c.drawPath(path, paint(fill, a, shader=gfx.linear_grad(0, b.top(), 0, b.bottom(), [hi, fill])))
    c.drawPath(path, paint("#10151f", 0.85 * a, stroke=3))


def wing_lines(c, side, a):
    """Original panel-line detail on an upper wing half."""
    sg = -1 if side == "L" else 1
    for k in range(3):
        xx = sg * (250 + 80 * k)
        line(c, xx, -100 + 18 * k, xx, 96 - 18 * k, "#10151f", 2, 0.22 * a)
    line(c, sg * 210, 40, sg * 480, 14, "#10151f", 2, 0.22 * a)


def draw_base(c, a=1.0, glow=0.0):
    P = paths()
    part(c, P["base"], BASE, "#7a869b", a)
    for sx in (-1, 1):                                  # wheel wells
        with Group(c, sx * 128, 36, sx * 8):
            c.drawOval(skia.Rect.MakeXYWH(-34, -70, 68, 140), paint(BASE_DK, a))
            c.drawOval(skia.Rect.MakeXYWH(-34, -70, 68, 140), paint("#10151f", 0.7 * a, stroke=3))
    slot = skia.Rect.MakeXYWH(-38, -80, 76, 118)         # cockpit slot
    c.drawRRect(skia.RRect.MakeRectXY(slot, 14, 14), paint("#222a38", a))
    c.drawRRect(skia.RRect.MakeRectXY(slot, 14, 14), paint(ACCENT if glow > 0 else "#10151f", (0.35 + 0.65 * glow) * a, stroke=3 + 3 * glow))


def draw_wing(c, side, a=1.0, lift=0.0):
    P = paths()
    part(c, P["wingL" if side == "L" else "wingR"], PANEL, PANEL_HI, a, shadow=lift)
    wing_lines(c, side, a)


def seat_side(c, a=1.0):
    """Cockpit seat (part 9) in side view, facing right."""
    body = "#8d9a85"
    rrect(c, -78, -150, 34, 190, 14, body, a); rrect(c, -78, 6, 170, 38, 12, body, a)
    rrect(c, -48, -118, 22, 84, 8, "#6f7c68", a)
    for r in (rrect,):
        r(c, -78, -150, 34, 190, 14, "#10151f", 0.8 * a, stroke=3)
        r(c, -78, 6, 170, 38, 12, "#10151f", 0.8 * a, stroke=3)


def pilot_side(c, a=1.0):
    """Pilot (part 8), original cartoon figure, seated, facing right. Origin = seat cushion top centre."""
    c.save()
    rrect(c, -40, -16, 130, 30, 14, "#5b6a45", a)                          # thighs
    rrect(c, 60, -10, 28, 78, 12, "#5b6a45", a)                           # shin
    rrect(c, 52, 56, 56, 22, 10, "#2c2f38", a)                            # boot
    with Group(c, -34, -20, -8):
        rrect(c, -20, -110, 52, 106, 20, "#6c7a4a", a)                    # torso
        rrect(c, -20, -110, 52, 106, 20, "#10151f", 0.7 * a, stroke=3)
    rrect(c, 4, -86, 74, 22, 11, "#6c7a4a", a)                            # arm to stick
    circle(c, -2, -140, 30, "#f0c8a0", a)                                  # head
    c.drawArc(skia.Rect.MakeXYWH(-34, -176, 64, 64), 180, 200, False, paint("#b5834a", a))   # helmet
    rrect(c, 4, -148, 30, 16, 8, "#2b3a4f", a)                            # goggles
    circle(c, 12, -142, 4, "#bfe6ff", a)
    c.restore()


def seat_plan(c, a=1.0, scale=1.0):
    """Seat + pilot seen from above, sized to fit the slot."""
    with Group(c, 0, 0, 0, scale, a=a):
        rrect(c, -34, -56, 68, 108, 14, "#8d9a85")
        rrect(c, -34, -56, 68, 108, 14, "#10151f", 0.8, stroke=3)
        rrect(c, -30, -44, 60, 26, 10, "#6c7a4a")                         # shoulders
        circle(c, 0, -26, 15, "#b5834a")                                   # helmet from above
        rrect(c, -10, 2, 20, 44, 8, "#5b6a45")                             # legs forward
    return


def label(c, x, y, tx, ty, s, a, size=34):
    """Part-number callout: dot on part, leader to a numbered badge."""
    if a <= 0.01:
        return
    line(c, x, y, tx, ty, "#ffffff", 3, 0.85 * a)
    circle(c, x, y, 7, ACCENT, a)
    with Group(c, tx, ty, 0, 0.8 + 0.2 * a, a=a):
        circle(c, 0, 0, 33, "#fbf7ee"); circle(c, 0, 0, 33, INK, stroke=4)
        text(c, s, 0, 0, size, INK, "black")


def chip(c, a, num, title):
    if a <= 0.01:
        return
    with Group(c, 90 - 30 * (1 - a), 74, a=a):
        w = gfx.text_width(title, 32, "extrabold") + 128
        gfx.shadow_rrect(c, 0, -34, w, 68, 34, 0.4, 10, 5)
        rrect(c, 0, -34, w, 68, 34, "#fbf7ee")
        circle(c, 36, 0, 27, "#e5484d")
        text(c, str(num), 36, 0, 30, "#ffffff", "black")
        text(c, title, 78, 0, 32, INK, "extrabold", align="left")


def ring(c, x, y, t, t0, col="#ffffff", r0=30, r1=170):
    p = (t - t0) / 0.6
    if 0 <= p <= 1:
        circle(c, x, y, lerp(r0, r1, 1 - (1 - p) ** 3), col, 0.7 * (1 - p), stroke=6 * (1 - p) + 1)


def check(c, x, y, t, t0):
    p = prog(t, t0, 0.45, "back")
    if p <= 0.01:
        return
    with Group(c, x, y, 0, p, a=min(1, p)):
        circle(c, 0, 0, 40, GOOD); circle(c, 0, 0, 40, "#0f3b22", stroke=4)
        pth = skia.Path(); pth.moveTo(-17, 2); pth.lineTo(-5, 15); pth.lineTo(19, -14)
        c.drawPath(pth, paint("#ffffff", 1.0, stroke=9))


class Scene:
    number = 1

    def __init__(self, tl, dim_dots=True):
        self.tl = tl
        w = tl.word
        s = tl.start
        T = {}
        T["lift"] = s("b")                      # wings rise off the base
        T["l13"] = w("b", "thirteen"); T["l12"] = w("b", "twelve")
        T["l7"] = w("c", "base")
        T["drop1"] = w("c", "onto"); T["land1"] = T["drop1"] + 0.85
        T["step2"] = s("d") - 0.2
        T["l9"] = w("d", "seat"); T["l8"] = w("d", "eight")
        T["drop2"] = w("d", "into"); T["land2"] = T["drop2"] + 0.8
        T["step3"] = s("e") - 0.15
        T["tip0"] = s("d2"); T["tip1"] = tl.end("d2")
        T["seatup"] = w("e", "drop")
        T["slot"] = w("e", "slot")
        T["drop3"] = w("e", "middle") - 0.25; T["land3"] = T["drop3"] + 0.8
        T["end"] = 1e9
        T["fus"] = 1e9
        self.T = T
        self.dur = tl.duration

    # --------------------------------------------------------------- SFX
    def sfx(self):
        T = self.T
        return [(T["lift"] + 0.1, "swish", -4, 11),
                (T["l13"], "pop", -4), (T["l12"], "pop", -4), (T["l7"], "pop", -4),
                (T["drop1"] + 0.05, "swish", -5, 12), (T["land1"], "thud", -2),
                (T["step2"], "whoosh", -6), (T["l9"], "pop", -4), (T["l8"], "pop", -4),
                (T["land2"], "thud", -3), (T["land2"] + 0.35, "ding", -6),
                (T["step3"], "whoosh", -6), (T["seatup"], "swish", -5, 13),
                (T["land3"], "thud", -2), (T["land3"] + 0.4, "ding", -3)]

    # --------------------------------------------------------------- state
    def assembly(self, t):
        """Plan-view assembly transform: (dx, dy, scale, alpha). Parks small during step 2."""
        T = self.T
        k = Track([(T["step2"] - 0.1, (0, 0, 1.0, 1.0)), (T["step2"] + 0.7, (-1.0, 330, 0.5, 0.0), "inout"),
                   (T["step3"] - 0.1, (-1.0, 330, 0.5, 0.0)), (T["step3"] + 0.8, (0, 0, 1.0, 1.0), "out")])
        v = k(t)
        return v

    def draw(self, c, t):
        T = self.T
        mat(c)
        # slow push-in for life
        z = 1.0 + 0.025 * (t / self.dur)
        c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)

        # ---- plan-view assembly (steps 1 & 3) -------------------------------------------
        dx, dy, sc, al = self.assembly(t)
        if t < T["step2"] + 0.9 or t > T["step3"] - 0.2:
            bob = math.sin(t * 2.4) * 5
            # wing lift/lower: 0 assembled -> -190 hovering -> 0 landed
            hover = Track([(T["lift"] - 0.3, 0.0), (T["lift"] + 0.9, 190.0, "back"),
                           (T["drop1"] - 0.05, 190.0), (T["land1"], 0.0, "in")])
            h = hover(t)
            pre = t < T["lift"] - 0.3
            with Group(c, CX + dx, CY + dy, 0, S * sc * (1 + pulse(t, T["land1"]) + pulse(t, T["land3"])), a=al):
                glow = window(t, T["slot"], T["land3"], 0.2) if t > T["step3"] else 0.0
                draw_base(c, glow=glow)
                # seat dropped in during step 3
                if t >= T["land3"]:
                    with Group(c, 0, -21):
                        seat_plan(c, 1.0, 1.0)
                for side, sg in (("L", -1), ("R", 1)):
                    hb = (bob if 0 < h else 0) * (1 if h > 100 else 0)
                    off = -h + (hb if h > 20 else 0)
                    with Group(c, sg * (h * 0.18), off):
                        draw_wing(c, side, 1.0, lift=min(h, 190) * 0.55)
                # guide arrows while hovering
                if 120 < h and t < T["land1"]:
                    ga = clamp((h - 120) / 60) * window(t, T["lift"] + 0.5, T["land1"] - 0.2, 0.2)
                    for sg in (-1, 1):
                        line(c, sg * 360, -100, sg * 360, 90, ACCENT, 6, ga * 0.9)
                        c.drawPath(poly([(sg * 360 - 18, 78), (sg * 360 + 18, 78), (sg * 360, 112)]), paint(ACCENT, ga))
            # labels (plan view, step 1)
            la = window(t, T["l13"], T["step2"] - 0.2, 0.2)
            if la > 0:
                lh = Track([(T["lift"] - 0.3, 0.0), (T["lift"] + 0.9, 190.0, "back"), (T["drop1"] - 0.05, 190.0), (T["land1"], 0.0, "in")])(t)
                y_w = CY - lh * S
                label(c, CX - 330 * S, y_w + 10 * S, CX - 560, CY - 330, "13", prog(t, T["l13"], 0.3, "back") * la)
                label(c, CX + 330 * S, y_w + 10 * S, CX + 560, CY - 330, "12", prog(t, T["l12"], 0.3, "back") * la)
                label(c, CX + 0, CY + 190 * S, CX + 360, CY + 330, "7", prog(t, T["l7"], 0.3, "back") * la)
            ring(c, CX - 330 * S, CY, t, T["land1"], "#ffffff", 40, 200)
            ring(c, CX + 330 * S, CY, t, T["land1"], "#ffffff", 40, 200)
            if t > T["land1"] + 0.3 and t < T["step2"]:
                check(c, CX, CY - 300, t, T["land1"] + 0.35)

        # ---- step 2: pilot + seat, side view ---------------------------------------------
        a2 = window(t, T["step2"] + 0.5, T["step3"] - 0.1, 0.3)
        if a2 > 0.01:
            bob = math.sin(t * 2.6) * 6
            drop = Track([(T["step2"] + 0.5, 80.0), (T["step2"] + 1.1, 80.0, "back"), (T["drop2"] - 0.05, 80.0), (T["land2"], 0.0, "in")])(t)
            with Group(c, CX, CY + 110, 0, 1.8, a=a2):
                draw_side_ground(c)
                seat_side(c)
                bb = bob if drop > 35 else 0
                with Group(c, 0, -drop + bb + 8):
                    pilot_side(c)
                if drop > 30:
                    ga = clamp((drop - 30) / 30)
                    line(c, 6, -150, 6, -30, ACCENT, 4, ga * 0.9)
                    c.drawPath(poly([(-6, -42), (18, -42), (6, -18)]), paint(ACCENT, ga))
            lb = window(t, T["l9"], T["step3"] - 0.3, 0.2)
            label(c, CX - 140, CY + 172, CX - 420, CY + 260, "9", prog(t, T["l9"], 0.3, "back") * lb)
            lh = Track([(T["step2"] + 0.5, 80.0), (T["step2"] + 1.1, 80.0), (T["drop2"] - 0.05, 80.0), (T["land2"], 0.0, "in")])(t)
            label(c, CX - 50, CY - 1.8 * lh - 4, CX + 330, CY - 300, "8", prog(t, T["l8"], 0.3, "back") * lb)
            ring(c, CX, CY + 190, t, T["land2"], "#ffffff", 40, 220)
            if T["land2"] + 0.3 < t < T["step3"]:
                check(c, CX + 330, CY + 250, t, T["land2"] + 0.35)

        # ---- step 3: seat assembly drops into the slot ------------------------------------
        if T["step3"] + 0.4 < t < T["land3"] + 0.02:
            up = Track([(T["seatup"] - 0.1, 0.0), (T["seatup"] + 0.55, 210.0, "back"), (T["drop3"], 210.0), (T["land3"], 0.0, "in")])(t)
            ap = prog(t, T["seatup"] - 0.1, 0.25, "out")
            with Group(c, CX, CY - 21 * S - up, 0, S, a=ap):
                seat_plan(c, 1.0, 1.0 + 0.25 * (up / 210))
            if up > 80:
                ga = clamp((up - 80) / 60)
                line(c, CX, CY - 140, CX, CY - 40, ACCENT, 6, ga * 0.9)
                c.drawPath(poly([(CX - 18, CY - 52), (CX + 18, CY - 52), (CX, CY - 20)]), paint(ACCENT, ga))
        if t > T["land3"]:
            ring(c, CX, CY - 20, t, T["land3"], ACCENT, 30, 190)
            check(c, CX + 330, CY - 250, t, T["land3"] + 0.35)

        c.restore()

        # ---- title card + header chips -------------------------------------------------------
        ta = 0.0
        if ta > 0.01:
            with Group(c, 0, 0, a=ta):
                c.drawRect(skia.Rect.MakeWH(W, H), paint("#0b0f18", 0.45))
                text(c, "SUPERMARINE SPITFIRE Mk II", W / 2, 270 - 20 * (1 - prog(t, 0.2, 0.7, "out")), 84, "#ffffff", "black", shadow=0.8, tracking=3)
                text(c, "BUILD PREVIEW  ·  STEPS 1–3", W / 2, 350, 40, ACCENT, "extrabold", tracking=6, a=prog(t, 0.6, 0.6, "out"))
        for (t0, t1, n, title) in ((T["lift"] - 0.2, T["step2"], 1, "Upper wing panels"),
                                   (T["step2"] + 0.3, T["step3"], 2, "Pilot into seat"),
                                   (T["step3"] + 0.3, self.dur - 0.1, 3, "Seat into wing base")):
            chip(c, window(t, t0, t1, 0.25), n, title)
        tip(c, window(t, T["tip0"], T["tip1"], 0.25), "Paint the pilot and cockpit before gluing")
        # progress dots
        for i in range(5):
            done = [T["land1"], T["land2"], T["land3"], 1e9, 1e9][i]
            on = 1.0 if t >= done else 0.0
            circle(c, W - 250 + i * 44, 74, 13, GOOD if on else "#ffffff", 1.0 if on else 0.25)
        # end card
        ea = prog(t, T["end"], 0.5, "out")
        if ea > 0.01:
            with Group(c, 0, 0, a=ea):
                c.drawRect(skia.Rect.MakeWH(W, H), paint("#0b0f18", 0.8 * ea))
                text(c, "NEXT: FUSELAGE HALVES", W / 2, 470, 78, "#ffffff", "black", shadow=0.8, tracking=3)
                text(c, "steps 4 and 5", W / 2, 548, 40, ACCENT, "extrabold", tracking=5)
                # little fly-by
                fx = lerp(-300, W + 300, prog(t, T["end"] + 0.4, 2.4, "linear"))
                with Group(c, fx, 760, 0, 0.35):
                    part(c, paths()["base"], BASE, "#7a869b", 1.0)
                    part(c, paths()["wingL"], PANEL, PANEL_HI, 1.0); part(c, paths()["wingR"], PANEL, PANEL_HI, 1.0)
                for k in range(5):
                    line(c, fx - 200 - k * 70, 760 + (k - 2) * 26, fx - 120 - k * 70, 760 + (k - 2) * 26, "#ffffff", 5, 0.25)
        # footer
        footer(c)


def tip(c, a, msg):
    """Beginner tip pill along the bottom of the mat."""
    if a <= 0.01:
        return
    w = gfx.text_width(msg, 30, "extrabold") + 200
    with Group(c, W / 2, 950 + 16 * (1 - a), 0, 1, a=a):
        gfx.shadow_rrect(c, -w / 2, -36, w, 72, 36, 0.45, 12, 6)
        rrect(c, -w / 2, -36, w, 72, 36, "#fbf7ee")
        rrect(c, -w / 2 + 8, -28, 96, 56, 28, ACCENT)
        text(c, "TIP", -w / 2 + 56, 0, 28, INK, "black", tracking=3)
        text(c, msg, -w / 2 + 116, 0, 30, INK, "extrabold", align="left")


def pulse(t, t0):
    """Small settle bounce after a part lands (scale offset)."""
    d = t - t0
    return 0.022 * math.exp(-d * 9) * math.sin(d * 28) if d >= 0 else 0.0


def footer(c):
    text(c, "Unofficial animated walkthrough · parts and steps follow Revell kit H-50 instructions · not affiliated with Revell",
         W / 2, H - 34, 22, "#ffffff", "medium", a=0.55)


def draw_side_ground(c):
    line(c, -240, 52, 260, 52, "#ffffff", 3, 0.18)
