"""Full-video 3D scenes: steps 6-9 (c03), 10-14 (c04), 15-18 (c05), paint and decals (c06) and the reveal outro (o3d).
Extends scene_step45.All. Every pose is a pure function of scene-local time. The whole assembled plane hangs off the empty `pl`
(wing assembly + fuselage halves + new parts) so it can be rolled over and lifted. Plane-local axes: +Y nose, fuselage axis at z=0.075,
wing underside at z=0, wing top at about z=0.058. Parts approach from a world offset, converted to plane-local so they also work upside-down.
Part roles are read from the drawings on page 2 of the Revell sheet; wording and animation are ours."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import bpy
from mathutils import Vector, Matrix, Euler
from engine.ease import Track, prog, lerp, clamp
import scene3d as S3, scene3d_full as F, scene_step45 as S45, timeline, airframe
from scene3d_full import ROW_Y

SEAM_Z = S45.SEAM_Z
LIFT = airframe.LIFT          # raise the plane this much when the wheels are down
ZTOP = 0.264                  # height of the upside-down plane's origin: pilot head just clears the cradle
HOLD = 0.0


def _bump(t, t0, dur):
    d = t - (t0 + dur)
    return 0.004 * math.exp(-d * 11) * abs(math.sin(d * 24)) if d >= 0 else 0.0


class Final(S45.All):
    def __init__(self, G, res=(1280, 720), samples=12):
        super().__init__(G, res, samples)
        sid = {s["id"]: s for s in G["scenes"]}
        self.TS = {k: sid[k]["T"] for k in ("c03", "c04", "c05", "c06", "o3d") if k in sid}
        self.pl = bpy.data.objects.new("plane", None); bpy.context.collection.objects.link(self.pl)
        for side in ("L", "R"): self.piv[side].parent = self.pl
        self.wa.parent = self.pl
        self.nv = {}
        self.build_new()
        for o in self.nv.values(): self.vis(o, False)

    # ------------------------------------------------------------------ helpers
    def vis(self, o, v):
        o.hide_render = not v
        for c in o.children_recursive: c.hide_render = not v

    def grp(self, name, loc, parent=None):
        e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc
        if parent is not None: e.parent = parent
        self.nv[name] = e; return e

    def set_plane(self, flip=0.0, lift=0.0, yaw=0.0):
        th = math.pi * flip
        z = lift + ZTOP * (1 - math.cos(th)) / 2 + 0.82 * math.sin(th)
        self.pl.rotation_euler = (0, th, yaw); self.pl.location = (0, 0, z)
        bpy.context.view_layer.update()

    def lo(self, wv):
        """World-space offset vector -> plane-local offset."""
        return self.pl.matrix_world.to_3x3().inverted() @ Vector(wv)

    def fly(self, name, tgt, t, t0, dur=0.8, off=(0, 0, 0.25), spin=0.0, show_before=False):
        o = self.nv[name]
        on = t >= t0
        self.vis(o, on or show_before)
        if not (on or show_before): return o
        p = prog(t, t0, dur, "in"); lf = self.lo(off)
        o.location = Vector(tgt) + lf * (1 - p) + self.lo((0, 0, 1)) * _bump(t, t0, dur)
        if spin: o.rotation_euler = (0, 0, math.radians(spin * (1 - p)))
        return o

    def W(self, local):
        v = self.pl.matrix_world @ Vector(local); return self.proj((v.x, v.y, v.z))

    def anc(self, key, local_pt):
        """Overlay anchor given as a plane-local point; projected after the camera for this frame is set."""
        self._anc[key] = (local_pt, False)

    def ancw(self, key, world_pt):
        self._anc[key] = (world_pt, True)

    def hide_new(self):
        for o in self.nv.values(): self.vis(o, False)
        for k in ("p1", "p2", "p3", "cut", "knife", "dec"): self._set_vis(self.items[k], False)

    # ------------------------------------------------------------------ geometry
    def build_new(self):
        M = S3.mat_plastic
        camo = airframe.camo_material("camo_tail")
        glass = M("canopy2", (0.30, 0.45, 0.6), 0.06, 0.0, coat=0.8)
        steel = M("steel2", (0.40, 0.42, 0.46), 0.25, 0.02, spec=0.8)
        dark = M("dark2", (0.05, 0.055, 0.065), 0.45, 0.05)
        rust = M("rust", (0.12, 0.07, 0.04), 0.5, 0.05)
        blue = M("blue_u", (0.78, 0.76, 0.70), 0.45, 0.1)
        rubber = M("rubber2", (0.025, 0.025, 0.03), 0.65, 0.2)
        hubm = M("hub2", (0.45, 0.46, 0.5), 0.3, 0.05)
        legm = M("leg2", (0.22, 0.24, 0.28), 0.4, 0.05)
        foam = M("foam", (0.62, 0.60, 0.55), 0.85, 0.3)
        spinm = M("spin2", (0.05, 0.05, 0.06), 0.35, 0.05); palem = M("spinpale", (0.55, 0.62, 0.52), 0.35, 0.05); tipm = M("proptip", (0.85, 0.68, 0.08), 0.4, 0.05)
        sprm = M("sprue", (0.40, 0.42, 0.46), 0.5, 0.1)
        pl = self.pl
        # --- step 6: tailplanes (parts 14, 15) and exhaust stacks (19, 20)
        for sx in (-1, 1):
            g = self.grp(f"tp{sx}", (sx * 0.13, -0.72, 0.105), pl)
            S3.ellipsoid("tailplane", (0.15, 0.06, 0.008), (0, 0, 0), camo, parent=g)
            g = self.grp(f"stk{sx}", (sx * 0.0, 0, 0), pl)
            for k in range(3):
                S3.ellipsoid("stack", (0.008, 0.021, 0.008), (sx * 0.053, 0.35 + 0.055 * k, 0.088), rust, rot=(math.radians(-8), 0, 0), parent=g)
        # --- step 7: tail wheel (21); steps 7-8: underwing parts 17, 26, 16, 18
        g = self.grp("tailwheel", (0, -0.70, 0.0), pl)
        S3.cyl("fork", 0.004, 0, (0, 0, 0.066), (0, 0, 0.040), legm, parent=g)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.008, minor_radius=0.005, location=(0, 0, 0.034), rotation=(0, math.radians(90), 0))
        t = bpy.context.active_object; t.data.materials.append(rubber); S3.smooth(t); t.parent = g
        g = self.grp("u17", (0, 0.40, 0.0), pl); S3.box("p17", (0.15, 0.08, 0.020), (0, 0, -0.006), blue, 0.003, parent=g)
        g = self.grp("u26", (-0.42, -0.02, 0.0), pl); S3.box("p26", (0.06, 0.06, 0.016), (0, 0, -0.004), blue, 0.002, parent=g)
        g = self.grp("u16", (-0.30, 0.10, 0.0), pl); S3.ellipsoid("p16", (0.040, 0.075, 0.016), (0, 0, -0.003), blue, parent=g)
        g = self.grp("u18", (0.30, 0.10, 0.0), pl); S3.ellipsoid("p18", (0.040, 0.075, 0.016), (0, 0, -0.003), blue, parent=g)
        # --- foam cradle for working on the underside
        for sx in (-1, 1):
            g = self.grp(f"cradle{sx}", (sx * 0.45, 0.0, 0.0))
            S3.box("foam", (0.16, 0.34, 0.205), (0, 0, 0.1025), foam, 0.03, parent=g)
        # --- sprue with a part on it, for the tips
        g = self.grp("sprue", (-0.78, -0.37, 0.0))
        S3.box("bar", (0.012, 0.16, 0.006), (0, 0, 0.003), sprm, 0.001, parent=g)
        for k, yy in enumerate((-0.05, 0.0, 0.05)):
            S3.box("twig", (0.04, 0.006, 0.005), (0.026, yy, 0.0025), sprm, 0.001, parent=g)
        self.sprue_part = S3.box("part", (0.034, 0.03, 0.006), (0.060, 0.0, 0.003), sprm, 0.002, parent=g)
        self.sprue_part.name = "sprue_part"
        # --- steps 10-14: two wheel assemblies, each: leg (attach end up), tyre and hub on an empty `wh` at the axle
        self.wheel = {}
        for sx in (-1, 1):
            g = self.grp(f"gear{sx}", (sx * 0.205, 0.02, 0.0), pl)
            leg = S3.cyl("leg", 0.010, 0, (0, 0, 0.040), (0, 0, -0.035), legm, parent=g)
            wh = bpy.data.objects.new("wh", None); bpy.context.collection.objects.link(wh); wh.parent = g; wh.location = (0, 0, -0.040)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.011, location=(0, 0, 0), rotation=(0, math.radians(90), 0),
                                            major_segments=48, minor_segments=24)
            tire = bpy.context.active_object; tire.data.materials.append(rubber); S3.smooth(tire); tire.parent = wh
            hub = S3.cyl("hub", 0.016, 0, (-0.012, 0, 0), (0.012, 0, 0), hubm, parent=wh)
            self.wheel[sx] = dict(g=g, leg=leg, wh=wh, tire=tire, hub=hub)
        # --- step 15: canopy (22), aerial mast (25)
        self.grp("canopy", (0, 0.03, 0.155), pl); S3.ellipsoid("glass", (0.036, 0.135, 0.056), (0, 0, 0), glass, parent=self.nv["canopy"])
        g = self.grp("mast", (0, -0.22, 0.13), pl)
        S3.cyl("rod", 0.0035, 0, (0, 0, 0), (0, -0.015, 0.10), dark, parent=g)
        S3.ellipsoid("cap", (0.006, 0.006, 0.006), (0, -0.015, 0.10), steel, parent=g)
        # --- steps 16-18: propeller (27), spinner (30), shaft parts (28, 29)
        g = self.grp("prop", (0, 0.575, 0.075), pl)
        for k in range(3):
            a = math.radians(120 * k)
            # radial in the x-z plane (about the nose axis Y), with a small pitch twist about the blade's own long axis
            rot = (Euler((0, a, 0)).to_matrix() @ Euler((0, 0, math.radians(14))).to_matrix()).to_euler()
            d = (math.sin(a), 0.0, math.cos(a))
            S3.ellipsoid("blade", (0.017, 0.012, 0.115), (d[0] * 0.11, 0.0, d[2] * 0.11), spinm, rot=tuple(rot), seg=32, parent=g)
            S3.ellipsoid("bladetip", (0.0175, 0.0125, 0.030), (d[0] * 0.200, 0.0, d[2] * 0.200), tipm, rot=tuple(rot), seg=24, parent=g)
        self.spinner = self.grp("spinner", (0, 0.575, 0.075), pl)
        S3.ellipsoid("cone", (0.034, 0.075, 0.034), (0, 0.055, 0), palem, seg=48, parent=self.spinner)
        S3.cyl("backplate", 0.040, 0, (0, -0.02, 0), (0, 0.005, 0), hubm, parent=g)
        g = self.grp("shaft", (0, 0.575, 0.075), pl); S3.cyl("rod", 0.006, 0, (0, -0.02, 0), (0, 0.07, 0), steel, parent=g)
        g = self.grp("p28", (0, 0.575, 0.075), pl); S3.cyl("d28", 0.014, 0, (0, 0.010, 0), (0, 0.020, 0), hubm, parent=g)
        g = self.grp("p29", (0, 0.575, 0.075), pl); S3.cyl("d29", 0.011, 0, (0, 0.022, 0), (0, 0.030, 0), steel, parent=g)
        # --- paint and decals: roundels (wing top L/R, fuselage side L), water dish
        rr = S3.mat_plastic("rr2", (0.5, 0.04, 0.05), 0.4, bump=0); ww = S3.mat_plastic("ww2", (0.8, 0.8, 0.78), 0.4, bump=0)
        bb = S3.mat_plastic("bb2", (0.04, 0.12, 0.4), 0.4, bump=0)
        yy = S3.mat_plastic("yy2", (0.85, 0.68, 0.06), 0.4, bump=0)
        for name, rad in (("dl", 0.046), ("dr", 0.046), ("df", 0.026)):
            g = self.grp(name, (0, 0, 0))
            rings = ((rad, bb, 0.0), (rad * 0.72, ww, 0.0006), (rad * 0.46, rr, 0.0012))
            if name == "df": rings = ((rad * 1.30, yy, -0.0006),) + rings
            for r, m, z in rings:
                S3.cyl("ring", r, 0, (0, 0, z), (0, 0, z + 0.0016), m, parent=g)
        g = self.grp("finflash", (0, -0.70, 0.20), pl)
        for sx in (-1, 1):
            for k, m in enumerate((bb, ww, rr)):
                S3.box("stripe", (0.0022, 0.022, 0.12), (sx * 0.0112, 0.030 - 0.022 * k - 0.0, -0.01), m, 0.0004, rot=(math.radians(-10), 0, 0), parent=g)
        g = self.grp("dish", (-0.95, -0.33, 0.0))
        S3.cyl("bowl", 0.07, 0, (0, 0, 0.0), (0, 0, 0.022), M("dish", (0.82, 0.82, 0.85), 0.2, 0.0, coat=0.4), parent=g)
        S3.cyl("water", 0.062, 0, (0, 0, 0.0215), (0, 0, 0.0232), M("water", (0.4, 0.6, 0.75), 0.05, 0.0, coat=0.9), parent=g)
        g = self.grp("swab", (0, 0, 0)); S3.cyl("stick", 0.004, 0, (0, -0.07, 0), (0, 0.05, 0), M("swabw", (0.88, 0.86, 0.8), 0.7, 0.0), parent=g)
        S3.ellipsoid("tip", (0.007, 0.011, 0.007), (0, 0.055, 0), M("cotton", (0.95, 0.95, 0.95), 0.9, 0.0), parent=g)
        self.sheet = self.grp("sheet", (-0.95, -0.62, 0.0))
        S3.box("paper", (0.12, 0.09, 0.0015), (0, 0, 0.001), M("paper2", (0.75, 0.75, 0.72), 0.5, bump=0), 0.0004, parent=self.sheet)

    # ------------------------------------------------------------------ scene state of every part
    def base_state(self, tail=True, stacks=True, under=True, tailwheel=True, gear=False, canopy=False, mast=False, prop=False, decals=False):
        """Everything fully attached, at its rest place in plane-local coordinates. Parts not in the state stay hidden."""
        N = self.nv
        for o in N.values(): self.vis(o, False)
        for sx in (-1, 1):
            if tail: self.vis(N[f"tp{sx}"], True); N[f"tp{sx}"].location = (sx * 0.13, -0.72, 0.105)
            if stacks: self.vis(N[f"stk{sx}"], True); N[f"stk{sx}"].location = (0, 0, 0)
            if gear: self.vis(self.wheel[sx]["g"], True); self.rest_wheel(sx)
        if tailwheel: self.vis(N["tailwheel"], True); N["tailwheel"].location = (0, -0.70, 0)
        if under:
            for k, loc in (("u17", (0, 0.40, 0)), ("u26", (-0.42, -0.02, 0)), ("u16", (-0.30, 0.10, 0)), ("u18", (0.30, 0.10, 0))):
                self.vis(N[k], True); N[k].location = loc
        if canopy: self.vis(N["canopy"], True); N["canopy"].location = (0, 0.03, 0.155)
        if mast: self.vis(N["mast"], True); N["mast"].location = (0, -0.22, 0.13)
        if prop:
            for k in ("prop", "spinner", "shaft", "p28", "p29"): self.vis(N[k], True); N[k].location = (0, 0.575, 0.075); N[k].rotation_euler = (0, 0, 0)
        if decals:
            self.vis(N["dl"], True); N["dl"].location = (-0.50, -0.02, 0.0562); N["dl"].rotation_euler = (0, 0, 0)
            self.vis(N["dr"], True); N["dr"].location = (0.50, -0.02, 0.0562); N["dr"].rotation_euler = (0, 0, 0)
            self.vis(N["df"], True); N["df"].location = (-0.0592, -0.10, 0.082); N["df"].rotation_euler = (0, math.radians(-90), 0)
            self.vis(N["finflash"], True); N["finflash"].location = (0, -0.70, 0.20)

    def rest_wheel(self, sx):
        w = self.wheel[sx]
        w["g"].location = (sx * 0.205, 0.02, 0.0); w["g"].rotation_euler = (0, 0, 0)
        w["leg"].location = (0, 0, 0); w["tire"].location = (0, 0, 0); w["hub"].location = (0, 0, 0); w["wh"].rotation_euler = (0, 0, 0)
        w["wh"].location = (0, 0, -0.040)

    # ------------------------------------------------------------------ dispatcher
    def pose_global(self, frame):
        sc, t = timeline.locate(self.G, frame)
        sid = sc["id"]
        full = "c06" in self.TS
        if sid in ("c03", "c04", "c05", "c06") or (sid == "o3d" and full):
            self.wa.location = (0, 0, 0)
            for g in self.items.values(): self._set_vis(g, False)
            self.seated_state(); self._show_halves(True); self.glue.hide_render = True
            for side in ("L", "R"):
                pv = self.piv[side]; pv.rotation_euler = (0, 0, 0); pv.location = (0, 0, SEAM_Z)
            self.hide_new()
            meta = dict(scene=sid, t=round(t, 4), anchors={})
            self._anc = {}
            getattr(self, "pose_" + sid)(t, self.TS[sid], meta["anchors"])
            bpy.context.view_layer.update()
            for k, (pt, world) in self._anc.items():          # project now that the camera and plane are in place
                p = Vector(pt) if world else self.pl.matrix_world @ Vector(pt)
                meta["anchors"][k] = self.proj((p.x, p.y, p.z))
            return meta
        self.pl.location = (0, 0, 0); self.pl.rotation_euler = (0, 0, 0)
        self.hide_new()
        meta = super().pose_global(frame)
        return meta

    # ------------------------------------------------------------------ c03: steps 6-9
    def pose_c03(self, t, T, A):
        N = self.nv
        # plane roll: over for step 7 (cradle), back for step 9
        f_in = prog(t, T["flip"] - 1.0, 2.4, "inout"); f_out = prog(t, T["s9"] + 0.9, 2.3, "inout")
        flip = f_in * (1 - f_out)
        self.set_plane(flip, 0.0)
        cr = prog(t, T["s7"] + 0.2, 1.2, "inout") * (1 - prog(t, T["s9"] + 2.6, 1.3, "inout"))
        for sx in (-1, 1):
            c = N[f"cradle{sx}"]; self.vis(c, cr > 0.01); c.location = (sx * (0.45 + 0.55 * (1 - cr)), 0, 0)
        # step 6
        for sx, k in ((-1, "l14"), (1, "l15")):
            self.fly(f"tp{sx}", (sx * 0.13, -0.72, 0.105), t, T[k] - 0.2, 1.0, off=(sx * 0.35, 0.0, 0.22))
        for sx, k in ((-1, "l19"), (1, "l20")):
            self.fly(f"stk{sx}", (0, 0, 0), t, T[k] - 0.2, 0.9, off=(sx * 0.25, 0.0, 0.14))
        # tip: sprue, cutters, knife
        sp = N["sprue"]; on = T["tip0"] + 0.3 <= t < T["tip1"] + 0.6
        self.vis(sp, on)
        if on:
            self.sprue_part.hide_render = t > T["sprue"] + 1.0
            self.place("cut", t, T["tip0"] + 0.2); self.place("knife", t, T["knife"] - 0.5)
            self.items["cut"].location.y = ROW_Y + 0.05 * prog(t, T["sprue"] + 0.4, 0.6, "inout")
            self.items["cut"].location.x = -0.78; self.items["cut"].rotation_euler.z = 0
            self.items["knife"].location.x = -0.52
        # step 7 and 8
        self.fly("u17", (0, 0.40, 0), t, T["l17"] - 0.3, 0.9, off=(0, 0, 0.30))
        self.fly("tailwheel", (0, -0.70, 0), t, T["l21"] - 0.3, 0.9, off=(0, 0, 0.30))
        self.fly("u26", (-0.42, -0.02, 0), t, T["l26"] - 0.3, 0.8, off=(0, 0, 0.28))
        self.fly("u16", (-0.30, 0.10, 0), t, T["l16"] - 0.3, 0.8, off=(0, 0, 0.28))
        self.fly("u18", (0.30, 0.10, 0), t, T["l18"] - 0.3, 0.8, off=(0, 0, 0.28))
        # anchors
        self.anc("tpL", (-0.15, -0.72, 0.11)); self.anc("tpR", (0.15, -0.72, 0.11))
        self.anc("stkL", (-0.053, 0.40, 0.09)); self.anc("stkR", (0.053, 0.40, 0.09))
        self.anc("u17", (0, 0.40, 0.0)); self.anc("u21", (0, -0.70, 0.03)); self.anc("u26", (-0.42, -0.02, 0.0))
        self.anc("u16", (-0.30, 0.10, 0.0)); self.anc("u18", (0.30, 0.10, 0.0))
        # camera
        cam = Track([
            (0.0, (-0.80, -1.55, 0.80, 0.0, -0.55, 0.10)),
            (T["s6b"] - 0.3, (-0.80, -1.55, 0.80, 0.0, -0.55, 0.10), "sine"),
            (T["s6b"] + 1.2, (-1.05, -0.50, 0.85, 0.0, 0.30, 0.08), "inout"),
            (T["tip0"] - 0.2, (-1.05, -0.50, 0.85, 0.0, 0.30, 0.08), "sine"),
            (T["tip0"] + 1.0, (-0.55, -1.55, 0.78, -0.55, -0.45, 0.05), "inout"),
            (T["s7"] + 0.2, (-0.55, -1.55, 0.78, -0.55, -0.45, 0.05), "sine"),
            (T["flip"] - 0.2, (0.0, -4.00, 2.00, 0.0, 0.0, 0.75), "inout"),
            (T["l17"] + 0.4, (0.0, -1.60, 1.15, 0.0, 0.20, 0.22), "inout"),
            (T["l21"] + 1.2, (-0.30, -1.55, 1.15, 0.0, -0.50, 0.22), "inout"),
            (T["s8"] + 0.3, (-0.75, -1.10, 0.95, -0.25, 0.0, 0.22), "inout"),
            (T["s9"] + 2.0, (0.0, -4.00, 2.00, 0.0, 0.0, 0.75), "inout"),
            (T["s9"] + 3.4, (0.0, -1.55, 0.95, 0.0, 0.0, 0.10), "inout"),
            (T["dur"], (0.05, -1.45, 0.85, 0.0, 0.0, 0.10), "sine")])(t)
        self.set_cam(cam)
        # parts present at rest (those that have already arrived stay where they are; fly() already placed them)
        # tailplanes etc. that have not arrived yet are hidden by fly(); parts already arrived are placed by fly() with p=1.

    # ------------------------------------------------------------------ c04: steps 10-14 (wheels)
    def pose_c04(self, t, T, A):
        N = self.nv
        # plane: upright, rolled over for the leg sockets (step 11-13), back up for step 14
        f_in = prog(t, T["s11"] - 1.6, 2.3, "inout"); f_out = prog(t, T["s14"] + 0.3, 2.2, "inout")
        flip = f_in * (1 - f_out)
        # step 14: wheels fold up into the wing, then come back down; the plane drops and rises with them
        fold = prog(t, T["tuck"] - 0.3, 1.3, "inout") * (1 - prog(t, T["tuck"] + 1.2, 1.2, "inout"))
        lift = LIFT * (1 - fold) * prog(t, T["s14"] + 2.4, 1.0, "inout")
        self.set_plane(flip, lift)
        self.base_state(gear=False)
        cr = prog(t, T["s11"] - 1.8, 1.2, "inout") * (1 - prog(t, T["s14"] + 2.2, 1.3, "inout"))
        for sx in (-1, 1):
            c = N[f"cradle{sx}"]; self.vis(c, cr > 0.01); c.location = (sx * (0.45 + 0.55 * (1 - cr)), 0, 0)
        # wheel A (sx=-1): built on the mat during step 10, inserted at step 11; wheel B (sx=+1): built at step 12, inserted at step 13
        for sx, tb, ti, tr in ((-1, T["l1"] - 0.3, T["slide"] - 0.6, T["roll"]), (1, T["l4"] - 0.3, T["slide2"] - 0.6, None)):
            self.pose_wheel(sx, t, tb, ti, tr, fold, A, T)
        # camera
        cam = Track([
            (0.0, (0.35, -1.05, 0.55, 0.60, -0.38, 0.05)),
            (T["s11"] - 2.0, (0.35, -1.05, 0.55, 0.60, -0.38, 0.05), "sine"),
            (T["s11"] - 0.45, (0.0, -4.00, 2.00, 0.0, 0.0, 0.75), "inout"),
            (T["s11"] + 1.2, (0.85, -1.05, 0.85, -0.05, 0.0, 0.15), "inout"),      # 3/4 view: wheel A arrives at its socket
            (T["s12"] - 0.5, (0.90, -1.00, 0.80, -0.05, 0.0, 0.15), "sine"),
            (T["s12"] + 1.2, (0.30, -1.10, 0.95, 0.40, -0.30, 0.15), "inout"),      # wheel B built on the mat
            (T["s13"] - 0.3, (0.85, -1.05, 0.85, 0.10, 0.0, 0.15), "inout"),        # 3/4 view: wheel B inserts
            (T["s14"] - 0.2, (0.90, -1.00, 0.80, 0.05, 0.0, 0.15), "sine"),
            (T["s14"] + 1.6, (0.95, -0.95, 0.55, 0.0, 0.0, 0.12), "inout"),         # 3/4 low view for wheels-up and the end
            (T["dur"], (0.90, -1.00, 0.52, 0.0, 0.0, 0.10), "sine")])(t)
        self.set_cam(cam)

    def pose_wheel(self, sx, t, tb, ti, troll, fold, A, T):
        """tb: start building on the mat, ti: start flying to the socket (arrives ti+1.3), troll: little roll time."""
        w = self.wheel[sx]; g = w["g"]
        mat_xy = Vector((0.62 - (0.0 if sx < 0 else 0.0), -0.38, 0.0))
        if t < tb:
            self.vis(g, False); return
        self.vis(g, True)
        arrive = ti + 1.3
        # world pose of the assembled wheel on the mat: leg attach end up at z = 0.077, tyre centre z = 0.037
        if t < ti:
            g.parent = None
            # build: tyre sits first, hub slides in, leg lowers on top
            pt = prog(t, tb, 0.6, "in"); ph = prog(t, tb + 0.9, 0.7, "inout"); pg = prog(t, tb + 1.9, 0.8, "inout")
            g.matrix_world = Matrix.Translation(mat_xy + Vector((0, 0, 0.077)))
            self.ancw("build", (mat_xy.x, mat_xy.y, 0.04))
            w["tire"].location = (0, 0, (1 - pt) * 0.15)
            w["hub"].location = ((1 - ph) * 0.12, 0, 0.0)
            w["leg"].location = (0, 0, (1 - pg) * 0.12)
            if troll is not None and t > troll:
                d = t - troll; r = prog(t, troll, 1.6, "sine")
                g.matrix_world = Matrix.Translation(mat_xy + Vector((0.07 * r, 0, 0.077)))
                w["wh"].rotation_euler = (-0.07 * r / 0.037, 0, 0)
            return
        # flight from the mat to the socket on the (rolled-over) plane; the wheel turns over to match the socket
        sock_local = Vector((sx * 0.205, 0.02, 0.0))
        q = prog(t, ti, 1.3, "inout")
        if q >= 1.0:
            g.parent = self.pl; g.matrix_parent_inverse = Matrix.Identity(4)
            self.rest_wheel(sx)
            g.rotation_euler = (0, -sx * math.radians(80) * fold, 0)          # wheels-up option: the leg swings out and up into the wing
        else:
            g.parent = None
            sock_world = self.pl.matrix_world @ sock_local
            start = mat_xy + Vector((0, 0, 0.077))
            pos = start.lerp(sock_world, q) + Vector((0, 0, 0.18 * math.sin(math.pi * q)))
            g.matrix_world = Matrix.Translation(pos) @ Euler((0, math.pi * q, 0), "XYZ").to_matrix().to_4x4()
            for k in ("leg", "tire", "hub"): w[k].location = (0, 0, 0)
            w["wh"].rotation_euler = (0, 0, 0)
        self.anc(f"wh{sx}", sock_local + Vector((0, 0, -0.040)))

    # ------------------------------------------------------------------ c05: steps 15-18
    def pose_c05(self, t, T, A):
        N = self.nv
        self.set_plane(0.0, LIFT)
        self.base_state(gear=True)
        for sx in (-1, 1): self.wheel[sx]["g"].parent = self.pl
        self.fly("canopy", (0, 0.03, 0.155), t, T["canopy"] - 0.4, 1.1, off=(0, 0, 0.35))
        self.fly("mast", (0, -0.22, 0.13), t, T["mast"] - 0.3, 0.9, off=(0, -0.05, 0.25))
        # tip: tiny dab of cement
        # step 16: spinner onto the propeller, lying flat on the mat
        pos = Vector((0.62, -0.42, 0.0)); Rx = Euler((math.pi / 2, 0, 0), "XYZ").to_matrix().to_4x4()
        pr, sp = N["prop"], self.spinner
        for o in (pr, sp):
            o.parent = None
        sh, p28, p29 = N["shaft"], N["p28"], N["p29"]
        if t < T["s18"]:
            on = t >= T["s16"] - 0.3
            for o in (pr, sp): self.vis(o, on)
            if on:
                pp = prog(t, T["s16"] - 0.3, 0.8, "in")
                pr.matrix_world = Matrix.Translation(pos + Vector((0, 0, 0.012 + (1 - pp) * 0.2))) @ Rx
                ps = prog(t, T["spin"] - 0.3, 1.2, "inout")
                sp.matrix_world = Matrix.Translation(pos + Vector((0, 0, 0.012 + 0.0 + (1 - ps) * 0.12))) @ Rx
            # shaft parts 28 and 29 slide onto the shaft sticking out of the nose
            self.vis(sh, t >= T["s17"] - 0.2)
            sh.parent = self.pl; sh.location = (0, 0.575, 0.075)
            for o, k, d in ((p28, "l28", 0.10), (p29, "l29", 0.12)):
                self.vis(o, t >= T[k] - 0.3)
                o.parent = self.pl
                o.location = Vector((0, 0.575, 0.075)) + self.lo((0, 0, 0)) + Vector((0, d * (1 - prog(t, T[k] - 0.3, 0.9, "inout")), 0.0)) + \
                    Vector((0, 0, 0.10 * (1 - prog(t, T[k] - 0.3, 0.9, "inout"))))
            self.ancw("prop", (pos.x, pos.y, 0.05)); self.ancw("spin", (pos.x, pos.y, 0.07))
        else:
            # step 18: the propeller travels to the nose, turning upright, and is pushed in; then a gentle spin
            for o in (sh, p28, p29): self.vis(o, True); o.parent = self.pl
            sh.location = (0, 0.575, 0.075); p28.location = (0, 0.575, 0.075); p29.location = (0, 0.575, 0.075)
            q = prog(t, T["s18"] + 0.2, 2.6, "inout")
            nose_w = self.pl.matrix_world @ Vector((0, 0.575 + 0.10 * (1 - prog(t, T["nose"] + 0.3, 0.9, "inout")), 0.075))
            start = pos + Vector((0, 0, 0.012)); mid = start.lerp(nose_w, q) + Vector((0, 0, 0.30 * math.sin(math.pi * q)))
            ang = (1 - q) * math.pi / 2
            Rq = Euler((ang, 0, 0), "XYZ").to_matrix().to_4x4()
            spinr = math.radians(220) * max(0.0, t - T["nose"] - 1.2) * (1 - prog(t, T["done"] + 0.5, 2.0)) * 0.5
            for o in (pr, sp):
                self.vis(o, True)
                o.matrix_world = Matrix.Translation(mid) @ Rq
            if q >= 1.0:
                for o in (pr, sp): o.parent = self.pl; o.location = (0, 0.575 + 0.10 * (1 - prog(t, T["nose"] + 0.3, 0.9, "inout")), 0.075)
                pr.rotation_euler = (0, spinr, 0); sp.rotation_euler = (0, spinr, 0)
            self.anc("prop", (0, 0.575 + 0.12, 0.075))
        self.anc("canopy", (0, 0.03, 0.215)); self.anc("mast", (0, -0.235, 0.23))
        self.anc("nose", (0, 0.65, 0.075))
        cam = Track([
            (0.0, (-0.60, -1.50, 0.95, 0.0, 0.0, 0.14)),
            (T["s15"] + 2.0, (-0.60, -1.50, 0.95, 0.0, 0.03, 0.15), "sine"),
            (T["mast"] - 0.2, (0.45, -1.35, 0.85, 0.0, -0.10, 0.14), "inout"),
            (T["tip0"] + 0.5, (0.45, -1.35, 0.85, 0.0, -0.10, 0.14), "sine"),
            (T["s16"] - 0.3, (0.75, -1.05, 0.55, 0.62, -0.42, 0.04), "inout"),
            (T["s17"] - 0.4, (0.75, -1.05, 0.55, 0.62, -0.42, 0.04), "sine"),
            (T["l28"] - 0.3, (0.70, 0.10, 0.50, 0.0, 0.55, 0.09), "inout"),
            (T["s18"] - 0.2, (0.70, 0.10, 0.50, 0.0, 0.55, 0.09), "sine"),
            (T["s18"] + 1.8, (0.85, -0.95, 0.62, 0.30, -0.05, 0.10), "inout"),
            (T["nose"] + 0.8, (0.62, 0.15, 0.40, 0.0, 0.60, 0.09), "inout"),
            (T["done"] + 0.2, (-0.40, -1.15, 0.50, 0.0, 0.15, 0.12), "inout"),
            (T["dur"], (-0.55, -1.40, 0.62, 0.0, 0.05, 0.12), "sine")])(t)
        self.set_cam(cam)

    # ------------------------------------------------------------------ c06: paint and decals
    def pose_c06(self, t, T, A):
        N = self.nv
        self.set_plane(0.0, LIFT)
        self.base_state(gear=True, canopy=True, mast=True, prop=True)
        for sx in (-1, 1): self.wheel[sx]["g"].parent = self.pl
        for k in ("prop", "spinner", "shaft", "p28", "p29"): N[k].parent = self.pl
        self.place("p1", t, T["light"] - 0.5); self.place("p2", t, T["olive"] - 0.5); self.place("p3", t, T["earth"] - 0.5)
        # sprue tip: painting the parts on the sprue
        sp = N["sprue"]; on = T["tip0"] + 0.2 <= t < T["tip1"] + 0.6
        self.vis(sp, on)
        if on:
            self.sprue_part.hide_render = False
            self.place("knife", t, T["tip0"] + 0.2)
        # decals
        self.vis(N["sheet"], t >= T["d0"]); self.vis(N["dish"], t >= T["d0"] + 0.4)
        sh = Vector(N["sheet"].location); dish = Vector(N["dish"].location)
        order = (("dl", T["cut"] + 0.4, Vector((-0.50, -0.02, 0.0562)), None),
                 ("dr", T["cut"] + 2.4, Vector((0.50, -0.02, 0.0562)), None),
                 ("df", T["cut"] + 4.4, Vector((-0.0592, -0.10, 0.082)), "side"))
        for name, t0, tgt, kind in order:
            o = N[name]; self.vis(o, t >= t0)
            if t < t0: continue
            u = t - t0
            start = sh + Vector((0.0, 0.0, 0.004)); wpos = dish + Vector((0, 0, 0.03))
            tgtw = self.pl.matrix_world @ tgt
            if u < 0.6: pos = start.lerp(wpos + Vector((0, 0, 0.10)), u / 0.6) + Vector((0, 0, 0.05 * math.sin(math.pi * u / 0.6)))
            elif u < 1.0: pos = (wpos + Vector((0, 0, 0.10))).lerp(wpos, (u - 0.6) / 0.4)
            elif u < 1.4: pos = wpos.lerp(wpos + Vector((0, 0, 0.10)), (u - 1.0) / 0.4)
            elif u < 2.4:
                q = (u - 1.4) / 1.0; q = q * q * (3 - 2 * q)
                pos = (wpos + Vector((0, 0, 0.10))).lerp(tgtw, q) + Vector((0, 0, 0.18 * math.sin(math.pi * q)))
            else: pos = tgtw
            rot = Matrix.Identity(4) if u < 2.4 else Matrix.Identity(4)
            if kind == "side": rot = Euler((0, math.radians(-90 * (prog(t, t0 + 1.4, 1.0, "inout"))), 0), "XYZ").to_matrix().to_4x4()
            o.parent = None; o.matrix_world = Matrix.Translation(pos) @ rot
            if u >= 2.4: o.parent = self.pl; o.location = tgt; o.rotation_euler = (0, math.radians(-90), 0) if kind == "side" else (0, 0, 0)
        self.vis(N["finflash"], t >= T["cut"] + 5.6); N["finflash"].location = (0, -0.70, 0.20)
        # cotton swab presses the decals (and blots)
        sw = N["swab"]; self.vis(sw, T["press"] - 0.3 <= t < T["done"] + 1.0)
        if sw.hide_render is False:
            tgt_seq = ((-0.50, -0.02), (0.50, -0.02))
            u = (t - T["press"]) / 1.0
            i = int(clamp(u, 0, 1.99)); x, y = tgt_seq[i]
            h = 0.03 + 0.02 * abs(math.sin(math.pi * (u % 1.0)))
            sw.matrix_world = Matrix.Translation((x, y - 0.04, h + 0.06)) @ Euler((math.radians(-35), 0, 0), "XYZ").to_matrix().to_4x4()
        self.anc("decal", (-0.50, -0.02, 0.06)); self.anc("decalR", (0.50, -0.02, 0.06))
        self.anc("under", (0.0, 0.0, 0.0))
        cam = Track([
            (0.0, (-0.80, -1.30, 0.40, 0.0, 0.0, 0.10)),
            (T["b0"] - 0.2, (-0.80, -1.30, 0.40, 0.0, 0.0, 0.10), "sine"),
            (T["b0"] + 1.5, (0.55, -1.30, 1.00, 0.0, -0.05, 0.12), "inout"),
            (T["tip0"] - 0.1, (0.55, -1.30, 1.00, 0.0, -0.05, 0.12), "sine"),
            (T["tip0"] + 1.0, (-0.45, -1.55, 0.80, -0.78, -0.40, 0.04), "inout"),
            (T["d0"] - 0.3, (-0.45, -1.55, 0.80, -0.78, -0.40, 0.04), "sine"),
            (T["d0"] + 1.5, (-0.40, -1.25, 0.95, -0.30, -0.15, 0.10), "inout"),
            (T["cut"] + 4.0, (0.20, -1.55, 0.85, 0.0, -0.05, 0.10), "inout"),
            (T["press"] + 0.6, (0.0, -1.20, 1.05, 0.0, 0.0, 0.08), "inout"),
            (T["dur"], (-0.20, -1.65, 0.75, 0.0, 0.0, 0.12), "sine")])(t)
        self.set_cam(cam)

    # ------------------------------------------------------------------ o3d: reveal
    def pose_o3d(self, t, T, A):
        self.base_state(gear=True, canopy=True, mast=True, prop=True, decals=True)
        for sx in (-1, 1): self.wheel[sx]["g"].parent = self.pl
        for k in ("prop", "spinner", "shaft", "p28", "p29", "dl", "dr", "df"): self.nv[k].parent = self.pl
        self.nv["df"].rotation_euler = (0, math.radians(-90), 0)
        orbit = prog(t, 0.0, T["a1"] + 1.0, "inout")
        hero = prog(t, T["a1"] + 0.6, 2.2, "inout")
        ang = math.radians(-70 + 360 * orbit + 35 * hero)           # one full turn, then settle on a front-left three-quarter view
        r = lerp(2.3, 1.95, orbit) + 0.15 * hero; z = lerp(0.85, 0.62, orbit) - 0.12 * hero
        self.set_plane(0.0, LIFT)
        self.set_cam((r * math.sin(ang), -r * math.cos(ang), z, 0.0, 0.0, 0.17))
        self.nv["prop"].rotation_euler = (0, math.radians(160) * prog(t, 0.0, T["a1"], "sine"), 0)
        self.anc("nose", (0, 0.65, 0.075))

    def render_frame(self, frame, path):
        meta = self.pose_global(frame)
        dbg = os.environ.get("SPIT_DBGCAM")             # test only: "x,y,z,fx,fy,fz" overrides the camera
        if dbg: self.set_cam(tuple(float(v) for v in dbg.split(","))); bpy.context.view_layer.update()
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return meta


