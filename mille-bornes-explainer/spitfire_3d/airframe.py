"""Finished-airframe parts for steps 4-18: fuselage, tail, canopy, gear, propeller, camouflage. Procedural, stylised.
Nose is +Y (away from camera). Wing base sits at z~0.013..0.06 (see scene3d.World3D). Everything here hangs off group `af`."""
import math
import bpy
from mathutils import Vector
import scene3d as S3

LIFT = 0.075   # how far the model is raised so the wheels reach the mat (gear down)


def camo_material(name="camo"):
    """Top: olive green + earth patches (noise ramp). Underside (normal pointing down): light blue."""
    m = S3.mat_plastic(name, (0.13, 0.16, 0.07), 0.5, 0.1, panels=True)
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]
    noise = n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.2; noise.inputs["Detail"].default_value = 2
    tc = n.new("ShaderNodeTexCoord")
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.47; ramp.color_ramp.elements[0].color = (0.065, 0.095, 0.03, 1)
    ramp.color_ramp.elements[1].position = 0.53; ramp.color_ramp.elements[1].color = (0.20, 0.135, 0.06, 1)
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ")
    l.new(geo.outputs["Normal"], sep.inputs["Vector"])
    # world-space normal z is not available directly: use the object-space one via Tex Coord Normal
    l.new(tc.outputs["Normal"], sep.inputs["Vector"])
    gt = n.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; gt.inputs[1].default_value = -0.25
    l.new(sep.outputs["Z"], gt.inputs[0])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
    l.new(gt.outputs["Value"], mix.inputs["Factor"])
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.34, 0.50, 0.66, 1)
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def build_airframe(paint=True):
    M = S3.mat_plastic
    grey = M("af_grey", (0.29, 0.32, 0.37), 0.42, 0.12, spec=0.35, panels=True)
    body_m = camo_material() if paint else grey
    glass = M("af_canopy", (0.25, 0.4, 0.55), 0.08, 0.0, coat=0.8)
    rubber = M("af_rubber", (0.025, 0.025, 0.03), 0.65, 0.2)
    hub = M("af_hub", (0.35, 0.36, 0.4), 0.35, 0.05)
    leg = M("af_leg", (0.2, 0.22, 0.26), 0.4, 0.05)
    spin = M("af_spin", (0.05, 0.05, 0.06), 0.35, 0.05)
    af = bpy.data.objects.new("airframe", None); bpy.context.collection.objects.link(af)
    parts = {}
    # fuselage (part 10+11 joined), a long ellipsoid tapering into the tail
    fus = S3.ellipsoid("fuselage", (0.066, 0.44, 0.070), (0, 0.02, 0.075), body_m, parent=af)
    tail = S3.ellipsoid("tail_cone", (0.042, 0.36, 0.044), (0, -0.44, 0.092), body_m, rot=(math.radians(-3), 0, 0), parent=af)
    nose = S3.ellipsoid("nose", (0.060, 0.12, 0.062), (0, 0.42, 0.072), body_m, parent=af)
    fin = S3.ellipsoid("fin", (0.008, 0.09, 0.10), (0, -0.74, 0.17), body_m, rot=(math.radians(-14), 0, 0), parent=af)
    tp = [S3.ellipsoid("tailplane", (0.15, 0.06, 0.008), (sx * 0.13, -0.72, 0.105), body_m, parent=af) for sx in (-1, 1)]
    canopy = S3.ellipsoid("canopy", (0.040, 0.13, 0.036), (0, 0.04, 0.142), glass, parent=af)
    parts["fuselage"] = [fus, tail, nose, fin] + tp
    parts["canopy"] = [canopy]
    # propeller (part 27), spinner (30), backplate (28, 29)
    prop = bpy.data.objects.new("prop", None); bpy.context.collection.objects.link(prop); prop.parent = af
    prop.location = (0, 0.555, 0.072)
    for k in range(3):
        a = math.radians(120 * k)
        S3.ellipsoid("blade", (0.017, 0.012, 0.115), (math.sin(a) * 0.11, 0.0, math.cos(a) * 0.11), spin,
                     rot=(0, math.radians(14), a), seg=32, parent=prop)
    cone = S3.ellipsoid("spinner", (0.034, 0.075, 0.034), (0, 0.055, 0), spin, seg=48, parent=prop)
    S3.cyl("backplate", 0.040, 0, (0, -0.02, 0), (0, 0.005, 0), hub, parent=prop)
    parts["prop"] = prop
    # undercarriage: leg + wheel on each side, wheels down
    gear = {}
    for sx in (-1, 1):
        g = bpy.data.objects.new("gear", None); bpy.context.collection.objects.link(g); g.parent = af
        g.location = (sx * 0.205, 0.02, 0.0)
        S3.cyl("leg", 0.010, 0, (0, 0, 0.040), (0, 0, -0.035), leg, parent=g)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.011, location=(0, 0, -0.040), major_segments=48, minor_segments=24,
                                         rotation=(0, math.radians(90), 0))
        t = bpy.context.active_object; t.location = (0, 0, -0.040); t.data.materials.append(rubber); S3.smooth(t); t.parent = g
        w = bpy.data.objects.new("wheel", None); bpy.context.collection.objects.link(w); w.parent = g
        t.parent = w; hb = S3.cyl("hubcap", 0.016, 0, (-0.012, 0, -0.040), (0.012, 0, -0.040), hub, parent=w)
        gear[sx] = (g, w, t)
    parts["gear"] = gear
    af.location = (0, 0, LIFT)
    parts["root"] = af
    return parts
