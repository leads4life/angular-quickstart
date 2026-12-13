"""Blender (bpy) scene: realistic 3D plastic Spitfire parts on a cutting mat. Original procedural models.
Run with a Python that has `bpy` installed:  python scene3d.py --t 10 --out frame.png
"""
import argparse, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import bpy, bmesh
from mathutils import Vector, Euler
from engine.ease import Track, prog, lerp, clamp
import timeline

K = 0.0016   # 2D px -> scene units (wingspan 1000px = 1.6 units ~ 16 cm at 1/72)


# ----------------------------------------------------------------------------- helpers
def mat_plastic(name, rgb, rough=0.38, bump=0.15, spec=0.5, coat=0.0, scale=900, panels=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except KeyError:
        pass
    if bump > 0:
        tex = n.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale; tex.inputs["Detail"].default_value = 6
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        l.new(tex.outputs["Fac"], bp.inputs["Height"])
        if panels:
            br = n.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 6; br.inputs["Mortar Size"].default_value = 0.010; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 0.6; br.offset = 0.0
            br.inputs["Mortar Smooth"].default_value = 0.6; br.inputs["Bias"].default_value = 0.0
            br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1)
            b2 = n.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.55; b2.inputs["Distance"].default_value = 0.004
            l.new(br.outputs["Fac"], b2.inputs["Height"]); l.new(bp.outputs["Normal"], b2.inputs["Normal"])
            l.new(b2.outputs["Normal"], b.inputs["Normal"])
        else:
            l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def smooth(o):
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.update()


def box(name, size, loc, m, bevel=0.002, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size; o.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
    o.data.materials.append(m); smooth(o)
    if parent: o.parent = parent
    return o


def ellipsoid(name, radii, loc, m, rot=(0, 0, 0), seg=96, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = radii; o.rotation_euler = rot
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); smooth(o)
    if parent: o.parent = parent
    return o


def cyl(name, r, length, p0, p1, m, parent=None):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=32, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m); smooth(o)
    if parent: o.parent = parent
    return o


def clip_panel(o, side):
    """Keep the outer wing part (|x| > 0.304) of an ellipsoid with a Boolean intersect."""
    sg = -1 if side == "L" else 1
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sg * (0.304 + 1.0), 0, 0))
    c = bpy.context.active_object; c.scale = (2.0, 3, 1); c.name = "clipper"
    md = o.modifiers.new("cut", "BOOLEAN"); md.operation = "INTERSECT"; md.object = c; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(c, do_unlink=True)
    smooth(o)


