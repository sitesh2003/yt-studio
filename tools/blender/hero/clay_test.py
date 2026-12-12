"""Clay-diorama look test (12 Dec 2026): the benchmark style (Professor Of How) built from kits, not primitives.

A white clay kitchen, an MPFB (CC0) person cutting a Poly Haven (CC0) onion, the irritant gas drawn as a
yellow-green translucent stream from the cut up to the eyes. Only the onion and the gas keep colour.

    blender -b --python tools/blender/hero/clay_test.py -- <out.png> [samples]
"""
import math
import pathlib
import sys

import bpy
from mathutils import Vector

ASSETS = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets" / "polyhaven" / "models"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//clay_test.png"
SAMPLES = int(argv[1]) if len(argv) > 1 else 96

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def clay(name="Clay", col=(0.86, 0.84, 0.80), rough=0.62):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    return m


CLAY = clay()
CLAY_DARK = clay("ClayDark", (0.62, 0.60, 0.57))


def append(asset, scale=1.0, loc=(0, 0, 0), rot_z=0.0, keep_material=False):
    """Append every object of a Poly Haven .blend, parent them to one empty, return the empty."""
    f = next((ASSETS / asset).glob("*.blend"))
    with bpy.data.libraries.load(str(f), link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(asset, None)
    sc.collection.objects.link(root)
    for o in dst.objects:
        if o is None or o.type not in {"MESH", "EMPTY"}:
            continue
        sc.collection.objects.link(o)
        if o.parent is None:
            o.parent = root
        if o.type == "MESH" and not keep_material:
            o.data.materials.clear()
            o.data.materials.append(CLAY)
    root.scale = (scale,) * 3
    root.location = loc
    root.rotation_euler.z = rot_z
    return root


def box(name, size, loc, mat=CLAY, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments = bevel, 3
    o.data.materials.append(mat)
    return o


# --- the room: floor, back wall, side wall, counter, shelf ---------------------------------------------
box("Floor", (6, 6, 0.1), (0, 0, -0.05))
box("BackWall", (6, 0.1, 3.2), (0, 1.45, 1.6))
box("SideWall", (0.1, 6, 3.2), (-1.9, 0, 1.6))
box("Counter", (2.6, 0.7, 0.9), (0, 0.2, 0.45), bevel=0.02)
box("CounterTop", (2.7, 0.76, 0.05), (0, 0.2, 0.925), CLAY_DARK)
box("Shelf", (1.4, 0.25, 0.04), (0.3, 1.27, 1.75))

top = 0.95
append("wooden_cutting_board", loc=(0.05, 0.12, top))
onion = append("yellow_onion", loc=(0.05, 0.12, top + 0.015), keep_material=True)        # the subject keeps colour
append("fish_knife", loc=(0.30, 0.05, top + 0.02), rot_z=0.5)
append("vintage_electric_kettle", loc=(-0.85, 0.35, top))
append("pot_enamel_01", loc=(0.85, 0.35, top))
append("metal_jug", loc=(0.55, 1.27, 1.77))
append("wooden_bowl_01", loc=(0.05, 1.27, 1.77))
append("tea_set_01", loc=(-0.55, 0.40, top), scale=0.8)

# --- the person (MPFB, CC0 base mesh) behind the counter, facing camera -------------------------------
from bl_ext.user_default.mpfb.services.humanservice import HumanService            # noqa: E402

human = HumanService.create_human()
human.location = (0.05, 0.85, 0)
# MPFB faces -y: toward the counter and the camera
human.data.materials.clear()
human.data.materials.append(CLAY)
bpy.context.view_layer.update()
head_z = max((human.matrix_world @ v.co).z for v in human.data.vertices)
eye = Vector((0.05, 0.85 - 0.11, head_z - 0.12))

# --- the gas: syn-propanethial-S-oxide drawn as a translucent stream from the cut to the eyes ---------
gas = bpy.data.materials.new("Gas")
gas.use_nodes = True
nt = gas.node_tree
nt.nodes.remove(nt.nodes["Principled BSDF"])
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.75, 0.95, 0.25, 1)
vol.inputs["Density"].default_value = 6.0
vol.inputs["Emission Strength"].default_value = 0.6
vol.inputs["Emission Color"].default_value = (0.7, 1.0, 0.2, 1)
nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])

start = Vector((0.05, 0.12, top + 0.08))
cu = bpy.data.curves.new("GasPath", "CURVE")
cu.dimensions = "3D"
sp = cu.splines.new("BEZIER")
sp.bezier_points.add(2)
mid = (start + eye) / 2 + Vector((0.12, 0.08, 0.05))
for p, co in zip(sp.bezier_points, (start, mid, eye)):
    p.co = co
    p.handle_left_type = p.handle_right_type = "AUTO"
cu.bevel_depth = 0.035
cu.bevel_resolution = 6
sp.bezier_points[0].radius = 1.4
sp.bezier_points[2].radius = 0.5
g = bpy.data.objects.new("Gas", cu)
sc.collection.objects.link(g)
g.data.materials.append(gas)

# --- light and camera: soft key, rim, bright bounce (the clean clay look) ------------------------------
world = bpy.data.worlds.new("W")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.92, 0.95, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
for name, loc, e, size in (("Key", (2.2, -1.6, 3.0), 600, 2.5), ("Rim", (-1.2, 2.2, 2.6), 250, 1.5),
                           ("Fill", (-2.0, -2.5, 1.4), 150, 3.0)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size = e, size
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    sc.collection.objects.link(lo)
    tr = lo.constraints.new("TRACK_TO")
    tr.target = onion

cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0.75, -1.5, 1.5)
cam.data.lens = 30
tgt = bpy.data.objects.new("Tgt", None)
sc.collection.objects.link(tgt)
tgt.location = (0.05, 0.45, 1.25)
c = cam.constraints.new("TRACK_TO")
c.target = tgt
cam.data.dof.use_dof = True
cam.data.dof.focus_object = onion
cam.data.dof.aperture_fstop = 4

sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 50
sc.render.filepath = OUT
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = True
bpy.ops.render.render(write_still=True)
print("CLAY_TEST", OUT)
