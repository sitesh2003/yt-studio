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
    globals()["_G"] = g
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


def cat(name="Mishti", loc=(0, 0, 0), turn=0.0, hair=True, coat=None, iris=(0.30, 0.62, 0.08), size=1.0):
    """Our cat: returns a dict with root, head (nod/turn), eyes (blink via scale z), tail (curve points), jaw."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location, root.rotation_euler.z = loc, turn
    root.scale = (size,) * 3
    co = coat or {}
    tab = tabby_mat(co.get("name", "Tabby"), co.get("a", (0.80, 0.36, 0.08)), co.get("b", (0.48, 0.17, 0.03)),
                    co.get("white", (0.93, 0.90, 0.84)))
    white = _mat("CatWhite", (0.93, 0.90, 0.84), 0.75, sheen=0.8)
    pink = _mat("CatPink", (0.95, 0.52, 0.55), 0.45, coat=0.3)
    body = _meta_mesh(name + "Body", [((0, -0.07, 0.15), 0.075, (1.0, 1.1, 1.05)), ((0, 0.04, 0.14), 0.08, (1.0, 1.2, 0.95)),
                                      ((0, 0.14, 0.14), 0.075, (1.05, 1.0, 1.0))],
                      tab, root)
    # 26 Dec 2026: each leg is its own piece on a hip/shoulder pivot, so the cat can walk (walk()); the top hides in the body
    legs = []
    legm = tabby_mat(co.get("name", "Tabby") + "Leg", co.get("a", (0.80, 0.36, 0.08)), co.get("b", (0.48, 0.17, 0.03)), white_below=-0.105)
    for k, (x, y, r) in enumerate(((-0.045, -0.09, 0.03), (0.045, -0.09, 0.03), (-0.05, 0.16, 0.034), (0.05, 0.16, 0.034))):
        pv = bpy.data.objects.new(name + "Hip%d" % k, None)
        bpy.context.scene.collection.objects.link(pv)
        pv.parent, pv.location = root, (x, y, 0.13)
        lg = _meta_mesh(name + "Leg%d" % k, [((0, 0, -0.06), r, (1, 1.1 if k > 1 else 1, 2.1))], legm, pv)
        _ball(name + "Paw%d" % k, 0.024, (0, -0.005, -0.114), white, pv, (1, 1.25, 0.65))
        legs.append((pv, lg))
    head = bpy.data.objects.new(name + "Head", None)
    bpy.context.scene.collection.objects.link(head)
    head.parent, head.location = root, (0, -0.12, 0.26)
    tabh = tabby_mat(co.get("name", "Tabby") + "Head", co.get("a", (0.80, 0.36, 0.08)), co.get("b", (0.48, 0.17, 0.03)), white_below=-0.2)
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
    eyes, lids = [], []
    for s in (-1, 1):
        ep = bpy.data.objects.new(name + "Eye%d" % s, None)
        bpy.context.scene.collection.objects.link(ep)
        ep.parent, ep.location = head, (s * 0.034, -0.056, 0.010)
        _ball(name + "Sclera%d" % s, 0.026, (0, 0, 0), _mat("CatEyeW", (0.95, 0.97, 0.92), 0.08, coat=1.0), ep, (1, 0.8, 1.05))
        _ball(name + "Iris%d" % s, 0.021, (0, -0.0165, 0), _mat("CatIris%.2f" % iris[0], iris, 0.1, coat=1.0, emit=0.25), ep, (1, 0.45, 1.05))
        _ball(name + "Pupil%d" % s, 0.012, (0, -0.0235, 0), _mat("CatPupil", (0.01, 0.01, 0.01), 0.05, coat=1.0), ep, (0.55, 0.4, 1.0))
        _ball(name + "Glint%d" % s, 0.0045, (s * -0.006, -0.0285, 0.008), _mat("Glint", (1, 1, 1), 0.1, emit=6.0), ep)
        eyes.append(ep)
        lids.append(_lid(name + "Lid%d" % s, ep, tabh))
    tg = _ball(name + "Tongue", 0.022, (0, -0.098, -0.064), _mat("CatTongue", (0.86, 0.30, 0.38), 0.35, coat=0.6), head, (0.70, 1.25, 0.24))
    tg.rotation_euler.x = 1.15                                        # the tip hangs down out of the mouth
    tg["shape"] = (0.70, 1.25, 0.24)                                   # lick() scales by this, so it stays a tongue
    tg.scale = (0.001,) * 3
    tail = bpy.data.objects.new(name + "TailPiv", None)
    bpy.context.scene.collection.objects.link(tail)
    tail.parent, tail.location = root, (0, 0.20, 0.15)
    # 27 Dec 2026: a soft question-mark tail (back, up, the tip curling over to one side), not a straight rod
    qpts = []
    for k in range(15):
        u = k / 14
        qpts.append((0.10 * u ** 3, 0.17 * math.sin(u * 1.9) - 0.05 * u ** 4, 0.33 * u ** 0.85 - 0.04 * u ** 5))
    tc = _tube(name + "Tail", qpts, 0.016, tabh, tail)
    tc.data.bevel_resolution, tc.data.resolution_u = 4, 4
    for i, pt in enumerate(tc.data.splines[0].points):
        pt.radius = 1.0 - 0.033 * i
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
        for _, lg in legs:
            fur(lg, legm, 1500, 0.009)
    return {"root": root, "head": head, "eyes": eyes, "tail": tail, "body": body, "legs": legs, "lids": lids, "tongue": tg,
            "turn": turn, "size": size}


def _lid(name, ep, m):
    """An upper eyelid: a dome over the eye that turns down on its x axis (OPEN -70, HALF 5, SHUT 80 degrees)."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.03], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.031, v.co.y * 0.040 + 0.002, v.co.z * 0.040))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
    o.parent = ep
    o.rotation_euler.x = math.radians(OPEN)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.031, minor_radius=0.0016, major_segments=48, minor_segments=8)
    ln = bpy.context.object                                          # the lash line along the lid's edge
    ln.name, ln.parent, ln.location, ln.scale = name + "Lash", o, (0, 0.002, -0.0012), (1, 1.29, 1)
    ln.data.materials.append(_mat("CatLine", (0.10, 0.05, 0.03), 0.5))
    return o


OPEN, HALF, SHUT = -70, 5, 80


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


# =============================================================== 26 Dec 2026: the four Mishti films (make_pets.py)
from pathlib import Path   # noqa: E402

FONT = Path(__file__).resolve().parents[3] / "assets" / "fonts" / "ArchivoBlack-Regular.ttf"


def _ms():
    import micro_story as MS
    if not getattr(MS, "_pets_ok", False):
        MS.install(_G)
        MS._pets_ok = True
    return MS


def wpos(o):
    bpy.context.view_layer.update()
    return o.matrix_world.translation.copy()


def _mono(keys):
    out = []
    for f, v in sorted(keys, key=lambda q: q[0]):
        f = max(1, int(f))
        if not out or f > out[-1][0]:
            out.append((f, v))
    return out


def lid_keys(c, keys):
    for f, deg in _mono(keys):
        u = max(0.0, min(1.0, (deg - OPEN) / (SHUT - OPEN)))
        for lo in c["lids"]:
            lo.rotation_euler.x = math.radians(deg)
            lo.keyframe_insert("rotation_euler", index=0, frame=f)
        for ep in c["eyes"]:                                         # a closing eye flattens, so a shut lid is a slit, not a ball
            ep.scale.z = 1.0 - 0.6 * u ** 1.6
            ep.keyframe_insert("scale", index=2, frame=f)


def slow_blink(c, f, hold=18, n_half=2):
    """A run of half-blinks, then a long narrowing (Humphrey et al. 2020); returns the frame it ends."""
    keys, t = [(f, OPEN)], f
    for _ in range(n_half):
        keys += [(t + 4, HALF), (t + 9, OPEN + 10)]
        t += 11
    keys += [(t + 7, 50), (t + 7 + hold, 54), (t + 15 + hold, OPEN)]
    lid_keys(c, keys)
    return t + 15 + hold


def lick(c, frames, nod=0.12):
    tg, hd = c["tongue"], c["head"]
    for f in frames:
        for df, sc, y, rx in ((-1, 0.001, -0.096, 0.0), (0, 0.001, -0.096, 0.0), (3, 1.0, -0.118, nod), (8, 1.0, -0.116, nod), (11, 0.001, -0.096, 0.0)):
            if f + df < 1:
                continue
            sh = tuple(tg.get("shape", (1, 1, 1)))
            tg.scale = tuple(sc * q for q in sh)
            tg.location.y = y
            tg.keyframe_insert("scale", frame=f + df)
            tg.keyframe_insert("location", frame=f + df)
            hd.rotation_euler.x = rx
            hd.keyframe_insert("rotation_euler", index=0, frame=f + df)


