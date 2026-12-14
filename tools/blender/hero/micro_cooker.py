"""Pressure cooker science shots for the hybrid Shorts (Blender + Cycles; the hook is the Veo whistle burst).
First used by pressure_cooker (main + Hindi + Why It Works), 14 Dec 2026. Look "cycles" (micro.py).

Sources (checked 14 Dec 2026, research/council/2026-12-14.md):
- NIST Chemistry WebBook, saturation properties of water: 1.0 bar abs boils at 99.6 C, 2.0 bar abs at 120.21 C.
- HyperPhysics "Pressure Cooker": venting at about 15 psi above atmospheric raises the boiling point to about 121 C.
So "about one more atmosphere, about 120 C" is the claim; nothing here says how much faster any food cooks.

Kinds (prefix pk_):
  pk_cut     mode 'open'    a cutaway steel pot on a flame: rolling boil, steam leaving freely, thermometer parked at 100
             mode 'sealed'  the same pot with the lid locked: steam trapped above the water, the gauge needle swings
                            from 1 to 2 bar, the thermometer climbs to 120, the boil calms
  pk_mol     mode 'push'    molecules: dense vapour above pressing on the water surface; escapees are knocked back
  pk_kitchen mode 'whistle' the clay diorama: a person at a stove, the cooker's weight lifts and a steam jet shoots up
Units: centimetres for pk_cut / pk_mol, metres for pk_kitchen.
"""
import math
import pathlib
import random

from mathutils import Vector

KINDS = ("pk_cut", "pk_mol", "pk_kitchen")
ASSETS = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets" / "polyhaven" / "models"


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def M(name, base, rough=0.4, metal=0.0, trans=0.0, ior=1.45, coat=0.0, emit=None, es=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def rig_lights(e=1800.0, dark=True):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.08, 0.075, 0.07, 1) if dark else (0.8, 0.82, 0.86, 1)
    bg.inputs["Strength"].default_value = 1.0 if dark else 0.4
    for name, loc, en, col, size in (("Key", (40, -50, 60), e, (1.0, 0.94, 0.86), 30),
                                     ("Rim", (-45, 40, 40), e * 0.8, (0.7, 0.82, 1.0), 25),
                                     ("Fill", (-50, -45, 10), e * 0.2, (1, 1, 1), 40)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size, ld.color = en * 100, size, col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0, 10)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def lathe(name, profile, mat, seg=96, cut=True):
    """A body of revolution from (r, z) pairs; with cut, only the back half (a cutaway facing -y)."""
    verts, faces = [], []
    a0, a1 = (0.0, math.pi) if cut else (0.0, 2 * math.pi)
    n = seg // 2 + 1 if cut else seg
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1 if cut else n)
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    m = len(profile)
    for i in range(n - 1 if cut else n):
        j = (i + 1) % n
        for k in range(m - 1):
            faces.append((i * m + k, j * m + k, j * m + k + 1, i * m + k + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    sol = o.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.35
    return o


def pot(cut=True, lid=False):
    steel = M("Steel", (0.82, 0.82, 0.84), rough=0.18, metal=1.0)
    body = [(9.6, 0.0), (10.0, 0.6), (10.2, 2.0), (10.2, 13.0), (10.4, 14.0)]
    lathe("Pot", [(0.0, 0.0)] + body, steel, cut=cut)
    if lid:
        lathe("Lid", [(10.6, 14.2), (10.0, 15.0), (6.0, 15.8), (1.2, 16.2), (0.0, 16.3)], steel, cut=cut)
        stem = M("Bakelite", (0.05, 0.05, 0.05), rough=0.4)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1.6, location=(0, 0, 17.0))
        bpy.context.object.data.materials.append(steel)
        bpy.ops.mesh.primitive_cylinder_add(radius=1.1, depth=1.6, location=(0, 0, 18.4))
        w = bpy.context.object
        w.name = "Weight"
        w.data.materials.append(stem)
    # the flame ring
    blue = M("Flame", (0.1, 0.25, 1.0), emit=(0.1, 0.3, 1.0), es=4.0)
    for i in range(24):
        a = 2 * math.pi * i / 24
        bpy.ops.mesh.primitive_cone_add(radius1=0.45, depth=2.2, location=(6 * math.cos(a), 6 * math.sin(a), -1.6))
        bpy.context.object.data.materials.append(blue)
    bpy.ops.mesh.primitive_cylinder_add(radius=13, depth=1.0, location=(0, 0, -3.2))
    bpy.context.object.data.materials.append(M("Hob", (0.06, 0.06, 0.06), rough=0.3, metal=0.6))


def water(level=9.0, cut=True):
    wat = M("Water", (0.85, 0.93, 1.0), rough=0.03, trans=1.0, ior=1.333)
    o = lathe("Water", [(0.0, 0.4), (9.75, 0.4), (9.75, level), (0.0, level)], wat, cut=cut)
    o.modifiers.clear()
    return o


def thermometer(x, z0, h, t_keys):
    """A glass thermometer with a red column; t_keys = [(frame, deg C)], the column spans 80..130 C."""
    glass = M("ThermoGlass", (0.95, 0.97, 1.0), rough=0.02, trans=1.0, ior=1.5)
    red = M("ThermoRed", (0.9, 0.05, 0.03), rough=0.3, emit=(1.0, 0.1, 0.05), es=2.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=h, location=(x, 0, z0 + h / 2))
    bpy.context.object.data.materials.append(glass)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.8, location=(x, 0, z0))
    bpy.context.object.data.materials.append(red)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.0, location=(x, 0, z0))
    col = bpy.context.object
    col.data.materials.append(red)
    for v in col.data.vertices:
        v.co.z += 0.5                                                 # pivot at the bottom
    for f, t in t_keys:
        col.scale.z = max(0.05, (t - 80) / 50 * h)
        col.keyframe_insert("scale", frame=f)
    # tick marks at 100 and 120 (white, wide enough to read on a phone)
    tick = M("Tick", (1, 1, 1), emit=(1, 1, 1), es=3.0)
    for t in (100, 120):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x - 0.95, -0.2, z0 + (t - 80) / 50 * h))
        o = bpy.context.object
        o.scale = (0.9, 0.1, 0.12)
        o.data.materials.append(tick)


