"""Realistic-look trials (29 Dec 2026, owner: match the Influx Picture / That British Guy look).

Run any finished shot with LOOK_TEST=<mode> set; nothing changes when it is not set.
    list       print every mesh and its materials, then stop (to see what a scene is made of)
    mannequin  faceless porcelain-white people (no eyes, brows, lashes, teeth), Poly Haven sky light,
               soft filmic contrast, more Cycles samples and denoise
"""
import pathlib
import sys

import bpy

ASSETS = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets" / "polyhaven"
FACE_BITS = ("Lash", "Brow", "Eye", "Iris", "Pupil", "Cornea", "Teeth", "Tooth", "Tongue", "Gum", "Dent", "Moust", "Beard", "Spark", "Bindi")
FILL = ("FilmWhite", "Iris")


def mannequin_mat():
    m = bpy.data.materials.get("Mannequin")
    if m:
        return m
    m = bpy.data.materials.new("Mannequin")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.80, 0.78, 0.75, 1)
    b.inputs["Roughness"].default_value = 0.42
    for k, v in (("Subsurface Weight", 0.12), ("Coat Weight", 0.15), ("Coat Roughness", 0.3)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.6, 0.5, 0.45)
    return m


def sky(name="lythwood_room", strength=0.9):
    d = ASSETS / "hdris" / name
    f = next(iter(sorted(d.glob("*.hdr")) + sorted(d.glob("*.exr"))), None)
    if not f:
        print("look_test: no HDRI in", d)
        return
    w = bpy.context.scene.world or bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(f), check_existing=True)
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    for l in list(bg.inputs["Color"].links):
        nt.links.remove(l)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength


def pbr(name, tex, scale=1.0):
    """A Poly Haven scanned surface (colour, roughness, normal) laid in object space, so stretched boxes keep true size."""
    m = bpy.data.materials.get("PH_" + name)
    if m:
        return m
    d = ASSETS / "textures" / tex / "textures"
    m = bpy.data.materials.new("PH_" + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(part, colour):
        f = next(iter(sorted(d.glob("*_%s_*" % part))), None)
        if not f:
            return None
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(f), check_existing=True)
        n.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        n.projection = "BOX"
        n.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n
    c, r, nn = img("diff", True), img("rough", False), img("nor_gl", False)
    if c:
        nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    if r:
        nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    if nn:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.6
        nt.links.new(nn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


# Real scanned props for the family kitchen (Poly Haven, CC0): (asset, x, y, z, turn). Back counter top z 0.90 at y ~0.36,
# shelf z 1.795 at y 0.52. Kept clear of the calendar (x 0.02) and the people at the island.
KITCHEN_PROPS = [("pot_enamel_01", -1.18, 0.40, 0.90, 0.4), ("wooden_cutting_board", -0.62, 0.36, 0.90, 0.1),
                 ("yellow_onion", -0.66, 0.34, 0.92, 0.0), ("lemon", -0.54, 0.38, 0.92, 0.0),
                 ("metal_jug", -0.30, 0.44, 0.90, 0.6), ("vintage_electric_kettle", 0.50, 0.42, 0.90, -0.5),
                 ("tea_set_01", 0.92, 0.38, 0.90, 0.3), ("potted_plant_02", -0.30, 0.52, 1.795, 0.0),
                 ("wooden_bowl_01", 1.20, 0.40, 0.90, 0.0)]


def dress(g):
    """Swap flat colours for scanned surfaces and set real props, when the shot holds a set we know."""
    obs = bpy.data.objects
    if "FloorK" in obs:
        obs["FloorK"].data.materials.clear()
        obs["FloorK"].data.materials.append(pbr("floor", "blue_floor_tiles_01", 1.4))
        obs["WallK"].data.materials.clear()
        obs["WallK"].data.materials.append(pbr("wall", "clay_plaster", 0.8))
        asset = g.get("asset") or getattr(sys.modules.get("micro_story"), "asset", None)
        if asset:
            from mathutils import Vector
            base = ("FloorK", "WallK", "Top", "Cab", "Tile", "Seam", "Knob", "Shelf", "Jar", "Cal", "Light")
            boxes = []                                               # what already stands in the shot: props keep clear
            for o in obs:
                if o.type in {"MESH", "CURVE"} and not o.hide_render and not o.name.startswith(base):
                    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
                    boxes.append((min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs),
                                  min(c.z for c in cs), max(c.z for c in cs), o.name))
            for aid, x, y, z, rz in KITCHEN_PROPS:
                hit = next((b[6] for b in boxes if b[0] - 0.14 < x < b[1] + 0.14 and b[2] - 0.14 < y < b[3] + 0.14
                            and b[4] - 0.05 < z + 0.15 and b[5] > z - 0.02), None)
                if hit:
                    print("look_test: prop", aid, "skipped, clashes with", hit)
                    continue
                try:
                    asset(aid, (x, y, z), 1.0, rz)
                except StopIteration:
                    print("look_test: missing prop", aid)