def walk(c, f0, f1, dist, amp=0.45, period=14):
    """Walk forward (the cat's own -y) dist metres between two frames; diagonal legs swing together."""
    r = c["root"]
    t = c["turn"]
    d = Vector((math.sin(t), -math.cos(t), 0)) * dist
    p0 = r.location.copy()
    for f in (1, f0):
        r.location = p0
        r.keyframe_insert("location", frame=max(1, f))
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / max(1, f1 - f0)
        r.location = p0 + d * u + Vector((0, 0, 0.006 * abs(math.sin(2 * math.pi * (f - f0) / period))))
        r.keyframe_insert("location", frame=f)
        for k, (pv, _) in enumerate(c["legs"]):
            ph = 0 if k in (0, 3) else math.pi
            pv.rotation_euler.x = amp * math.sin(2 * math.pi * (f - f0) / period + ph)
            pv.keyframe_insert("rotation_euler", index=0, frame=f)
    r.location = p0 + d
    r.keyframe_insert("location", frame=f1 + 1)
    for pv, _ in c["legs"]:
        pv.rotation_euler.x = 0
        pv.keyframe_insert("rotation_euler", index=0, frame=f1 + 2)


def hop(c, f0, dur, to):
    """A jump on an arc to a new spot (root location 'to')."""
    r = c["root"]
    a = r.location.copy()
    b = Vector(to)
    r.keyframe_insert("location", frame=max(1, f0))
    for k in range(1, dur + 1):
        u = k / dur
        r.location = a.lerp(b, u) + Vector((0, 0, 0.22 * math.sin(math.pi * u)))
        r.keyframe_insert("location", frame=f0 + k)
        for pv, _ in c["legs"]:
            pv.rotation_euler.x = 0.5 * math.sin(math.pi * u)
            pv.keyframe_insert("rotation_euler", index=0, frame=f0 + k)


def keyv(o, path, keys, index=-1):
    for f, v in _mono(keys):
        if index >= 0:
            getattr(o, path)[index] = v
            o.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(o, path, v)
            o.keyframe_insert(path, frame=f)


def head_turn(c, keys):
    keyv(c["head"], "rotation_euler", keys, 2)


def tail_up(c, f, up=0.9):
    keyv(c["tail"], "rotation_euler", [(1, 0.0), (f, 0.0), (f + 10, -up)], 0)


def show_between(o, f0, f1):
    for q in [o] + list(o.children_recursive):
        for f, h in ((1, True), (max(1, f0 - 1), True), (max(1, f0), False), (f1, False), (f1 + 1, True)):
            q.hide_render = h
            q.keyframe_insert("hide_render", frame=f)


def text3d(body, loc, size, m, rot=(math.pi / 2, 0, 0), parent=None, align="CENTER"):
    font = bpy.data.fonts.get("ArchivoBlack-Regular") or bpy.data.fonts.load(str(FONT))
    cu = bpy.data.curves.new("Txt", "FONT")
    cu.body, cu.font, cu.size, cu.extrude, cu.bevel_depth = body, font, size, size * 0.06, size * 0.01
    cu.align_x, cu.align_y = align, "CENTER"
    o = bpy.data.objects.new("Txt_" + body[:8], cu)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    o.parent = parent
    return o


def heart(name, loc, m, size=1.0):
    h = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(h)
    h.location = loc
    for x in (-1, 1):
        _ball(name + "L%d" % x, 0.022 * size, (x * 0.016 * size, 0, 0.008 * size), m, h)
    _cone(name + "P", 0.036 * size, 0.045 * size, (0, 0, -0.022 * size), (math.pi, 0, 0), m, h)
    return h


def purr_rings(at, f0, f1, every=12, m=None, rot=(math.pi / 2, 0, 0), big=1.0):
    MS = _ms()
    m = m or _mat("PurrRing", (1.0, 0.78, 0.40), 0.4, emit=3.0)
    for f in range(max(2, f0), f1, every):
        r = MS.torus("Ring%d" % f, 0.05 * big, 0.0035 * big, at, rot, m, None)
        keyv(r, "scale", [(f, (0.3,) * 3), (f + every * 2, (2.2,) * 3)])
        MS.linear(r)
        show_between(r, f, f + every * 2)


def jitter(c, f0, f1, a=0.0012):
    r = c["root"]
    p0 = r.location.copy()
    rnd = __import__("random").Random(3)
    for f in range(max(1, f0), f1, 2):
        r.location = p0 + Vector((0, 0, rnd.uniform(-a, a)))
        r.keyframe_insert("location", frame=f)


def props(rug=True):
    """Things in the room so it reads as a home: a window of light, a plant, a cushion, a ball of wool."""
    MS = _ms()
    MS.box("Window", (0.9, 0.02, 0.7), (-0.75, 1.18, 0.95), _mat("WinGlow", (1.0, 0.93, 0.78), 0.3, emit=2.2), None, 0.01)
    for x in (-0.75,):
        MS.box("WinBarV", (0.03, 0.03, 0.72), (x, 1.16, 0.95), _mat("WinFrame", (0.95, 0.94, 0.90), 0.5), None, 0.005)
    MS.box("WinBarH", (0.92, 0.03, 0.03), (-0.75, 1.16, 0.95), _mat("WinFrame", (0.95, 0.94, 0.90), 0.5), None, 0.005)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.22, location=(0.85, 0.85, 0.11), vertices=32)
    bpy.context.object.data.materials.append(_mat("Pot", (0.72, 0.34, 0.20), 0.6))
    for k in range(9):
        a = k * 2.4
        _ball("Leaf%d" % k, 0.07, (0.85 + 0.09 * math.cos(a), 0.85 + 0.09 * math.sin(a), 0.30 + 0.04 * (k % 3)),
              _mat("Leaf", (0.12, 0.42, 0.14), 0.5, sheen=0.4), None, (0.5, 1.0, 0.25))
    _ball("Cushion", 0.18, (-0.85, 0.55, 0.07), _mat("Cushion", (0.85, 0.55, 0.20), 0.9, sheen=0.8), None, (1.0, 0.8, 0.40))
    _ball("Wool", 0.05, (0.62, -0.10, 0.05), _mat("Wool", (0.80, 0.18, 0.30), 0.9, sheen=0.9), None)


def room(rug=True):
    cosy_room()
    if not rug:
        o = bpy.data.objects.get("Cylinder")
        if o:
            bpy.data.objects.remove(o)
    props()


def cam_cut(cam, tgt, segs):
    MS = _ms()
    MS.cuts(cam, tgt, [(f, MS.view(a[0], a[1], a[2], a[3]), MS.view(b[0], b[1], b[2], b[3]), st) for f, a, b, st in segs])


def headp(c, dz=0.0):
    return wpos(c["head"]) + Vector((0, 0, dz))


# ------------------------------------------------------------ film 1: the slow blink
def pet_blink_hook(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=0.0)
    wag(c, N, 0.25, 50)
    f = MS.cue("slowly", "", default=0.30)
    lid_keys(c, [(1, OPEN), (f, OPEN), (f + 10, HALF), (f + 22, 62), (f + 44, 64), (f + 56, OPEN)])
    h = headp(c)
    cam_cut(cam, tgt, [(1, (h, 0.62, 10, 0.03), (h, 0.42, 4, 0.02), 4.0)])


def pet_blink_eye(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=0.0)
    f0, f1, f2 = MS.cue("half", "", default=0.25), MS.cue("narrow", "", default=0.6), MS.cue("shut", "", default=0.8)
    keys = [(1, OPEN), (f0, OPEN)]
    for k in range(3):
        keys += [(f0 + 11 * k + 4, HALF), (f0 + 11 * k + 9, OPEN + 10)]
    keys += [(f1, OPEN + 10), (f1 + 8, 46), (f2, 50), (f2 + 6, SHUT), (f2 + 22, SHUT), (f2 + 32, OPEN)]
    lid_keys(c, keys)
    e = (wpos(c["eyes"][0]) + wpos(c["eyes"][1])) / 2
    cam_cut(cam, tgt, [(1, (e, 0.34, 0, 0.0), (e, 0.27, 0, 0.0), 3.2)])   # 27 Dec: 0.17->0.13 was a blur of nose


def pet_blink_owner(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=0.35)
    wag(c, N, 0.2, 60)
    f = MS.cue("narrowed", "", default=0.55)
    slow_blink(c, MS.cue("slow", "", default=0.2), hold=10, n_half=1)
    slow_blink(c, f, hold=22)
    h = headp(c)
    cam_cut(cam, tgt, [(1, (h + Vector((0.05, 0.05, -0.05)), 0.75, 40, 0.10), (h, 0.62, 34, 0.08), 5.0),
                       (f - 6, (h, 0.40, 22, 0.02), (h, 0.34, 20, 0.02), 4.0)])


def pet_blink_stranger(cam, tgt):
    MS = _ms()
    room()
    c = cat(loc=(0.05, 0.55, 0), turn=0.0)
    f = MS.cue("come", "", default=0.45)
    slow_blink(c, MS.cue("tried", "", default=0.15), hold=10, n_half=1)
    walk(c, f, f + 50, 0.55)
    tail_up(c, f)
    head_turn(c, [(1, 0.0)])
    p = Vector((0.05, 0.25, 0.22))
    cam_cut(cam, tgt, [(1, (p, 0.85, 0, 0.18), (p - Vector((0, 0.15, 0)), 0.70, 0, 0.16), 6.0)])