def add_props():
    """Cozy workbench props on the far edge of the mat and on the desk: mug, magnifier, tweezers, brush, plant, kit box, desk lamp."""
    M = mat_plastic
    cer = M("ceramic", (0.78, 0.70, 0.56), 0.25, 0.02, coat=0.4); coffee = M("coffee", (0.10, 0.05, 0.03), 0.15, 0.0, coat=0.6)
    steel = M("p_steel", (0.55, 0.57, 0.6), 0.22, 0.02, spec=0.8); woodm = M("p_wood", (0.30, 0.17, 0.08), 0.5, 0.05)
    clay = M("clay", (0.55, 0.26, 0.15), 0.6, 0.1); leaf = M("leaf", (0.12, 0.30, 0.10), 0.5, 0.05)
    glass = M("p_glass", (0.7, 0.85, 0.95), 0.05, 0.0, coat=1.0); box = M("kitbox", (0.08, 0.18, 0.40), 0.55, 0.05)
    stripe = M("boxstripe", (0.55, 0.06, 0.06), 0.5, 0.0); lampm = M("lampbody", (0.06, 0.07, 0.06), 0.4, 0.05)
    before = set(bpy.data.objects)
    # mug
    cyl("mug", 0.30, 0, (-1.5, 0.78, 0.0), (-1.5, 0.78, 0.62), cer); cyl("coffee", 0.26, 0, (-1.5, 0.78, 0.60), (-1.5, 0.78, 0.625), coffee)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.035, location=(-1.22, 0.78, 0.31), rotation=(math.radians(90), 0, 0))
    h = bpy.context.active_object; h.data.materials.append(cer); smooth(h)
    # magnifier lying on the mat
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.025, location=(-0.95, 0.74, 0.028), major_segments=48)
    r = bpy.context.active_object; r.data.materials.append(steel); smooth(r)
    cyl("lens", 0.33, 0, (-0.95, 0.74, 0.020), (-0.95, 0.74, 0.030), glass)
    cyl("mag_handle", 0.035, 0, (-0.95 + 0.34, 0.74 - 0.05, 0.03), (-0.95 + 0.95, 0.74 - 0.18, 0.03), woodm)
    # tweezers
    for sg in (-1, 1):
        box_ = box
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.50 + 0.55, 0.93 + sg * 0.012, 0.012)); o = bpy.context.active_object
        o.scale = (1.1, 0.014, 0.008); o.rotation_euler = (0, 0, math.radians(sg * 1.2)); o.data.materials.append(steel)
    # paint brush
    cyl("brush_handle", 0.014, 0, (0.45, 0.88, 0.016), (0.45 + 0.9, 0.9, 0.016), woodm); cyl("ferrule", 0.017, 0, (0.45 - 0.1, 0.88, 0.016), (0.45, 0.88, 0.016), steel)
    cyl("bristles", 0.012, 0, (0.45 - 0.22, 0.88, 0.016), (0.45 - 0.1, 0.88, 0.016), coffee)
    # plant
    cyl("pot", 0.20, 0, (1.0, 0.86, 0.0), (1.0, 0.86, 0.30), clay)
    for k in range(6):
        a = math.radians(60 * k + 10)
        ellipsoid("leaf", (0.07, 0.20, 0.025), (1.0 + math.cos(a) * 0.17, 0.86 + math.sin(a) * 0.17, 0.46), leaf, rot=(math.radians(-35), 0, a - math.radians(90)), seg=24)
    # kit box
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.5, 0.70, 0.16)); b = bpy.context.active_object
    b.scale = (1.1, 0.7, 0.32); b.rotation_euler = (0, 0, math.radians(8)); b.data.materials.append(box); smooth(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.5, 0.70, 0.321)); st = bpy.context.active_object
    st.scale = (1.0, 0.18, 0.004); st.rotation_euler = (0, 0, math.radians(8)); st.data.materials.append(stripe)
    new = [o for o in bpy.data.objects if o not in before]
    gl = bpy.data.objects.new("props_left", None); gr = bpy.data.objects.new("props_right", None)
    for g, x in ((gl, -0.6), (gr, 0.4)):
        bpy.context.collection.objects.link(g); g.location = (x, 0.85, 0.0); g.scale = (0.5, 0.5, 0.5)
    for o in new:
        o.parent = gl if o.location.x < -0.2 else gr      # parent without inverse: local coords scaled by 0.5
    # desk lamp on the wood, back left: base, arm, glowing shade, warm spot light on the mat
    cyl("lamp_base", 0.24, 0, (-1.9, 1.3, -0.012), (-1.9, 1.3, 0.04), lampm)
    cyl("lamp_arm", 0.025, 0, (-1.9, 1.3, 0.04), (-1.62, 1.12, 1.15), lampm)
    bpy.ops.mesh.primitive_cone_add(radius1=0.34, radius2=0.10, depth=0.38, location=(-1.52, 1.07, 1.12), rotation=(math.radians(25), math.radians(-18), 0))
    sh = bpy.context.active_object; sh.data.materials.append(lampm); smooth(sh)
    em = bpy.data.materials.new("bulb"); em.use_nodes = True; nb = em.node_tree.nodes["Principled BSDF"]
    nb.inputs["Emission Color"].default_value = (1.0, 0.72, 0.38, 1); nb.inputs["Emission Strength"].default_value = 18.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(-1.5, 1.0, 0.98)); bu = bpy.context.active_object; bu.data.materials.append(em)
    sp = bpy.data.lights.new("lamp", "SPOT"); sp.energy = 900; sp.spot_size = math.radians(85); sp.spot_blend = 0.9; sp.color = (1.0, 0.62, 0.32)
    so = bpy.data.objects.new("lamp", sp); bpy.context.collection.objects.link(so); so.location = (-1.5, 1.0, 0.98)
    tgt = bpy.data.objects.new("lamp_tgt", None); bpy.context.collection.objects.link(tgt); tgt.location = (0.1, 0.0, 0.0)
    c = so.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"


