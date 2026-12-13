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