def pet_blink_smile(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=-0.25)
    wag(c, N, 0.3, 46)
    f = MS.cue("smile", "", default=0.6)
    slow_blink(c, MS.cue("friendly", "", default=0.15), hold=14, n_half=1)
    lid_keys(c, [(f, OPEN), (f + 8, 48), (N + 2, 50)])
    hp = headp(c)
    ht = heart("Heart", hp + Vector((0.12, 0.0, 0.07)), _mat("HeartM", (0.95, 0.25, 0.35), 0.3, coat=0.6, emit=0.6), 0.8)
    MS.pop_in(ht, f, 10)
    keyv(ht, "location", [(f, ht.location.copy()), (N + 2, ht.location + Vector((0, 0, 0.06)))])
    cam_cut(cam, tgt, [(1, (hp, 0.62, 30, 0.04), (hp, 0.50, -10, 0.03), 4.5)])


def pet_blink_try(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=0.0)
    wag(c, N, 0.22, 54)
    fr, fc, fb, fn = (MS.cue("Relax", "", default=0.1), MS.cue("close", "", default=0.3),
                      MS.cue("Slow", "", default=0.55), MS.cue("closer", "", default=0.85))
    lid_keys(c, [(1, OPEN), (fr, OPEN), (fr + 10, HALF), (fc, HALF), (fc + 8, SHUT), (fc + 40, SHUT), (fc + 52, OPEN)])
    slow_blink(c, max(fb, fc + 56), hold=14, n_half=1)
    walk(c, fn - 6, fn + 30, 0.18)
    h = headp(c)
    cam_cut(cam, tgt, [(1, (h, 0.50, -6, 0.02), (h, 0.40, 0, 0.02), 4.0)])


def laptop(loc, rot_z=0.0):
    MS = _ms()
    lp = bpy.data.objects.new("Laptop", None)
    bpy.context.scene.collection.objects.link(lp)
    lp.location, lp.rotation_euler.z = loc, rot_z
    alu = _mat("Alu", (0.62, 0.64, 0.68), 0.3, coat=0.3)
    MS.box("LpBase", (0.46, 0.32, 0.016), (0, 0, 0.008), alu, lp, 0.004)
    MS.box("LpKeys", (0.40, 0.17, 0.004), (0, -0.02, 0.017), _mat("Keys", (0.08, 0.08, 0.09), 0.5), lp, 0.001)
    sc = bpy.data.objects.new("LpHinge", None)
    bpy.context.scene.collection.objects.link(sc)
    sc.parent, sc.location, sc.rotation_euler = lp, (0, 0.16, 0.016), (-0.28, 0, 0)
    MS.box("LpLid", (0.46, 0.012, 0.32), (0, 0.006, 0.16), alu, sc, 0.004)
    MS.box("LpScreen", (0.42, 0.002, 0.28), (0, -0.001, 0.16), _mat("Screen", (0.85, 0.92, 1.0), 0.3, emit=1.6), sc, 0)
    return lp, sc


def pet_blink_joke(cam, tgt):
    MS = _ms()
    room()
    lp, sc = laptop((0, 0.0, 0.0))
    c = cat(loc=(0.04, -0.07, -0.075), turn=-math.pi / 2)
    head_turn(c, [(1, 1.25)])
    wag(c, N, 0.35, 36)
    lid_keys(c, [(1, 18), (N, 22)])
    ink = _mat("Ink", (0.08, 0.10, 0.20), 0.5)
    text3d("MY HOMEWORK", (0, -0.004, 0.265), 0.034, ink, (math.pi / 2, 0, 0), sc)
    fl, fh = MS.cue("laptop", "", default=0.45), MS.cue("homework", "", default=0.8)
    for k, t in enumerate(("asdfghjkl;;;;", "jjjjjjjjjjjjj", "mmmmmmmmmm;;", "ppppppppppp")):
        o = text3d(t, (0, -0.004, 0.225 - 0.03 * k), 0.024, ink, (math.pi / 2, 0, 0), sc)
        MS.pop_in(o, fl + 6 * k, 4)
    red = _mat("Red", (0.9, 0.08, 0.06), 0.4, emit=0.8)
    d = text3d("DELETED", (0, -0.008, 0.19), 0.07, red, (math.pi / 2, 0, 0), sc)
    MS.pop_in(d, fh, 8)
    p = Vector((0, 0.02, 0.27))   # 27 Dec: aim higher so the screen sits below the headline
    cam_cut(cam, tgt, [(1, (p, 0.72, 10, 0.40), (p, 0.62, 4, 0.36), 5.0)])


# ------------------------------------------------------------ film 2: the sandpaper tongue
def pet_tongue_hook(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=0.0)
    lick(c, list(range(int(N * 0.10), N, 18)))
    lid_keys(c, [(1, OPEN), (N, -40)])
    h = headp(c, -0.02)
    cam_cut(cam, tgt, [(1, (h, 0.42, 6, 0.0), (h, 0.30, 0, -0.02), 3.6)])


def _inside(bg=(0.40, 0.08, 0.10), e=0.5):
    MS = _ms()
    SC.render.film_transparent = False
    MS.ambient(bg, e)
    MS.light("InKey", (-1.2, -1.6, 1.8), (0, 0, 0), 260, 1.6, (1.0, 0.90, 0.82))
    MS.light("InRim", (1.2, 1.4, 1.2), (0, 0, 0), 160, 1.2, (1.0, 0.65, 0.55))


