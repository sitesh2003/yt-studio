"""First-rain smell (petrichor) science shots for the hybrid Shorts (Blender + Cycles; the hook is the Veo raindrop).
First used by petrichor (main + Hindi), 14 Dec 2026. Look "cycles" (micro.py).

Sources (checked, see research/council/2026-12-14.md and the library entry):
- Joung & Buie 2015, Nat Commun 6:6083: a drop landing on porous soil traps air; bubbles rise through the drop and
  burst at its surface, flinging out aerosols (hundreds per drop, fast, within microseconds).
- Bear & Thomas 1964, Nature 201:993: named "petrichor", the oily earthy smell released from dry soil and rock.
- Geosmin: the earthy compound made by soil bacteria (actinomycetes).

Kinds (prefix pe_):
  pe_drop    mode 'bubbles'  side cutaway at the soil: the drop sits on packed grains, air bubbles climb through it
             mode 'jets'     the drop's top from just above: bubbles burst and each throws a thin jet of tiny droplets
  pe_mol     mode 'geosmin'  a ball-and-stick geosmin molecule (C12H22O) lifting off a mist droplet over the soil
  pe_garden  mode 'sniff'    the clay diorama: a person in a garden courtyard, rain, a faint amber mist rising
Units: millimetres for pe_drop / pe_mol, metres for pe_garden.
"""
import math
import pathlib
import random

from mathutils import Vector

