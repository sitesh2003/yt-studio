"""Pet Shorts (26 Dec 2026): our own soft-cartoon cat for the animal channel (owner picked "Soft cartoon").

Owner, 26 Dec 2026: Why It Works becomes a funny animal channel ("think how we can make multiple funny videos"). One
recurring cat does an odd thing, the video asks why, a 3D look inside shows the published reason, and an absurd
"the more X, the more Y" joke closes it. Everything here is built from scratch (no downloaded models).

Units: metres. The cat stands at its root, facing -y (towards a camera at -y), about 0.45 m nose to tail base.
"""
import math

import bpy
from mathutils import Vector


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def _mat(name, rgb, rough=0.5, coat=0.0, emit=0.0, sheen=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def tabby_mat(name="Tabby", a=(0.80, 0.36, 0.08), b_=(0.48, 0.17, 0.03), white=(0.93, 0.90, 0.84), white_below=0.085):
    """Orange tabby: soft bands round the body (object space), a white chest and muzzle from below."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.75
    bs.inputs["Sheen Weight"].default_value = 0.8
    bs.inputs["Sheen Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 3.2
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.45, 0.75
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*a, 1), (*b_, 1)
    nt.links.new(wv.outputs["Fac"], rp.inputs["Fac"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")                       # white below: chest, belly, chin
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = white_below, white_below + 0.03
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (*white, 1)
    nt.links.new(rp.outputs["Color"], mix.inputs["A"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(mr.outputs["Result"], inv.inputs[1])
    nt.links.new(inv.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    return m


def _meta_mesh(name, parts, m, parent, res=0.012):
    """Metaball parts fused, then turned into a mesh so it can grow fur."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = res
    mb.threshold = 0.6
    for co, r, sz in parts:
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co, e.radius = co, r * 1.6
        e.size_x, e.size_y, e.size_z = sz
        e.stiffness = 2.0
    o = bpy.data.objects.new(name, mb)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    for q in bpy.context.selected_objects:
        q.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.clear()
    o.data.materials.append(m)
    o.parent = parent
    return o


def fur(o, m, count=9000, length=0.012, child=6):
    """Soft fur strands on a mesh, rendered as Cycles curves in the same material."""
    ps = o.modifiers.new("Fur", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"
    st.count = count
    st.hair_length = length
    st.child_type = "INTERPOLATED"
    st.child_percent = st.rendered_child_count = child
    st.child_length = 0.9
    st.roughness_2 = 0.006
    st.root_radius, st.tip_radius = 0.0012, 0.0002
    st.material_slot = m.name
    st.use_hair_bspline = True
    st.display_step, st.render_step = 2, 3
    return ps


def _ball(name, r, loc, m, parent, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    o = bpy.context.object
    o.name, o.scale = name, scale
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    o.parent = parent
    return o


def _cone(name, r, h, loc, rot, m, parent):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=0.002, depth=h, location=loc, rotation=rot, vertices=24)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    o.parent = parent
    return o


def _tube(name, pts, rad, m, parent):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", rad, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    o.parent = parent
    return o


def cat(name="Mishti", loc=(0, 0, 0), turn=0.0, hair=True):
    """Our cat: returns a dict with root, head (nod/turn), eyes (blink via scale z), tail (curve points), jaw."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location, root.rotation_euler.z = loc, turn
    tab = tabby_mat()
    white = _mat("CatWhite", (0.93, 0.90, 0.84), 0.75, sheen=0.8)
    pink = _mat("CatPink", (0.95, 0.52, 0.55), 0.45, coat=0.3)
    body = _meta_mesh(name + "Body", [((0, -0.07, 0.15), 0.075, (1.0, 1.1, 1.05)), ((0, 0.04, 0.14), 0.08, (1.0, 1.2, 0.95)),
                                      ((0, 0.14, 0.14), 0.075, (1.05, 1.0, 1.0)),
                                      ((-0.045, -0.09, 0.07), 0.03, (1, 1, 2.2)), ((0.045, -0.09, 0.07), 0.03, (1, 1, 2.2)),
                                      ((-0.05, 0.16, 0.08), 0.034, (1, 1.2, 2.0)), ((0.05, 0.16, 0.08), 0.034, (1, 1.2, 2.0))],
                      tab, root)
    for k, (x, y) in enumerate(((-0.045, -0.10), (0.045, -0.10), (-0.05, 0.16), (0.05, 0.16))):
        _ball(name + "Paw%d" % k, 0.024, (x, y - 0.005, 0.016), white, root, (1, 1.25, 0.65))
    head = bpy.data.objects.new(name + "Head", None)
    bpy.context.scene.collection.objects.link(head)
    head.parent, head.location = root, (0, -0.12, 0.26)
    tabh = tabby_mat("TabbyHead", white_below=-0.2)
    skull = _meta_mesh(name + "Skull", [((0, 0, 0), 0.075, (1.15, 1.0, 0.95)), ((-0.05, -0.02, -0.025), 0.045, (1, 1, 0.9)),
                                        ((0.05, -0.02, -0.025), 0.045, (1, 1, 0.9))], tabh, head)
    _ball(name + "Muzzle", 0.038, (0, -0.072, -0.03), white, head, (1.25, 0.8, 0.75))
    _ball(name + "Chin", 0.022, (0, -0.064, -0.058), white, head, (1.1, 0.8, 0.7))
    _ball(name + "Nose", 0.011, (0, -0.103, -0.012), pink, head, (1.3, 0.8, 0.8))
    dark = _mat("CatLine", (0.10, 0.05, 0.03), 0.5)
    for s in (-1, 1):
        _tube(name + "Mouth%d" % s, [(0, -0.104, -0.024), (s * 0.010, -0.106, -0.034), (s * 0.022, -0.100, -0.030)], 0.0018, dark, head)
        e = _cone(name + "Ear%d" % s, 0.034, 0.06, (s * 0.05, 0.005, 0.075), (0.15, s * 0.32, 0), tabh, head)
        _cone(name + "EarIn%d" % s, 0.022, 0.045, (s * 0.049, -0.006, 0.072), (0.15, s * 0.32, 0), pink, head)
        for k in range(3):
            _tube(name + "Wh%d%d" % (s, k), [(s * 0.03, -0.09, -0.03 + 0.008 * k), (s * 0.12, -0.08, -0.04 + 0.022 * k)], 0.0007,
                  _mat("Whisker", (0.95, 0.95, 0.93), 0.3), head)
    eyes = []
    for s in (-1, 1):
        ep = bpy.data.objects.new(name + "Eye%d" % s, None)
        bpy.context.scene.collection.objects.link(ep)
        ep.parent, ep.location = head, (s * 0.034, -0.056, 0.010)
        _ball(name + "Sclera%d" % s, 0.026, (0, 0, 0), _mat("CatEyeW", (0.95, 0.97, 0.92), 0.08, coat=1.0), ep, (1, 0.8, 1.05))
        _ball(name + "Iris%d" % s, 0.021, (0, -0.0165, 0), _mat("CatIris", (0.30, 0.62, 0.08), 0.1, coat=1.0, emit=0.25), ep, (1, 0.45, 1.05))
        _ball(name + "Pupil%d" % s, 0.012, (0, -0.0235, 0), _mat("CatPupil", (0.01, 0.01, 0.01), 0.05, coat=1.0), ep, (0.55, 0.4, 1.0))
        _ball(name + "Glint%d" % s, 0.0045, (s * -0.006, -0.0285, 0.008), _mat("Glint", (1, 1, 1), 0.1, emit=6.0), ep)
        eyes.append(ep)
    tail = bpy.data.objects.new(name + "TailPiv", None)
    bpy.context.scene.collection.objects.link(tail)
    tail.parent, tail.location = root, (0, 0.20, 0.15)
    tc = _tube(name + "Tail", [(0.004 * k, 0.03 * k - 0.0012 * k * k, 0.02 * k + 0.0016 * k * k) for k in range(11)], 0.017, tabh, tail)
    tc.data.bevel_resolution, tc.data.resolution_u = 4, 4
    for i, pt in enumerate(tc.data.splines[0].points):
        pt.radius = 1.0 - 0.045 * i
    bpy.context.view_layer.objects.active = tc
    for q in bpy.context.selected_objects:
        q.select_set(False)
    tc.select_set(True)
    bpy.ops.object.convert(target="MESH")
    tmesh = bpy.context.object
    for pl in tmesh.data.polygons:
        pl.use_smooth = True
    if hair:
        fur(body, tab, 14000, 0.011)
        fur(skull, tabh, 5000, 0.008)
        fur(tmesh, tabh, 3000, 0.012)
    return {"root": root, "head": head, "eyes": eyes, "tail": tail, "body": body}


def blink_cat(c, frames):
    for f in frames:
        for ep in c["eyes"]:
            for df, z in ((-2, 1.0), (0, 0.08), (2, 1.0)):
                ep.scale.z = z
                ep.keyframe_insert("scale", index=2, frame=max(1, f + df))


def wag(c, n, amp=0.35, period=40):
    """The tail sways from its base, side to side (radians)."""
    t = c["tail"]
    for f in range(1, n + 3, 4):
        t.rotation_euler = (0, amp * math.sin(2 * math.pi * f / period), 0)
        t.keyframe_insert("rotation_euler", frame=f)


def cosy_room():
    """A warm living room corner: floor, wall, a rug and soft window light."""
    SC.render.film_transparent = False
    w = bpy.data.worlds.new("PetW")
    SC.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.95, 0.88, 0.78, 1), 0.35
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
    bpy.context.object.data.materials.append(_mat("PetFloor", (0.45, 0.28, 0.15), 0.5))
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 1.2, 2), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(_mat("PetWall", (0.88, 0.78, 0.62), 0.9))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=0.01, location=(0, 0.05, 0.005), vertices=64)
    bpy.context.object.data.materials.append(_mat("Rug", (0.20, 0.42, 0.55), 0.95, sheen=0.6))
    for nm, loc, e, size, col in (("PKey", (-0.9, -1.2, 1.4), 120, 1.2, (1.0, 0.92, 0.80)), ("PFill", (1.0, -1.0, 0.8), 35, 1.5, (0.80, 0.88, 1.0)),
                                  ("PRim", (0.4, 0.9, 0.9), 60, 0.8, (1.0, 0.85, 0.65))):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.size, ld.color = e, size, col
        o = bpy.data.objects.new(nm, ld)
        SC.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.2)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def pet_test(cam, tgt):
    cosy_room()
    c = cat(turn=0.9)
    blink_cat(c, [20, 50])
    wag(c, N)
    cam.data.lens = 60
    cam.data.dof.aperture_fstop = 5.6
    cam.location, tgt.location = (0.25, -1.35, 0.42), (0, -0.02, 0.20)


def build(cam, tgt):
    return globals()[KIND](cam, tgt)