def _surface(name, size, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name, o.scale = name, (size[0], size[1], 1)
    sub = o.modifiers.new("s", "SUBSURF")
    sub.levels = sub.render_levels = 4
    sub.subdivision_type = "SIMPLE"
    tx = bpy.data.textures.new(name + "N", "CLOUDS")
    tx.noise_scale = 0.08
    dsp = o.modifiers.new("d", "DISPLACE")
    dsp.texture, dsp.strength = tx, 0.02
    o.data.materials.append(m)
    return o


def papilla(name, loc, h, m, parent=None, tilt=-1.05):
    """A hook: a slim cone leaning back towards the throat (+y)."""
    o = _cone(name, h * 0.20, h, loc, (tilt, 0, 0), m, parent)
    return o


def pet_tongue_hooks(cam, tgt):
    MS = _ms()
    _inside()
    tongue = _mat("TongueSurf", (0.85, 0.36, 0.42), 0.45, coat=0.4)
    _surface("Tongue", (3.0, 4.0), tongue)
    ker = _mat("Keratin", (0.96, 0.90, 0.84), 0.35, coat=0.5)
    first = papilla("P0", (0, 0, 0.04), 0.15, ker)
    rnd = __import__("random").Random(5)
    for i in range(-7, 8):
        for j in range(-9, 14):
            if i == 0 and j == 0:
                continue
            o = first.copy()
            o.location = (i * 0.11 + rnd.uniform(-0.02, 0.02) + (0.055 if j % 2 else 0), j * 0.11 + rnd.uniform(-0.02, 0.02), 0.04)
            o.rotation_euler.z = rnd.uniform(-0.12, 0.12)
            SC.collection.objects.link(o)
    cam_cut(cam, tgt, [(1, (Vector((0, -0.6, 0.08)), 0.55, -35, 0.30), (Vector((0, 0.1, 0.08)), 0.45, -55, 0.25), 5.0)])


def _glass(name, rgb, trans=0.6, rough=0.25, emit=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = _mat(name, rgb, rough, coat=0.4, emit=emit)
    m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = trans
    return m


def pet_tongue_scoop(cam, tgt):
    """One hook, see-through: the hollow at its tip fills with saliva on its own (Noel and Hu 2018)."""
    MS = _ms()
    _inside((0.30, 0.06, 0.10), 0.45)
    _surface("Tongue", (3.0, 3.0), _mat("TongueSurf", (0.85, 0.36, 0.42), 0.45, coat=0.4))
    piv = bpy.data.objects.new("Pap", None)
    SC.collection.objects.link(piv)
    piv.rotation_euler.x = -0.45
    _cone("BigPap", 0.15, 0.60, (0, 0, 0.28), (0, 0, 0), _glass("KeratinClear", (0.98, 0.95, 0.92), 0.85, 0.12), piv)
    _cone("Hollow", 0.036, 0.14, (0, 0, 0.45), (0, 0, 0), _glass("HollowAir", (0.55, 0.45, 0.40), 0.5, 0.2), piv)
    sal = _mat("SalivaSolid", (0.02, 0.22, 1.0), 0.2, coat=0.6, emit=3.0)
    fs = MS.cue("soaks", "", default=0.65)
    fill = bpy.data.objects.new("FillP", None)
    SC.collection.objects.link(fill)
    fill.parent, fill.location = piv, (0, 0, 0.38)
    _cone("Fill", 0.034, 0.14, (0, 0, 0.07), (0, 0, 0), sal, fill)
    keyv(fill, "scale", [(1, (1, 1, 0.001)), (fs, (1, 1, 0.001)), (fs + 30, (1, 1, 1.0))])
    pool = _ball("Pool", 0.20, (0.0, -0.30, 0.0), sal, None, (1.0, 1.0, 0.08))
    for k in range(8):
        st = Vector((0.03 * math.sin(k * 1.7), -0.22, 0.03))
        b = _ball("Rise%d" % k, 0.012, st, sal, None)
        f = fs - 6 + 4 * k
        keyv(b, "location", [(1, st), (f, st), (f + 14, wpos(fill) + Vector((0, 0, 0.02)))])
        show_between(b, f, f + 14)
    c_ = wpos(piv) + Vector((0, 0.10, 0.30))
    tip = wpos(fill) + Vector((0, 0.03, 0.06))
    cam_cut(cam, tgt, [(1, (c_, 0.85, -70, 0.10), (c_, 0.75, -80, 0.10), 4.0),
                       (fs - 8, (tip, 0.30, -80, 0.10), (tip, 0.26, -88, 0.08), 4.0)])


def pet_tongue_fur(cam, tgt):
    MS = _ms()
    _inside((0.25, 0.10, 0.06), 0.5)
    skin = _mat("Skin", (0.86, 0.62, 0.52), 0.6)
    _surface("SkinS", (3.0, 1.6), skin)
    furm = _mat("FurStrand", (0.85, 0.42, 0.10), 0.6, sheen=0.6)
    rnd = __import__("random").Random(8)
    base = None
    for k in range(420):
        x, y = rnd.uniform(-1.2, 1.2), rnd.uniform(-0.5, 0.6)
        if base is None:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.36, location=(x, y, 0.18), vertices=8)
            base = bpy.context.object
            base.data.materials.append(furm)
            o = base
        else:
            o = base.copy()
            SC.collection.objects.link(o)
            o.location = (x, y, 0.18)
        o.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(0.2, 0.5), 0)
    slab = bpy.data.objects.new("Slab", None)
    SC.collection.objects.link(slab)
    MS.box("TongueSlab", (0.55, 0.7, 0.08), (0, 0, 0.44), _mat("TongueSurf", (0.85, 0.36, 0.42), 0.45, coat=0.4), slab, 0.03)
    ker = _mat("Keratin", (0.96, 0.90, 0.84), 0.35, coat=0.5)
    for i in range(5):
        for j in range(6):
            _cone("SH%d%d" % (i, j), 0.03, 0.30, (-0.22 + 0.11 * i, -0.28 + 0.11 * j, 0.26), (math.pi - 0.5, 0, 0), ker, slab)
    keyv(slab, "location", [(1, Vector((-1.5, 0, 0))), (N, Vector((1.4, 0, 0)))])
    MS.linear(slab)
    sal = _glass("Saliva", (0.35, 0.65, 1.0), 0.7, 0.05, emit=0.5)
    for k in range(24):
        x = -1.2 + 0.1 * k
        f = int(1 + (x + 1.5) / 2.9 * (N - 1)) + 4
        d = _ball("Dep%d" % k, 0.035, (x, rnd.uniform(-0.2, 0.2), 0.012), sal, None, (1.3, 1.3, 0.35))
        MS.pop_in(d, f, 8)
    cam_cut(cam, tgt, [(1, (Vector((-0.3, 0, 0.22)), 0.95, 0, 0.05), (Vector((0.3, 0, 0.22)), 0.85, 0, 0.05), 4.5)])