def gauge(loc, keys):
    """A round pressure gauge on the lid: the needle swings with keys = [(frame, bar)] over a 0..3 bar dial."""
    face = M("GaugeFace", (0.95, 0.95, 0.92), rough=0.5)
    rim = M("Steel", (0.82, 0.82, 0.84), rough=0.18, metal=1.0)
    red = M("Needle", (0.85, 0.05, 0.03), rough=0.3, emit=(1, 0.1, 0.05), es=1.5)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.4, depth=0.5, location=loc, rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(rim)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.15, depth=0.52, location=loc, rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(face)
    piv = bpy.data.objects.new("NeedlePivot", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = Vector(loc) + Vector((0, -0.4, 0))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.9))
    nd = bpy.context.object
    nd.scale = (0.12, 0.06, 1.8)
    nd.data.materials.append(red)
    nd.parent = piv
    for f, bar in keys:                                                   # 0 bar at -135 deg, 3 bar at +135 deg
        piv.rotation_euler = (0, math.radians(-135 + 270 * bar / 3), 0)
        piv.keyframe_insert("rotation_euler", frame=f)


def bubbles(n, f0, f1, level, rate=1.0, seed=3):
    air = M("Bubble", (1, 1, 1), rough=0.0, trans=1.0, ior=1.0 / 1.333)
    random.seed(seed)
    for i in range(int(n * rate)):
        a = random.uniform(0.05, math.pi - 0.05)
        r = random.uniform(1.0, 8.5)
        x, y = r * math.cos(a), r * math.sin(a)
        rad = random.uniform(0.15, 0.5)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, segments=12, ring_count=6, location=(x, y, 0.8))
        o = bpy.context.object
        o.data.materials.append(air)
        start = random.randint(f0, max(f0 + 1, f1 - 12))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=max(1, start - 1))
        o.scale = (1,) * 3
        o.keyframe_insert("scale", frame=start)
        o.keyframe_insert("location", frame=start)
        o.location.z = level - rad
        o.keyframe_insert("location", frame=start + 14)
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=start + 15)


