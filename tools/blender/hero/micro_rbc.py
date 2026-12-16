"""Red blood cell trip science shots for the hybrid Shorts (Blender + Cycles; the hook is the Veo blood bead).
First used by rbc_trip (main + Hindi), 14 Dec 2026. Look "cycles" (micro.py).

Shape: the Evans & Fung (1972) biconcave profile, D = 7.82 um,
  z(r) = +-D sqrt(1 - 4q) (a0 + a1 q + a2 q^2), q = (r/D)^2, a0 0.0518, a1 2.0026, a2 -4.491.
  (q is (r/D)^2, NOT (2r/D)^2: the wrong one collapses the rim into a second ring. Centre 0.81 um thick, rim about 2.6 um.)
Distance: Bray 2001 (Cell Movements, p.86, BioNumbers 101803) estimates about 300 miles (about 480 km) in ~120 days.

Kinds (prefix rb_):
  rb_vessel  mode 'flow'     inside an artery: a stream of red cells tumbling past, the wall glowing pink
             mode 'squeeze'  a capillary narrower than the cell: one cell folds into a hollow bullet and slips through
  rb_loop    mode 'laps'     a see-through body, vessels along its bones, one bright cell lapping faster
             mode 'final'    the same, from the heart out to the whole circuit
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
        q = (r / D) ** 2
        prof.append((r, D * math.sqrt(max(0.0, 1 - 4 * q)) * (C0 + C1 * q + C2 * q * q)))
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


def parachute(o, seg=64, rings=24):
    """Shape key 'fold': the disc folds into the long hollow bullet a red cell becomes in a 3 um capillary.
    Same vertex order as rbc_mesh: front face centre to rim, then back face rim to centre. Nose towards local +z."""
    o.data = o.data.copy()
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="fold")
    R, nose, body = 1.3, 7.0, 12.0
    cap = R * math.pi / 2
    ring = []
    for i in range(rings + 1):                                            # front: round nose, then straight sides
        d = (cap + body) * i / rings
        if d < cap:
            ring.append((R * math.sin(d / R), nose - R * (1 - math.cos(d / R))))
        else:
            ring.append((R, nose - R - (d - cap)))
    tail = nose - R - body
    for i in range(rings - 1, -1, -1):                                    # back: the hollow behind the nose
        u = i / rings
        ring.append((R * 0.92 * u, tail + 4.5 * (1 - u * u)))
    for j in range(seg):
        a = 2 * math.pi * j / seg
        for i, (r, z) in enumerate(ring):
            k.data[j * len(ring) + i].co = (r * math.cos(a), r * math.sin(a), z)
    return k


def vessel_glass(name, tint, edge=0.8, face=0.03):
    """A thin living wall: clear face-on, solid at the edges, so the cell inside always reads."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Coat Weight"].default_value = 0.5
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = face, edge
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    return m


