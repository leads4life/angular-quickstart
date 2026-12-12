"""Thin drawing helpers over skia-python. All coordinates are in a 1920x1080 design space."""
import math
import os
import skia

W, H = 1920, 1080
FONT_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")
FONT_FILES = {
    "medium": "Inter-Medium.otf",
    "semibold": "Inter-SemiBold.otf",
    "bold": "Inter-Bold.otf",
    "extrabold": "Inter-ExtraBold.otf",
    "black": "Inter-Black.otf",
    "display": "InterDisplay-ExtraBold.otf",
    "display-black": "InterDisplay-Black.otf",
}
_tf = {}
_fonts = {}


def typeface(weight):
    if weight not in _tf:
        path = os.path.join(FONT_DIR, FONT_FILES[weight])
        tf = skia.Typeface.MakeFromFile(path)
        if tf is None:
            raise FileNotFoundError(path)
        _tf[weight] = tf
    return _tf[weight]


def font(size, weight="bold"):
    key = (round(size, 2), weight)
    if key not in _fonts:
        f = skia.Font(typeface(weight), size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _fonts[key] = f
    return _fonts[key]


def rgb(hexstr, a=1.0):
    h = hexstr.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.ColorSetARGB(max(0, min(255, int(round(a * 255)))), r, g, b)


def mix(hex_a, hex_b, t):
    a = [int(hex_a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(hex_b.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{int(round(x + (y - x) * t)):02x}" for x, y in zip(a, b))


def paint(color="#ffffff", a=1.0, stroke=None, cap="round", blur=0.0, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor(rgb(color, a) if isinstance(color, str) else color)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap == "round" else skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(a)
    return p


def rrect_path(x, y, w, h, r):
    path = skia.Path()
    path.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))
    return path


def rrect(c, x, y, w, h, r, color="#ffffff", a=1.0, stroke=None, shader=None):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r),
                paint(color, a, stroke=stroke, shader=shader))


def shadow_rrect(c, x, y, w, h, r, a=0.35, blur=10, dy=6):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + dy, w, h), r, r),
                paint("#000000", a, blur=blur))


def circle(c, x, y, r, color="#ffffff", a=1.0, stroke=None):
    c.drawCircle(x, y, r, paint(color, a, stroke=stroke))


def line(c, x0, y0, x1, y1, color="#ffffff", width=4, a=1.0):
    c.drawLine(x0, y0, x1, y1, paint(color, a, stroke=width))


def poly(points, close=True):
    p = skia.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    if close:
        p.close()
    return p


def text_width(s, size, weight="bold"):
    return font(size, weight).measureText(s)


def fit_size(s, size, max_w, weight="bold"):
    w = text_width(s, size, weight)
    return size if w <= max_w else size * max_w / w


def text(c, s, x, y, size, color="#ffffff", weight="bold", align="center", a=1.0,
         shadow=0.0, max_w=None, tracking=0.0):
    """Draw text vertically centred on y (cap-height aware)."""
    if a <= 0.003 or not s:
        return
    if max_w:
        size = fit_size(s, size, max_w, weight)
    f = font(size, weight)
    m = f.getMetrics()
    cap = abs(m.fCapHeight) if m.fCapHeight else abs(m.fAscent) * 0.72
    base = y + cap / 2
    w = f.measureText(s) + tracking * max(0, len(s) - 1)
    x0 = x - w / 2 if align == "center" else x - w if align == "right" else x
    if shadow > 0:
        _draw_str(c, s, x0, base + size * 0.06, f, paint("#000000", a * shadow, blur=size * 0.08), tracking)
    _draw_str(c, s, x0, base, f, paint(color, a), tracking)


def _draw_str(c, s, x, y, f, p, tracking):
    if tracking == 0:
        c.drawString(s, x, y, f, p)
        return
    for ch in s:
        c.drawString(ch, x, y, f, p)
        x += f.measureText(ch) + tracking


class Group:
    """Context manager: save/transform/alpha-layer, restore."""

    def __init__(self, c, x=0, y=0, rot=0.0, sx=1.0, sy=None, a=1.0):
        self.c, self.x, self.y, self.rot, self.sx = c, x, y, rot, sx
        self.sy = sx if sy is None else sy
        self.a = a

    def __enter__(self):
        c = self.c
        if self.a < 0.999:
            c.saveLayerAlpha(None, max(0, int(self.a * 255)))
        else:
            c.save()
        c.translate(self.x, self.y)
        if self.rot:
            c.rotate(self.rot)
        if self.sx != 1 or self.sy != 1:
            c.scale(self.sx, self.sy)
        return c

    def __exit__(self, *exc):
        self.c.restore()


def linear_grad(x0, y0, x1, y1, colors, pos=None):
    return skia.GradientShader.MakeLinear(
        [skia.Point(x0, y0), skia.Point(x1, y1)], [rgb(h) for h in colors], pos)


def radial_grad(cx, cy, r, colors, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [rgb(h) for h in colors], pos)


def arrow(c, pts, color="#ffffff", width=8, a=1.0, head=24, progress=1.0):
    """Polyline/curve arrow through quadratic control points [(x0,y0),(cx,cy),(x1,y1)], drawn up to progress."""
    if progress <= 0.001 or a <= 0:
        return
    (x0, y0), (cx, cy), (x1, y1) = pts
    n = 40
    m = max(2, int(n * progress))
    path = skia.Path()
    last = prev = None
    for i in range(m + 1):
        t = progress * i / m
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        if i == 0:
            path.moveTo(x, y)
        else:
            path.lineTo(x, y)
        prev, last = last, (x, y)
    c.drawPath(path, paint(color, a, stroke=width))
    if prev and last:
        ang = math.atan2(last[1] - prev[1], last[0] - prev[0])
        tip = (last[0] + math.cos(ang) * head * 0.35, last[1] + math.sin(ang) * head * 0.35)
        l = (tip[0] - math.cos(ang - 0.5) * head, tip[1] - math.sin(ang - 0.5) * head)
        r = (tip[0] - math.cos(ang + 0.5) * head, tip[1] - math.sin(ang + 0.5) * head)
        c.drawPath(poly([tip, l, r]), paint(color, a))