HEAD_BITS = ("Cap", "Wisps", "Bun", "Hair", "Glass", "Spec", "Rim", "Temple", "Bridge", "Jhumka", "Drop", "Stud", "NosePin", "Bindi")


def faceless(o):
    """A shop-mannequin head: the sculpted head is masked away and a smooth egg takes its place, weighted to the same
    head bone so it turns and nods with the body. Hair, glasses and earrings go with the face."""
    import bmesh
    vs = o.data.vertices
    if not vs:
        return
    zs = sorted(v.co.z for v in vs)
    lo, hi = zs[0], zs[-1]
    h = hi - lo
    bands = {}                                                       # the neck = the narrowest slice under the head
    for v in vs:
        if hi - 0.42 * h < v.co.z < hi - 0.08 * h:
            b = int((v.co.z - lo) / (0.01 * h))
            a = bands.setdefault(b, [9.0, -9.0])
            a[0], a[1] = min(a[0], v.co.x), max(a[1], v.co.x)
    full = {b: a[1] - a[0] for b, a in bands.items() if a[1] > a[0]}
    if full:
        top_w = max(w for b, w in full.items() if b * 0.01 * h + lo > hi - 0.2 * h)
        neck_b = min((b for b in full if full[b] < 0.6 * top_w), key=lambda b: (full[b], -b), default=None)
    else:
        neck_b = None
    cut = (lo + (neck_b + 1.5) * 0.01 * h) if neck_b is not None else hi - 0.2 * h
    head = [v for v in vs if v.co.z >= cut]
    if len(head) < 20:
        return
    vg = o.vertex_groups.new(name="MannequinHead")
    vg.add([v.index for v in head], 1.0, "REPLACE")
    mk = o.modifiers.new("MannequinMask", "MASK")
    mk.vertex_group, mk.invert_vertex_group = vg.name, True
    o.modifiers.move(o.modifiers.find(mk.name), 0)
    tot = {}                                                         # the bone that carries the head
    names = {g.index: g.name for g in o.vertex_groups}
    for v in head:
        for gr in v.groups:
            n = names.get(gr.group, "")
            if n != vg.name:
                tot[n] = tot.get(n, 0.0) + gr.weight
    bone = max(tot, key=tot.get) if tot else None
    xs = sorted(v.co.x for v in head)
    ys = sorted(v.co.y for v in head)
    q = lambda a, f: a[int(f * (len(a) - 1))]
    cx, cy = (q(xs, 0.06) + q(xs, 0.94)) / 2, (q(ys, 0.03) + q(ys, 0.97)) / 2
    rx, ry = (q(xs, 0.94) - q(xs, 0.06)) / 2 * 0.90, (q(ys, 0.97) - q(ys, 0.03)) / 2 * 0.92   # a touch smaller than the toon head
    bot = cut - 0.012 * h                                            # dips over the open neck
    rz = (hi - bot) / 2 * 0.93
    cz = bot + rz
    me = bpy.data.meshes.new(o.name + "Egg")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        k = 1.0 - 0.22 * max(0.0, -z) ** 1.5                          # a narrower chin
        if z > 0:                                                    # a round skull, not a pointed egg
            k *= 1.0 + 0.06 * z
            z *= 0.86
        v.co = (cx + x * rx * k, cy + y * ry * k, cz + z * rz)
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    egg = bpy.data.objects.new(o.name + "Egg", me)
    for c in o.users_collection:
        c.objects.link(egg)
    egg.parent, egg.matrix_parent_inverse = o.parent, o.matrix_parent_inverse.copy()
    egg.location, egg.rotation_euler, egg.scale = o.location, o.rotation_euler, o.scale
    egg.data.materials.append(mannequin_mat())
    arm = next((m.object for m in o.modifiers if m.type == "ARMATURE" and m.object), None)
    if arm and bone:
        egg.vertex_groups.new(name=bone).add(list(range(len(me.vertices))), 1.0, "REPLACE")
        am = egg.modifiers.new("Arm", "ARMATURE")
        am.object = arm
    print("look_test: mannequin head", o.name, "bone", bone, "size %.3f %.3f %.3f" % (rx, ry, rz))


