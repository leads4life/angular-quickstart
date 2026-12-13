"""Steps 4-5: join the two fuselage halves (parts 10, 11) with a dry-fit and cement, then lower the fuselage onto the wing.
Standalone render: blender -b -P scene_step45.py -- --out out/s45 --meta out/s45m --samples 12 [--only f,f]  (24 fps)"""
import argparse, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import bpy
from mathutils import Vector
from engine.ease import Track, prog, lerp, clamp
import scene3d as S3, scene3d_full as F, timeline, airframe

SEAM_Z = 0.075          # fuselage axis height when seated on the wing
Y_C = 0.14              # y offset that centres the fuselage on the mat while it is being built
FPS = 24


def half_box(side):
    """Large cube covering x<0 (side L) or x>0 (side R)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.5 if side == "L" else 0.5, 0, 0))
    c = bpy.context.active_object; c.scale = (1.0, 4.0, 4.0); c.name = "halfbox"
    return c


def bool_apply(o, cutter, op):
    md = o.modifiers.new("b", "BOOLEAN"); md.operation = op; md.object = cutter; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="b")
    S3.smooth(o)


class Step45(F.Full):
    def __init__(self, G, res=(1280, 720), samples=12):
        super().__init__(G, res, samples)
        self.T45 = [s for s in G["scenes"] if s["id"] == "sp02"][0]["T"]
        for g in self.items.values(): self._set_vis(g, False)
        self.seated_state()
        # whole wing assembly under one empty so it can slide in
        self.wa = bpy.data.objects.new("wingassy", None); bpy.context.collection.objects.link(self.wa)
        for o in list(bpy.data.objects):
            if o.parent is None and (o is self.base or o in self.wing.values() or o.name.startswith(("part7_strip", "well", "slot"))
                                     or o is self.sg or o is self.pilot):
                o.parent = self.wa
        self.build_halves()

    # -------------------------------------------------------------------------- geometry
    def build_halves(self):
        camo = airframe.camo_material("camo_fuse")
        inner = S3.mat_plastic("inner", (0.10, 0.12, 0.09), 0.6, 0.05)
        self.piv = {}; self.half = {}
        for side in ("L", "R"):
            pv = bpy.data.objects.new("pivot" + side, None); bpy.context.collection.objects.link(pv)
            self.piv[side] = pv; self.half[side] = []
            for name, rad, loc, rot in (("fus", (0.066, 0.44, 0.070), (0, 0.02, 0.075), (0, 0, 0)),
                                        ("tail", (0.042, 0.36, 0.044), (0, -0.44, 0.092), (math.radians(-3), 0, 0)),
                                        ("nose", (0.060, 0.12, 0.062), (0, 0.42, 0.072), (0, 0, 0)),
                                        ("fin", (0.008, 0.09, 0.10), (0, -0.74, 0.17), (math.radians(-14), 0, 0))):
                o = S3.ellipsoid(f"{name}_{side}", rad, loc, camo, rot=rot)
                if name == "fus":     # open cockpit so the pilot and seat sit in the fuselage
                    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.034, 0.115))
                    c = bpy.context.active_object; c.scale = (0.10, 0.20, 0.15)
                    bool_apply(o, c, "DIFFERENCE"); bpy.data.objects.remove(c, do_unlink=True)
                hb = half_box(side)
                bool_apply(o, hb, "INTERSECT"); bpy.data.objects.remove(hb, do_unlink=True)
                o.parent = pv; o.location = (0, 0, -SEAM_Z)
                self.half[side].append(o)
        # cement line along the seam (on the right half's cut face)
        glue = S3.mat_plastic("glue", (0.75, 0.72, 0.55), 0.12, 0.0, coat=0.8)
        self.glue = S3.cyl("cement_line", 0.0028, 0, (0, -0.74, 0.0), (0, 0.50, 0.0), glue, parent=self.piv["R"])
        self.glue.location = (0.0, -0.12, 0.03)
        self.glue.hide_render = True

    # -------------------------------------------------------------------------- animation (pure function of time)
    def pose45(self, t):
        T = self.T45
        # how far the halves are closed (0 = lying open, cut faces up; 1 = joined)
        dry = Track([(T["fit"] - 0.3, 0.0), (T["fit"] + 0.9, 1.0, "inout"), (T["edges"] + 0.2, 1.0), (T["edges"] + 1.4, 0.0, "inout")])(t)
        press = prog(t, T["press"] - 0.2, 0.9, "inout")
        close = max(dry, press)
        # drop in at the start
        z_in = (1 - prog(t, 0.0, 0.9, "in")) * 0.35
        # lift a little while closing so the flip clears the mat
        lift = math.sin(math.pi * clamp(close, 0, 1)) * 0.10
        # step 5: joined fuselage rises, centres, then lowers onto the wing
        up5 = Track([(T["s5"], 0.0), (T["s5"] + 1.0, 0.30, "inout"), (T["lower"] + 0.6, 0.30), (T["seat"], 0.0, "in")])(t)
        yoff = lerp(Y_C, 0.0, prog(t, T["s5"], 1.0, "inout"))
        bounce = 0.0
        if t > T["seat"]:
            d = t - T["seat"]; bounce = 0.005 * math.exp(-d * 9) * abs(math.sin(d * 20))
        settle = 0.003 * prog(t, T["down"], 0.5, "inout") - 0.003 * prog(t, T["down"] + 0.5, 0.5, "inout")
        for side, sg in (("L", -1), ("R", 1)):
            pv = self.piv[side]
            pv.rotation_euler = (0, sg * math.radians(90) * (1 - close), 0)
            # lying positions: halves side by side, mirror about x=0; joined: x=0
            lying_x = sg * 0.17
            pv.location = (lying_x * (1 - close), yoff, 0.068 * (1 - close) + SEAM_Z * close + lift + z_in * (1 - close) + up5 + bounce + settle)
        # wing assembly slides in for step 5 (parked off to the side during step 4)
        slide = prog(t, T["s5"] + 0.1, 1.3, "inout")
        self.wa.location = ((1 - slide) * 2.6, 0, 0)
        # cement line grows with the brush
        g = prog(t, T["brush"], T["edge2"] - T["brush"] + 0.3, "sine")
        self.glue.hide_render = not (g > 0.01 and t < T["press"] + 0.6)
        self.glue.scale = (1, max(g, 0.001), 1)
        # camera: top-down while building, then a 3/4 view for step 5
        cam = Track([(0.0, (0.02, -0.12, 3.3, 0.0, 0.0, 0.0)), (T["s5"] - 0.3, (0.02, -0.12, 3.3, 0.0, 0.0, 0.0), "sine"),
                     (T["s5"] + 1.6, (-0.95, -1.35, 0.95, 0.0, 0.0, 0.10), "inout"),
                     (T["seat"] + 0.4, (-0.55, -1.0, 0.62, 0.0, 0.02, 0.10), "inout"),
                     (T["dur"], (-0.45, -1.15, 0.72, 0.0, 0.0, 0.10), "sine")])(t)
        self.set_cam(cam)
        bpy.context.view_layer.update()

    def render45(self, frame, path):
        self.pose45(frame / FPS)
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)


class All(Step45):
    """Whole calm video: intro, steps 1-3, steps 4-5, outro."""
    def _show_halves(self, v):
        for side in ("L", "R"):
            for o in self.half[side]: o.hide_render = not v
        if not v: self.glue.hide_render = True

    def pose_global(self, frame):
        sc, t = timeline.locate(self.G, frame)
        if sc["id"] == "sp02":
            for g in self.items.values(): self._set_vis(g, False)
            self.seated_state(); self._show_halves(True)
            self.pose45(t)
            meta = dict(scene="sp02", t=round(t, 4), anchors={})
            for side in ("L", "R"):
                p = self.piv[side].matrix_world @ Vector((0, -0.12, 0.0))
                meta["anchors"]["half" + side] = self.proj((p.x, p.y, p.z))
            meta["anchors"]["fuse"] = self.proj((0.0, -0.12, 0.10))
            return meta
        self.wa.location = (0, 0, 0)
        self._show_halves(False)
        meta = super().pose_global(frame)
        if sc["id"] == "o3d":            # fuselage is already on the wing by now
            self._show_halves(True)
            for side in ("L", "R"):
                pv = self.piv[side]; pv.rotation_euler = (0, 0, 0); pv.location = (0, 0, SEAM_Z)
            self.glue.hide_render = True
            bpy.context.view_layer.update()
        return meta

    def render_frame(self, frame, path):
        meta = self.pose_global(frame)
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/s45"); ap.add_argument("--meta", default="out/s45m")
    ap.add_argument("--samples", type=int, default=12); ap.add_argument("--only")
    ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = ap.parse_args(argv)
    G = timeline.load_all()
    W = Step45(G, (a.w, a.h), a.samples)
    n = int(round(W.T45["dur"] * FPS))
    os.makedirs(a.out, exist_ok=True)
    frames = [int(x) for x in a.only.split(",")] if a.only else range(n)
    t0 = time.time(); done = 0
    for f in frames:
        p = os.path.join(a.out, f"s{f:04d}.png")
        if os.path.exists(p): continue
        W.render45(f, os.path.abspath(p)); done += 1
        print(f"frame {f}/{n} done={done} elapsed {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
