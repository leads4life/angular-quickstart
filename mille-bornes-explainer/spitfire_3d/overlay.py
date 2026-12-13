"""Composite 2D overlays (title, chips, part-number badges, labels, tips, outro cards, footer, scene dips) onto the Blender frames.
Anchors for badges/labels come from the per-frame metadata written by scene3d_full.py."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import timeline
from engine.ease import window, prog, lerp, clamp

W, H, SS = 1280, 720, 2
FD = os.path.join(os.path.dirname(HERE), "assets", "fonts")
_f = {}


def font(w, size):
    k = (w, size)
    if k not in _f:
        _f[k] = ImageFont.truetype(os.path.join(FD, f"Inter-{w}.otf"), int(size * SS))
    return _f[k]


ACC = (255, 180, 58); INK = (31, 36, 51); GOOD = (71, 209, 122); CREAM = (251, 247, 238)


class Canvas:
    def __init__(self):
        self.im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def text(self, xy, s, w="ExtraBold", size=28, fill=(255, 255, 255), a=1.0, anchor="mm", shadow=True, tracking=0):
        x, y = xy[0] * SS, xy[1] * SS
        if tracking:
            s = (" " * 0).join(s)
        if shadow:
            lay = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((x, y + 3 * SS), s, font=font(w, size), fill=(0, 0, 0, int(150 * a)), anchor=anchor)
            self.im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4 * SS))); self.d = ImageDraw.Draw(self.im)
        self.d.text((x, y), s, font=font(w, size), fill=(*fill, int(255 * a)), anchor=anchor)

    def rrect(self, box, r, fill, a=1.0, outline=None, width=0):
        b = [v * SS for v in box]
        self.d.rounded_rectangle(b, radius=r * SS, fill=(*fill, int(255 * a)) if fill else None,
                                 outline=(*outline, int(255 * a)) if outline else None, width=int(width * SS))

    def circle(self, c, r, fill, a=1.0, outline=None, width=0):
        x, y = c[0] * SS, c[1] * SS
        self.d.ellipse([x - r * SS, y - r * SS, x + r * SS, y + r * SS], fill=(*fill, int(255 * a)) if fill else None,
                       outline=(*outline, int(255 * a)) if outline else None, width=int(width * SS))

    def line(self, p, q, fill, w, a=1.0):
        self.d.line([p[0] * SS, p[1] * SS, q[0] * SS, q[1] * SS], fill=(*fill, int(255 * a)), width=int(w * SS))

    def tw(self, s, w, size):
        return font(w, size).getlength(s) / SS


def badge(cv, anchor, num, a, off=(-46, -58)):
    if a <= 0.01:
        return
    x, y = anchor; bx, by = x + off[0], y + off[1]
    cv.line((x, y), (bx, by), (255, 255, 255), 2, 0.85 * a)
    cv.circle((x, y), 5, ACC, a)
    cv.circle((bx, by), 19, CREAM, a, outline=INK, width=3)
    cv.text((bx, by), str(num), "Black", 22, INK, a, shadow=False)


def label(cv, x, y, s, a):
    if a <= 0.01:
        return
    w = cv.tw(s, "ExtraBold", 16) + 22
    cv.rrect((x - w / 2, y - 16, x + w / 2, y + 16), 16, (14, 22, 20), 0.72 * a)
    cv.text((x, y), s, "ExtraBold", 16, (255, 255, 255), a, shadow=False)


def chip(cv, a, n, title):
    if a <= 0.01:
        return
    x = 30 - 20 * (1 - a)
    w = cv.tw(title, "ExtraBold", 21) + 78
    cv.rrect((x, 22, x + w, 66), 22, CREAM, a)
    cv.circle((x + 23, 44), 17, (229, 72, 77), a)
    cv.text((x + 23, 44), str(n), "Black", 20, (255, 255, 255), a, shadow=False)
    cv.text((x + 50, 44), title, "ExtraBold", 21, INK, a, anchor="lm", shadow=False)


def tip(cv, a, msg):
    if a <= 0.01:
        return
    w = cv.tw(msg, "ExtraBold", 21) + 130
    x0 = W / 2 - w / 2; y = 665 + 10 * (1 - a)
    cv.rrect((x0, y - 25, x0 + w, y + 25), 25, CREAM, a)
    cv.rrect((x0 + 6, y - 19, x0 + 70, y + 19), 19, ACC, a)
    cv.text((x0 + 38, y), "TIP", "Black", 19, INK, a, shadow=False)
    cv.text((x0 + 84, y), msg, "ExtraBold", 21, INK, a, anchor="lm", shadow=False)


def counter(cv, a, n):
    if a > 0.01:
        cv.text((W - 120, 44), f"STEP {n} / 18", "Black", 20, (255, 255, 255), a)


def callout(cv, a, msg, y=154, w=None):
    if a <= 0.01:
        return
    w = w or (cv.tw(msg, "ExtraBold", 19) + 60)
    cv.rrect((W / 2 - w / 2, y - 22, W / 2 + w / 2, y + 22), 22, CREAM, a)
    cv.text((W / 2, y), msg, "ExtraBold", 19, INK, a, shadow=False)


def plane_icon(cv, cx, cy, down, a):
    """Tiny side-view plane for the wheels-down / wheels-up cards."""
    cv.rrect((cx - 52, cy - 8, cx + 52, cy + 8), 8, (60, 90, 50), a)             # fuselage
    cv.rrect((cx - 70, cy + 2, cx + 30, cy + 8), 3, (150, 170, 190), a)           # wing
    cv.rrect((cx - 62, cy - 22, cx - 50, cy - 4), 3, (60, 90, 50), a)             # fin
    cv.circle((cx + 56, cy), 4, (30, 30, 35), a)                                  # prop hub
    if down:
        cv.line((cx - 10, cy + 8), (cx - 10, cy + 22), (60, 60, 70), 3, a); cv.circle((cx - 10, cy + 25), 7, (20, 20, 24), a)
        cv.line((cx + 14, cy + 8), (cx + 14, cy + 22), (60, 60, 70), 3, a); cv.circle((cx + 14, cy + 25), 7, (20, 20, 24), a)


def choice_card(cv, x, label_, sub, down, a):
    if a <= 0.01:
        return
    cv.rrect((x - 130, 470, x + 130, 610), 20, CREAM, a)
    cv.circle((x - 100, 497), 16, ACC, a); cv.text((x - 100, 497), label_, "Black", 20, INK, a, shadow=False)
    cv.text((x + 10, 497), sub, "ExtraBold", 19, INK, a, shadow=False)
    plane_icon(cv, x, 553, down, a)


def swatch(cv, x, y, nm, col, a):
    if a <= 0.01:
        return
    w = cv.tw(nm, "ExtraBold", 17) + 64
    cv.rrect((x - w / 2, y - 20, x + w / 2, y + 20), 20, CREAM, a)
    cv.circle((x - w / 2 + 24, y), 11, col, a, outline=INK, width=2)
    cv.text((x - w / 2 + 44, y), nm, "ExtraBold", 17, INK, a, anchor="lm", shadow=False)


def footer(cv):
    cv.text((W / 2, H - 14), "Unofficial animated walkthrough · parts and steps follow Revell kit H-50 instructions · not affiliated with Revell",
            "Medium", 12, (255, 255, 255), 0.6)


def dip(sc_idx, G, f):
    """Black dips at scene boundaries (0.25 s each side), plus fade-in at start and fade-out at end."""
    fps = G["fps"]; a = 0.0
    for i, s in enumerate(G["scenes"]):
        t = (f - s["f0"]) / fps
        d = s["n"] / fps
        if 0 <= t < 0.3 and True:
            a = max(a, 1 - t / 0.3)
        if d - 0.3 < t <= d:
            a = max(a, (t - (d - 0.3)) / 0.3)
    return clamp(a)


def render_overlay(G, f, meta):
    sc, t = timeline.locate(G, f)
    T = sc["T"]; A = meta["anchors"]
    cv = Canvas()
    if sc["id"] == "sp00":
        ta = window(t, 0.25, T["tool"] - 0.2, 0.3) * prog(t, 0.2, 0.5, "out")
        if ta > 0.01:
            cv.rrect((0, 120, W, 262), 0, (11, 15, 24), 0.5 * ta)
            cv.text((W / 2, 165), "SUPERMARINE SPITFIRE Mk II", "Black", 54, (255, 255, 255), ta)
            cv.text((W / 2, 228), "A RELAXING BUILD-ALONG  ·  REVELL KIT H-50", "ExtraBold", 24, ACC, ta)
        for key, nm, t0 in (("cut", "CUTTERS", T["cut"]), ("knife", "KNIFE", T["knife"]), ("cem", "CEMENT", T["cem"]),
                            ("p1", "LIGHT BLUE", T["p1"]), ("p2", "OLIVE GREEN", T["p2"]), ("p3", "EARTH", T["p3"])):
            if key in A:
                label(cv, A[key][0], A[key][1] + 44, nm, prog(t, t0 + 0.05, 0.3, "out"))
    elif sc["id"] == "sp01":
        for (t0, t1, n, title) in ((T["lift"] - 0.2, T["step2"], 1, "Upper wing panels"), (T["step2"] + 0.3, T["step3"], 2, "Pilot into seat"),
                                   (T["step3"] + 0.3, T["dur"] - 0.1, 3, "Seat into wing base")):
            chip(cv, window(t, t0, t1, 0.25), n, title)
        for i, tt in enumerate((T["land1"], T["land2"], T["land3"])):
            cv.circle((W - 110 + i * 30, 44), 9, GOOD if t >= tt else (255, 255, 255), 1.0 if t >= tt else 0.28)
        badge(cv, A["wingL"], 13, window(t, T["l13"], T["land1"] + 0.6, 0.2) * prog(t, T["l13"], 0.3, "back"))
        badge(cv, A["wingR"], 12, window(t, T["l12"], T["land1"] + 0.6, 0.2) * prog(t, T["l12"], 0.3, "back"), off=(46, -58))
        badge(cv, A["base"], 7, window(t, T["l7"], T["land1"] + 0.8, 0.2) * prog(t, T["l7"], 0.3, "back"), off=(60, 46))
        badge(cv, A["pilot"], 8, window(t, T["l8"], T["land2"] + 0.8, 0.2) * prog(t, T["l8"], 0.3, "back"), off=(60, -40))
        badge(cv, A["seat"], 9, window(t, T["l9"], T["land2"] + 0.8, 0.2) * prog(t, T["l9"], 0.3, "back"), off=(-60, 40))
        tip(cv, window(t, T["tip0"], T["tip1"], 0.25), "Paint the pilot and cockpit before gluing")
        nz = A.get("nose")
        if nz and 0 < nz[0] < W and 30 < nz[1] < H - 40:
            na_ = window(t, T["land2"] + 0.2, T["dur"] - 0.2, 0.3)
            if na_ > 0.01 and t > T["step3"] - 1.5:
                label(cv, nz[0], nz[1] - 30, "NOSE", na_)
    elif sc["id"] == "sp02":
        for (t0, t1, n, title) in ((T["s4"] - 0.2, T["s5"], 4, "Fuselage halves"), (T["s5"] + 0.3, T["dur"] - 0.1, 5, "Fuselage onto wing")):
            chip(cv, window(t, t0, t1, 0.25), n, title)
        for i in range(5):
            done = i < 3 or (i == 3 and t >= T["press"] + 0.9) or (i == 4 and t >= T["seat"] + 0.3)
            cv.circle((W - 170 + i * 30, 44), 9, GOOD if done else (255, 255, 255), 1.0 if done else 0.28)
        bA = window(t, T["halves"], T["fit"] - 0.2, 0.2) * prog(t, T["halves"], 0.3, "back")
        badge(cv, A["halfL"], 10, bA, off=(-60, -40)); badge(cv, A["halfR"], 11, bA, off=(60, -40))
        tip(cv, window(t, T["tip0"], T["tip1"], 0.25), "Test-fit first, glue second")
        ok = window(t, T["fit"] + 0.9, T["edges"] + 0.9, 0.2)
        if ok > 0.01:
            cv.rrect((W / 2 - 120, 132, W / 2 + 120, 176), 22, CREAM, ok)
            cv.circle((W / 2 - 92, 154), 14, GOOD, ok); cv.text((W / 2 - 92, 154), "✓", "Black", 16, (255, 255, 255), ok, shadow=False)
            cv.text((W / 2 - 68, 154), "EDGES MEET", "ExtraBold", 19, INK, ok, anchor="lm", shadow=False)
        cm = window(t, T["brush"], T["press"] + 0.2, 0.25)
        if cm > 0.01:
            cv.rrect((W / 2 - 150, 132, W / 2 + 150, 176), 22, CREAM, cm)
            cv.text((W / 2, 154), "THIN LINE OF CEMENT", "ExtraBold", 19, INK, cm, shadow=False)
    elif sc["id"] == "c03":
        steps = ((T["s6"] - 0.2, T["s7"], 6, "Tailplanes and exhausts"), (T["s7"] + 0.2, T["s8"], 7, "Turn over, tail wheel"),
                 (T["s8"] + 0.2, T["s9"], 8, "Underwing parts"), (T["s9"] + 0.2, T["dur"] - 0.1, 9, "Wheels down or up"))
        for t0, t1, n, title in steps:
            chip(cv, window(t, t0, t1, 0.25), n, title); counter(cv, window(t, t0, t1, 0.25), n)
        bw = lambda t0, t1: window(t, t0, t1, 0.2) * prog(t, t0, 0.3, "back")
        badge(cv, A["tpL"], 14, bw(T["l14"], T["l14"] + 2.6), off=(-60, -50)); badge(cv, A["tpR"], 15, bw(T["l15"], T["l15"] + 2.6), off=(60, -50))
        badge(cv, A["stkL"], 19, bw(T["l19"], T["l19"] + 2.4), off=(-60, -50)); badge(cv, A["stkR"], 20, bw(T["l20"], T["l20"] + 2.4), off=(60, -50))
        badge(cv, A["u17"], 17, bw(T["l17"], T["l17"] + 3.0), off=(60, -50)); badge(cv, A["u21"], 21, bw(T["l21"], T["l21"] + 3.0), off=(50, -50))
        badge(cv, A["u26"], 26, bw(T["l26"], T["l26"] + 3.0), off=(-50, -50)); badge(cv, A["u16"], 16, bw(T["l16"], T["l16"] + 3.0), off=(-50, 50))
        badge(cv, A["u18"], 18, bw(T["l18"], T["l18"] + 3.0), off=(50, 50))
        tip(cv, window(t, T["tip0"], T["tip1"], 0.25), "Cut small parts slowly, then smooth the nub")
        choice_card(cv, W / 2 - 160, "A", "WHEELS DOWN", True, window(t, T["down"] - 0.2, T["dur"] - 0.3, 0.3))
        choice_card(cv, W / 2 + 160, "B", "WHEELS UP", False, window(t, T["up"] - 0.2, T["dur"] - 0.3, 0.3))
    elif sc["id"] == "c04":
        steps = ((T["s10"] - 0.2, T["s11"], 10, "Build a wheel"), (T["s11"] + 0.2, T["s12"], 11, "Leg into socket"),
                 (T["s12"] + 0.2, T["s13"], 12, "Second wheel"), (T["s13"] + 0.2, T["s14"], 13, "Fit the other leg"),
                 (T["s14"] + 0.2, T["dur"] - 0.1, 14, "Wheels up option"))
        for t0, t1, n, title in steps:
            chip(cv, window(t, t0, t1, 0.25), n, title); counter(cv, window(t, t0, t1, 0.25), n)
        b = A.get("build")
        if b:
            bw = lambda t0, t1: window(t, t0, t1, 0.2) * prog(t, t0, 0.3, "back")
            for (k, num, off) in (("l1", 1, (-70, -70)), ("l2", 2, (-95, 10)), ("l3", 3, (75, -30))):
                badge(cv, b, num, bw(T[k], T["s11"] - 0.2), off=off)
            for (k, num, off) in (("l4", 4, (-70, -70)), ("l5", 5, (-95, 10)), ("l6", 6, (75, -30))):
                badge(cv, b, num, bw(T[k], T["s13"] - 0.2), off=off)
            callout(cv, window(t, T["nocem"] - 0.2, T["roll"] - 0.2, 0.25), "NO CEMENT, SO IT CAN TURN", 154)
            callout(cv, window(t, T["l6"], T["s13"] - 0.6, 0.25), "NO CEMENT", 154)
        callout(cv, window(t, T["up"] + 3.0, T["tuck"] + 2.2, 0.3), "WHEELS UP: TUCKED AWAY", 154)
    elif sc["id"] == "c05":
        steps = ((T["s15"] - 0.2, T["s16"], 15, "Canopy and aerial mast"), (T["s16"] + 0.2, T["s17"], 16, "Spinner onto propeller"),
                 (T["s17"] + 0.2, T["s18"], 17, "Shaft parts"), (T["s18"] + 0.2, T["dur"] - 0.1, 18, "Propeller into the nose"))
        for t0, t1, n, title in steps:
            chip(cv, window(t, t0, t1, 0.25), n, title); counter(cv, window(t, t0, t1, 0.25), n)
        bw = lambda t0, t1: window(t, t0, t1, 0.2) * prog(t, t0, 0.3, "back")
        badge(cv, A["canopy"], 22, bw(T["l22"], T["mast"] + 0.5), off=(-60, -40)); badge(cv, A["mast"], 25, bw(T["l25"], T["tip0"]), off=(60, -50))
        tip(cv, window(t, T["tip0"], T["tip1"], 0.25), "A tiny dab of cement keeps clear parts clear")
        if "prop" in A and t < T["s18"]:
            badge(cv, A["spin"], 30, bw(T["l30"], T["s17"] - 0.3), off=(60, -60)); badge(cv, A["prop"], 27, bw(T["l27"], T["s17"] - 0.3), off=(-60, 40))
        if t >= T["s17"] and t < T["s18"] + 0.5 and "nose" in A:
            badge(cv, A["nose"], 28, bw(T["l28"], T["s18"]), off=(-60, -50)); badge(cv, A["nose"], 29, bw(T["l29"], T["s18"]), off=(60, -50))
        callout(cv, window(t, T["spin2"] - 0.3, T["s18"] - 0.2, 0.25), "NO CEMENT, SO IT CAN SPIN", 154)
        done = prog(t, T["done"], 0.5, "out")
        if done > 0.01:
            cv.rrect((W / 2 - 190, 132, W / 2 + 190, 176), 22, CREAM, done)
            cv.circle((W / 2 - 160, 154), 14, GOOD, done); cv.text((W / 2 - 160, 154), "✓", "Black", 16, (255, 255, 255), done, shadow=False)
            cv.text((W / 2 - 134, 154), "AIRFRAME COMPLETE", "ExtraBold", 19, INK, done, anchor="lm", shadow=False)
    elif sc["id"] == "c06":
        chip(cv, window(t, T["a0"] - 0.2, T["d0"] - 0.1, 0.25), "P", "Paint")
        chip(cv, window(t, T["d0"] + 0.1, T["dur"] - 0.1, 0.25), "D", "Decals")
        swatch(cv, W / 2 - 230, 650, "LIGHT BLUE", (84, 128, 168), window(t, T["light"] - 0.2, T["tip0"] - 0.2, 0.3))
        swatch(cv, W / 2, 650, "OLIVE GREEN", (40, 60, 20), window(t, T["olive"] - 0.2, T["tip0"] - 0.2, 0.3))
        swatch(cv, W / 2 + 230, 650, "EARTH", (92, 69, 33), window(t, T["earth"] - 0.2, T["tip0"] - 0.2, 0.3))
        tip(cv, window(t, T["tip0"], T["tip1"], 0.25), "Paint parts on the sprue, where you can")
        callout(cv, window(t, T["cut"] - 0.2, T["dip"] - 0.2, 0.25), "CUT EACH DECAL OUT", 154)
        callout(cv, window(t, T["dip"] - 0.2, T["slide"] - 0.2, 0.25), "DIP IN WATER", 154)
        callout(cv, window(t, T["slide"] - 0.2, T["press"] - 0.2, 0.25), "SLIDE INTO PLACE", 154)
        callout(cv, window(t, T["press"] - 0.2, T["done"] - 0.2, 0.25), "PRESS SOFTLY, BLOT DRY", 154)
    elif sc["id"] == "o3d" and "there" in T:
        ta = window(t, 0.2, T["a1"] + 1.0, 0.4)
        if ta > 0.01:
            cv.rrect((0, 56, W, 168), 0, (11, 15, 24), 0.45 * ta)
            cv.text((W / 2, 100), "YOUR SPITFIRE", "Black", 50, (255, 255, 255), ta)
            cv.text((W / 2, 146), "SUPERMARINE SPITFIRE Mk II  ·  REVELL KIT H-50", "ExtraBold", 20, ACC, ta)
        th = prog(t, T["thanks"], 0.6, "out")
        if th > 0.01:
            cv.rrect((0, 0, W, H), 0, (11, 15, 24), 0.55 * th)
            cv.text((W / 2, 330), "THANKS FOR BUILDING ALONG", "Black", 50, (255, 255, 255), th)
            cv.text((W / 2, 392), "REST EASY", "ExtraBold", 26, ACC, th * prog(t, T["thanks"] + 0.4, 0.6))
    else:
        rows = ["Upper wing panels", "Pilot into seat", "Seat into wing base", "Fuselage halves", "Fuselage onto wing"]
        ra = window(t, 0.1, T["nxt"] - 0.15, 0.3)
        if ra > 0.01:
            cv.text((200, 54), "WHAT YOU'VE BUILT", "Black", 20, ACC, ra, anchor="mm")
            for i, nm in enumerate(rows):
                t0 = lerp(T["a0"] + 0.3, T["a1"] - 0.6, i / 5)
                p = prog(t, t0, 0.35, "back")
                if p <= 0.01:
                    continue
                y = 104 + i * 54; x = 30 - 20 * (1 - p)
                cv.rrect((x, y - 22, x + 340, y + 22), 22, CREAM, ra * min(1, p))
                cv.circle((x + 24, y), 14, GOOD, ra * min(1, p))
                cv.text((x + 24, y), "✓", "Black", 16, (255, 255, 255), ra * min(1, p), shadow=False)
                cv.text((x + 50, y), nm, "ExtraBold", 19, INK, ra * min(1, p), anchor="lm", shadow=False)
        na = window(t, T["nxt"], T["thanks"] - 0.1, 0.3)
        if na > 0.01:
            cv.text((W / 2, 70), "UP NEXT", "Black", 42, (255, 255, 255), na)
        for key, nm, t0 in (("wheels", "WHEELS", T["wheels"]), ("prop", "PROPELLER", T["prop"]), ("dec", "DECALS", T["dec"])):
            if key in A:
                label(cv, A[key][0], A[key][1] + 44, nm, prog(t, t0 + 0.05, 0.3, "out") * window(t, T["nxt"], T["dur"], 0.3))
        th = prog(t, T["thanks"], 0.5, "out")
        if th > 0.01:
            cv.rrect((0, 0, W, H), 0, (11, 15, 24), 0.62 * th)
            cv.text((W / 2, 330), "THANKS FOR BUILDING ALONG!", "Black", 52, (255, 255, 255), th)
            cv.text((W / 2, 392), "SPITFIRE Mk II  ·  STEPS 1–5", "ExtraBold", 24, ACC, th * prog(t, T["thanks"] + 0.3, 0.5))
    footer(cv)
    return cv.im.resize((W, H), Image.LANCZOS)


def run(src_dir, meta_dir, out_dir, frames=None):
    G = timeline.load_all()
    os.makedirs(out_dir, exist_ok=True)
    for f in (frames if frames is not None else range(G["total"])):
        base = Image.open(os.path.join(src_dir, f"a{f:04d}.png")).convert("RGBA")
        meta = json.load(open(os.path.join(meta_dir, f"m{f:04d}.json")))
        im = Image.alpha_composite(base, render_overlay(G, f, meta))
        k = dip(None, G, f)
        if k > 0.003:
            im = Image.blend(im, Image.new("RGBA", im.size, (11, 15, 24, 255)), k)
        im.convert("RGB").save(os.path.join(out_dir, f"o{f:04d}.png"))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", help="comma list"); ap.add_argument("--src", default="out/all")
    ap.add_argument("--meta", default="out/meta"); ap.add_argument("--out", default="out/final")
    a = ap.parse_args()
    if a.frames and ":" in a.frames:
        lo, hi = (int(x) for x in a.frames.split(":")); fr = list(range(lo, hi + 1))
    else:
        fr = [int(x) for x in a.frames.split(",")] if a.frames else None
    run(a.src, a.meta, a.out, fr)