def apply(mode, g):
    sc = bpy.context.scene
    if mode == "list":
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            if o.type == "MESH":
                print("OBJ", o.name, "|", ",".join(s.material.name for s in o.material_slots if s.material), "| hide", o.hide_render)
        sys.exit(0)
    if mode == "mannequin":
        mm = mannequin_mat()
        cast = tuple(o.name[:-4] for o in bpy.data.objects if o.name.endswith("Skin")) or ("\0",)
        for o in bpy.data.objects:
            if o.name.startswith(cast) and any(k in o.name for k in HEAD_BITS):
                o.hide_render = True                                 # hair, glasses, earrings (meshes or curves)
                continue
            if o.type != "MESH":
                continue
            mats = [s.material.name for s in o.material_slots if s.material]
            if any(k in o.name for k in FILL) or any(k in n for n in mats for k in FILL):
                o.hide_render = True                                 # eyeballs go: the head is smoothed over them
            elif (any(k in o.name for k in FACE_BITS) or any(k in n for n in mats for k in FACE_BITS + ("FilmHair",))
                  or (o.name.startswith(cast) and any(k in o.name for k in HEAD_BITS))):
                o.hide_render = True
            elif o.name.endswith("Skin") or any("Skin" in n for n in mats):
                for s in o.material_slots:
                    s.material = mm
                sk = o.data.shape_keys                               # a mannequin does not talk: mouth and lids held at rest
                if sk:
                    if sk.animation_data:
                        sk.animation_data_clear()
                    for kb in sk.key_blocks[1:]:
                        shut = kb.name.startswith("blink")           # lids closed: a smooth brow-to-cheek face, no blank eyeballs
                        if shut:
                            kb.slider_max = 1.6                      # some faces need more than 1.0 to shut fully
                        kb.value = 1.35 if shut else 0.0
                        kb.mute = not shut
                    print("look_test: keys", [kb.name for kb in sk.key_blocks][:12])
                faceless(o)
        dress(g)
        if g.get("SPEC", {}).get("sky") != "none":                    # a cartoon film keeps its own painted sky
            sky(*(g.get("SPEC", {}).get("sky") or ("lythwood_room", 0.9)))
        sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in type(sc.view_settings).bl_rna.properties["view_transform"].enum_items] else "Filmic"
        try:
            sc.view_settings.look = "AgX - Medium High Contrast"
        except TypeError:
            pass
        if g.get("SPEC", {}).get("view") == "Standard":              # 29 Dec 2026: a cartoon keeps its true colours
            sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Standard", "None", 0.0
        if sc.render.engine == "CYCLES":
            # samples stay as the spec says (story films: 32, owner rule 27 Dec); 48 cost 15-22 s a frame with fog and props
            sc.cycles.use_denoising = True
            # 29 Dec 2026: the kitchen gas fog took 23 s a frame; coarser fog steps and no bounces inside it
            sc.cycles.volume_step_rate = 4.0
            sc.cycles.volume_max_steps = 256
            sc.cycles.volume_bounces = 0
            sc.cycles.max_bounces = min(sc.cycles.max_bounces, 6)
            sc.cycles.use_adaptive_sampling = True
            sc.cycles.adaptive_threshold = max(sc.cycles.adaptive_threshold, 0.03)
