"""Red blood cell trip science shots for the hybrid Shorts (Blender + Cycles; the hook is the Veo blood bead).
First used by rbc_trip (main + Hindi), 14 Dec 2026. Look "cycles" (micro.py).

Shape: the Evans & Fung (1972) biconcave profile, D = 7.82 um,
  z(r) = +-0.5 D sqrt(1 - x^2) (C0 + C1 x^2 + C2 x^4), x = 2r/D, C0 0.0518, C1 2.0026, C2 -4.491.
Distance: Bray 2001 (Cell Movements, p.86, BioNumbers 101803) estimates about 300 miles (about 480 km) in ~120 days.

Kinds (prefix rb_):
  rb_vessel  mode 'flow'     inside an artery: a stream of red cells tumbling past, the wall glowing pink
             mode 'squeeze'  a capillary narrower than the cell: one cell folds and slips through
  rb_loop    mode 'laps'     the clay diorama: a person, a glowing loop round the body, one red bead lapping faster
Units: micrometres for rb_vessel, metres for rb_loop.
"""
import math
import pathlib
import random

from mathutils import Vector

KINDS = ("rb_vessel", "rb_loop")


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def M(name, base, rough=0.4, sss=0.0, sss_r=(1.0, 0.3, 0.2), trans=0.0, ior=1.4, emit=None, es=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_r
        b.inputs["Subsurface Scale"].default_value = 0.6
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def rbc_mesh(name="RBC"):
    """One biconcave red cell (Evans & Fung 1972), smooth, centred, lying in the XY plane."""
    me = bpy.data.meshes.get(name)
    if me:
        return me
    D, C0, C1, C2 = 7.82, 0.0518, 2.0026, -4.491
    seg, rings = 64, 24
    verts, faces = [], []
    prof = []
    for i in range(rings + 1):
        x = math.sin(0.5 * math.pi * i / rings)                       # denser near the rim
        r = 0.5 * D * x
        h = 0.5 * D * math.sqrt(max(0.0, 1 - x * x)) * (C0 + C1 * x * x + C2 * x ** 4)
        prof.append((r, max(h, 0.02)))
    ring = [(r, h) for r, h in prof] + [(r, -h) for r, h in reversed(prof[:-1])]
    m = len(ring)
    for j in range(seg):
        a = 2 * math.pi * j / seg
        for r, z in ring:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(seg):
        k = (j + 1) % seg
        for i in range(m - 1):
            faces.append((j * m + i, k * m + i, k * m + i + 1, j * m + i + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    for p in me.polygons:
        p.use_smooth = True
    return me


def cell(name, loc, rot):
    o = bpy.data.objects.new(name, rbc_mesh())
    bpy.context.scene.collection.objects.link(o)
    if not o.data.materials:
        o.data.materials.append(M("RBCmat", (0.62, 0.03, 0.03), rough=0.35, sss=0.35, coat=0.3))
    o.location, o.rotation_euler = loc, rot
    return o


def tube(name, R, L, mat, seg=96, rings=200, wobble=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=R, depth=L, end_fill_type="NOTHING",
                                        location=(0, L / 2, 0), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if wobble:
        tex = bpy.data.textures.new(name + "n", "CLOUDS")
        tex.noise_scale = 2.5
        sub = o.modifiers.new("sub", "SUBSURF")
        sub.levels = sub.render_levels = 2
        d = o.modifiers.new("d", "DISPLACE")
        d.texture, d.strength = tex, wobble
    return o


def vessel_world(light_e=8000.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.02, 0.02, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
    ld = bpy.data.lights.new("Glow", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = light_e, (1.0, 0.75, 0.65), 6
    return ld


def follow_light(ld, cam):
    lo = bpy.data.objects.new("Glow", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = cam
    lo.location = (2, 3, 0)


def shot_vessel(cam, tgt):
    mode = SHOT.get("mode", "flow")
    ld = vessel_world()
    wall = M("VesselWall", (0.85, 0.35, 0.32), rough=0.5, sss=0.6, sss_r=(1.0, 0.4, 0.3), emit=(0.9, 0.3, 0.28), es=0.0)
    random.seed(8)
    if mode == "flow":
        L = 700.0
        t = tube("Artery", 22.0, L, wall, wobble=1.5)
        t.location.y = 0
        t.data.materials[0].use_backface_culling = False
        cells = []
        for i in range(260):
            a = random.uniform(0, 2 * math.pi)
            r = random.uniform(0, 17)
            y0 = random.uniform(-200, 170)
            o = cell(f"c{i}", (r * math.cos(a), y0, r * math.sin(a)),
                     (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)))
            sp = random.uniform(0.5, 0.9)                                # micrometres per frame, towards the camera
            o.keyframe_insert("location", frame=1)
            o.location.y = y0 + sp * N
            o.keyframe_insert("location", frame=N)
            o.rotation_euler.x += random.uniform(-3, 3)
            o.keyframe_insert("rotation_euler", frame=N)
            linear(o)
        key_loc(cam, [(1, (0, 300, 6)), (N, (0, 275, 4))])
        key_loc(tgt, [(1, (0, 150, 0)), (N, (0, 120, 0))])
        cam.data.lens = 24
        cam.data.dof.aperture_fstop = 2.8
    else:                                                                 # squeeze: a capillary narrower than the cell
        cap = M("Capillary", (0.95, 0.8, 0.75), rough=0.15, trans=0.92, ior=1.2)
        L = 70.0
        t = tube("Capillary", 1.6, L, cap, rings=120)                   # about 3.2 um across (BioNumbers 100795: as small as 3 um); the cell is 7.8 um
        t.location.y = -10
        o = cell("Squeezer", (0, 34, 0), (0, math.pi / 2, 0))           # edge-on, facing the opening
        # approach, fold (squash across, stretch along) inside, then out the far end
        f1, f2, f3 = int(N * 0.25), int(N * 0.45), int(N * 0.85)
        o.keyframe_insert("location", frame=1)
        o.scale = (1, 1, 1)
        o.keyframe_insert("scale", frame=f1)
        o.location = (0, 24, 0)
        o.keyframe_insert("location", frame=f1)
        o.location = (0, 12, 0)
        o.scale = (0.4, 1.6, 0.4)
        o.keyframe_insert("location", frame=f2)
        o.keyframe_insert("scale", frame=f2)
        o.location = (0, -18, 0)
        o.keyframe_insert("location", frame=f3)
        o.keyframe_insert("scale", frame=f3)
        o.rotation_euler = (0, math.pi / 2, 0)
        o.keyframe_insert("rotation_euler", frame=1)
        for k in range(3):                                               # a queue of cells waiting their turn
            cell(f"wait{k}", (random.uniform(-1, 1), 52 + 11 * k, random.uniform(-1, 1)),
                 (random.uniform(0, 1), math.pi / 2, random.uniform(0, 1)))
        key_loc(cam, [(1, (34, 30, 8)), (N, (30, 6, 7))])
        key_loc(tgt, [(1, (0, 30, 0)), (N, (0, 2, 0))])
        cam.data.lens = 30
        cam.data.dof.aperture_fstop = 8
        w = bpy.context.scene.world.node_tree.nodes["Background"]
        w.inputs["Color"].default_value = (0.12, 0.02, 0.03, 1)
        w.inputs["Strength"].default_value = 1.0
    follow_light(ld, cam)
    smooth(cam)
    smooth(tgt)


def shot_loop(cam, tgt):
    """The clay person with a glowing circulation loop; one red bead laps it, faster and faster."""
    sc = bpy.context.scene
    clay = M("Clay", (0.86, 0.84, 0.80), rough=0.62)
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.56, 0.66, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
    for name, loc, e, size in (("Key", (2.0, -2.5, 3.0), 260, 2.0), ("Rim", (-1.6, 2.0, 2.6), 180, 1.4)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size = e, size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=10)
    bpy.context.object.data.materials.append(clay)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.6, 1.6))
    o = bpy.context.object
    o.scale = (10, 0.1, 3.2)
    o.data.materials.append(M("WallBlue", (0.32, 0.4, 0.55), rough=0.7))
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    data = pathlib.Path(bpy.utils.user_resource("EXTENSIONS")) / ".user" / "user_default" / "mpfb" / "data"
    macro = TargetService.get_default_macro_info_dict()
    macro["gender"] = 1.0
    hm = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(hm, "default")
    for kind, asset in (("Clothes", "clothes/male_casualsuit02"), ("Clothes", "clothes/shoes02"), ("Hair", "hair/short02")):
        HumanService.add_mhclo_asset(str(next((data / asset).glob("*.mhclo"))), hm, asset_type=kind,
                                     material_type="MAKESKIN")
    ghost = M("ClayGhost", (0.85, 0.74, 0.64), rough=0.6, trans=0.25, ior=1.1)    # see-through so the loop reads
    for o in rig.children_recursive:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(ghost)
    rig.location = (0, 0.4, 0)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for b, deg in (("upperarm01.L", (0, 0, -35)), ("upperarm01.R", (0, 0, 35))):
        pb = rig.pose.bones.get(b)
        if pb:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = tuple(math.radians(v) for v in deg)
    bpy.ops.object.mode_set(mode="OBJECT")
    # the loop: heart -> head -> heart -> legs -> heart, a glowing tube a little in front of the body
    heart = Vector((0.03, 0.34, 1.32))
    pts = [heart, Vector((0.17, 0.3, 1.36)), Vector((0.12, 0.3, 1.5)), Vector((-0.12, 0.3, 1.5)), Vector((-0.17, 0.3, 1.36)), heart,
           Vector((0.16, 0.3, 1.0)), Vector((0.16, 0.3, 0.4)), Vector((-0.16, 0.3, 0.4)),
           Vector((-0.16, 0.3, 1.0)), heart]
    cu = bpy.data.curves.new("Loop", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    cu.bevel_depth = 0.009
    loop = bpy.data.objects.new("Loop", cu)
    sc.collection.objects.link(loop)
    loop.data.materials.append(M("LoopGlow", (1.0, 0.25, 0.2), emit=(1.0, 0.2, 0.15), es=6.0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=heart)
    bead = bpy.context.object
    bead.data.materials.append(M("Bead", (1.0, 0.1, 0.05), emit=(1.0, 0.15, 0.05), es=25.0))
    fp = bead.constraints.new("FOLLOW_PATH")
    fp.target = loop
    fp.use_fixed_location = True
    bead.location = (0, 0, 0)
    laps = 0.0
    for f in range(1, N + 1, 3):                                          # accelerating laps
        laps = (f / N) ** 2 * 6
        fp.offset_factor = laps % 1.0
        fp.keyframe_insert("offset_factor", frame=f)
    for fc in _fcurves(bead.animation_data.action) if bead.animation_data and bead.animation_data.action else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    if SHOT.get("mode") == "final":                                       # close on the heart, then pull out to the whole loop
        key_loc(cam, [(1, (0.25, -0.75, 1.35)), (N, (0.7, -3.0, 1.15))])
        key_loc(tgt, [(1, (0.03, 0.34, 1.3)), (N, (0, 0.4, 1.0))])
    else:
        key_loc(cam, [(1, (0.6, -2.4, 1.2)), (N, (0.4, -1.9, 1.25))])
        key_loc(tgt, [(1, (0, 0.4, 1.05)), (N, (0, 0.4, 1.1))])
    cam.data.lens = 32
    cam.data.dof.aperture_fstop = 5.6
    smooth(cam)
    smooth(tgt)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"


def build(cam, tgt):
    cam.data.clip_end = 2000
    if KIND == "rb_loop":
        return shot_loop(cam, tgt)
    return shot_vessel(cam, tgt)
