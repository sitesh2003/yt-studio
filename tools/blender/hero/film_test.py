"""Look test for the film cast: blender -b --python film_test.py -- OUT_DIR who view[,view...] [samples]"""
import pathlib
import sys

import bpy
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import film_cast as C  # noqa: E402
import toon as T  # noqa: E402
from mathutils import Vector  # noqa: E402
out, who, views, *rest = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
a = C.cast(who)
sc = bpy.context.scene
for nm, loc, e, size in (("K", (1.2, -2, 2.2), 62, 1.0), ("F", (-1.6, -1.6, 1.3), 16, 1.5), ("B", (-0.9, 1.4, 2.0), 60, 0.6)):
    ld = bpy.data.lights.new(nm, "AREA")
    ld.energy, ld.size = e, size
    q = bpy.data.objects.new(nm, ld)
    sc.collection.objects.link(q)
    q.location = loc
    q.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.24, 0.17, 1)
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"
pr.get_devices()
for d in pr.devices:
    d.use = True
sc.cycles.samples = int(rest[0]) if rest else 40
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
cm = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cm)
sc.camera = cm
FACE, BODY, MID = ((0.20, -1.30, 1.10), (0, 0, 1.065), 125), ((0.35, -2.9, 0.80), (0, 0, 0.62), 70), ((0.15, -1.9, 0.95), (0, 0, 0.86), 70)
Q = {"blink": ("calm", FACE), "body": ("calm", BODY), "hold": ("happy", MID), "point": ("firm", MID),
     "handL": ("calm", ((0.0, -1.0, 0.86), (0.0, -0.2, 0.80), 70)), "back": ("calm", ((-1.2, 2.2, 1.1), (0, 0, 0.9), 60)), "face": ("calm", FACE)}
for v in views.split(","):
    md, (loc, at, lens) = Q.get(v, (v, FACE))                        # any mood name is a face view
    T.mood(a, [(1, md)])
    a["blinks"] = [-2] if v == "blink" else []
    a["gz"] = [(1, 0.1, 0)]
    a["grips"] = {"L": [(1, "relax")], "R": [(1, "relax")]}
    if v in ("hold", "handL"):
        T.arm(a, "L", [(1, (0.10, -0.23, 0.74))], point=[(1, (-0.55, -0.45, 0.65))], palm=[(1, (-0.5, 0.75, 0.2))])
        T.arm(a, "R", [(1, (-0.12, -0.22, 0.72))], point=[(1, (0.55, -0.45, 0.65))], palm=[(1, (0.5, 0.75, 0.2))])
        a["grips"] = {"L": [(1, "hold")], "R": [(1, "take")]}
    elif v == "point":
        T.arm(a, "R", [(1, (-0.20, -0.24, 0.95))], point=[(1, (0.0, -0.2, 1.0))], palm=[(1, (0.3, -1.0, 0.1))])
        T.arm(a, "L", [(1, (0.20, -0.20, 0.72))], point=[(1, (-0.6, -0.6, 0.35))], palm=[(1, (-0.5, 0.6, 0))])
        a["grips"] = {"R": [(1, "one")], "L": [(1, "fist")]}
    T.bake_mouth(a, 1, [], 0, 24)
    T.bake_hands(a, 1)
    sc.frame_set(1)
    cm.location = loc
    cm.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cm.data.lens = lens
    sc.render.resolution_x = sc.render.resolution_y = 720
    sc.render.filepath = f"{out}/{who}_{v}.png"
    bpy.ops.render.render(write_still=True)