KINDS = ("pe_drop", "pe_mol", "pe_garden")
ASSETS = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets" / "polyhaven" / "models"


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def M(name, base, rough=0.4, metal=0.0, trans=0.0, ior=1.45, coat=0.0, emit=None, es=0.0, sss=0.0):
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
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def soil_mat():
    m = bpy.data.materials.get("Soil")
    if m:
        return m
    m = M("Soil", (0.36, 0.24, 0.15), rough=0.85)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14
    nz.inputs["Detail"].default_value = 10
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.12, 0.07, 0.04, 1)
    rp.color_ramp.elements[1].color = (0.36, 0.23, 0.13, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def lights(key=(6, -10, 12), e=3500.0):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.10, 0.09, 0.08, 1)
    bg.inputs["Strength"].default_value = 1.0
    for name, loc, en, col, size in (("Key", key, e, (1.0, 0.95, 0.88), 8),
                                     ("Rim", (-8, 10, 6), e * 0.7, (0.75, 0.85, 1.0), 6),
                                     ("Fill", (-9, -8, 2), e * 0.15, (1.0, 1.0, 1.0), 12)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size, ld.color = en, size, col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        bpy.context.scene.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def sphere(name, r, loc, mat, seg=24, rings=12, smooth_=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    if smooth_:
        bpy.ops.object.shade_smooth()
    return o


def soil_bed(extent=7.0, depth=2.2, n=900, seed=4, cut_y=None):
    """Packed grains: a bed of lumpy spheres; with cut_y only grains behind the cut plane (a clean cutaway)."""
    random.seed(seed)
    mat = soil_mat()
    src = sphere("GrainSrc", 1.0, (0, 0, -50), mat, seg=16, rings=8)
    tex = bpy.data.textures.new("grainn", "CLOUDS")
    tex.noise_scale = 0.6
    d = src.modifiers.new("d", "DISPLACE")
    d.texture, d.strength = tex, 0.25
    placed = []
    tries = 0
    while len(placed) < n and tries < n * 12:
        tries += 1
        r = random.uniform(0.18, 0.34)
        p = Vector((random.uniform(-extent, extent), random.uniform(-extent, extent), random.uniform(-depth, -r * 0.4)))
        if cut_y is not None and p.y < cut_y:
            continue
        if any((p - q).length < (r + s) * 0.92 for q, s in placed[-400:]):
            continue
        placed.append((p, r))
    for i, (p, r) in enumerate(placed):
        o = src.copy()
        o.data = src.data
        o.location = p
        o.scale = (r, r * random.uniform(0.8, 1.1), r * random.uniform(0.7, 1.0))
        o.rotation_euler = (random.random() * 6, random.random() * 6, random.random() * 6)
        bpy.context.scene.collection.objects.link(o)
    src.hide_render = True
    # a dark base so no sky shows between the deep grains
    bpy.ops.mesh.primitive_plane_add(size=extent * 4, location=(0, 0, -depth - 0.2))
    bpy.context.object.data.materials.append(M("SoilDeep", (0.12, 0.08, 0.05), rough=0.9))
    return placed


def drop_mesh(R=2.2, flat=0.55, cut=False):
    """The landed drop: a squashed sphere sitting on the soil (Joung & Buie 2015 photograph a cap-shaped drop)."""
    water = M("Water", (0.9, 0.95, 1.0), rough=0.02, trans=1.0, ior=1.333)
    o = sphere("Drop", R, (0, 0, 0), water, seg=96, rings=48)
    o.scale = (1, 1, flat)
    o.location.z = R * flat * 0.62
    if cut:                                                    # a cutaway: keep only the half behind the camera plane
        b = o.modifiers.new("cut", "BOOLEAN")
        bpy.ops.mesh.primitive_cube_add(size=2 * R + 2, location=(0, -(R + 1), R * flat))
        cutter = bpy.context.object
        cutter.hide_render = True
        cutter.display_type = "WIRE"
        b.object, b.operation = cutter, "DIFFERENCE"
    return o


def bubbles(n, R, flat, f0, f1, seed=7):
    """Air bubbles leaving the soil gaps under the drop, rising through it, and bursting at the top."""
    random.seed(seed)
    air = M("Air", (1.0, 1.0, 1.0), rough=0.0, trans=1.0, ior=1.0 / 1.333)
    out = []
    top = R * flat * 1.62
    for i in range(n):
        x = random.uniform(-R * 0.7, R * 0.7)
        y = random.uniform(-R * 0.05, R * 0.7)
        r = random.uniform(0.05, 0.16)
        o = sphere(f"bub{i}", r, (x, y, 0.05), air, seg=16, rings=8)
        a = int(f0 + random.uniform(0, (f1 - f0) * 0.7))
        b = int(a + random.uniform(18, 34))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=max(1, a - 1))
        o.scale = (1,) * 3
        o.keyframe_insert("scale", frame=a + 4)
        o.location = (x, y, 0.05)
        o.keyframe_insert("location", frame=a)
        zt = top * (1 - (x * x + y * y) / (R * R) * 0.9) - r
        o.location = (x * 0.9, y * 0.9, max(0.2, zt))
        o.keyframe_insert("location", frame=b)
        o.keyframe_insert("scale", frame=b)
        o.scale = (0.01,) * 3                                     # it bursts
        o.keyframe_insert("scale", frame=b + 2)
        out.append((o, b, Vector((x * 0.9, y * 0.9, max(0.2, zt + r)))))
    return out


def jet(at, f, seed, n=14, speed=0.55, mist=None):
    """One burst: a thin column of tiny droplets thrown up from `at` on frame f (they fly out of frame fast)."""
    random.seed(seed)
    mat = mist or M("Mist", (0.95, 0.85, 0.6), rough=0.1, trans=0.6, ior=1.33, emit=(1.0, 0.78, 0.4), es=1.2)
    for k in range(n):
        r = random.uniform(0.02, 0.06)
        o = sphere(f"mist{seed}_{k}", r, at, mat, seg=10, rings=5)
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=max(1, f - 1))
        o.scale = (1,) * 3
        o.keyframe_insert("scale", frame=f)
        o.location = at
        o.keyframe_insert("location", frame=f)
        v = Vector((random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), 1.0)).normalized()
        dt = 40
        o.location = at + v * speed * dt * random.uniform(0.6, 1.3)
        o.keyframe_insert("location", frame=f + dt)
        for fc in _fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def shot_drop(cam, tgt):
    mode = SHOT.get("mode", "bubbles")
    lights()
    R, flat = 2.2, 0.55
    if mode == "bubbles":
        soil_bed()
        drop_mesh(R, flat)
        bubbles(40, R, flat, 4, int(N * 0.8))
        key_loc(cam, [(1, (0.0, -10.5, 2.6)), (N, (0.0, -7.6, 2.2))])
        key_loc(tgt, [(1, (0, 0, 0.5)), (N, (0, 0, 0.7))])
        cam.data.lens = 50
        cam.data.dof.aperture_fstop = 5.6
    else:                                                        # jets: bursts at the top, mist flies up
        soil_bed()
        drop_mesh(R, flat)
        bs = bubbles(34, R, flat, 1, int(N * 0.55), seed=11)
        for i, (o, b, top) in enumerate(bs):
            jet(top, b + 2, seed=100 + i)
        key_loc(cam, [(1, (5.5, -9.5, 4.2)), (N, (4.0, -7.0, 5.6))])
        key_loc(tgt, [(1, (0, 0, 1.0)), (N, (0, 0, 2.4))])
        cam.data.lens = 45
        cam.data.dof.aperture_fstop = 8
    smooth(cam)
    smooth(tgt)