def steam(n, f0, f1, top, free=True, seed=9):
    """Steam wisps: free = they rise out of the pot and away; trapped = they swirl under the lid."""
    vap = M("Steam", (1, 1, 1), rough=0.6, trans=0.0, emit=(1, 1, 1), es=0.6)
    random.seed(seed)
    for i in range(n):
        a = random.uniform(0.1, math.pi - 0.1)
        r = random.uniform(0.5, 8.0)
        p0 = Vector((r * math.cos(a), r * math.sin(a), top))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.25, 0.6), location=p0)
        o = bpy.context.object
        o.data.materials.append(vap)
        s = random.randint(f0, max(f0 + 1, f1 - 10))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=max(1, s - 1))
        o.scale = (1,) * 3
        o.keyframe_insert("scale", frame=s)
        o.keyframe_insert("location", frame=s)
        if free:
            o.location = p0 + Vector((random.uniform(-3, 3), random.uniform(0, 3), random.uniform(14, 24)))
            o.scale = (2.5,) * 3
        else:
            o.location = Vector((random.uniform(-8, 8) * 0.9, random.uniform(0.5, 8.5), random.uniform(top + 0.5, 14.5)))
        o.keyframe_insert("location", frame=s + 40)
        o.keyframe_insert("scale", frame=s + 40)


def shot_cut(cam, tgt):
    mode = SHOT.get("mode", "open")
    rig_lights()
    sealed = mode == "sealed"
    pot(cut=True, lid=sealed)
    water(9.0)
    if sealed:
        thermometer(4.0, 2.0, 9.5, [(1, 100), (int(N * 0.25), 100), (int(N * 0.85), 120), (N, 120)])
        gauge((-6.5, 2.0, 19.5), [(1, 1.0), (int(N * 0.2), 1.0), (int(N * 0.8), 2.0), (N, 2.0)])
        bubbles(60, 1, N, 9.0, rate=0.5)
        steam(70, 1, N, 9.0, free=False)
        key_loc(cam, [(1, (0, -48, 14)), (N, (0, -40, 13))])
        key_loc(tgt, [(1, (0, 0, 9)), (N, (0, 0, 10))])
    else:
        thermometer(4.0, 2.0, 9.5, [(1, 92), (int(N * 0.4), 100), (N, 100)])
        bubbles(110, 1, N, 9.0)
        steam(60, 1, N, 9.0, free=True)
        key_loc(cam, [(1, (0, -46, 12)), (N, (0, -39, 12.5))])
        key_loc(tgt, [(1, (0, 0, 8)), (N, (0, 0, 9))])
    cam.data.lens = 40
    cam.data.dof.aperture_fstop = 11
    smooth(cam)
    smooth(tgt)


def shot_mol(cam, tgt):
    """Water molecules at the surface; vapour molecules crowd above and knock escapees back down."""
    rig_lights(e=900)
    O = M("MolO", (0.85, 0.12, 0.1), rough=0.3, coat=0.5)
    H = M("MolH", (0.93, 0.93, 0.96), rough=0.3, coat=0.5)
    src = bpy.data.objects.new("H2O", None)
    bpy.context.scene.collection.objects.link(src)

    def molecule(loc):
        root = bpy.data.objects.new("w", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = loc
        root.rotation_euler = (random.random() * 6, random.random() * 6, random.random() * 6)
        for dx, mat, r in (((0, 0, 0), O, 0.55), ((0.62, 0.0, 0.42), H, 0.35), ((-0.62, 0.0, 0.42), H, 0.35)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=16, ring_count=8, location=dx)
            a = bpy.context.object
            a.data.materials.append(mat)
            a.parent = root
            bpy.ops.object.shade_smooth()
        return root

    random.seed(2)
    surf = M("SurfaceSheet", (0.3, 0.6, 1.0), rough=0.1, trans=0.7, ior=1.33)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    bpy.context.object.data.materials.append(surf)
    for i in range(70):                                          # the liquid, packed below the surface
        m = molecule((random.uniform(-9, 9), random.uniform(-2, 9), random.uniform(-6, -0.6)))
        wander(m, m.location.copy(), amp=0.25, every=8)
    crowd = []
    for i in range(46):                                          # the trapped vapour, dense, above
        m = molecule((random.uniform(-9, 9), random.uniform(-2, 9), random.uniform(1.5, 9)))
        wander(m, m.location.copy(), amp=1.6, every=6)
        crowd.append(m)
    for k in range(4):                                            # escapees bounced back
        m = molecule((-4.5 + 3 * k, 0.5, -0.6))
        f0 = 8 + 12 * k
        m.keyframe_insert("location", frame=f0)
        m.location.z = 2.4
        m.keyframe_insert("location", frame=f0 + 10)
        m.location.z = -0.8
        m.keyframe_insert("location", frame=f0 + 22)
    arrow = M("PushArrow", (1.0, 0.55, 0.1), emit=(1.0, 0.5, 0.1), es=3.0)
    for x in (-5, 0, 5):                                          # three big "push" arrows down onto the surface
        bpy.ops.mesh.primitive_cone_add(radius1=1.2, depth=2.0, location=(x, -4, 1.6), rotation=(math.pi, 0, 0))
        bpy.context.object.data.materials.append(arrow)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=3.0, location=(x, -4, 4.1))
        bpy.context.object.data.materials.append(arrow)
    key_loc(cam, [(1, (0, -24, 3)), (N, (0, -19, 2.5))])
    key_loc(tgt, [(1, (0, 2, 0.5)), (N, (0, 2, 0.5))])
    cam.data.lens = 35
    cam.data.dof.aperture_fstop = 6
    smooth(cam)
    smooth(tgt)


