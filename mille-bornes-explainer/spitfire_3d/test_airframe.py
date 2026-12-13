"""Render still tests of the finished airframe: python test_airframe.py out/af"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import bpy
from mathutils import Vector
import scene3d_full as F, timeline, airframe

G = timeline.load_all()
W = F.Full(G, (960, 540), 10)
W.seated_state()
for g in W.items.values(): W._set_vis(g, False)
for ob in list(W.wing.values()): pass
W.sg.location = (0, 0.034, 0.0395)
AF = airframe.build_airframe(paint=True)
# lift the whole wing assembly with the airframe so it sits on the wheels
for o in (W.base, W.wing["L"], W.wing["R"]):
    o.location.z += airframe.LIFT
for o in bpy.data.objects:
    if o.name.startswith(("part7", "well", "slot", "seat_", "torso", "head", "helmet", "goggles", "thigh", "shin", "boot", "arm")) and o.parent is None and o.name not in ("part7_wing",):
        if not o.name.startswith("part7_wing"): o.location.z += airframe.LIFT
W.sg.location.z += airframe.LIFT; W.pilot.location.z += airframe.LIFT
out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "out/af"
os.makedirs(out, exist_ok=True)
shots = {"hero": (-0.9, -1.55, 0.75, 0.0, -0.1, 0.1), "side": (-1.9, -0.2, 0.45, 0.0, -0.1, 0.1)}
for k, v in shots.items():
    W.set_cam(v); W.sc.render.filepath = os.path.abspath(f"{out}/{k}.png"); bpy.ops.render.render(write_still=True)
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.name.startswith(("part7_wing", "part_1", "gear", "wheel", "fuselage", "airframe", "leg")):
        print("ZDBG", o.name, tuple(round(v, 3) for v in o.matrix_world.translation))
W.set_cam((0.0, -2.0, 0.12, 0.0, 0.0, 0.08)); W.sc.render.filepath = os.path.abspath(f"{out}/front.png"); bpy.ops.render.render(write_still=True)