# ----------------------------------------------------------------------------- scene build
class World3D:
    def __init__(self, T, res=(1280, 720), samples=24):
        self.T = T
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
        if os.environ.get("SPIT_GPU"):
            try:
                pr = bpy.context.preferences.addons["cycles"].preferences
                for kind in ("OPTIX", "CUDA"):
                    try:
                        pr.compute_device_type = kind; pr.get_devices()
                        if any(d.type == kind for d in pr.devices):
                            for d in pr.devices:
                                d.use = d.type == kind
                            sc.cycles.device = "GPU"; print("cycles device:", kind); break
                    except Exception:
                        continue
            except Exception as e:
                print("GPU setup failed, using CPU:", e)
        try:
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
        sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
        sc.view_settings.view_transform = "AgX"
        sc.render.image_settings.file_format = "PNG"
        # world
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
        bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.05, 0.055, 0.07, 1); bg.inputs["Strength"].default_value = 0.6
        self.sc = sc
        self.build_set()
        self.build_parts()
        self.build_camera()
        self.build_lights()

    def build_set(self):
        # wooden bench
        wood = bpy.data.materials.new("wood"); wood.use_nodes = True
        n = wood.node_tree.nodes; l = wood.node_tree.links; b = n["Principled BSDF"]
        wv = n.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 6; wv.inputs["Distortion"].default_value = 12
        wv.inputs["Detail"].default_value = 3; wv.bands_direction = "Y"
        ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.05, 0.03, 0.02, 1); ramp.color_ramp.elements[1].color = (0.16, 0.09, 0.05, 1)
        l.new(wv.outputs["Color"], ramp.inputs["Fac"]); l.new(ramp.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.012)); t = bpy.context.active_object; t.scale = (9, 6, 1); t.data.materials.append(wood)
        # cutting mat with procedural grid
        m = bpy.data.materials.new("mat"); m.use_nodes = True
        n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
        geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sep.inputs["Vector"])
        def line(axis, pitch, width):
            md = n.new("ShaderNodeMath"); md.operation = "PINGPONG"; md.inputs[1].default_value = pitch
            l.new(sep.outputs[axis], md.inputs[0])
            lt = n.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width
            l.new(md.outputs[0], lt.inputs[0]); return lt
        gx, gy = line("X", 0.1, 0.0035), line("Y", 0.1, 0.0035)
        gmax = n.new("ShaderNodeMath"); gmax.operation = "MAXIMUM"; l.new(gx.outputs[0], gmax.inputs[0]); l.new(gy.outputs[0], gmax.inputs[1])
        mixn = n.new("ShaderNodeMix"); mixn.data_type = "RGBA"
        mixn.inputs[6].default_value = (0.045, 0.20, 0.15, 1); mixn.inputs[7].default_value = (0.20, 0.42, 0.34, 1)
        l.new(gmax.outputs[0], mixn.inputs[0]); l.new(mixn.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.62
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 700
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08
        l.new(nz.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.006)); mt = bpy.context.active_object
        mt.scale = (3.8, 2.1, 0.012); bpy.ops.object.transform_apply(scale=True)
        md = mt.modifiers.new("bev", "BEVEL"); md.width = 0.008; md.segments = 3
        mt.data.materials.append(m)
        if not os.environ.get("SPIT_PLAIN"):
            add_props()

    def build_parts(self):
        if os.environ.get("SPIT_PLAIN"):      # old grey look (unpainted)
            light = mat_plastic("light", (0.29, 0.32, 0.37), 0.42, 0.12, spec=0.35, coat=0.0, panels=True)
            base = mat_plastic("base", (0.17, 0.19, 0.24), 0.42, 0.12, panels=True)
        else:                                  # painted first: camouflage on top, light blue underneath
            import airframe
            light = airframe.camo_material("camo_top")
            base = mat_plastic("base", (0.26, 0.40, 0.55), 0.42, 0.12, panels=True)
        dark = mat_plastic("dark", (0.05, 0.055, 0.07), 0.5, 0.05)
        olive = mat_plastic("olive", (0.13, 0.16, 0.07), 0.55, 0.1)
        skin = mat_plastic("skin", (0.62, 0.38, 0.26), 0.5, 0.05)
        brown = mat_plastic("brown", (0.25, 0.13, 0.05), 0.32, 0.05)
        seatm = mat_plastic("seat", (0.40, 0.45, 0.36), 0.4, 0.1)
        bootm = mat_plastic("boot", (0.04, 0.04, 0.05), 0.45, 0.05)
        goggle = mat_plastic("goggle", (0.02, 0.05, 0.1), 0.15, 0.0, coat=0.5)
        # wing base (part 7)
        self.base = ellipsoid("part7_wing", (0.80, 0.24, 0.013), (0, 0, 0.013), base)
        fus = ellipsoid("part7_strip", (0.062, 0.385, 0.030), (0, -0.032, 0.016), base)
        for sx in (-1, 1):
            ellipsoid("well", (0.054, 0.112, 0.004), (sx * 0.205, -0.058, 0.0255), dark, rot=(0, 0, math.radians(sx * 8)))
        box("slot", (0.122, 0.19, 0.006), (0, 0.034, 0.0255), dark, bevel=0.006)
        # upper wing panels (parts 13 L, 12 R)
        self.wing = {}
        for side in ("L", "R"):
            o = ellipsoid(f"part_{'13' if side=='L' else '12'}", (0.80, 0.24, 0.017), (0, 0, 0.0415), light, seg=128)
            clip_panel(o, side); self.wing[side] = o
        # seat + pilot, parked on the mat at the right
        self.sg = bpy.data.objects.new("seatgroup", None); bpy.context.collection.objects.link(self.sg)
        box("seat_cushion", (0.10, 0.13, 0.012), (0, 0, -0.006), seatm, 0.003, parent=self.sg)
        box("seat_back", (0.10, 0.014, 0.12), (0, -0.065, 0.054), seatm, 0.004, parent=self.sg)
        for sx in (-1, 1):
            box("seat_rail", (0.010, 0.13, 0.026), (sx * 0.05, 0, 0.013), seatm, 0.003, parent=self.sg)
        self.pilot = bpy.data.objects.new("pilot", None); bpy.context.collection.objects.link(self.pilot)
        P = self.pilot
        ellipsoid("torso", (0.040, 0.030, 0.075), (0, -0.03, 0.07), olive, rot=(math.radians(-8), 0, 0), parent=P)
        ellipsoid("head", (0.030, 0.032, 0.034), (0, -0.015, 0.155), skin, parent=P)
        ellipsoid("helmet", (0.034, 0.035, 0.030), (0, -0.022, 0.168), brown, parent=P)
        box("goggles", (0.050, 0.010, 0.016), (0, 0.016, 0.158), goggle, 0.004, parent=P)
        for sx in (-1, 1):
            cyl("thigh", 0.018, 0, (sx * 0.020, -0.01, 0.018), (sx * 0.020, 0.085, 0.018), olive, parent=P)
            cyl("shin", 0.016, 0, (sx * 0.020, 0.085, 0.018), (sx * 0.020, 0.10, -0.050), olive, parent=P)
            box("boot", (0.026, 0.050, 0.020), (sx * 0.020, 0.108, -0.058), bootm, 0.004, parent=P)
            cyl("arm", 0.013, 0, (sx * 0.044, -0.03, 0.105), (sx * 0.040, 0.050, 0.080), olive, parent=P)
        self.pilot.scale = (0.72, 0.72, 0.72)     # sits low inside the slim canopy
        self.park = Vector((1.15, 0.05, 0.0))
        self.lie_loc = Vector((1.55, 0.02, 0.040))

    def build_camera(self):
        cam = bpy.data.cameras.new("cam"); cam.lens = 40; cam.sensor_width = 36
        cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.0
        self.cam = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(self.cam)
        self.focus = bpy.data.objects.new("focus", None); bpy.context.collection.objects.link(self.focus)
        c = self.cam.constraints.new("TRACK_TO"); c.target = self.focus; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
        cam.dof.focus_object = self.focus
        self.sc.camera = self.cam
        T = self.T
        P = lambda *a: tuple(a)
        self.camtrack = Track([
            (0.0, (-0.20, -1.90, 1.55, 0.0, 0.02, 0.10)),
            (T["lift"] + 1.2, (0.05, -1.72, 1.36, 0.0, 0.0, 0.12), "sine"),
            (T["land1"] + 0.6, (0.10, -1.55, 1.20, 0.0, 0.0, 0.05), "sine"),
            (T["step2"], (0.12, -1.52, 1.18, 0.0, 0.0, 0.05), "sine"),
            (T["step2"] + 0.9, (1.20, -1.35, 1.02, 1.20, 0.05, 0.24), "inout"),
            (T["land2"] + 1.0, (1.15, -1.05, 0.74, 1.15, 0.05, 0.12), "sine"),
            (T["seatup"] + 0.1, (0.90, -1.15, 0.90, 0.80, 0.05, 0.12), "inout"),
            (T["drop3"] + 0.2, (0.20, -1.00, 0.80, 0.0, 0.034, 0.06), "inout"),
            (T["land3"] + 0.7, (0.0, -0.85, 0.66, 0.0, 0.034, 0.04), "sine"),
            (T["dur"], (0.0, -1.50, 1.20, 0.0, 0.0, 0.05), "inout"),
        ])

    def build_lights(self):
        def area(name, loc, power, size, col=(1, 1, 1)):
            d = bpy.data.lights.new(name, "AREA"); d.energy = power; d.size = size; d.color = col
            o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
            c = o.constraints.new("TRACK_TO"); c.target = self.tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
        self.tgt = bpy.data.objects.new("ltgt", None); bpy.context.collection.objects.link(self.tgt); self.tgt.location = (0.4, 0, 0)
        area("key", (-1.8, -1.4, 2.2), 200, 2.2, (1.0, 0.86, 0.68))
        area("fill", (2.4, -1.0, 1.6), 50, 3.0, (0.8, 0.88, 1.0))
        area("rim", (0.2, 2.0, 1.2), 60, 1.5, (1.0, 1.0, 1.0))

    # ------------------------------------------------------------------ animation as a pure function of time
    def pose(self, t):
        T = self.T
        # wing panels
        h = Track([(T["lift"] - 0.3, 0.0), (T["lift"] + 0.9, 190.0, "back"), (T["drop1"] - 0.05, 190.0), (T["land1"], 0.0, "in")])(t)
        bob = math.sin(t * 2.4) * 0.004 if h > 100 else 0
        for side, sg in (("L", -1), ("R", 1)):
            o = self.wing[side]
            o.location = (sg * h * 0.18 * K, 0, h * K + bob)
        # pilot: lying -> upright over the seat -> seated
        up = prog(t, T["step2"] + 0.35, 0.85, "back")
        hov = Track([(T["step2"] + 1.2, 1.0), (T["drop2"] - 0.05, 1.0), (T["land2"], 0.0, "in")])(t)
        seat_top = Vector((self.park.x, self.park.y, 0.0))
        # seat group path (step 3)
        sx = Track([(T["seatup"] + 0.2, self.park.x), (T["drop3"], 0.0, "inout")])(t)
        sy = Track([(T["seatup"] + 0.2, self.park.y), (T["drop3"], 0.034, "inout")])(t)
        sz = Track([(T["seatup"] - 0.1, 0.012), (T["seatup"] + 0.55, 0.34, "back"), (T["drop3"], 0.34),
                    (T["land3"], 0.0395, "in")])(t)
        self.sg.location = (sx, sy, sz)
        if t < T["step2"] + 0.35:
            self.pilot.location = self.lie_loc; self.pilot.rotation_euler = (math.radians(90), 0, math.radians(90))
        elif t < T["land2"]:
            p = prog(t, T["step2"] + 0.35, 0.85, "inout")
            seated = Vector((0, -0.01, 0.026)); above = seated + Vector((0, 0, 0.30 * hov))
            tgt = Vector(self.sg.location) + above
            loc = self.lie_loc.lerp(tgt + Vector((0, 0, 0.0)), p) + Vector((0, 0, math.sin(p * math.pi) * 0.22))
            self.pilot.location = loc
            self.pilot.rotation_euler = (math.radians(lerp(90, 0, p)), 0, math.radians(lerp(90, 0, p)))
        else:
            self.pilot.location = Vector(self.sg.location) + Vector((0, -0.01, 0.026)); self.pilot.rotation_euler = (0, 0, 0)
        # camera
        v = self.camtrack(t)
        self.cam.location = v[:3]; self.focus.location = v[3:]
        dist = (Vector(v[:3]) - Vector(v[3:])).length
        self.cam.data.dof.focus_distance = dist
        bpy.context.view_layer.update()

    def render(self, t, path):
        self.pose(t)
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--t", type=float, default=10.0)
    ap.add_argument("--out", default="frame.png")
    ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--seq", help="output dir: render every frame (resumable)")
    ap.add_argument("--fps", type=int, default=24)
    a = ap.parse_args()
    tl, T = timeline.load()
    W3 = World3D(T, (a.w, a.h), a.samples)
    import time; t0 = time.time()
    if a.seq:
        os.makedirs(a.seq, exist_ok=True)
        n = int(round(T["dur"] * a.fps))
        for f in range(n):
            p = os.path.join(a.seq, f"f{f:04d}.png")
            if os.path.exists(p):
                continue
            W3.render(f / a.fps, p)
            print(f"frame {f}/{n}  elapsed {time.time()-t0:.0f}s", flush=True)
    else:
        W3.render(a.t, os.path.abspath(a.out))
        print("render s:", round(time.time() - t0, 1))