def atom(name, el, loc, parent):
    spec = {"C": (0.32, (0.18, 0.18, 0.2)), "O": (0.30, (0.85, 0.12, 0.1)), "H": (0.18, (0.92, 0.92, 0.95))}[el]
    o = sphere(name, spec[0], loc, M(f"El_{el}", spec[1], rough=0.3, coat=0.6), seg=32, rings=16)
    o.parent = parent
    return o


def bond(a, b, parent, r=0.08):
    mat = M("Bond", (0.75, 0.75, 0.78), rough=0.35)
    d = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(Vector(a) + Vector(b)) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat)
    o.parent = parent
    bpy.ops.object.shade_smooth()


def geosmin(parent):
    """Geosmin as a ball-and-stick sketch: two fused six-rings (decalin), two methyls and the OH on a ring junction.
    The rings are drawn flat-ish (a readable diagram, not a computed conformer)."""
    s = 1.0
    ring = lambda cx, start: [Vector((cx + s * math.cos(math.radians(start + 60 * i)),
                                       s * math.sin(math.radians(start + 60 * i)),
                                       0.18 * (-1) ** i)) for i in range(6)]
    a = ring(-0.866, 30)
    b = ring(0.866, 210)
    shared = [a[0], a[5]]
    carbons = a + [p for p in b if min((p - q).length for q in shared) > 0.3]
    for i, p in enumerate(carbons):
        atom(f"C{i}", "C", p, parent)
    for ring_pts in (a, b):
        for i in range(6):
            bond(ring_pts[i], ring_pts[(i + 1) % 6], parent)
    o = a[0] + Vector((0, 0, 1.3))                                   # OH on the ring junction
    atom("O", "O", o, parent)
    bond(a[0], o, parent)
    atom("HO", "H", o + Vector((0.6, 0, 0.5)), parent)
    bond(o, o + Vector((0.6, 0, 0.5)), parent)
    for k, base in enumerate((a[5], b[3])):                           # the two methyl groups
        me = base + (base - Vector((0, 0, 0))).normalized() * 1.3 * Vector((1, 1, 0)) + Vector((0, 0, -0.6))
        atom(f"Me{k}", "C", me, parent)
        bond(base, me, parent)
        for j in range(3):
            h = me + Vector((0.55 * math.cos(j * 2.1), 0.55 * math.sin(j * 2.1), -0.4))
            atom(f"HMe{k}{j}", "H", h, parent)
            bond(me, h, parent, r=0.05)
    for i, p in enumerate(carbons):                                    # a few ring hydrogens, enough to read as organic
        if i % 2:
            out = p + Vector((p.x * 0.35, p.y * 0.45, 0.55 * (-1) ** i))
            atom(f"H{i}", "H", out, parent)
            bond(p, out, parent, r=0.05)


