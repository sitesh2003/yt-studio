"""Everyday-physics Shorts for 16-18 Dec (council 29 Nov 2026): straw, old window glass, steel vs wooden spoon.
Look v2. Sources: LibreTexts 'Extra-Long Straws' + OpenStax Chemistry 2e 8.1 (atmosphere pushes; 10.3 m limit);
Zanotto 1998, Am J Phys 66:392 (cathedral glass flow time beyond the age of the universe), crown-glass making;
OpenStax College Physics Table 14.3 (stainless steel 14, wood 0.08-0.16 W/m K).

Kinds: dy_straw (option: mode 'sip' | 'tall'), dy_glass (mode 'window' | 'atoms' | 'crown'), dy_spoon (mode 'touch' | 'heat').
Units: cm (straw sip, spoons), m (tall straw), nm-ish (atoms), cm (window, crown).
"""
import math
import random

import bmesh
from mathutils import Vector

KINDS = ("dy_straw", "dy_glass", "dy_spoon")


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def P(name, base, rough=0.4, metal=0.0, trans=0.0, ior=1.45, alpha=1.0, coat=0.0, emit=None, es=0.0):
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
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "DITHERED"
    return m


def lathe(name, profile, mat, segs=96):
    """Revolve [(r, z), ...] round Z."""
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * j / segs), r * math.sin(2 * math.pi * j / segs), z)) for j in range(segs)]
             for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        for j in range(segs):
            bm.faces.new((a[j], a[(j + 1) % segs], b[(j + 1) % segs], b[j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def table(z=0.0, size=80):
    wood = P("TableTop", (0.36, 0.22, 0.12), rough=0.5)
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    bpy.context.object.data.materials.append(wood)


def room_world():
    world((0.09, 0.085, 0.08), 0.8)


def molecules(n, box, mat, r=0.08, jitter=0.6, name="mol"):
    (x0, x1), (y0, y1), (z0, z1) = box
    out = []
    for i in range(n):
        p = Vector((random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1)))
        o = blob(f"{name}{i}", r, p, (1, 1, 1), mat, lump=0, subdiv=1)
        for fr in range(1, N + 1, 5):                          # thermal jiggle
            o.location = p + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * jitter
            o.keyframe_insert("location", frame=fr)
        out.append(o)
    return out


# ---------------------------------------------------------------- straw
def shot_straw(cam, tgt):
    mode = SHOT.get("mode", "sip")
    room_world()
    if mode == "tall":                                       # units: m - a 12 m straw beside a 3-storey wall
        P("Brick", (0.55, 0.3, 0.22), rough=0.8)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.5, 2.0, 6))
        wl = bpy.context.object
        wl.scale = (5, 0.4, 12)
        wl.data.materials.append(bpy.data.materials["Brick"])
        for k in range(1, 4):                                # floor lines every ~3.4 m
            bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.5, 1.78, k * 3.4))
            fl = bpy.context.object
            fl.scale = (5.02, 0.02, 0.06)
            fl.data.materials.append(P("Line", (0.9, 0.9, 0.85), emit=(1, 1, 0.9), es=1.0))
        glass = P("StrawClear", (0.95, 0.97, 1.0), rough=0.03, alpha=0.18, coat=1.0)
        lathe("tall", [(0.16, 0), (0.16, 12.5), (0.14, 12.5), (0.14, 0)], glass, segs=32)
        water = P("Juice", (1.0, 0.55, 0.15), rough=0.12, alpha=0.88, coat=0.6, emit=(1.0, 0.5, 0.1), es=0.5)
        col = lathe("col", [(0.0, 0), (0.138, 0), (0.138, 1), (0.0, 1)], water, segs=32)
        for fr, h in ((1, 0.3), (int(N * 0.7), 10.3), (N, 10.3)):
            col.scale = (1, 1, h)
            col.keyframe_insert("scale", frame=fr)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.6, depth=0.4, location=(0, 0, 0.2))
        bpy.context.object.data.materials.append(water)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.05, location=(0, 0, 10.3))
        bpy.context.object.data.materials.append(P("Mark", (1, 0.9, 0.3), emit=(1, 0.85, 0.3), es=4))
        table(0.0, 60)
        area_light((6, -10, 14), (0, 0, 6), 6000, (1, 0.95, 0.88), 8)
        key_loc(cam, [(1, (7, -16, 3)), (N, (6, -14, 6.5))])
        key_loc(tgt, [(1, (0, 0, 4)), (N, (0, 0, 7))])
        smooth(cam)
        smooth(tgt)
        cam.data.dof.aperture_fstop = 11.0
        return
    # sip: a glass of juice cut away, a straw, air molecules pushing on the open surface
    table(0.0)
    glass = P("GlassCup", (0.95, 0.97, 1.0), rough=0.03, alpha=0.16, coat=1.0)
    lathe("cup", [(3.2, 0.0), (3.6, 9.5), (3.45, 9.5), (3.05, 0.25), (0.0, 0.25)], glass)
    juice = P("Juice", (1.0, 0.55, 0.15), rough=0.12, alpha=0.88, coat=0.6, emit=(1.0, 0.5, 0.1), es=0.5)
    lathe("liq", [(0.0, 0.26), (3.04, 0.26), (3.38, 7.0), (0.0, 7.0)], juice)
    straw = P("Straw", (0.95, 0.97, 1.0), rough=0.04, alpha=0.22, coat=1.0)
    lathe("straw", [(0.32, 0.6), (0.32, 16), (0.27, 16), (0.27, 0.6)], straw, segs=48)
    # 02 Dec: built at its own origin and moved to the surface; scaling a disc that sat 7 units above its origin
    # threw it ~6,000 units off-screen, so the drink never rose in the straw
    inside = lathe("sliq", [(0.0, 0.0), (0.265, 0.0), (0.265, 0.01), (0.0, 0.01)], juice, segs=48)
    inside.location.z = 7.0
    rise = float(SHOT.get("rise", 8.5))
    for fr, h in ((1, 1.0), (int(N * 0.2), 1.0), (int(N * 0.75), rise * 100), (N, rise * 100)):
        inside.scale = (1, 1, h)
        inside.keyframe_insert("scale", frame=fr)
    am = glow("AirMol", (0.6, 0.85, 1.0), 3.0)
    molecules(180, ((-6, 6), (-4, 4), (7.3, 18)), am, r=0.09, jitter=0.35, name="out")
    arrows_m = glow("PushArrow", (0.45, 0.85, 1.0), 4.0)
    for k, (x, y) in enumerate(((-2.2, 0), (2.2, 0), (0, -2.2), (-1.5, 1.6), (1.6, 1.4))):   # atmosphere pressing down
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.25, radius2=0, depth=0.6, location=(x, y, 7.45),
                                        rotation=(math.pi, 0, 0))
        bpy.context.object.data.materials.append(arrows_m)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.07, depth=1.6, location=(x, y, 8.5))
        bpy.context.object.data.materials.append(arrows_m)
    if SHOT.get("fewer", True):                              # inside the straw: fewer molecules once you lower the pressure
        molecules(6, ((-0.2, 0.2), (-0.2, 0.2), (12, 15.5)), am, r=0.07, jitter=0.1, name="in")
    area_light((-14, -20, 24), (0, 0, 6), 4200, (1.0, 0.95, 0.88), 18)
    area_light((18, 10, 10), (0, 0, 6), 1600, (0.7, 0.85, 1.0), 14)
    key_loc(cam, [(1, (10, -26, 12)), (N, (7, -21, 10))])
    key_loc(tgt, [(1, (0, 0, 8)), (N, (0, 0, 9))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)


# ---------------------------------------------------------------- glass
def shot_glass(cam, tgt):
    mode = SHOT.get("mode", "window")
    if mode == "atoms":                                      # crystal (top) vs glass network (below): Si blue, O red
        # 02 Dec: stacked, not side by side; the portrait frame cut both lattices off at its edges
        world((0.01, 0.012, 0.02))
        si = P("Si", (0.35, 0.55, 1.0), rough=0.3, emit=(0.3, 0.5, 1.0), es=0.6)
        ox = P("O", (1.0, 0.3, 0.25), rough=0.3, emit=(1.0, 0.3, 0.2), es=0.4)
        from micro_anatomy import _tubes
        bond = P("Bond", (0.85, 0.85, 0.9), rough=0.4)
        bonds = []
        for side, z0 in (("c", 9.6), ("g", -0.4)):
            pts = {}
            for i in range(6):
                for j in range(6):
                    if side == "c":
                        p = Vector((-4 + i * 1.6, 0, z0 + j * 1.6))
                    else:
                        p = Vector((-4 + i * 1.6 + random.uniform(-0.45, 0.45), random.uniform(-0.3, 0.3), z0 + j * 1.6 + random.uniform(-0.45, 0.45)))
                    pts[(i, j)] = p
                    blob(f"si{side}{i}{j}", 0.32, tuple(p), (1, 1, 1), si, lump=0, subdiv=2)
            for (i, j), p in pts.items():
                for di, dj in ((1, 0), (0, 1)):
                    q = pts.get((i + di, j + dj))
                    if q is None or (side == "g" and random.random() < 0.18):
                        continue
                    mid = (p + q) / 2 + (Vector((0, random.uniform(-0.25, 0.25), 0)) if side == "g" else Vector())
                    blob(f"o{side}{i}{j}{di}", 0.24, tuple(mid), (1, 1, 1), ox, lump=0, subdiv=2)
                    bonds.append([(tuple(p), 0.06), (tuple(mid), 0.06)])
                    bonds.append([(tuple(mid), 0.06), (tuple(q), 0.06)])
        _tubes("bonds", bonds, bond, empty("B"), res=3)
        area_light((-6, -16, 20), (0, 0, 8.6), 2500, (1, 0.95, 0.9), 16)
        key_loc(cam, [(1, (0, -28, 11.4)), (N, (0, -26, 11.4))])   # aim above centre and stay back: the dolly-in pushed the
        key_loc(tgt, [(1, (0, 0, 11.4))])                           # crystal into the title labels (02 Dec contact sheet)
        smooth(cam)
        cam.data.dof.aperture_fstop = 16.0
        bloom(0.4, 0.85)
        return
    if mode == "crown":                                      # a gather of molten glass spun into a flat disc
        world((0.02, 0.012, 0.008))
        hot = P("HotGlass", (1.0, 0.45, 0.1), rough=0.2, emit=(1.0, 0.45, 0.08), es=2.6)
        rod = P("Rod", (0.25, 0.25, 0.27), rough=0.4, metal=1.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.6, depth=40, location=(0, -22, 0), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(rod)
        disc = lathe("crown", [(0.0, 0.9), (2.0, 0.7), (6.0, 0.25), (10.0, 0.15), (10.3, 0.0), (10.0, -0.15), (6.0, -0.25), (2.0, -0.7), (0.0, -0.9)], hot)
        disc.rotation_euler = (math.pi / 2, 0, 0)
        for fr, s_ in ((1, 0.2), (int(N * 0.8), 1.0), (N, 1.05)):
            disc.scale = (s_, s_, 1.0 / max(0.4, s_) ** 0.5)
            disc.keyframe_insert("scale", frame=fr)
        disc.rotation_euler = (math.pi / 2, 0, 0)
        disc.keyframe_insert("rotation_euler", frame=1)
        disc.rotation_euler = (math.pi / 2, 0, math.pi * 2 * N / FPS * 0.8)
        disc.keyframe_insert("rotation_euler", frame=N)
        linear(disc)
        area_light((-10, -20, 14), (0, 0, 0), 1500, (1, 0.9, 0.8), 14)
        key_loc(cam, [(1, (14, -26, 8)), (N, (11, -22, 6))])
        key_loc(tgt, [(1, (0, 0, 0))])
        smooth(cam)
        cam.data.dof.aperture_fstop = 8.0
        bloom(0.6, 0.7)
        return
    # window: an old leaded window; one pane cut in section shows it is uneven (thick and thin edges)
    room_world()
    lead = P("Lead", (0.18, 0.18, 0.2), rough=0.45, metal=0.8)
    old = P("OldGlass", (0.72, 0.84, 0.76), rough=0.06, alpha=0.35, coat=1.0)
    for i in range(3):
        for j in range(4):
            x, z = (i - 1) * 9, j * 9
            thick_bottom = random.random() < 0.6                # not always at the bottom
            prof = [(0, 0.1), (8, 0.1)]
            bm = bmesh.new()
            vs = []
            for a in range(9):
                for b_ in range(9):
                    u, v = a / 8, b_ / 8
                    t = 0.12 + 0.35 * ((1 - v) if thick_bottom else v) + 0.08 * math.sin(u * 3 + j)
                    vs.append(bm.verts.new((x - 4 + 8 * u, -t / 2, z + 8 * v)))
                    vs.append(bm.verts.new((x - 4 + 8 * u, t / 2, z + 8 * v)))
            me = bpy.data.meshes.new("pane")
            bm.verts.ensure_lookup_table()
            for a in range(8):
                for b_ in range(8):
                    k0 = (a * 9 + b_) * 2
                    k1 = ((a + 1) * 9 + b_) * 2
                    for off in (0, 1):
                        f = (bm.verts[k0 + off], bm.verts[k1 + off], bm.verts[k1 + 2 + off], bm.verts[k0 + 2 + off])
                        bm.faces.new(f if off else tuple(reversed(f)))
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(f"pane{i}{j}", me)
            SC.collection.objects.link(o)
            o.data.materials.append(old)
            o.modifiers.new("Sol", "SOLIDIFY").thickness = 0.02
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, z + 4))
            fr_ = bpy.context.object
            fr_.scale = (8.6, 0.8, 8.6)
            fr_.modifiers.new("W", "WIREFRAME").thickness = 0.35
            fr_.data.materials.append(lead)
    sec = P("OldGlassSec", (0.55, 0.75, 0.62), rough=0.1, coat=1.0, alpha=0.75)
    bm = bmesh.new()                                         # a cut pane: 8 cm tall, ~6 mm thick at the bottom, ~2 mm at the top
    prof = [(-0.3, 0.0), (0.3, 0.0), (0.1, 8.0), (-0.1, 8.0)]
    vs = [bm.verts.new((x_, y_, z_)) for x_ in (-3.0, 3.0) for (y_, z_) in prof]
    bm.faces.new(vs[0:4]); bm.faces.new(vs[4:8][::-1])
    for k in range(4):
        bm.faces.new((vs[k], vs[(k + 1) % 4], vs[4 + (k + 1) % 4], vs[4 + k]))
    me = bpy.data.meshes.new("section")
    bm.to_mesh(me)
    bm.free()
    so = bpy.data.objects.new("section", me)
    SC.collection.objects.link(so)
    so.data.materials.append(sec)
    so.location = (10, -14, 10)
    so.rotation_euler = (0, 0, -0.9)
    so.scale = (1.6, 1.6, 1.6)
    area_light((0, 30, 20), (0, 0, 16), 2600, (1.0, 0.95, 0.85), 30)
    area_light((20, -30, 26), (10, -14, 14), 1800, (1.0, 0.95, 0.9), 12)
    area_light((-20, -30, 20), (0, 0, 16), 2000, (0.8, 0.85, 1.0), 20)
    key_loc(cam, [(1, (22, -42, 18)), (N, (18, -34, 16))])
    key_loc(tgt, [(1, (6, -6, 16))])
    smooth(cam)
    cam.data.dof.aperture_fstop = 8.0


