"""Full 3D preview: intro (tools + paints placed on the mat) + steps 1-3 + outro (what's next). Extends scene3d.World3D."""
import argparse, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from engine.ease import Track, prog, lerp, clamp
import scene3d as S3
import timeline

ROW_Y = -0.62


class Full(S3.World3D):
    def __init__(self, G, res=(1280, 720), samples=12):
        self.G = G
        self.res = res
        super().__init__(G["scenes"][1]["T"], res, samples)
        self.build_items()
        self.T0 = G["scenes"][0]["T"]; self.T3 = [s for s in G["scenes"] if s["id"] == "o3d"][0]["T"]
        self.cam_intro = Track([
            (0.0, (-1.00, -1.35, 0.62, 0.0, 0.0, 0.04)),
            (self.T0["tool"] - 0.1, (0.0, -2.20, 1.15, 0.0, -0.30, 0.04), "inout"),
            (self.T0["paints"], (0.0, -2.60, 1.30, 0.0, -0.30, 0.04), "sine"),
            (self.T0["dur"], (0.0, -2.55, 1.28, 0.0, -0.30, 0.04), "sine"),
        ])
        if "nxt" in self.T3:      # preview outro only; the full video's reveal scene sets its own camera
            self.cam_outro = Track([
                (0.0, (0.70, -1.25, 0.70, 0.0, 0.0, 0.05)),
                (self.T3["nxt"] - 0.2, (-0.70, -1.25, 0.70, 0.0, 0.0, 0.05), "sine"),
                (self.T3["nxt"] + 1.0, (0.0, -2.60, 1.30, 0.0, -0.30, 0.04), "inout"),
                (self.T3["dur"], (0.0, -2.70, 1.35, 0.0, -0.30, 0.04), "sine"),
            ])

    # ------------------------------------------------------------------ extra props
    def _grp(self, name, loc):
        e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc; return e

    def build_items(self):
        M = S3.mat_plastic
        red = M("red", (0.45, 0.04, 0.04), 0.35, 0.05); steel = M("steel", (0.55, 0.57, 0.6), 0.22, 0.02, spec=0.8)
        orange = M("orange", (0.7, 0.35, 0.04), 0.4, 0.05); blue = M("tube", (0.06, 0.2, 0.55), 0.3, 0.05)
        capm = M("cap", (0.55, 0.05, 0.05), 0.3, 0.05); metal = M("tin", (0.25, 0.26, 0.28), 0.3, 0.05, spec=0.7)
        rubber = M("rubber", (0.025, 0.025, 0.03), 0.65, 0.2); grey = M("hub", (0.35, 0.36, 0.4), 0.35, 0.05); darkprop = M("darkprop", (0.05, 0.06, 0.05), 0.4, 0.05)
        paper = M("paper", (0.75, 0.75, 0.72), 0.5, bump=0); rr = M("rr", (0.5, 0.04, 0.05), 0.4, bump=0)
        ww = M("ww", (0.8, 0.8, 0.78), 0.4, bump=0); bb = M("bb", (0.04, 0.12, 0.4), 0.4, bump=0)
        import airframe; lite = airframe.camo_material("camo_item") if not os.environ.get("SPIT_PLAIN") else M("lite", (0.5, 0.53, 0.58), 0.36, 0.1, coat=0.05); glass = M("canopy", (0.2, 0.35, 0.5), 0.1, coat=0.6, bump=0)
        self.items = {}
        # --- tools
        g = self._grp("cutters", (-0.78, ROW_Y, 0))
        for sg in (-1, 1):
            S3.box("blade", (0.012, 0.085, 0.004), (sg * 0.006, 0.05, 0.004), steel, 0.001, rot=(0, 0, math.radians(-sg * 8)), parent=g)
            S3.box("handle", (0.014, 0.095, 0.012), (sg * 0.018, -0.05, 0.007), red, 0.004, rot=(0, 0, math.radians(sg * 8)), parent=g)
        S3.cyl("pivot", 0.007, 0, (0, 0.0, 0.0), (0, 0.0, 0.016), steel, parent=g)
        self.items["cut"] = g
        g = self._grp("knife", (-0.52, ROW_Y, 0))
        S3.cyl("handle", 0.011, 0, (0, -0.07, 0.011), (0, 0.04, 0.011), orange, parent=g)
        bpy.ops.mesh.primitive_cone_add(radius1=0.0075, radius2=0.0, depth=0.07, location=(0, 0.075, 0.011), rotation=(math.radians(-90), 0, 0))
        c = bpy.context.active_object; c.data.materials.append(steel); S3.smooth(c); c.parent = g
        self.items["knife"] = g
        g = self._grp("cement", (-0.26, ROW_Y, 0))
        S3.cyl("tube", 0.019, 0, (0, -0.06, 0.019), (0, 0.045, 0.019), blue, parent=g)
        S3.cyl("cap", 0.010, 0, (0, 0.045, 0.019), (0, 0.075, 0.019), capm, parent=g)
        S3.box("crimp", (0.038, 0.01, 0.006), (0, -0.065, 0.007), blue, 0.002, parent=g)
        self.items["cem"] = g
        # --- paint pots
        for key, x, col in (("p1", 0.26, (0.16, 0.33, 0.58)), ("p2", 0.52, (0.10, 0.15, 0.05)), ("p3", 0.78, (0.36, 0.27, 0.13))):
            g = self._grp("pot_" + key, (x, ROW_Y, 0))
            S3.cyl("pot", 0.034, 0, (0, 0, 0.0), (0, 0, 0.034), metal, parent=g)
            S3.cyl("paint", 0.029, 0, (0, 0, 0.033), (0, 0, 0.0365), M("pc_" + key, col, 0.55, bump=0.02), parent=g)
            S3.cyl("rim", 0.0345, 0, (0, 0, 0.030), (0, 0, 0.034), metal, parent=g)
            self.items[key] = g
        # --- outro items
        g = self._grp("fuselage", (-0.78, ROW_Y, 0))
        S3.ellipsoid("body", (0.034, 0.17, 0.034), (0, 0, 0.034), lite, parent=g)
        S3.ellipsoid("canopy", (0.022, 0.05, 0.02), (0, 0.02, 0.058), glass, parent=g)
        self.items["fus"] = g
        g = self._grp("wheel", (-0.25, ROW_Y, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.014, location=(0, 0, 0.014), major_segments=48, minor_segments=24)
        t = bpy.context.active_object; t.data.materials.append(rubber); S3.smooth(t); t.parent = g
        S3.cyl("hub", 0.024, 0, (0, 0, 0.0), (0, 0, 0.022), grey, parent=g)
        self.items["wheels"] = g
        g = self._grp("prop", (0.25, ROW_Y, 0))
        for k in range(3):
            a = math.radians(120 * k)
            S3.ellipsoid("blade", (0.011, 0.055, 0.0025), (-math.sin(a) * 0.05, math.cos(a) * 0.05, 0.004), darkprop,
                         rot=(math.radians(8), 0, a), seg=32, parent=g)
        S3.ellipsoid("hub", (0.016, 0.016, 0.014), (0, 0, 0.012), metal, seg=32, parent=g)
        self.items["prop"] = g
        g = self._grp("decals", (0.78, ROW_Y, 0))
        S3.box("sheet", (0.13, 0.085, 0.0015), (0, 0, 0.001), paper, 0.0004, parent=g)
        for (r, m, z) in ((0.026, rr, 0.0020), (0.019, ww, 0.0024), (0.011, bb, 0.0028), (0.0045, rr, 0.0032)):
            S3.cyl("roundel", r, 0, (-0.03, 0.0, z), (-0.03, 0.0, z + 0.0004), m, parent=g)
        self.items["dec"] = g
        for g in self.items.values():
            g.scale = (1.5, 1.5, 1.5)
            self._set_vis(g, False)

    def _set_vis(self, obj, v):
        obj.hide_render = not v
        for c in obj.children:
            c.hide_render = not v

    def place(self, key, t, t0, dur=0.5, spin=0.0):
        """Part is lifted in and set down on the mat at time t0 (arrives at t0+dur)."""
        g = self.items[key]
        vis = t >= t0 - 0.0
        self._set_vis(g, vis)
        if vis:
            p = prog(t, t0, dur, "in")
            bounce = 0.0
            d = t - (t0 + dur)
            if d >= 0:
                bounce = 0.006 * math.exp(-d * 10) * abs(math.sin(d * 22))
            g.location.z = (1 - p) * 0.12 + bounce
            g.rotation_euler.z = math.radians(spin * (1 - p))

    # ------------------------------------------------------------------ assembly states
    def seated_state(self):
        for side, sg in (("L", -1), ("R", 1)):
            self.wing[side].location = (0, 0, 0.0)
        self.sg.location = (0.0, 0.034, 0.0395)
        self.pilot.location = Vector(self.sg.location) + Vector((0, -0.01, 0.026)); self.pilot.rotation_euler = (0, 0, 0)

    def parked_state(self):
        for side in ("L", "R"):
            self.wing[side].location = (0, 0, 0.0)
        self.sg.location = (1.15, 0.05, 0.012)
        self.pilot.location = self.lie_loc; self.pilot.rotation_euler = (math.radians(90), 0, math.radians(90))

    def set_cam(self, v):
        self.cam.location = v[:3]; self.focus.location = v[3:]
        self.cam.data.dof.focus_distance = (Vector(v[:3]) - Vector(v[3:])).length

    def proj(self, p):
        v = world_to_camera_view(self.sc, self.cam, Vector(p))
        return [round(v.x * self.res[0], 1), round((1 - v.y) * self.res[1], 1)]

    # ------------------------------------------------------------------ global pose
    def pose_global(self, frame):
        sc, t = timeline.locate(self.G, frame)
        meta = dict(scene=sc["id"], t=round(t, 4), anchors={})
        for g in self.items.values():
            self._set_vis(g, False)
        if sc["id"] == "sp00":
            T = self.T0
            self.parked_state()
            self.place("cut", t, T["cut"] - 0.45); self.place("knife", t, T["knife"] - 0.45); self.place("cem", t, T["cem"] - 0.45)
            self.place("p1", t, T["p1"] - 0.45); self.place("p2", t, T["p2"] - 0.45); self.place("p3", t, T["p3"] - 0.45)
            self.set_cam(self.cam_intro(t)); bpy.context.view_layer.update()
            for k in ("cut", "knife", "cem", "p1", "p2", "p3"):
                meta["anchors"][k] = self.proj(self.items[k].location.xyz if False else (self.items[k].location.x, ROW_Y, 0.0))
        elif sc["id"] == "sp01":
            self.pose(t)
            bpy.context.view_layer.update()
            a = meta["anchors"]
            for side, sg in (("L", -1), ("R", 1)):
                o = self.wing[side]; a["wing" + side] = self.proj((sg * 0.55 + o.location.x, 0, o.location.z + 0.02))
            a["base"] = self.proj((0.0, -0.40, 0.04)); a["nose"] = self.proj((0.0, 0.37, 0.04))
            a["seat"] = self.proj((self.sg.location.x - 0.06, self.sg.location.y, self.sg.location.z + 0.02))
            a["pilot"] = self.proj((self.pilot.location.x, self.pilot.location.y, self.pilot.location.z + 0.19))
        else:
            T = self.T3
            self.seated_state()
            self.place("wheels", t, T["wheels"] - 0.45)
            if "fus" in T: self.place("fus", t, T["fus"] - 0.45)
            self.place("prop", t, T["prop"] - 0.45); self.place("dec", t, T["dec"] - 0.45)
            self.set_cam(self.cam_outro(t)); bpy.context.view_layer.update()
            meta["anchors"]["nose"] = self.proj((0.0, 0.37, 0.04))
            for k in ("fus", "wheels", "prop", "dec"):
                if k == "fus" and "fus" not in T: continue
                meta["anchors"][k] = self.proj((self.items[k].location.x, ROW_Y, 0.0))
        bpy.context.view_layer.update()
        return meta

    def render_frame(self, frame, path):
        meta = self.pose_global(frame)
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/all")
    ap.add_argument("--meta", default="out/meta")
    ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--only", help="comma list of frames (test)")
    ap.add_argument("--reuse", action="store_true", help="reuse old steps 1-3 frames (stale after look changes)")
    ap.add_argument("--meta-only", action="store_true", help="write overlay metadata for every frame, no rendering")
    ap.add_argument("--range", help="first:last frame, inclusive (for previews)")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]   # works under `blender -b -P ... -- args`
    a = ap.parse_args(argv)
    G = timeline.load_all()
    cls = Full
    if any(s["id"] == "c06" for s in G["scenes"]):
        from scene_final import Final as cls
    elif any(s["id"] == "sp02" for s in G["scenes"]):
        from scene_step45 import All as cls
    W = cls(G, (a.w, a.h), a.samples)
    os.makedirs(a.out, exist_ok=True); os.makedirs(a.meta, exist_ok=True)
    # reuse frames already rendered for steps 1-3
    old = os.path.join(HERE, "out", "frames"); s1 = G["scenes"][1]
    for f in (range(s1["n"]) if a.reuse else []):
        src = os.path.join(old, f"f{f:04d}.png"); dst = os.path.join(a.out, f"a{s1['f0'] + f:04d}.png")
        if os.path.exists(src) and not os.path.exists(dst):
            os.link(src, dst)
    if a.range:
        lo, hi = (int(x) for x in a.range.split(":")); frames = range(lo, min(hi, G["total"] - 1) + 1)
    else:
        frames = [int(x) for x in a.only.split(",")] if a.only else range(G["total"])
    t0 = time.time(); done = 0
    for f in frames:
        p = os.path.join(a.out, f"a{f:04d}.png"); mp = os.path.join(a.meta, f"m{f:04d}.json")
        if a.meta_only:
            if not os.path.exists(mp):
                json.dump(W.pose_global(f), open(mp, "w"))
            continue
        if os.path.exists(p) and os.path.exists(mp):
            continue
        if os.path.exists(p):
            json.dump(W.pose_global(f), open(mp, "w")); continue
        meta = W.render_frame(f, os.path.abspath(p))
        json.dump(meta, open(mp, "w")); done += 1
        print(f"frame {f}/{G['total']} done={done} elapsed {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