def shot_mol(cam, tgt):
    lights(key=(6, -8, 10), e=2600)
    w = bpy.context.scene.world.node_tree.nodes["Background"]
    w.inputs["Color"].default_value = (0.05, 0.06, 0.09, 1)
    root = bpy.data.objects.new("Geosmin", None)
    bpy.context.scene.collection.objects.link(root)
    geosmin(root)
    mist = M("MistBig", (0.95, 0.9, 0.75), rough=0.05, trans=1.0, ior=1.33)
    drop = sphere("MistDrop", 3.2, (0, 0, -4.2), mist, seg=64, rings=32)
    root.location = (0, 0, -3.0)
    root.keyframe_insert("location", frame=1)
    root.location = (0, 0.4, 1.4)
    root.keyframe_insert("location", frame=N)
    root.rotation_euler = (0.3, 0, 0)
    root.keyframe_insert("rotation_euler", frame=1)
    root.rotation_euler = (0.5, 0.2, math.radians(140))
    root.keyframe_insert("rotation_euler", frame=N)
    drop.keyframe_insert("location", frame=1)
    drop.location = (0, 0, -5.5)
    drop.keyframe_insert("location", frame=N)
    key_loc(cam, [(1, (0, -11, 0.5)), (N, (0, -9, 1.2))])
    key_loc(tgt, [(1, (0, 0, -2.0)), (N, (0, 0.3, 1.2))])
    cam.data.lens = 50
    cam.data.dof.aperture_fstop = 4
    smooth(cam)
    smooth(tgt)
    smooth(root)