def area(name, loc, aim, e, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = e, size, col
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    lo.visible_camera = False
    bpy.context.scene.collection.objects.link(lo)
    return lo


def shot_flow(cam, tgt):
    """Inside an artery: red cells stream at the lens and slide past it."""
    ld = vessel_world(9000.0)
    wall = M("VesselWall", (0.85, 0.35, 0.32), rough=0.5, sss=0.6, sss_r=(1.0, 0.4, 0.3))
    t = tube("Artery", 22.0, 700.0, wall, wobble=1.5)
    t.location.y = 0
    for k, y in enumerate((225, 150, 60)):                                # lamps down the vessel, or the far cells go black
        l2 = bpy.data.lights.new(f"Deep{k}", "POINT")
        l2.energy, l2.color, l2.shadow_soft_size = 14000, (1.0, 0.7, 0.6), 5
        lo = bpy.data.objects.new(f"Deep{k}", l2)
        lo.location = (0, y, 15)
        lo.visible_camera = False
        bpy.context.scene.collection.objects.link(lo)
    random.seed(8)
    made = 0
    while made < 420:
        a, r, y0 = random.uniform(0, 2 * math.pi), 17 * math.sqrt(random.random()), random.uniform(-150, 285)
        sp = random.uniform(0.6, 1.0)                                     # micrometres per frame, towards the camera
        x, z = r * math.cos(a), r * math.sin(a)
        if y0 + sp * N > 255 and math.hypot(x, z - 5) < 8.5:              # would hit the lens: leave the lane open
            continue
        o = cell(f"c{made}", (x, y0, z), [random.uniform(0, 6.28) for _ in range(3)])
        o.keyframe_insert("location", frame=1)
        o.keyframe_insert("rotation_euler", frame=1)
        o.location.y = y0 + sp * N
        o.keyframe_insert("location", frame=N)
        o.rotation_euler.x += random.uniform(-1.6, 1.6)
        o.rotation_euler.z += random.uniform(-1.0, 1.0)
        o.keyframe_insert("rotation_euler", frame=N)
        linear(o)
        made += 1
    key_loc(cam, [(1, (0, 300, 6)), (N, (0, 280, 4))])
    key_loc(tgt, [(1, (0, 180, 0)), (N, (0, 150, 0))])
    cam.data.lens = 24
    cam.data.dof.aperture_fstop = 4
    follow_light(ld, cam)


def shot_squeeze(cam, tgt):
    """A capillary about 3.2 um across (BioNumbers 100795: as small as 3 um) and a 7.8 um cell that folds to get in.
    The vessel runs DOWN the frame, because the frame is tall."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.30, 0.30, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

    def rad(z):                                                           # wide above, 1.6 um radius below
        u = min(1.0, max(0.0, z / 14.0))
        return 1.6 + 5.6 * u * u * (3 - 2 * u)
    seg, zs = 96, [-60 + 0.5 * i for i in range(241)]
    verts = [(rad(z) * math.cos(2 * math.pi * j / seg), rad(z) * math.sin(2 * math.pi * j / seg), z)
             for z in zs for j in range(seg)]
    faces = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)
             for i in range(len(zs) - 1) for j in range(seg)]
    me = bpy.data.meshes.new("Capillary")
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    t = bpy.data.objects.new("Capillary", me)
    sc.collection.objects.link(t)
    me.materials.append(vessel_glass("CapWall", (0.95, 0.62, 0.55)))
    tissue = M("Tissue", (0.50, 0.17, 0.17), rough=0.8)                   # soft out-of-focus tissue behind
    nt = tissue.node_tree
    nz, cr = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = 5.0
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.35, 0.68
    cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (0.20, 0.05, 0.07, 1), (0.62, 0.26, 0.24, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=260, location=(-38, 30, 0))
    bg = bpy.context.object
    bg.rotation_euler = (Vector((30, -20, 4)) - Vector((-38, 30, 0))).to_track_quat("Z", "Y").to_euler()
    bg.data.materials.append(tissue)
    area("Key", (26, -30, 30), (0, 0, 2), 16000, 18, (1, 0.94, 0.88))
    area("Rim", (-18, 14, 18), (0, 0, 0), 12000, 10, (1, 0.8, 0.75))
    area("Fill", (30, 14, -16), (0, 0, 0), 5000, 20)

    def run(name, start, fold_at):                                        # start height; frame the fold begins
        o = cell(name, (0, 0, start), (math.pi, 0, 0))                    # nose down
        k = parachute(o)
        f1, f2 = fold_at, fold_at + int(N * 0.28)
        for f, z, v in ((1, start, 0.0), (f1, 10.5, 0.0), (f2, 1.5, 1.0), (f2 + int(N * 0.55), -13, 1.0)):
            if f < 1:
                continue
            o.location.z = z
            o.keyframe_insert("location", frame=f)
            k.value = v
            k.keyframe_insert("value", frame=f)
        smooth(o)
        for fc in _fcurves(o.data.shape_keys.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
    run("Squeezer", 15.0, int(N * 0.2))
    run("Next", 33.0, int(N * 0.85))
    ahead = cell("Ahead", (0, 0, -12), (math.pi, 0, 0))                   # one already through, so the fold is read at once
    parachute(ahead).value = 1.0
    ahead.keyframe_insert("location", frame=1)
    ahead.location.z = -40
    ahead.keyframe_insert("location", frame=N)
    linear(ahead)
    key_loc(cam, [(1, (32, -21, 30)), (N, (30, -20, 4))])
    key_loc(tgt, [(1, (0, 0, 6)), (N, (0, 0, -5))])
    cam.data.lens = 50
    cam.data.dof.aperture_fstop = 5.6


def shot_vessel(cam, tgt):
    (shot_squeeze if SHOT.get("mode") == "squeeze" else shot_flow)(cam, tgt)
    smooth(cam)
    smooth(tgt)


def shot_loop(cam, tgt):
    """A see-through body in a dark room; its main vessels follow the skeleton, and one bright cell laps the circuit."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.10, 0.14, 0.26, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    area("Key", (2.2, -2.2, 2.8), (0, 0.4, 1.1), 90, 1.6, (1, 0.95, 0.9))
    area("RimL", (-1.8, 1.4, 2.2), (0, 0.4, 1.2), 160, 0.9, (0.55, 0.7, 1.0))
    area("RimR", (1.7, 1.5, 1.4), (0, 0.4, 0.9), 110, 0.9, (0.6, 0.75, 1.0))
    room = M("Room", (0.045, 0.06, 0.12), rough=0.55)
    bpy.ops.mesh.primitive_plane_add(size=30)
    bpy.context.object.data.materials.append(room)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(room)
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
    ghost = vessel_glass("GlassBody", (0.55, 0.70, 0.95), edge=0.75, face=0.05)
    for o in rig.children_recursive:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(ghost)
    rig.location = (0, 0.4, 0)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for bn, deg in (("upperarm01.L", (0, 0, -35)), ("upperarm01.R", (0, 0, 35))):
        pb = rig.pose.bones.get(bn)
        if pb:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = tuple(math.radians(v) for v in deg)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    def J(name, dx=0.0, dz=0.0):                                          # a joint in the world, nudged sideways
        return rig.matrix_world @ rig.pose.bones[name].head + Vector((dx, 0, dz))
    sh = (J("upperarm01.L") + J("upperarm01.R")) / 2
    hip = (J("upperleg01.L") + J("upperleg01.R")) / 2
    side = 1 if J("upperarm01.L").x > 0 else -1                           # which way the body's left is
    front = -0.03                                                         # just in front of the spine
    heart = Vector((0.025 * side, sh.y + front, sh.z - 0.11))
    head = J("head") + Vector((0, 0, 0.10))

    def vessel(name, pts, r, es, col=(1.0, 0.03, 0.02), cyclic=False):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions = "3D"
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        sp.use_cyclic_u = cyclic
        sp.resolution_u = 24
        cu.bevel_depth, cu.bevel_resolution = r, 4
        o = bpy.data.objects.new(name, cu)
        sc.collection.objects.link(o)
        o.data.materials.append(M(f"Glow{es}", (0.6, 0.01, 0.01), emit=col, es=es))
        return o

    for sd, sx in (("L", side), ("R", -side)):                            # arms and legs, out along the bones
        vessel(f"arm{sd}", [heart, J(f"upperarm01.{sd}"), J(f"lowerarm01.{sd}"), J(f"wrist.{sd}")], 0.006, 0.9)
        vessel(f"leg{sd}", [heart, hip + Vector((0.01 * sx, front, 0.12)), J(f"upperleg01.{sd}"), J(f"lowerleg01.{sd}"),
                            J(f"foot.{sd}")], 0.007, 0.9)
    # the lap: heart, up to the head, back, down one leg to the foot, back up to the heart
    d = 0.022 * side
    lap = vessel("Lap", [heart, Vector((d * 1.3, sh.y + front, sh.z + 0.06)), head, Vector((-d * 1.3, sh.y + front, sh.z + 0.06)),
                         heart + Vector((-d * 1.4, 0, -0.03)), hip + Vector((0, front, 0.10)), J("upperleg01.L", -d),
                         J("lowerleg01.L", -d), J("foot.L", -d * 0.7, 0.05), J("foot.L", -d * 0.4), J("foot.L", d * 0.4), J("foot.L", d * 0.7, 0.05), J("lowerleg01.L", d), J("upperleg01.L", d),
                         hip + Vector((d * 2.2, front, 0.14))], 0.008, 2.2, cyclic=True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=heart)     # the heart itself
    h = bpy.context.object
    h.scale = (0.9, 0.8, 1.15)
    h.data.materials.append(M("Heart", (0.7, 0.02, 0.02), rough=0.35, emit=(1.0, 0.03, 0.02), es=0.7, coat=0.4))
    bpy.ops.object.shade_smooth()
    beads = []
    for k in range(5):                                                    # the cell and its fading tail
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024 * (1 - 0.17 * k), location=(0, 0, 0))
        o = bpy.context.object
        bpy.ops.object.shade_smooth()
        o.data.materials.append(M(f"Bead{k}", (1, 0.5, 0.2), emit=(1.0, 0.50 - 0.08 * k, 0.12 - 0.02 * k), es=6.0 * 0.75 ** k))
        fp = o.constraints.new("FOLLOW_PATH")
        fp.target, fp.use_fixed_location = lap, True
        beads.append(fp)
    final = SHOT.get("mode") == "final"
    for f in range(1, N + 1):                                             # laps: speeding up, then steady and fast
        u = f / N
        laps = 1.0 + (3.0 * u if final else 0.35 * u + 2.4 * u * u)
        speed = (3.0 if final else 0.35 + 4.8 * u) / N
        for k, fp in enumerate(beads):
            fp.offset_factor = (laps - k * max(0.011, speed * 0.45)) % 1.0
            fp.keyframe_insert("offset_factor", frame=f)
    for o in [c.id_data for c in beads]:
        for fc in _fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    if final:                                                             # from the heart, out to the whole circuit
        key_loc(cam, [(1, (0.22, -0.55, heart.z + 0.05)), (int(N * 0.55), (0.5, -1.75, 0.98)), (N, (0.42, -1.65, 0.98))])
        key_loc(tgt, [(1, tuple(heart)), (int(N * 0.55), (0, 0.4, 0.86)), (N, (0, 0.4, 0.86))])
    else:
        key_loc(cam, [(1, (0.65, -1.7, 1.0)), (N, (0.2, -1.35, 1.05))])
        key_loc(tgt, [(1, (0, 0.4, 0.88)), (N, (0, 0.4, 0.95))])
    cam.data.lens = 32
    cam.data.dof.aperture_fstop = 8
    smooth(cam)
    smooth(tgt)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"


def build(cam, tgt):
    cam.data.clip_end = 2000
    if KIND == "rb_loop":
        return shot_loop(cam, tgt)
    return shot_vessel(cam, tgt)
