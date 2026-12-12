"""Scene 7 — Coup Fourré: Sam's Accident on Leo, Driving Ace crosswise, +100/+300, Maya loses her turn."""
import math
from engine import gfx
from engine.gfx import Group, text, rrect, circle, poly, paint
from engine.ease import prog, window
from millebornes import table as T
from millebornes.board import snapshot
from millebornes.scenes.base import BoardScene

LEO_FOCUS = (700, 560, 1.3)
WIDE = (960, 540, 1.0)

SNAP = dict(Maya=dict(battle=["Roll", "Flat Tire", "Spare Tire"], dist=[75, 100, 100, 75, 50],
                      safety=[("Right of Way", False)]),
            Leo=dict(battle=["Roll"], dist=[100, 200]),
            Sam=dict(battle=["Roll"], dist=[100, 100, 50]))


class Scene(BoardScene):
    number, title = 6, "Coup Fourré"

    def build(self):
        tl, b = self.tl, self.board
        b.__init__(snapshot(**SNAP), draw_n=60, discard=["Repairs", "End of Limit"])
        t_sam = self.w("a", "sam")
        b.draw(t_sam - 0.45, "Sam")
        b.play(self.w("a", "accident") - 0.3, "Sam", "Accident", "battle", target="Leo", glow="#ff6b5b")
        self.t_hold = self.w("a", "holding")
        self.t_cf = self.w("b", "coo foo ray")
        t_side = self.w("b", "sideways")
        self.t_play_da = t_side - 0.5
        b.play(self.t_play_da, "Leo", "Driving Ace", "safety", crosswise=True, dur=0.7, glow="#ffd54a")
        b.remove_top(self.w("c", "accident") - 0.1, "Leo", "battle")
        self.floats = [(self.w("c", "one hundred"), 330, 760, "+100", "#ffd54a"),
                       (self.w("c", "three hundred"), 330, 680, "+300", "#ff9d3d")]
        t_then = self.w("d", "then")
        b.draw(self.w("d", "takes") - 0.1, "Leo")
        b.play(self.w("d", "next turn") + 0.3, "Leo", 75, "dist")
        self.t_maya = self.w("d", "maya")
        self.t_loses = self.w("d", "loses")
        self.turns = [(0.2, "Sam"), (t_then - 0.1, "Leo")]
        self.cam = T.Camera([(0, WIDE), (t_sam + 0.4, WIDE), (t_sam + 1.4, LEO_FOCUS),
                             (t_then - 0.2, LEO_FOCUS), (t_then + 0.8, WIDE)])
        self.extra_sfx = [(self.t_hold, "chime", -12), (self.t_cf - 0.1, "whoosh", -4, 31),
                          (self.t_cf, "shield", -3), (self.floats[0][0], "tally", -8), (self.floats[1][0], "tally", -8),
                          (self.t_loses, "thud", -6)]

    def world(self, c, t, st):
        # Leo reveals Driving Ace in his hand
        a = window(t, self.t_hold - 0.1, self.t_play_da, 0.25)
        if a > 0:
            hx, hy = T.hand_slot("Leo", 2.5)[0]
            T.card_at(c, hx + 170, hy, "Driving Ace", 0.8, a=a, glow="#ffd54a", glow_a=a, lift=0.5)
            T.caption_tag(c, hx + 170, hy - 115, "IN LEO'S HAND", a=a, col="#ffd54a", size=18)
        la = window(t, self.t_loses - 0.1, self.tl.duration - 0.2, 0.2)
        if la > 0:
            x, y = T.PLAYERS["Maya"]["plate"]
            with Group(c, x, y - 78, -8, 0.8 + 0.2 * prog(t, self.t_loses - 0.1, 0.3, "back"), a=la):
                rrect(c, -120, -24, 240, 48, 12, "#e5484d")
                text(c, "TURN SKIPPED", 0, 0, 26, "#ffffff", "black", tracking=1)

    def hud(self, c, t, st):
        # crosswise callout (screen space, follows camera)
        la = window(t, self.t_play_da + 0.8, self.t_play_da + 3.4, 0.25)
        if la > 0:
            cx, cy, z = self.cam.view(t)
            wx, wy = T.to_world("Leo", -530, 0)
            sx, sy = (wx - cx) * z + 960, (wy - cy) * z + 540
            T.caption_tag(c, sx + 150, sy, "SIDEWAYS = COUP FOURRÉ", a=la, col="#ffd54a", size=22)
        # COUP FOURRÉ burst
        a = window(t, self.t_cf - 0.1, self.t_cf + 1.6, 0.2)
        if a > 0:
            s = 0.6 + 0.4 * prog(t, self.t_cf - 0.15, 0.4, "back")
            with Group(c, 960, 300, -4, s, a=a):
                pts = []
                for k in range(28):
                    r = 330 if k % 2 == 0 else 250
                    ang = math.pi * 2 * k / 28 + t * 0.4
                    pts.append((math.cos(ang) * r, math.sin(ang) * r * 0.45))
                c.drawPath(poly(pts), paint("#ffd54a"))
                c.drawPath(poly(pts), paint("#e5484d", 1, stroke=6))
                text(c, "COUP FOURRÉ!", 0, -10, 64, "#1f2433", "black")
                text(c, "“coo-foo-RAY”", 0, 58, 28, "#7a4b00", "bold")
        # turn-order diagram
        da = window(t, self.t_maya - 0.4, self.tl.duration - 0.2, 0.3)
        if da > 0:
            with Group(c, 960, 210, a=da):
                gfx.shadow_rrect(c, -380, -70, 760, 140, 30, 0.45, 12, 6)
                rrect(c, -380, -70, 760, 140, 30, "#fbf7ee")
                nodes = [("Sam", -250), ("Maya", 0), ("Leo", 250)]
                for name, x in nodes:
                    col = T.PLAYERS[name]["color"]
                    circle(c, x, -6, 34, col)
                    text(c, name, x, -6, 22, "#1f2433", "black")
                    if name == "Maya":
                        sk = prog(t, self.t_loses - 0.1, 0.3, "back")
                        if sk > 0.01:
                            gfx.line(c, x - 26, -32, x + 26, 20, "#e5484d", 8, min(1, sk))
                            gfx.line(c, x + 26, -32, x - 26, 20, "#e5484d", 8, min(1, sk))
                text(c, "attacked", -250, 46, 18, "#5b6271", "bold")
                text(c, "skipped", 0, 46, 18, "#e5484d", "bold", a=prog(t, self.t_loses, 0.3))
                text(c, "plays next", 250, 46, 18, "#2a9d63", "bold")
                ap = prog(t, self.t_maya - 0.2, 0.9)
                gfx.arrow(c, [(-215, -42), (0, -150), (215, -42)], "#2a9d63", 7, 1.0, 22, ap)