# ---------------------------------------------------------------- spoons
def _spoon(name, mat, wood=False):
    """A spoon (cm): an oval bowl dished on top, a tapering handle. Lying along +X."""
    bm = bmesh.new()
    nu, nv = 40, 16
    rows = []
    for i in range(nu + 1):
        u = i / nu
        x = -4 + 22 * u
        if x < 2.5:                                          # bowl
            t = (x + 4) / 6.5
            hw = 2.1 * math.sin(math.pi * t) ** 0.6
            dish = 0.55 * math.sin(math.pi * t)
        else:                                                # handle
            t = (x - 2.5) / 15.5
            hw = 0.35 + 0.55 * t if not wood else 0.55 + 0.25 * t
            dish = 0.0
        row = []
        for j in range(nv + 1):
            v = j / nv
            y = (v - 0.5) * 2 * hw
            k = (y / max(hw, 1e-3)) ** 2
            z = dish * (k - 1) if x < 2.5 else 0.15 * math.sin(math.pi * u) - 0.1
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(nv):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.data.materials.append(mat)
    o.modifiers.new("T", "SOLIDIFY").thickness = 0.35 if wood else 0.12
    o.modifiers.new("S", "SUBSURF").levels = 2
    return o


def _wood_mat():
    m = bpy.data.materials.get("SpoonWood")
    if m:
        return m
    m = bpy.data.materials.new("SpoonWood")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.25, 3.0, 3.0)        # grain runs along the spoon
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 2.0
    wv.inputs["Distortion"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.42, 0.25, 0.12, 1)
    mix.inputs["B"].default_value = (0.62, 0.42, 0.22, 1)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    m["look_v2"] = 1
    return m