def thermal(c, cool_at=None):
    m = bpy.data.materials.new("Thermal")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    els = rp.color_ramp.elements
    els[0].position, els[0].color = 0.35, (0.55, 0.05, 0.25, 1)
    els[1].position, els[1].color = 0.70, (1.0, 0.85, 0.15, 1)
    mid = els.new(0.52)
    mid.color = (1.0, 0.25, 0.02, 1)
    nt.links.new(ns.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(rp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.4
    keep = ("Sclera", "Iris", "Pupil", "Glint")
    for o in c["root"].children_recursive:
        if o.type == "MESH" and not any(k in o.name for k in keep):
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m
    return m


def pet_tongue_cool(cam, tgt):
    MS = _ms()
    SC.render.film_transparent = False
    MS.ambient((0.02, 0.03, 0.12), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=8)
    bpy.context.object.data.materials.append(_mat("ThermFloor", (0.05, 0.06, 0.30), 0.8, emit=0.5))
    c = cat(turn=-0.6, hair=False)
    thermal(c)
    fd = MS.cue("dries", "", default=0.3)
    head_turn(c, [(1, 0.0), (8, 0.0), (20, 1.1)])
    lick(c, list(range(22, max(23, fd + 20), 14)), nod=0.25)
    tm = bpy.data.materials["Thermal"]                               # the whole coat cools: yellow-hot -> magenta-warm
    rp = [n for n in tm.node_tree.nodes if n.type == "VALTORGB"][0]
    for el, hot, cold in ((rp.color_ramp.elements[1], (1.0, 0.25, 0.02, 1), (0.55, 0.08, 0.45, 1)),
                          (rp.color_ramp.elements[2], (1.0, 0.85, 0.15, 1), (0.85, 0.30, 0.55, 1))):
        for f, col in ((1, hot), (fd, hot), (fd + 70, cold)):
            el.color = col
            el.keyframe_insert("color", frame=f)
    patch = c["body"]
    steam = _glass("Steam", (0.9, 0.95, 1.0), 0.8, 0.2, emit=0.8)
    rnd = __import__("random").Random(2)
    for k in range(10):
        st = wpos(c["root"]) + Vector((0.07 + rnd.uniform(0.0, 0.04), rnd.uniform(-0.06, 0.10), 0.24))
        b = _ball("Wisp%d" % k, 0.014, st, steam, None)
        f = fd + 6 + 5 * k
        keyv(b, "location", [(1, st), (f, st), (f + 30, st + Vector((0.03, 0, 0.25)))])
        show_between(b, f, f + 30)
    p = (headp(c) + wpos(c["body"])) / 2
    cam_cut(cam, tgt, [(1, (p, 0.70, 25, 0.10), (p, 0.62, 12, 0.08), 6.0)])


def pet_tongue_lion(cam, tgt):
    MS = _ms()
    room()
    lion = cat("Leo", (0.30, 0.45, 0), -0.35, True, {"name": "LionCoat", "a": (0.78, 0.55, 0.26), "b": (0.70, 0.48, 0.22),
                                                    "white": (0.92, 0.82, 0.62)}, (0.85, 0.55, 0.10), 2.4)
    mane = _meta_mesh("Mane", [((0, 0.03, -0.015), 0.085, (1.65, 0.6, 1.6))], _mat("Mane", (0.22, 0.09, 0.02), 0.85, sheen=0.5), lion["head"])
    fur(mane, bpy.data.materials["Mane"], 6000, 0.03)
    for k in range(4):
        lion["tail"].children[0].data.materials[0] = bpy.data.materials["LionCoatHead"]
    mi = cat(loc=(-0.28, -0.15, 0), turn=0.45)
    lick(mi, list(range(10, N, 18)))
    lick(lion, list(range(18, N, 26)))
    p = Vector((0.02, 0.15, 0.40))
    cam_cut(cam, tgt, [(1, (p, 1.45, -6, 0.06), (p, 1.30, 0, 0.06), 6.0)])


def brush(loc):
    MS = _ms()
    b = bpy.data.objects.new("Brush", None)
    SC.collection.objects.link(b)
    b.location = loc
    MS.box("BrHandle", (0.04, 0.22, 0.02), (0, 0.17, 0.03), _mat("BrPlastic", (0.15, 0.55, 0.75), 0.3, coat=0.5), b, 0.008)
    MS.box("BrHead", (0.10, 0.10, 0.02), (0, 0, 0.03), _mat("BrPlastic", (0.15, 0.55, 0.75), 0.3, coat=0.5), b, 0.008)
    ker = _mat("BrHook", (0.95, 0.90, 0.80), 0.4)
    for i in range(4):
        for j in range(4):
            _cone("BrH%d%d" % (i, j), 0.006, 0.03, (-0.036 + 0.024 * i, -0.036 + 0.024 * j, 0.008), (math.pi - 0.6, 0, 0), ker, b)
    return b


def pet_tongue_joke(cam, tgt):
    MS = _ms()
    room()
    t = 1.15
    c = cat(turn=t)
    wag(c, N, 0.3, 44)
    rot = lambda v: Vector((v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t), v[2]))
    b = brush((0, 0, 0))
    b.rotation_euler.z = t
    b.scale = (1.4,) * 3
    keys = []
    for k, f in enumerate(range(1, N + 2, 20)):
        keys.append((f, rot((0.0, 0.06 + (0.06 if k % 2 else -0.06), 0.228))))
    keyv(b, "location", keys)
    MS.smooth(b)
    fi = MS.cue("impressed", "", default=0.85)
    lid_keys(c, [(1, 22), (fi - 6, 22), (fi, HALF)])
    head_turn(c, [(1, 0.0), (fi - 8, 0.0), (fi + 4, -1.0)])
    q = rot((0, -0.05, 0.22))   # 27 Dec: face was cut off the right edge; aim nearer the head, step back
    cam_cut(cam, tgt, [(1, (q, 0.95, -22, 0.33), (q, 0.85, -16, 0.30), 5.0)])


# ------------------------------------------------------------ film 3: the box
def cbox(name, size, loc, rot_z=0.0, flaps=True):
    MS = _ms()
    w, d, h = size
    o = bpy.data.objects.new(name, None)
    SC.collection.objects.link(o)
    o.location, o.rotation_euler.z = loc, rot_z
    card = _mat("Card", (0.62, 0.42, 0.22), 0.8)
    t = 0.008
    MS.box(name + "F", (w, t, h), (0, -d / 2, h / 2), card, o, 0.002)
    MS.box(name + "B", (w, t, h), (0, d / 2, h / 2), card, o, 0.002)
    MS.box(name + "L", (t, d, h), (-w / 2, 0, h / 2), card, o, 0.002)
    MS.box(name + "R", (t, d, h), (w / 2, 0, h / 2), card, o, 0.002)
    MS.box(name + "Bt", (w, d, t), (0, 0, t / 2), card, o, 0.002)
    for k, (x, y, rot) in enumerate(((0, -d / 2, (-0.5, 0, 0)), (0, d / 2, (0.5, 0, 0))) if flaps else ()):
        MS.box(name + "Flap%d" % k, (w, t, h * 0.45), (x, y + (-1 if k == 0 else 1) * h * 0.1, h + h * 0.2), card, o, 0.002, rot)
    return o


def toy_mouse(loc):
    m = bpy.data.objects.new("ToyMouse", None)
    SC.collection.objects.link(m)
    m.location = loc
    g = _mat("MouseGrey", (0.55, 0.55, 0.60), 0.7, sheen=0.6)
    _ball("MBody", 0.04, (0, 0, 0.03), g, m, (0.8, 1.3, 0.7))
    for s in (-1, 1):
        _ball("MEar%d" % s, 0.016, (s * 0.02, -0.035, 0.06), _mat("CatPink", (0.95, 0.52, 0.55), 0.45), m, (1, 0.4, 1))
    _tube("MTail", [(0, 0.05, 0.02), (0.02, 0.09, 0.01), (-0.01, 0.13, 0.008)], 0.003, _mat("CatPink", (0.95, 0.52, 0.55), 0.45), m)
    _ball("MBow", 0.015, (0, 0.0, 0.065), _mat("Bow", (0.9, 0.1, 0.2), 0.3, coat=0.6), m)
    return m


def pet_box_hook(cam, tgt):
    MS = _ms()
    room()
    toy_mouse((-0.22, -0.20, 0))
    _ball("ToyBall", 0.045, (-0.32, -0.05, 0.045), _mat("ToyBallM", (0.15, 0.45, 0.95), 0.3, coat=0.6), None)
    cbox("Box", (0.26, 0.40, 0.15), (0.24, 0.0, 0.0))
    c = cat(loc=(-0.05, 0.05, 0), turn=-0.2)
    wag(c, N, 0.3, 40)
    ft, fb = MS.cue("toy", "", default=0.15), MS.cue("box", "", default=0.4)
    head_turn(c, [(1, 0.0), (ft, 0.4), (ft + 14, 0.4), (ft + 22, -0.6)])
    hop(c, fb, 16, (0.24, 0.02, -0.03))
    keyv(c["root"], "rotation_euler", [(fb, (0, 0, -0.2)), (fb + 16, (0, 0, 0.0))])
    lid_keys(c, [(1, OPEN), (fb + 24, OPEN), (fb + 34, 15)])
    p = Vector((0.04, -0.02, 0.17))
    cam_cut(cam, tgt, [(1, (Vector((0.0, 0.0, 0.17)), 0.98, 2, 0.14), (Vector((0.22, 0.0, 0.20)), 0.66, 0, 0.10), 5.0)])


PALETTES = [{"name": "TabA"}, {"name": "Grey", "a": (0.42, 0.42, 0.45), "b": (0.22, 0.22, 0.25)},
            {"name": "Black", "a": (0.05, 0.05, 0.06), "b": (0.02, 0.02, 0.02), "white": (0.05, 0.05, 0.06)},
            {"name": "Cream", "a": (0.88, 0.80, 0.65), "b": (0.75, 0.62, 0.45)},
            {"name": "Brown", "a": (0.40, 0.25, 0.14), "b": (0.20, 0.12, 0.06)}]


def pet_box_shelter(cam, tgt):
    MS = _ms()
    room(rug=False)
    fl = _mat("PenFloor", (0.80, 0.80, 0.76), 0.6)
    wall = _mat("PenWall", (0.30, 0.55, 0.62), 0.5)
    ften = MS.cue("Ten", "", default=0.55)
    k = 0
    for grp, x0 in ((0, -0.55), (1, 0.30)):
        for n in range(10 if grp == 0 else 9):
            col, row = n % 2, n // 2
            x, y = x0 + col * 0.36, 0.9 - row * 0.50
            MS.box("Pen%d" % k, (0.34, 0.48, 0.01), (x, y, 0.005), fl, None, 0.003)
            MS.box("PenW%d" % k, (0.34, 0.01, 0.08), (x, y - 0.245, 0.04), wall, None, 0.002)
            cat("C%d" % k, (x - 0.04, y + 0.05, 0), 0.3 * math.sin(k), False, PALETTES[k % 5], size=0.55)
            if grp == 0:
                bx = cbox("PBox%d" % k, (0.12, 0.17, 0.08), (x + 0.09, y - 0.10, 0), flaps=False)
                MS.pop_in(bx, ften + 2 * n, 8)
            k += 1
    white = _mat("SignW", (0.10, 0.12, 0.16), 0.5)
    text3d("BOX", (-0.37, -1.42, 0.01), 0.13, white, (0, 0, 0))
    text3d("NO BOX", (0.48, -1.42, 0.01), 0.11, white, (0, 0, 0))
    p = Vector((-0.05, 0.10, 0.0))
    cam_cut(cam, tgt, [(1, (p, 2.20, 0, 1.3), (p, 2.00, 0, 1.3), 8.0)])


def _curve(name, pts, rad, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", rad, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    o = bpy.data.objects.new(name, cu)
    SC.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def pet_box_stress(cam, tgt):
    MS = _ms()
    room(rug=False)
    MS.box("Board", (0.74, 0.03, 0.95), (0, 0.30, 0.58), _mat("BoardW", (0.97, 0.96, 0.93), 0.6), None, 0.01)
    ax = _mat("Axis", (0.15, 0.15, 0.18), 0.5)
    _curve("AxX", [(-0.28, 0.28, 0.22), (0.31, 0.28, 0.22)], 0.004, ax)
    _curve("AxZ", [(-0.28, 0.28, 0.22), (-0.28, 0.28, 0.92)], 0.004, ax)
    X = lambda d: -0.28 + (d - 1) / 13 * 0.57
    Z = lambda v: 0.22 + (v - 0.30) / 0.55 * 0.66
    box_v = [0.78, 0.62, 0.40, 0.37] + [0.36] * 10
    no_v = [0.80, 0.77, 0.74, 0.70, 0.67, 0.63, 0.59, 0.55, 0.51, 0.47, 0.43, 0.40, 0.38, 0.36]
    g, o_ = _mat("BoxLine", (0.05, 0.55, 0.22), 0.4, emit=0.5), _mat("NoLine", (0.92, 0.38, 0.04), 0.4, emit=0.5)
    lb = _curve("BoxC", [(X(d), 0.27, Z(v)) for d, v in zip(range(1, 15), box_v)], 0.009, g)
    ln = _curve("NoC", [(X(d), 0.27, Z(v)) for d, v in zip(range(1, 15), no_v)], 0.009, o_)
    for c_, f0, f1 in ((lb, 4, int(N * 0.55)), (ln, 4, int(N * 0.92))):
        c_.data.bevel_factor_end = 0.0
        c_.data.keyframe_insert("bevel_factor_end", frame=f0)
        c_.data.bevel_factor_end = 1.0
        c_.data.keyframe_insert("bevel_factor_end", frame=f1)
    text3d("BOX", (X(4) + 0.02, 0.26, Z(0.36) - 0.06), 0.045, g, (math.pi / 2, 0, 0))
    text3d("NO BOX", (X(8) + 0.06, 0.26, Z(0.62)), 0.045, o_, (math.pi / 2, 0, 0))
    for d in (3, 14):
        text3d("DAY %d" % d, (X(d), 0.26, 0.17), 0.03, ax, (math.pi / 2, 0, 0))
    text3d("STRESS", (-0.20, 0.26, 0.97), 0.03, ax, (math.pi / 2, 0, 0))
    p = Vector((0, 0.28, 0.62))
    cam_cut(cam, tgt, [(1, (p, 1.30, 0, 0.0), (p, 1.20, 0, 0.0), 8.0)])


def pet_box_hide(cam, tgt):
    MS = _ms()
    room()
    cbox("Box", (0.26, 0.40, 0.18), (0, 0.0, 0.0), flaps=False)
    c = cat(loc=(0, 0.02, -0.035), turn=0.0)
    head_turn(c, [(1, 0.0), (int(N * 0.2), 0.5), (int(N * 0.45), 0.5), (int(N * 0.65), -0.5), (int(N * 0.85), -0.5), (N, 0.0)])
    blink_cat(c, [int(N * 0.5), int(N * 0.9)])
    h = headp(c)
    cam_cut(cam, tgt, [(1, (h + Vector((0, 0, -0.03)), 0.55, -8, 0.0), (h, 0.45, 4, 0.0), 4.0)])


def pac(name, center, corner, r, m, outward=False):
    """A paper circle with a quarter cut out, the cut facing the square's centre (or away: the jumbled control)."""
    import bmesh
    cx, cy = corner
    a0 = math.atan2(center[1] - cy, center[0] - cx) + (math.pi if outward else 0)
    bm = bmesh.new()
    vs = [bm.verts.new((0, 0, 0))]
    for k in range(49):
        a = a0 + math.pi / 4 + k * (1.5 * math.pi / 48)
        vs.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
    for k in range(1, 49):
        bm.faces.new((vs[0], vs[k], vs[k + 1]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.location = (cx, cy, 0.003)
    o.data.materials.append(m)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
    return o


def kanizsa(cx, cy, side, m, outward=False, f0=None, step=6):
    out = []
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        o = pac("Pac%d_%d" % (int(cx * 100), k), (cx, cy), (cx + sx * side / 2, cy + sy * side / 2), side * 0.22, m, outward)
        if f0 is not None:
            _ms().pop_in(o, f0 + step * k, 6)
        out.append(o)
    return out


def paper(loc, size):
    _ms().box("Paper%d" % int(loc[0] * 100), (size[0], size[1], 0.002), (loc[0], loc[1], 0.001),
              _mat("PaperW", (0.95, 0.95, 0.93), 0.7), None, 0)


def pet_box_fake(cam, tgt):
    MS = _ms()
    room(rug=False)
    ink = _mat("PaperInk", (0.01, 0.01, 0.012), 0.8)
    paper((0, -0.05), (0.80, 0.80))
    ff = MS.cue("four", "", default=0.4)
    kanizsa(0, -0.05, 0.42, ink, False, ff, 7)
    p = Vector((0, -0.05, 0.0))
    cam_cut(cam, tgt, [(1, (p, 0.95, 0, 1.4), (p, 0.82, 6, 1.25), 8.0)])


def pet_box_sits(cam, tgt):
    MS = _ms()
    room(rug=False)
    ink = _mat("PaperInk", (0.01, 0.01, 0.012), 0.8)
    paper((0, 0.10), (1.05, 1.05))
    rx, ry, sd = -0.27, 0.35, 0.30
    for k, (x, y, w, d) in enumerate(((rx, ry - sd / 2, sd, 0.022), (rx, ry + sd / 2, sd, 0.022), (rx - sd / 2, ry, 0.022, sd), (rx + sd / 2, ry, 0.022, sd))):
        MS.box("Sq%d" % k, (w, d, 0.003), (x, y, 0.004), ink, None, 0)
    kanizsa(0.27, 0.35, sd, ink, outward=True)
    kanizsa(0.0, -0.17, 0.34, ink)
    c = cat(loc=(0.0, 0.85, 0), turn=0.0)
    fw = MS.cue("sat", "", default=0.05)
    walk(c, fw, fw + 60, 1.0)
    keyv(c["root"], "location", [(fw + 62, Vector((0, -0.15, 0))), (fw + 74, Vector((0, -0.15, -0.06)))])
    fr = MS.cue("real", "", default=0.4)
    fj = MS.cue("jumbled", "", default=0.6)
    gm = _mat("NumG", (0.05, 0.55, 0.22), 0.4, emit=0.6)
    om = _mat("NumO", (0.92, 0.38, 0.04), 0.4, emit=0.6)
    for x, y, t, m_, f in ((rx, ry - 0.26, "8", gm, fr), (0.20, -0.17, "7", gm, fr + 6), (0.27, ry - 0.26, "1", om, fj)):
        o = text3d(t, (x if t != "7" else 0.0, y if t != "7" else -0.45, 0.01), 0.17, m_, (0, 0, 0))
        MS.pop_in(o, f, 8)
    lid_keys(c, [(1, OPEN), (fw + 78, OPEN), (fw + 90, 18)])
    p = Vector((0.0, 0.05, 0.05))
    cam_cut(cam, tgt, [(1, (p, 1.75, 0, 1.0), (p, 1.60, 3, 0.95), 7.0)])


def pet_box_joke(cam, tgt):
    MS = _ms()
    room()
    plush = _mat("Plush", (0.50, 0.25, 0.70), 0.9, sheen=1.0)
    MS.torus("Bed", 0.17, 0.07, (-0.30, 0.05, 0.07), (0, 0, 0), plush, None)
    _ball("BedPad", 0.17, (-0.30, 0.05, 0.03), plush, None, (1, 1, 0.2))
    MS.box("Tag", (0.11, 0.004, 0.06), (-0.12, -0.15, 0.16), _mat("TagW", (0.97, 0.96, 0.92), 0.5), None, 0.004, (0, 0, 0.3))
    text3d("PRICEY", (-0.12, -0.155, 0.16), 0.022, _mat("Red", (0.9, 0.08, 0.06), 0.4, emit=0.8), (math.pi / 2, 0, 0.3))
    cbox("Box", (0.26, 0.40, 0.15), (0.22, 0.05, 0.0))
    c = cat(loc=(0.22, 0.07, -0.03), turn=0.15)
    wag(c, N, 0.3, 40)
    fd, fsq = MS.cue("draw", "", default=0.75), MS.cue("square", "", default=0.9)
    chalk = _mat("Chalk", (1.0, 1.0, 1.0), 0.9, emit=1.0)
    sq = bpy.data.objects.new("ChalkSq", None)                      # 27 Dec: the what-if ending - the square keeps shrinking
    SC.collection.objects.link(sq)
    sq.location = (0.10, -0.22, 0.013)
    for k, (x, y, w, d) in enumerate(((0, -0.20, 0.42, 0.035), (0, 0.20, 0.42, 0.035), (-0.20, 0, 0.035, 0.42), (0.20, 0, 0.035, 0.42))):
        s_ = MS.box("Chalk%d" % k, (w, d, 0.003), (x, y, 0), chalk, sq, 0)
        MS.pop_in(s_, fd + 3 * k, 5)
    hop(c, max(fsq, fd + 14), 14, (0.10, -0.22, -0.05))
    lid_keys(c, [(1, 15), (N, 15)])
    s1, s2, fm = MS.cue("smaller", "", default=0.72), MS.cue("smaller", "", nth=2, default=0.8), MS.cue("matchbox", "", default=0.92)
    keyv(sq, "scale", [(1, (1, 1, 1)), (s1, (1, 1, 1)), (s1 + 8, (0.62, 0.62, 1)), (s2, (0.62, 0.62, 1)), (s2 + 8, (0.36, 0.36, 1)),
                       (fm - 4, (0.36, 0.36, 1)), (fm + 4, (0.22, 0.22, 1))])
    r = c["root"]
    base = tuple(r.scale)
    keyv(r, "scale", [(1, base), (s1, base), (s1 + 8, tuple(q * 0.62 for q in base)), (s2, tuple(q * 0.62 for q in base)),
                      (s2 + 8, tuple(q * 0.36 for q in base)), (fm - 4, tuple(q * 0.36 for q in base)), (fm + 4, tuple(q * 0.22 for q in base))])
    z0 = -0.05                                                       # keep the shrinking cat standing on the floor
    keyv(r, "location", [(s1, (0.10, -0.22, z0)), (s1 + 8, (0.10, -0.22, z0 * 0.62)), (s2 + 8, (0.10, -0.22, z0 * 0.36)),
                         (fm - 4, (0.10, -0.24, z0 * 0.36)), (fm + 4, (0.10, -0.24, 0.004))])
    mb = bpy.data.objects.new("Matchbox", None)
    SC.collection.objects.link(mb)
    mb.location = (0.10, -0.22, 0.0)
    red = _mat("MbRed", (0.85, 0.12, 0.08), 0.5)
    tray = _mat("MbTrayM", (0.90, 0.80, 0.60), 0.7)               # an open tray, so the tiny cat shows
    MS.box("MbFloor", (0.13, 0.20, 0.004), (0, 0.02, 0.002), tray, mb, 0.001)
    for k, (x, y, w, d) in enumerate(((0, -0.08, 0.13, 0.004), (-0.063, 0.02, 0.004, 0.20), (0.063, 0.02, 0.004, 0.20))):
        MS.box("MbWall%d" % k, (w, d, 0.03), (x, y, 0.015), tray, mb, 0.001)
    MS.box("MbSleeve", (0.136, 0.12, 0.04), (0, 0.13, 0.02), red, mb, 0.002)
    text3d("MATCHES", (0, 0.069, 0.022), 0.016, _mat("MbInk", (1.0, 0.95, 0.70), 0.4, emit=0.6), (math.pi / 2, 0, 0), mb)
    MS.pop_in(mb, fm, 8)
    p = Vector((-0.02, -0.10, 0.10))
    q = Vector((0.10, -0.20, 0.04))
    cam_cut(cam, tgt, [(1, (p, 1.40, 4, 0.55), (p, 1.28, 0, 0.52), 6.0),
                       (s1 - 2, (q, 0.95, 6, 0.55), (q, 0.42, 2, 0.62), 6.0)])


# ------------------------------------------------------------ film 4: the purr
def loaf(c, z=-0.10):
    c["root"].location.z = z


def pet_purr_hook(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=0.3)
    loaf(c)
    lid_keys(c, [(1, 18), (N, 22)])
    wag(c, N, 0.12, 80)
    jitter(c, 1, N + 2)
    purr_rings(wpos(c["body"]) + Vector((-0.02, -0.18, 0.0)), 6, N)
    h = headp(c)
    cam_cut(cam, tgt, [(1, (h + Vector((0.05, 0.08, -0.06)), 0.70, 20, 0.06), (h, 0.50, 10, 0.04), 4.5)])


def piano(loc, n=8):
    MS = _ms()
    p = bpy.data.objects.new("Piano", None)
    SC.collection.objects.link(p)
    p.location = loc
    MS.box("PianoBody", (0.06 * n + 0.04, 0.26, 0.10), (0, 0.06, 0.05), _mat("PianoBlack", (0.03, 0.03, 0.035), 0.2, coat=1.0), p, 0.01)
    keys = []
    for k in range(n):
        piv = bpy.data.objects.new("KeyP%d" % k, None)
        SC.collection.objects.link(piv)
        piv.parent, piv.location = p, ((k - (n - 1) / 2) * 0.06, 0.10, 0.10)
        MS.box("KeyW%d" % k, (0.056, 0.20, 0.02), (0, -0.10, 0.01), _mat("Ivory", (0.97, 0.96, 0.92), 0.3), piv, 0.004)
        keys.append(piv)
        if k % 7 not in (2, 6) and k < n - 1:
            MS.box("KeyB%d" % k, (0.032, 0.12, 0.022), ((k - (n - 1) / 2) * 0.06 + 0.03, 0.04, 0.125), _mat("PianoBlack", (0.03, 0.03, 0.035), 0.2, coat=1.0), p, 0.004)
    return p, keys


def pet_purr_low(cam, tgt):
    MS = _ms()
    room()
    c = cat(loc=(-0.06, -0.08, 0), turn=-0.25)
    loaf(c)
    lid_keys(c, [(1, 18), (N, 22)])
    jitter(c, 1, N + 2)
    purr_rings(wpos(c["body"]) + Vector((0.05, -0.16, 0.0)), 4, N)
    pn, keys = piano((0.14, 0.32, 0), 8)
    pn.rotation_euler.z = 0.15
    fp = MS.cue("piano", "", default=0.6)
    lo = keys[0]
    kk = [(1, 0.0)]
    for f in range(fp, N, 8):
        kk += [(f, 0.0), (f + 2, -0.12), (f + 6, 0.0)]
    keyv(lo, "rotation_euler", kk, 0)
    glow = _mat("KeyGlow", (1.0, 0.8, 0.3), 0.3, emit=4.0)
    purr_rings(wpos(lo) + Vector((0, -0.12, 0.05)), fp, N, 8, glow, (0, 0, 0), 0.8)
    p = Vector((-0.01, 0.10, 0.12))
    cam_cut(cam, tgt, [(1, (p, 0.98, 0, 0.30), (p, 0.88, 3, 0.28), 6.0)])


def larynx(name, loc, s=1.0, parent=None):
    """A cat voice box, stylised: the windpipe (rings) and two vocal folds on top, each holding two soft pads."""
    MS = _ms()
    r = bpy.data.objects.new(name, None)
    SC.collection.objects.link(r)
    r.location, r.scale, r.parent = loc, (s,) * 3, parent
    wall = _mat("LarWall", (0.80, 0.38, 0.38), 0.45, coat=0.3)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.40, location=(0, 0, 0), vertices=48, end_fill_type="NOTHING")
    t = bpy.context.object
    t.name, t.parent = name + "Pipe", r
    t.data.materials.append(wall)
    t.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    for p in t.data.polygons:
        p.use_smooth = True
    ring = _mat("LarRing", (0.95, 0.88, 0.82), 0.5)
    for k in range(5):
        MS.torus(name + "R%d" % k, 0.127, 0.012, (0, 0, -0.17 + 0.075 * k), (0, 0, 0), ring, r)
    fold = _glass("Fold", (0.95, 0.55, 0.55), 0.35, 0.3)
    pad = _mat("Pad", (1.0, 0.82, 0.30), 0.5, emit=0.5)
    folds = []
    for sx in (-1, 1):
        fp = bpy.data.objects.new(name + "FoldP%d" % sx, None)
        SC.collection.objects.link(fp)
        fp.parent, fp.location = r, (sx * 0.055, 0, 0.19)
        _ball(name + "Fold%d" % sx, 0.05, (0, 0, 0), fold, fp, (0.9, 2.2, 0.7))
        for j in (-1, 1):
            _ball(name + "Pad%d%d" % (sx, j), 0.018, (sx * 0.005, j * 0.045, 0.0), pad, fp)
        folds.append(fp)
    return r, folds


def vibrate(folds, f0, f1, period=6, amp=0.022):
    for f in range(max(1, f0), f1 + 1, max(1, period // 3)):
        u = 0.5 + 0.5 * math.sin(2 * math.pi * (f - f0) / period)
        for k, fp in enumerate(folds):
            sx = -1 if k == 0 else 1
            fp.location.x = sx * (0.032 + amp * u)
            fp.keyframe_insert("location", index=0, frame=f)


def pet_purr_old(cam, tgt):
    MS = _ms()
    _inside((0.25, 0.04, 0.06), 0.45)
    r, folds = larynx("Lar", (0, 0, 0))
    nerve = _mat("Nerve", (1.0, 0.85, 0.35), 0.4, emit=1.2)
    path = [(-0.10, 0.06, 0.64), (-0.13, 0.04, 0.48), (-0.10, 0.02, 0.32), (-0.05, 0.0, 0.20)]
    _tube("NerveT", path, 0.010, nerve, None)
    spark = _mat("Spark", (1.0, 0.95, 0.6), 0.2, emit=12.0)
    fb = MS.cue("brain", "", default=0.25)
    for k, f in enumerate(range(fb, N - 10, 10)):
        b = _ball("Sp%d" % k, 0.02, path[0], spark, None)
        keyv(b, "location", [(1, Vector(path[0])), (f, Vector(path[0])), (f + 8, Vector(path[-1]))])
        MS.linear(b)
        show_between(b, f, f + 8)
        for j, fp in enumerate(folds):
            sx = -1 if j == 0 else 1
            keyv(fp, "location", [(f + 7, Vector((sx * 0.055, 0, 0.19))), (f + 9, Vector((sx * 0.030, 0, 0.19))), (f + 13, Vector((sx * 0.055, 0, 0.19)))])
    MS.box("BrainHint", (0.0001, 0.0001, 0.0001), path[0], nerve, None, 0)
    _ball("Brain", 0.09, (-0.09, 0.07, 0.73), _mat("BrainM", (0.95, 0.62, 0.68), 0.5, coat=0.2), None, (1.2, 1.0, 0.9))
    p = Vector((-0.04, 0.03, 0.34))
    cam_cut(cam, tgt, [(1, (p, 1.00, -12, 0.40), (p, 0.92, -4, 0.38), 6.0)])


def pet_purr_test(cam, tgt):
    MS = _ms()
    _inside((0.10, 0.14, 0.20), 0.6)
    MS.box("Bench", (2.4, 0.6, 0.05), (0, 0, -0.30), _mat("Bench", (0.85, 0.86, 0.88), 0.3), None, 0.01)
    fa, fp_ = MS.cue("air", "", default=0.55), MS.cue("purred", "", default=0.85)
    alls = []
    for k in range(8):
        r, folds = larynx("L%d" % k, ((k % 4 - 1.5) * 0.16, 0.0 if k < 4 else 0.24, -0.20), 0.34)
        alls.append((r, folds))
        vibrate(folds, fp_, N + 2, 4, 0.012 if k != 4 else 0.02)
    r4, f4 = alls[4]
    vibrate(f4, fa, fp_, 4, 0.02)
    air = _glass("Air", (0.85, 0.95, 1.0), 0.8, 0.1, emit=0.4)
    for k in range(16):
        st = wpos(r4) + Vector((0.02 * math.sin(k), 0.02 * math.cos(k), -0.12))
        b = _ball("Air%d" % k, 0.008, st, air, None)
        f = fa + 3 * k
        keyv(b, "location", [(1, st), (f, st), (f + 14, st + Vector((0, 0, 0.22)))])
        show_between(b, f, f + 14)
    for r, _ in alls:
        purr_rings(wpos(r) + Vector((0, 0, 0.12)), fp_, N, 10, None, (0, 0, 0), 0.6)
    a = Vector((0, 0, -0.10))
    b4 = wpos(r4) + Vector((0, 0, -0.02))
    a = Vector((0, 0.12, -0.12))
    cam_cut(cam, tgt, [(1, (a, 0.95, 0, 0.55), (a, 0.88, 0, 0.55), 6.0),
                       (fa - 4, (b4, 0.42, -15, 0.45), (b4, 0.38, -8, 0.45), 4.0),
                       (fp_ - 2, (a, 0.92, 0, 0.55), (a, 0.85, 0, 0.55), 6.0)])


def string(name, x0, x1, z, rad, m, period, amp, n_frames, y=0.0):
    pts = [(x0 + (x1 - x0) * k / 20, y, z) for k in range(21)]
    o = _curve(name, pts, rad, m)
    sp = o.data.splines[0]
    for f in range(1, n_frames + 2, 1):
        w = math.sin(2 * math.pi * f / period)
        for k, pt in enumerate(sp.points):
            pt.co = (pts[k][0], y, z + amp * w * math.sin(math.pi * k / 20), 1)
            pt.keyframe_insert("co", frame=f)
    return o


def pet_purr_pads(cam, tgt):
    MS = _ms()
    _inside((0.25, 0.04, 0.06), 0.45)
    fg = MS.cue("guitar", "", default=0.6)
    r, folds = larynx("Lar", (0, 0, 0), 1.6)
    vibrate(folds, 1, fg + 4, 18, 0.018)
    show_between(r, 1, fg - 1)
    wood = _mat("Fret", (0.55, 0.32, 0.14), 0.5)
    MS.box("Neck", (1.3, 0.12, 0.04), (0, 0.10, 0.10), wood, None, 0.01)
    thin = _mat("StrThin", (0.85, 0.85, 0.90), 0.2, coat=1.0)
    thick = _mat("StrThick", (0.80, 0.62, 0.30), 0.25, coat=1.0)
    s1 = string("Thin", -0.6, 0.6, 0.30, 0.004, thin, 4, 0.02, N)
    s2 = string("Thick", -0.6, 0.6, 0.18, 0.016, thick, 14, 0.035, N)
    w = _mat("SignW", (0.96, 0.96, 0.94), 0.5, emit=0.3)
    t1 = text3d("THIN: FAST, HIGH", (0, 0.0, 0.36), 0.04, w)
    t2 = text3d("THICK: SLOW, LOW", (0, 0.0, 0.10), 0.04, w)
    for o in (s1, s2, t1, t2):
        show_between(o, fg, N + 2)
    p1 = Vector((0, 0, 0.30))
    p2 = Vector((0, 0.05, 0.22))
    cam_cut(cam, tgt, [(1, (p1, 0.75, -30, 0.35), (p1, 0.62, -10, 0.30), 3.0),
                       (fg, (p2, 0.95, 0, 0.05), (p2, 0.85, 0, 0.05), 6.0)])


def pet_purr_own(cam, tgt):
    MS = _ms()
    room()
    c = cat(turn=-0.3)
    loaf(c)
    lid_keys(c, [(1, 18), (N, 22)])
    jitter(c, 1, N + 2)
    purr_rings(wpos(c["body"]) + Vector((0.02, -0.18, 0.0)), 4, N)
    fb = MS.cue("But", "", default=0.4)
    lar, folds = larynx("Lx", wpos(c["root"]) + Vector((0.24, -0.08, 0.20)), 0.42)
    vibrate(folds, fb, N + 2, 6, 0.02)
    MS.pop_in(lar, fb, 10, 0.42)
    h = headp(c)
    q = h + Vector((0.11, -0.04, -0.05))
    cam_cut(cam, tgt, [(1, (q, 0.92, -6, 0.06), (q, 0.84, -2, 0.05), 5.0)])


def hand(loc):
    h = bpy.data.objects.new("Hand", None)
    SC.collection.objects.link(h)
    h.location = loc
    skin = _mat("HandSkin", (0.62, 0.40, 0.28), 0.5, coat=0.1)
    _ball("Palm", 0.05, (0, 0, 0), skin, h, (0.85, 1.0, 0.35))
    for k in range(4):
        _ball("Fing%d" % k, 0.014, (-0.033 + 0.022 * k, -0.075, -0.004), skin, h, (1, 2.4, 0.9))
    _ball("Thumb", 0.015, (0.055, -0.02, -0.004), skin, h, (2.0, 1.0, 0.9))
    _ball("Wrist", 0.04, (0, 0.07, 0.01), _mat("Sleeve", (0.20, 0.35, 0.65), 0.8, sheen=0.5), h, (1.1, 1.5, 0.6))
    return h


def pet_purr_joke(cam, tgt):
    MS = _ms()
    room()
    T_ = 1.25
    c = cat(turn=T_)
    loaf(c)
    lid_keys(c, [(1, 20), (N, 26)])
    jitter(c, 1, N + 2)
    r0 = wpos(c["root"])
    bc = Vector((r0.x, r0.y, 0.0))
    hd = hand(bc + Vector((0, 0, 0.17)))
    hd.rotation_euler.z = T_
    fwd = Vector((math.sin(T_), -math.cos(T_), 0))
    keys = []
    for k, f in enumerate(range(1, N + 2, 18)):
        keys.append((f, bc + Vector((0, 0, 0.16 if k % 2 else 0.18)) + fwd * (0.03 if k % 2 == 0 else -0.13)))
    keyv(hd, "location", keys)
    MS.smooth(hd)
    purr_rings(bc + Vector((0, 0, 0.04)) + fwd * 0.18, 4, N, 12)
    fl, fj = MS.cue("loop", "", default=0.55), MS.cue("job", "", default=0.8)
    arrow = MS.torus("Loop", 0.30, 0.010, bc + Vector((0, 0, 0.04)), (0.08, 0, 0), _mat("LoopM", (0.2, 0.8, 1.0), 0.3, emit=2.0), None)
    MS.pop_in(arrow, fl, 10)
    keyv(arrow, "rotation_euler", [(fl, (0.08, 0, 0)), (N + 2, (0.08, 0, 3.0))], -1)
    card = bpy.data.objects.new("Badge", None)
    SC.collection.objects.link(card)
    card.location = bc + fwd * 0.06 + Vector((0, -0.30, 0.05))
    card.rotation_euler.x = -0.6
    MS.box("BadgeB", (0.16, 0.005, 0.08), (0, 0, 0), _mat("TagW", (0.97, 0.96, 0.92), 0.5), card, 0.004)
    text3d("FULL-TIME", (0, -0.004, 0.012), 0.022, _mat("Ink", (0.08, 0.10, 0.20), 0.5), (math.pi / 2, 0, 0), card)
    text3d("STAFF", (0, -0.004, -0.018), 0.022, _mat("Red", (0.9, 0.08, 0.06), 0.4, emit=0.8), (math.pi / 2, 0, 0), card)
    MS.pop_in(card, fj, 10)
    fv = MS.cue("vibrate", "", default=0.85)                          # 27 Dec: the what-if ending - vibrate mode
    r = c["root"]
    p0 = r.location.copy()
    rnd = __import__("random").Random(11)
    for f in range(fv, N + 3):
        t = (f - fv) / max(1, N + 2 - fv)
        drift = Vector((0.30 * t, -0.10 * t, 0))
        r.location = p0 + drift + Vector((rnd.uniform(-0.012, 0.012), rnd.uniform(-0.012, 0.012), rnd.uniform(0, 0.010)))
        r.keyframe_insert("location", frame=f)
    keyv(hd, "location", [(fv, keys[-1][1] if keys else bc), (fv + 10, bc + Vector((0, 0, 0.60)))])
    purr_rings(bc + Vector((0, 0, 0.06)), fv, N, 5, big=1.8)
    bz = text3d("BZZZ!", bc + Vector((0.18, -0.20, 0.26)), 0.06, _mat("Bzz", (1.0, 0.85, 0.10), 0.3, emit=2.0), (math.pi / 2 - 0.3, 0, 0))
    MS.pop_in(bz, fv + 4, 6)
    p = bc + fwd * 0.06 + Vector((0, 0, 0.08))
    q = bc + Vector((0.12, -0.05, 0.10))
    cam_cut(cam, tgt, [(1, (p, 0.80, 10, 0.35), (p, 0.72, 4, 0.32), 5.0), (fv - 2, (q, 1.05, 6, 0.30), (q, 1.15, 0, 0.30), 6.0)])


def build(cam, tgt):
    return globals()[KIND](cam, tgt)