def append_asset(asset, loc, scale=1.0, rot_z=0.0, mat=None):
    f = next((ASSETS / asset).glob("*.blend"))
    with bpy.data.libraries.load(str(f), link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(asset, None)
    bpy.context.scene.collection.objects.link(root)
    for o in dst.objects:
        if o is None or o.type not in {"MESH", "EMPTY"}:
            continue
        bpy.context.scene.collection.objects.link(o)
        if o.parent is None:
            o.parent = root
        if mat and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(mat)
    root.location, root.scale = loc, (scale,) * 3
    root.rotation_euler.z = rot_z
    return root


def person(loc, look_up=True):
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    data = pathlib.Path(bpy.utils.user_resource("EXTENSIONS")) / ".user" / "user_default" / "mpfb" / "data"
    macro = TargetService.get_default_macro_info_dict()
    macro["gender"] = 0.0                                          # a woman; clay keeps her generic
    h = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(h, "default")
    for kind, asset in (("Clothes", "clothes/female_casualsuit01"), ("Clothes", "clothes/shoes01"),
                        ("Hair", "hair/ponytail01")):
        HumanService.add_mhclo_asset(str(next((data / asset).glob("*.mhclo"))), h, asset_type=kind,
                                     material_type="MAKESKIN")
    skin = M("ClaySkin", (0.86, 0.68, 0.56), rough=0.55)
    cloth = M("ClayKurta", (0.86, 0.45, 0.30), rough=0.7)
    hair = M("ClayHair", (0.12, 0.10, 0.09), rough=0.6)
    for o in rig.children_recursive:
        if o.type == "MESH":
            m = skin if o is h else hair if "ponytail" in o.name.lower() or "hair" in o.name.lower() else cloth
            o.data.materials.clear()
            o.data.materials.append(m)
    rig.location = loc
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for b, deg in (("upperarm01.L", (0, 0, -40)), ("upperarm01.R", (0, 0, 40)),
                   ("neck01", (-14 if look_up else 8, 0, 0)), ("head", (-10 if look_up else 0, 0, 0))):
        pb = rig.pose.bones.get(b)
        if pb:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = tuple(math.radians(v) for v in deg)
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def shot_garden(cam, tgt):
    """The clay courtyard: dry ground, pots, a person turning her face up as the first drops fall and a mist rises."""
    sc = bpy.context.scene
    clay = M("Clay", (0.86, 0.84, 0.80), rough=0.62)
    ground = M("ClayGround", (0.62, 0.48, 0.36), rough=0.8)
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.72, 0.76, 0.82, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    for name, loc, e, size in (("Key", (3, -3, 5), 380, 3.0), ("Rim", (-2.5, 3.5, 3.5), 240, 2.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size = e, size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=12)
    bpy.context.object.data.materials.append(ground)
    for size, loc in (((12, 0.2, 3.0), (0, 2.6, 1.5)), ((0.2, 12, 3.0), (-2.8, 0, 1.5))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.object
        o.scale = size
        o.data.materials.append(clay)
    for asset, loc, s in (("planter_pot_clay", (-0.8, 1.7, 0), 1.0), ("potted_plant_01", (0.75, 1.8, 0), 1.0),
                          ("potted_plant_02", (-0.9, 0.7, 0), 1.0), ("stone_01", (0.5, 0.3, 0), 1.0)):
        try:
            append_asset(asset, loc, s, mat=clay)
        except StopIteration:
            pass
    person((0.0, 1.0, 0.0))
    # first drops: thin streaks falling
    random.seed(5)
    rain = M("RainStreak", (0.85, 0.9, 1.0), rough=0.05, trans=0.8, ior=1.33)
    for i in range(70):
        x, y = random.uniform(-2.5, 2.5), random.uniform(-1.5, 2.4)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.18, location=(x, y, 3.2))
        o = bpy.context.object
        o.data.materials.append(rain)
        f0 = random.randint(-30, N)
        for f, z in ((f0, 3.2), (f0 + 22, 0.05)):
            o.location.z = z
            o.keyframe_insert("location", frame=max(1, f) if f >= 1 else 1)
        for fc in _fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    # the rising amber mist: a volume slab over the ground, density from noise, thickening over the shot
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.6, 0.25))
    vol = bpy.context.object
    vol.scale = (6, 4, 0.5)
    vm = bpy.data.materials.new("GroundMist")
    vm.use_nodes = True
    nt = vm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vp = nt.nodes.new("ShaderNodeVolumePrincipled")
    vp.inputs["Color"].default_value = (1.0, 0.8, 0.5, 1)
    vp.inputs["Emission Color"].default_value = (1.0, 0.75, 0.4, 1)
    vp.inputs["Emission Strength"].default_value = 1.2
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 7.0
    nz.inputs["Detail"].default_value = 6
    gz = nt.nodes.new("ShaderNodeSeparateXYZ")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], gz.inputs[0])
    fall = nt.nodes.new("ShaderNodeMapRange")                          # thick at the ground, thin higher up
    fall.inputs["From Min"].default_value, fall.inputs["From Max"].default_value = -0.5, 0.5
    fall.inputs["To Min"].default_value, fall.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(gz.outputs["Z"], fall.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    wisp = nt.nodes.new("ShaderNodeMapRange")                          # only the noise peaks: wisps, not fog
    wisp.inputs["From Min"].default_value, wisp.inputs["From Max"].default_value = 0.52, 0.75
    nt.links.new(nz.outputs["Fac"], wisp.inputs["Value"])
    nt.links.new(wisp.outputs["Result"], mul.inputs[0])
    nt.links.new(fall.outputs["Result"], mul.inputs[1])
    amt = nt.nodes.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    nt.links.new(mul.outputs[0], amt.inputs[0])
    amt.inputs[1].default_value = 0.0
    amt.inputs[1].keyframe_insert("default_value", frame=1)
    amt.inputs[1].default_value = 3.0
    amt.inputs[1].keyframe_insert("default_value", frame=N)
    nt.links.new(amt.outputs[0], vp.inputs["Density"])
    nt.links.new(vp.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    vol.data.materials.append(vm)
    key_loc(cam, [(1, (0.9, -1.7, 1.05)), (N, (0.6, -1.15, 1.25))])     # low, looking up at her face, pots behind
    key_loc(tgt, [(1, (0, 1.0, 1.25)), (N, (0, 1.0, 1.45))])
    cam.data.lens = 32
    cam.data.dof.aperture_fstop = 4
    smooth(cam)
    smooth(tgt)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"


def build(cam, tgt):
    cam.data.clip_end = 1000
    if KIND == "pe_mol":
        return shot_mol(cam, tgt)
    if KIND == "pe_garden":
        return shot_garden(cam, tgt)
    return shot_drop(cam, tgt)