def shot_spoon(cam, tgt):
    """Steel spoon and wooden spoon side by side, both at room temperature (same thermometer reading). mode 'touch':
    a fingertip presses each; heat (orange specks) pours from the finger into the steel and spreads along it, but
    barely creeps into the wood. mode 'heat': the same, closer, the specks carry the comparison."""
    room_world()
    table(0.0)
    steel = P("Steel", (0.8, 0.8, 0.82), rough=0.18, metal=1.0)
    s = _spoon("steel", steel)
    s.location = (-2, -5, 0.5)
    w = _spoon("wood", _wood_mat(), wood=True)
    w.location = (-2, 5, 0.6)
    import look
    skin = look.skin("Finger", (0.7, 0.46, 0.36), unit_cm=1.0)
    heat = glow("Heat", (1.0, 0.5, 0.15), 5.0)
    T = N / FPS
    for k, (spoon_y, k_rate, spread) in enumerate(((-5, 1.0, 14.0), (5, 0.06, 1.2))):   # steel fast, wood slow
        # 02 Dec: a fingertip, not a peg: pad, a knuckle dip, wider than thick, and it leans AWAY from the camera so its
        # back and nail face it (it used to lean the other way, showing only the pad, with the nail buried inside)
        f = lathe(f"finger{k}", [(0.0, -1.0), (0.5, -0.9), (0.78, -0.5), (0.86, 0.3), (0.9, 1.4), (0.83, 2.3),
                                 (0.95, 3.0), (0.98, 4.5), (1.02, 6.0), (1.06, 9.5), (1.1, 14.0), (0.6, 14.4),
                                 (0.0, 14.5)], skin, segs=48)   # long enough to leave the frame: no flat cap in shot
        f.location = (5.53, spoon_y, 6)
        f.rotation_euler = (0.0, -0.45, 0)
        f.scale = (0.86, 1.0, 1.0)
        nail = blob(f"nail{k}", 0.5, (0.74, 0, -0.35), (0.25, 0.95, 1.3),
                    P("Nail", (0.93, 0.76, 0.72), rough=0.12, coat=0.9), lump=0, subdiv=3, parent=f)
        f_touch = int(N * 0.18)
        key_loc(f, [(1, (5.73, spoon_y, 5.5)), (f_touch, (5.53, spoon_y, 2.0)), (N, (5.53, spoon_y, 2.0))])   # tip stays at x~6
        smooth(f)
        n = int(220 * k_rate) + 10
        for i in range(n):
            t0 = f_touch + random.randint(0, max(1, N - f_touch - 10))
            p0 = Vector((6 + random.uniform(-0.6, 0.6), spoon_y + random.uniform(-0.5, 0.5), 1.1))
            d = random.uniform(-1, 1) * spread
            p1 = p0 + Vector((d, random.uniform(-0.5, 0.5) * min(spread, 1.0), random.uniform(-0.2, 0.1)))
            o = blob(f"h{k}_{i}", 0.09, tuple(p0), (1, 1, 1), heat, lump=0, subdiv=1)
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=t0)
            key_loc(o, [(t0, p0), (min(N, t0 + int(1.5 * FPS)), p1)])
    area_light((-14, -20, 24), (0, 0, 0), 3800, (1.0, 0.95, 0.88), 18)
    area_light((18, 10, 10), (0, 0, 0), 1400, (0.7, 0.85, 1.0), 14)
    if SHOT.get("mode", "touch") == "heat":
        key_loc(cam, [(1, (14, -16, 12)), (N, (11, -12, 9))])
        key_loc(tgt, [(1, (5, 0, 1))])
    else:
        key_loc(cam, [(1, (18, -26, 18)), (N, (14, -20, 14))])
        key_loc(tgt, [(1, (3, 0, 1))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)
    bloom(0.4, 0.85)


def build(cam, tgt):
    {"dy_straw": shot_straw, "dy_glass": shot_glass, "dy_spoon": shot_spoon}[KIND](cam, tgt)