def shot_kitchen(cam, tgt):
    """The clay kitchen: a person at the stove, the whistle weight lifts and a steam jet shoots up."""
    sc = bpy.context.scene
    clay = M("Clay", (0.86, 0.84, 0.80), rough=0.62)
    clay_dark = M("ClayDark", (0.62, 0.60, 0.57), rough=0.62)
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.92, 0.95, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    for name, loc, e, size in (("Key", (2.2, -1.6, 3.0), 220, 2.0), ("Rim", (-1.2, 2.2, 2.6), 160, 1.2),
                               ("Fill", (-2.0, -2.5, 1.4), 50, 3.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size = e, size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0.3, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    def box(size, loc, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.object
        o.scale = size
        bpy.ops.object.transform_apply(scale=True)
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = 0.01, 3
        o.data.materials.append(mat)
        return o

    box((6, 6, 0.1), (0, 0, -0.05), clay)
    box((6, 0.1, 3.2), (0, 1.45, 1.6), clay)
    box((2.6, 0.7, 0.9), (0, 0.2, 0.45), clay)
    box((2.7, 0.76, 0.05), (0, 0.2, 0.925), clay_dark)
    box((0.6, 0.45, 0.06), (0.0, 0.15, 0.98), M("Hob", (0.08, 0.08, 0.08), rough=0.3, metal=0.5))
    # the cooker, metres: a small version of the cutaway pot, whole, with its weight
    steel = M("Steel", (0.82, 0.82, 0.84), rough=0.18, metal=1.0)
    s = 0.012
    body = lathe("CookerBody", [(0.0, 0.0), (9.6 * s, 0.0), (10.2 * s, 2 * s), (10.2 * s, 13 * s), (10.4 * s, 14 * s)],
                 steel, cut=False)
    lid = lathe("CookerLid", [(10.6 * s, 14.2 * s), (10.0 * s, 15 * s), (6 * s, 15.8 * s), (0.0, 16.3 * s)], steel, cut=False)
    for o in (body, lid):
        o.location = (0.0, 0.15, 1.01)
        o.modifiers["s"].thickness = 0.004
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.22, 0.15, 1.01 + 14 * s))
    h = bpy.context.object
    h.scale = (0.2, 0.03, 0.025)
    h.data.materials.append(M("Bakelite", (0.05, 0.05, 0.05), rough=0.4))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.014, depth=0.02, location=(0, 0.15, 1.01 + 17.5 * s))
    wt = bpy.context.object
    wt.data.materials.append(M("Bakelite", (0.05, 0.05, 0.05), rough=0.4))
    hiss = int(N * 0.3)
    for f, dz in ((1, 0), (hiss - 2, 0), (hiss, 0.025), (hiss + 4, 0.018), (hiss + 8, 0.026), (N, 0.02)):
        wt.location.z = 1.01 + 17.5 * s + dz
        wt.keyframe_insert("location", frame=f)
    # steam jet: a volume cone that switches on at the hiss
    bpy.ops.mesh.primitive_cone_add(radius1=0.015, radius2=0.12, depth=0.8, location=(0, 0.15, 1.01 + 17.5 * s + 0.42))
    jet = bpy.context.object
    vm = bpy.data.materials.new("SteamJet")
    vm.use_nodes = True
    nt = vm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vp = nt.nodes.new("ShaderNodeVolumePrincipled")
    vp.inputs["Color"].default_value = (1, 1, 1, 1)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9
    nz.inputs["Detail"].default_value = 6
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.4, 0.7
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    amt = nt.nodes.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    nt.links.new(mr.outputs["Result"], amt.inputs[0])
    amt.inputs[1].default_value = 0.0
    amt.inputs[1].keyframe_insert("default_value", frame=hiss - 1)
    amt.inputs[1].default_value = 25.0
    amt.inputs[1].keyframe_insert("default_value", frame=hiss + 2)
    nt.links.new(amt.outputs[0], vp.inputs["Density"])
    nt.links.new(vp.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    jet.data.materials.append(vm)
    # the person behind the counter, facing camera, hands near the cooker
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    data = pathlib.Path(bpy.utils.user_resource("EXTENSIONS")) / ".user" / "user_default" / "mpfb" / "data"
    macro = TargetService.get_default_macro_info_dict()
    macro["gender"] = 0.0
    hm = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(hm, "default")
    for kind, asset in (("Clothes", "clothes/female_casualsuit02"), ("Clothes", "clothes/shoes01"), ("Hair", "hair/bob02")):
        HumanService.add_mhclo_asset(str(next((data / asset).glob("*.mhclo"))), hm, asset_type=kind,
                                     material_type="MAKESKIN")
    skin = M("ClaySkin", (0.86, 0.68, 0.56), rough=0.55)
    cloth = M("ClayShirt", (0.30, 0.45, 0.70), rough=0.7)
    hair = M("ClayHair", (0.12, 0.10, 0.09), rough=0.6)
    for o in rig.children_recursive:
        if o.type == "MESH":
            m = skin if o is hm else hair if any(k in o.name.lower() for k in ("bob", "hair")) else cloth
            o.data.materials.clear()
            o.data.materials.append(m)
    rig.location = (0.05, 0.85, 0)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for side, hand, pole in (("L", (0.26, 0.2, 1.08), (0.9, 1.3, 0.7)), ("R", (-0.28, 0.25, 1.0), (-0.9, 1.3, 0.7))):
        pb = rig.pose.bones.get(f"lowerarm02.{side}") or rig.pose.bones[f"lowerarm01.{side}"]
        ik = pb.constraints.new("IK")
        e = bpy.data.objects.new(f"hand{side}", None)
        sc.collection.objects.link(e)
        e.location = hand
        if side == "L":                                              # her left hand jerks back at the hiss
            e.keyframe_insert("location", frame=hiss)
            e.location = (0.32, 0.55, 1.15)
            e.keyframe_insert("location", frame=hiss + 6)
        p = bpy.data.objects.new(f"pole{side}", None)
        sc.collection.objects.link(p)
        p.location = pole
        ik.target, ik.pole_target, ik.pole_angle = e, p, math.radians(-90)
        ik.chain_count = 4 if pb.name.startswith("lowerarm02") else 2
    bpy.ops.object.mode_set(mode="OBJECT")
    key_loc(cam, [(1, (0.55, -0.9, 1.35)), (N, (0.4, -0.65, 1.42))])
    key_loc(tgt, [(1, (0.0, 0.35, 1.2)), (N, (0.0, 0.3, 1.25))])
    cam.data.lens = 30
    cam.data.dof.aperture_fstop = 4
    smooth(cam)
    smooth(tgt)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"


def build(cam, tgt):
    cam.data.clip_end = 1000
    if KIND == "pk_mol":
        return shot_mol(cam, tgt)
    if KIND == "pk_kitchen":
        return shot_kitchen(cam, tgt)
    return shot_cut(cam, tgt)
