"""Body book shots for micro.py (29 Nov 2026): "The Secret Life Of Your Cells". Built for look v2.

Units: micrometres (1 unit = 1 um) except body_dna (1 unit = 1 nm).
Shapes from published measurements:
  - red blood cell: Evans & Fung 1972, Microvasc Res 4:335 - biconcave profile
    z(r) = +/- 0.5 sqrt(1 - p^2) (0.81 + 7.83 p^2 - 4.39 p^4) um, p = r / 3.91 um  (7.8 um across, ~2.4 um rim, ~0.8 um centre)
  - capillary narrower than the cell, cells fold to pass (textbook physiology; capillaries ~5-10 um)
  - spleen: narrow inter-endothelial slits filter old cells (MacDonald et al. 1987; Mebius & Kraal 2005)
  - neutrophil ~12 um, crawls ~10-20 um per minute toward bacteria (Butler et al. 2010, PLoS One 5:e11921), shown faster
  - myelinated vs bare nerve fibres: saltatory conduction node to node (Purves et al., Neuroscience)
  - nucleosome: 146 bp in 1.65 left-handed superhelical turns round a histone octamer (Luger et al. 1997, Nature 389:251)

Kinds: body_vessel, body_capillary, body_spleen, body_census, body_marrow, body_chase, body_nerve, body_dna,
body_nucleus. Options per shot in the spec (see each function).
"""
import math
import random

import bmesh
from mathutils import Vector

KINDS = ("body_vessel", "body_capillary", "body_spleen", "body_census", "body_marrow", "body_chase", "body_nerve",
         "body_dna", "body_nucleus")


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


# ---------------------------------------------------------------- shared pieces
def portrait():
    return SC.render.resolution_y > SC.render.resolution_x


def _mat(name, base, rough=0.4, sss=0.0, sss_r=(1, 0.3, 0.2), sss_s=0.5, coat=0.0, emit=None, emit_s=0.0,
         alpha=1.0, trans=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = sss_r
    b.inputs["Subsurface Scale"].default_value = sss_s
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    if alpha < 1.0 or trans > 0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "DITHERED"    # objects inside a see-through cell stay visible
        except Exception:
            pass
    return m


def rbc_mat(old=False, deox=False):
    if deox:  # low in oxygen: a darker red, never blue
        return _mat("RBCdeox", (0.16, 0.006, 0.014), rough=0.34, sss=0.6, sss_r=(1.0, 0.15, 0.1), sss_s=0.7, coat=0.25)
    if old:   # an aged cell: darker, duller, stiffer (it will not pass the slit)
        return _mat("RBCold", (0.18, 0.03, 0.025), rough=0.6, sss=0.3, sss_s=0.3)
    return _mat("RBC", (0.62, 0.035, 0.03), rough=0.32, sss=0.65, sss_r=(1.0, 0.18, 0.1), sss_s=0.8, coat=0.25)


def rbc_mesh(name="RBCmesh", segs=48, rings=20):
    """Evans & Fung biconcave disc, axis Z, ~7.8 x 2.4 um."""
    R = 3.91
    prof = []
    for i in range(rings + 1):                      # top surface, centre -> rim (denser at the rim)
        p = math.sin(0.5 * math.pi * i / rings)
        z = 0.5 * math.sqrt(max(0.0, 1 - p * p)) * (0.81 + 7.83 * p * p - 4.39 * p ** 4)
        prof.append((p * R, z))
    prof += [(r, -z) for r, z in reversed(prof[:-1])]  # bottom surface, rim -> centre
    bm = bmesh.new()
    top = bm.verts.new((0, 0, prof[0][1]))
    bot = bm.verts.new((0, 0, prof[-1][1]))
    ring_v = []
    for r, z in prof[1:-1]:
        ring_v.append([bm.verts.new((r * math.cos(2 * math.pi * j / segs), r * math.sin(2 * math.pi * j / segs), z))
                       for j in range(segs)])
    for j in range(segs):
        bm.faces.new((top, ring_v[0][j], ring_v[0][(j + 1) % segs]))
        bm.faces.new((bot, ring_v[-1][(j + 1) % segs], ring_v[-1][j]))
    for a, b in zip(ring_v, ring_v[1:]):
        for j in range(segs):
            bm.faces.new((a[j], b[j], b[(j + 1) % segs], a[(j + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


_RBC = {}


def rbc(name, loc, rot=(0, 0, 0), old=False, own_mesh=False, s=1.0, deox=False):
    key = "deox" if deox else "old" if old else "young"
    if own_mesh:
        me = rbc_mesh(name + "me")
    else:
        if key not in _RBC:
            _RBC[key] = rbc_mesh("RBC_" + key)
        me = _RBC[key]
    if not me.materials:
        me.materials.append(rbc_mat(old, deox))
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, (s, s, s)
    return o


def fold_key(o):
    """A shape key on an own-mesh cell: the 'parachute' a red cell takes in a capillary (narrower, cupped back)."""
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Fold")
    for v in k.data:
        x, y, z = v.co
        r = math.hypot(x, y)
        v.co = (x * 0.66, y * 0.66, z * 0.8 - 0.11 * r * r)
    return k


def _rand_rot():
    return (random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28))


def plasma_dust(n, box, rgb=(1.0, 0.6, 0.45), s=(0.05, 0.16)):
    m = glow("PlasmaDust", rgb, 2.5)
    (x0, x1), (y0, y1), (z0, z1) = box
    for i in range(n):
        p = Vector((random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1)))
        o = blob(f"pd{i}", random.uniform(*s), p, (1, 1, 1), m, lump=0, subdiv=1)
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.4
        key_loc(o, [(1, p), (N, p + d * N / FPS)])
        linear(o)


def point(loc, energy, rgb=(1.0, 0.85, 0.75), radius=2.0):
    ld = bpy.data.lights.new("P", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = energy, rgb, radius
    o = bpy.data.objects.new("P", ld)
    SC.collection.objects.link(o)
    o.location = loc
    return o


def wall_mat(name="Endo", base=(0.62, 0.3, 0.3)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = organic(name, base, (0.9, 0.35, 0.3), 0.08, sss=0.7, noise=0.18, rough=0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.0   # tissue, not lacquer
    return m


# ---------------------------------------------------------------- 1. inside a vessel, cells streaming past
def shot_vessel(cam, tgt):
    """Inside a small artery (radius ~22 um): red cells tumbling past, a few platelets; camera drifts with the flow.
    Options: speed (um/s on screen), white (a white cell rolling on the wall), look_back."""
    world((0.03, 0.004, 0.004))
    Rv = 22.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=Rv, depth=700, location=(0, 0, 0),
                                        rotation=(math.pi / 2, 0, 0), end_fill_type="NOTHING")
    t = bpy.context.object
    t.data.materials.append(wall_mat())
    tex = bpy.data.textures.new("EndoT", "VORONOI")
    tex.noise_scale = 5.0
    t.modifiers.new("S", "SUBSURF").levels = 2
    d = t.modifiers.new("D", "DISPLACE")
    d.texture = tex
    d.strength = 1.2
    stretch = empty("EndoStretch")                             # endothelial cells are long along the flow
    stretch.scale = (1.0, 3.0, 1.0)
    d.texture_coords = "OBJECT"
    d.texture_coords_object = stretch
    for p in t.data.polygons:
        p.use_smooth = True
    v = float(SHOT.get("speed", 40.0))
    T = N / FPS
    cam_v = v * 0.55
    for i in range(int(SHOT.get("count", 170))):
        while True:
            r = Rv * 0.8 * math.sqrt(random.random())
            a = random.uniform(0, 6.28)
            x_, z_ = r * math.cos(a), r * math.sin(a)
            lane = (2, 2) if SHOT.get("look_back") else (3, 4)
            if math.hypot(x_ - lane[0], z_ - lane[1]) > 5.5:     # the camera's lane stays clear
                break
        y0 = random.uniform(-90, 140) - v * T * 0.3
        p0 = Vector((x_, y0, z_))
        vv = v * (1.15 - 0.6 * (r / Rv) ** 2)                 # faster in the middle (the flow profile)
        o = rbc(f"rbc{i}", p0, _rand_rot(), deox=bool(SHOT.get("dark")))
        key_loc(o, [(1, p0), (N, p0 + Vector((0, vv * T, 0)))])
        r0 = Vector(o.rotation_euler)
        o.keyframe_insert("rotation_euler", frame=1)
        o.rotation_euler = tuple(r0 + Vector(_rand_rot()) * 0.25 * T)
        o.keyframe_insert("rotation_euler", frame=N)
        linear(o)
    if SHOT.get("hero"):                                      # our red cell: rides just ahead of the camera, in focus
        hc = hero_cell("hero", (0, 0, 0), (0.4, 0.9, 0.2))
        base = Vector((0.6, 18, 1.0)) if not SHOT.get("look_back") else Vector((0.4, 22, 0.6))
        y_cam0 = -60 if not SHOT.get("look_back") else 40
        for fr in range(1, N + 1, 6):
            t_ = (fr - 1) / FPS
            hc.location = Vector((base.x + 0.8 * math.sin(t_ * 1.3), y_cam0 + base.y + cam_v * t_ + 1.5 * math.sin(t_ * 0.7),
                                  base.z + 0.6 * math.cos(t_)))
            hc.keyframe_insert("location", frame=fr)
            hc.rotation_euler = (0.4 + t_ * 0.6, 0.9 + t_ * 0.35, 0.2)
            hc.keyframe_insert("rotation_euler", frame=fr)
        tgt_follow = True
    pm = _mat("Platelet", (0.85, 0.7, 0.45), rough=0.45, sss=0.4)
    for i in range(18):
        p0 = Vector((random.uniform(-15, 15), random.uniform(-80, 150), random.uniform(-15, 15)))
        o = blob(f"plt{i}", 1.2, p0, (1, 1, 0.35), pm, lump=0.1, subdiv=2)
        key_loc(o, [(1, p0), (N, p0 + Vector((0, v * T, 0)))])
        linear(o)
    if SHOT.get("white"):
        wm = _mat("WBC", (0.85, 0.86, 0.9), rough=0.5, sss=0.6, sss_r=(0.8, 0.8, 1.0), sss_s=1.5)
        p0 = Vector((0, 30, -Rv + 6.5))
        o = blob("wbc", 6.0, p0, (1, 1, 0.9), wm, lump=1.3, lump_scale=0.4, subdiv=5)
        key_loc(o, [(1, p0), (N, p0 + Vector((0, v * 0.12 * T, 0)))])
        o.keyframe_insert("rotation_euler", frame=1)
        o.rotation_euler = (v * 0.12 * T / 6.0, 0, 0)
        o.keyframe_insert("rotation_euler", frame=N)
        linear(o)
    plasma_dust(260, ((-18, 18), (-100, 200), (-18, 18)))
    for y in range(-120, 260, 45):                            # light rides along the vessel
        point((random.uniform(-6, 6), y, Rv * 0.45), 9000, (1.0, 0.82, 0.7), 4)
    if SHOT.get("look_back"):
        key_loc(cam, [(1, (2, 40, 2)), (N, (2, 40 + cam_v * T, 2))])
        key_loc(tgt, [(1, (0, -20, 0)), (N, (0, -20 + cam_v * T, 0))])
    else:
        key_loc(cam, [(1, (3, -60, 4)), (N, (3, -60 + cam_v * T, 4))])
        key_loc(tgt, [(1, (0, 0, 0)), (N, (0, cam_v * T, 0))])
    if SHOT.get("hero"):                                      # focus on our cell
        cam.data.dof.focus_object = bpy.data.objects["hero"]
    linear(cam)
    linear(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 4.0)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- 2. a capillary: cells fold to get through
def shot_capillary(cam, tgt):
    """A capillary (~6 um wide) narrower than a red cell (7.8 um): cells arrive flat, fold into a cup, pass single file.
    Side view through the thin wall. Options: count, speed, scale_bar."""
    world((0.008, 0.004, 0.006))
    Rc = 3.0
    glassy = _mat("CapWall", (0.95, 0.65, 0.62), rough=0.25, trans=0.75, alpha=0.35, sss=0.2)
    glassy.use_backface_culling = False
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=Rc + 0.35, depth=200, location=(0, 70, 0),
                                        rotation=(math.pi / 2, 0, 0), end_fill_type="NOTHING")
    cap = bpy.context.object
    cap.data.materials.append(glassy)
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=16, radius2=Rc + 0.35, depth=26, location=(0, -43, 0),
                                    rotation=(-math.pi / 2, 0, 0), end_fill_type="NOTHING")
    bpy.context.object.data.materials.append(glassy)
    for i in range(8):                                        # wall cell nuclei: flat bulges along the tube
        y = -20 + i * 25 + random.uniform(-4, 4)
        a = random.uniform(0, 6.28)
        blob(f"endo{i}", 1.6, (math.cos(a) * (Rc + 0.4), y, math.sin(a) * (Rc + 0.4)), (1, 2.4, 0.4),
             _mat("EndoN", (0.6, 0.35, 0.45), rough=0.5, sss=0.6), lump=0.05, subdiv=3)
    v = float(SHOT.get("speed", 14.0))
    T = N / FPS
    gap = 9.5
    n = int(SHOT.get("count", 14))
    for i in range(n):
        y0 = -70 + i * gap - v * T * 0.4
        o = rbc(f"cap{i}", (0, y0, 0), (random.uniform(0, 3), random.uniform(0, 3), 0), own_mesh=True)
        k = fold_key(o)
        y1 = y0 + v * T

        def frame_at(y):
            return 1 + (y - y0) / max(1e-3, (y1 - y0)) * (N - 1)

        key_loc(o, [(1, (0, y0, 0)), (N, (0, y1, 0))])
        linear(o)
        fa, fb = frame_at(-38), frame_at(-30)               # through the funnel: fold and turn face-on to the flow
        for fr, val, rot in ((1, 0.0, o.rotation_euler[:]), (fa, 0.0, o.rotation_euler[:]),
                             (fb, 1.0, (math.pi / 2, 0, 0)), (N, 1.0, (math.pi / 2, 0, 0.6))):
            fr = int(max(1, min(N, fr)))
            k.value = val
            k.keyframe_insert("value", frame=fr)
            o.rotation_euler = rot
            o.keyframe_insert("rotation_euler", frame=fr)
    plasma_dust(120, ((-30, 30), (-80, 120), (-25, 25)), rgb=(0.8, 0.5, 1.0))
    area_light((-20, -30, 30), (0, 0, 0), 7000, (1.0, 0.86, 0.72), 18)
    area_light((25, 10, -10), (0, 0, 0), 3200, (0.5, 0.7, 1.0), 14)
    yc = float(SHOT.get("look_y", -18))
    key_loc(cam, [(1, (24, yc - 10, 7)), (N, (21, yc + 6, 5))])
    key_loc(tgt, [(1, (0, yc - 4, 0)), (N, (0, yc + 10, 0))])
    linear(cam)
    linear(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- 3. the spleen filter
def shot_spleen(cam, tgt):
    """A wall of bars with ~1 um slits. Young cells turn edge-on and squeeze through; an old stiff cell sticks and a
    macrophage engulfs it. Option: old (default True)."""
    world((0.012, 0.005, 0.008))
    barm = wall_mat("SlitBar", (0.55, 0.32, 0.38))
    for k in range(-5, 6):                                    # bars along X, gaps of ~1 um between them
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.2, depth=90, location=(0, 0, k * 5.4),
                                            rotation=(0, math.pi / 2, 0))
        b = bpy.context.object
        b.scale = (1, 1.35, 1)
        b.data.materials.append(barm)
        for p in b.data.polygons:
            p.use_smooth = True
    slit_z = [k * 5.4 + 2.7 for k in range(-5, 5)]
    T = N / FPS
    cells = []
    for i, (x, zi) in enumerate(((-14, 4), (6, 5), (20, 3), (-4, 6), (12, 4))):
        z = slit_z[zi]
        o = rbc(f"sp{i}", (x, -26, z + random.uniform(-3, 3)), _rand_rot())
        f_arrive = int(N * (0.08 + 0.13 * i))
        f_in = f_arrive + int(0.35 * FPS)
        f_out = f_in + int(0.6 * FPS)
        steps = [(1, (x, -26 - 4 * i, z + 2)), (f_arrive, (x, -5, z)), (f_in, (x, 0, z)), (f_out, (x, 6, z)),
                 (N, (x + 2, 6 + (N - f_out) / FPS * 6, z - 2))]
        key_loc(o, [(fr, p) for fr, p in steps if fr <= N])
        for fr, sc, rot in ((1, (1, 1, 1), o.rotation_euler[:]), (f_arrive, (1, 1, 1), (0, math.pi / 2, 0)),
                            (f_in, (1.25, 1.25, 0.32), (0, math.pi / 2, 0)), (f_out, (1, 1, 1), (0, math.pi / 2, 0.4))):
            if fr <= N:
                o.scale = sc
                o.rotation_euler = rot
                o.keyframe_insert("scale", frame=fr)
                o.keyframe_insert("rotation_euler", frame=fr)
        cells.append(o)
    if SHOT.get("old", True):
        z = slit_z[5]
        old = rbc("old", (-2, -30, z + 3), _rand_rot(), old=True)
        fa = int(N * 0.3)
        key_loc(old, [(1, (-2, -30, z + 3)), (fa, (-2, -4.4, z)), (N, (-2, -4.6, z))])
        old.rotation_euler = (0, math.pi / 2, 0)
        old.keyframe_insert("rotation_euler", frame=fa)
        mm = _mat("Macro", (0.82, 0.8, 0.72), rough=0.55, sss=0.7, sss_r=(1, 0.9, 0.7), sss_s=2.0)
        mac = blob("macro", 9.0, (-30, -16, z - 10), (1.0, 0.85, 0.8), mm, lump=2.6, lump_scale=0.3, subdiv=5)
        fm, fe = int(N * 0.5), int(N * 0.85)
        key_loc(mac, [(1, (-34, -18, z - 12)), (fm, (-12, -9, z - 3)), (fe, (-2, -6, z))])
        smooth(mac)
        for fr, sc in ((1, 1.0), (fm, 1.0), (fe, 0.0)):
            old.scale = (sc, sc, sc)
            old.keyframe_insert("scale", frame=fr)
    plasma_dust(140, ((-40, 40), (-40, 30), (-30, 30)))
    area_light((-30, -45, 30), (0, 0, 0), 8000, (1.0, 0.85, 0.72), 22)
    area_light((30, 25, 10), (0, 0, 0), 4500, (0.5, 0.7, 1.0), 18)
    key_loc(cam, [(1, (26, -52, 14)), (N, (14, -44, 9))])
    key_loc(tgt, [(1, (-2, -4, 6)), (N, (-2, -4, 4))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- 4. the census: 84 of every 100 cells
def shot_census(cam, tgt):
    """100 cells in a 10 x 10 field; 84 are red blood cells (Sender, Fuchs & Milo 2016). The others glow faintly blue.
    Option: highlight (the red ones brighten in a wave)."""
    world((0.006, 0.006, 0.014))
    other = [_mat("Lympho", (0.75, 0.8, 0.95), rough=0.45, sss=0.6, sss_r=(0.7, 0.8, 1.0), sss_s=1.0,
                  emit=(0.3, 0.6, 1.0), emit_s=0.6),
             _mat("Plt2", (0.85, 0.72, 0.5), rough=0.45, sss=0.4, emit=(1.0, 0.8, 0.4), emit_s=0.4),
             _mat("Endo2", (0.55, 0.75, 0.7), rough=0.5, sss=0.5, emit=(0.3, 1.0, 0.8), emit_s=0.5)]
    idx = list(range(100))
    random.shuffle(idx)
    reds = set(idx[:84])
    for k in range(100):
        gx, gy = k % 10, k // 10
        p = Vector(((gx - 4.5) * 11, (gy - 4.5) * 11, random.uniform(-1.5, 1.5)))
        if k in reds:
            o = rbc(f"c{k}", p, (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 6)))
        else:
            kind = random.choice((0, 0, 1, 2))
            sc = (1, 1, 1) if kind == 0 else (1, 1, 0.35) if kind == 1 else (1.5, 1.0, 0.45)
            r = 3.4 if kind == 0 else 1.6 if kind == 1 else 3.0
            o = blob(f"c{k}", r, p, sc, other[kind], lump=0.08, subdiv=3)
        q = p + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        key_loc(o, [(1, p), (N, q)])
        linear(o)
    area_light((-40, -60, 70), (0, 0, 0), 2.2e4, (1.0, 0.9, 0.8), 40)
    area_light((60, 30, 20), (0, 0, 0), 6e3, (0.5, 0.7, 1.0), 30)
    if portrait():
        key_loc(cam, [(1, (6, -46, 118)), (N, (3, -30, 84))])
    else:
        key_loc(cam, [(1, (30, -120, 95)), (N, (14, -86, 60))])
    key_loc(tgt, [(1, (0, 0, 0)), (N, (0, 4, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 11.0)
    bloom(0.3, 0.95)


# ---------------------------------------------------------------- 5. the marrow: new red cells, nonstop
def shot_marrow(cam, tgt):
    """A cluster of precursor cells in the marrow; new red cells keep appearing and drifting off into a vessel."""
    world((0.02, 0.006, 0.005))
    pre = organic("Precursor", (0.88, 0.52, 0.58), (1.0, 0.35, 0.45), 0.25, sss=0.9, noise=0.35, rough=0.4)
    nuc = _mat("Nuc", (0.35, 0.15, 0.4), rough=0.5, sss=0.4)
    for i in range(26):
        p = Vector((random.gauss(0, 9), random.gauss(0, 7), random.gauss(0, 7)))
        r = random.uniform(4.5, 7.0)
        blob(f"pre{i}", r, p, (1, 1, 1), pre, lump=1.0, lump_scale=0.45, subdiv=4)
        blob(f"nuc{i}", r * 0.55, p + Vector((0, -r * 0.3, 0)), (1, 1, 1), nuc, lump=0.05, subdiv=2)
    every = max(2, int(SHOT.get("every", 4)))
    T = N / FPS
    for j, f0 in enumerate(range(-N, N, every)):
        a = random.uniform(-0.8, 0.8)
        p0 = Vector((12 + random.uniform(0, 4), random.uniform(-6, 6), random.uniform(-6, 6)))
        o = rbc(f"new{j}", p0, _rand_rot())
        travel = Vector((40 + random.uniform(0, 20), 10 * a, random.uniform(-8, 8)))
        fa = max(1, f0)
        o.scale = (0.01, 0.01, 0.01) if f0 >= 1 else (1, 1, 1)
        o.keyframe_insert("scale", frame=fa)
        if f0 >= 1:
            o.scale = (1, 1, 1)
            o.keyframe_insert("scale", frame=min(N, f0 + 8))
        life = 2 * N
        pos_at = lambda f: p0 + travel * ((f - f0) / life) * 2.2
        key_loc(o, [(fa, pos_at(fa)), (N, pos_at(N))])
        linear(o)
    plasma_dust(160, ((-40, 90), (-40, 40), (-30, 30)))
    area_light((-30, -45, 40), (10, 0, 0), 14000, (1.0, 0.85, 0.72), 26)
    area_light((60, 20, 10), (20, 0, 0), 3500, (0.5, 0.7, 1.0), 20)
    if portrait():
        key_loc(cam, [(1, (12, -52, 14)), (N, (24, -44, 8))])
        key_loc(tgt, [(1, (8, 0, 0)), (N, (20, 0, 0))])
    else:
        key_loc(cam, [(1, (18, -78, 24)), (N, (34, -66, 16))])
        key_loc(tgt, [(1, (8, 0, 0)), (N, (24, 0, 0))])
    smooth(cam)
    smooth(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- 6. the chase
def shot_chase(cam, tgt):
    """A neutrophil crawls after a bacterium among red cells (the classic blood-smear chase). Options: engulf."""
    world((0.75, 0.72, 0.68), 0.35)
    gm = _mat("Smear", (0.86, 0.8, 0.74), rough=0.6)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -1.3))
    bpy.context.object.data.materials.append(gm)
    for i in range(110):                                      # red cells lying flat
        while True:
            p = Vector((random.uniform(-70, 70), random.uniform(-50, 70), 0))
            if abs(p.x) > 9 or abs(p.y - 10) > 30:
                break
        rbc(f"sm{i}", p, (random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), random.uniform(0, 6)))
    bm_ = _mat("Bact", (0.25, 0.75, 0.3), rough=0.35, sss=0.4, emit=(0.3, 1.0, 0.35), emit_s=2.2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
    bac = bpy.context.object
    bac.scale = (0.7, 1.8, 0.7)
    bac.data.materials.append(bm_)
    path = []
    p = Vector((0, -16, 0.5))
    for k in range(int(N / 4) + 2):                           # a wandering path, a little faster than the cell
        p = p + Vector((math.sin(k * 0.7) * 1.4 + random.uniform(-0.6, 0.6), 1.15, 0))
        path.append((1 + k * 4, p.copy()))
    engulf = bool(SHOT.get("engulf"))
    stop = int(N * 0.78)
    wm = _mat("Neutro", (0.82, 0.84, 0.9), rough=0.5, sss=0.7, sss_r=(0.8, 0.85, 1.0), sss_s=2.0)
    neu = blob("neutro", 6.0, (0, -34, 1.5), (1, 1, 0.55), wm, lump=1.8, lump_scale=0.33, subdiv=5)
    lag = int(1.6 * FPS)
    for fr, q in path:
        if fr > N:
            break
        if engulf and fr >= stop:
            q = dict(path)[max(f for f, _ in path if f < stop)]
        bac.location = q
        bac.keyframe_insert("location", frame=fr)
        nb = [x for x in path if x[0] <= fr - lag] or [path[0]]
        target = nb[-1][1] if not (engulf and fr >= stop) else q
        neu.location = (target.x, target.y - 4.5, 1.5)
        neu.keyframe_insert("location", frame=fr)
        sx = 1.0 + 0.12 * math.sin(fr * 0.35)                 # the crawling cell pushes and relaxes
        neu.scale = (1.0 / sx, sx * 1.05, 0.55)
        neu.keyframe_insert("scale", frame=fr)
    if engulf:
        bac.scale = (0.7, 1.8, 0.7)
        bac.keyframe_insert("scale", frame=stop)
        bac.scale = (0.01, 0.01, 0.01)
        bac.keyframe_insert("scale", frame=min(N, stop + int(1.2 * FPS)))
    area_light((-40, -50, 70), (0, 0, 0), 1.8e4, (1.0, 0.95, 0.88), 50)
    area_light((50, 30, 30), (0, 0, 0), 5e3, (0.6, 0.75, 1.0), 30)
    key_loc(cam, [(1, (10, -44, 30)), (N, (10, -58 + path[min(len(path) - 1, N // 4)][1].y * 0.9 + 16, 26))])
    key_loc(tgt, [(1, (0, -18, 0)), (N, (0, path[min(len(path) - 1, N // 4)][1].y - 4, 0))])
    smooth(cam)
    smooth(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)


# ---------------------------------------------------------------- 7. two nerve fibres racing
def shot_nerve(cam, tgt):
    """A myelinated fibre (sheath segments, signal jumping node to node) beside a thin bare fibre (signal crawling).
    Options: mode 'race' (both) | 'myelin' (close on the jumping signal) | 'bare'."""
    world((0.004, 0.006, 0.018))
    mode = SHOT.get("mode", "race")
    axon = organic("Axon2", (0.85, 0.45, 0.3), (1.0, 0.5, 0.25), 0.4, sss=1.0, noise=0.6)
    myel = _mat("Myelin", (0.9, 0.88, 0.8), rough=0.3, sss=0.7, sss_r=(1, 0.95, 0.85), sss_s=1.5, coat=0.4)
    fast = glow("PulseFast", (0.45, 0.95, 1.0), 14.0)
    slow = glow("PulseSlow", (1.0, 0.55, 0.2), 10.0)
    L, seg, gapw = 320, 26.0, 2.0
    xs = {"race": (-7, 7), "myelin": (0, None), "bare": (None, 0)}[mode]
    T = N / FPS
    if xs[0] is not None:
        x = xs[0]
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.2, depth=L, location=(x, L / 2 - 40, 0),
                                            rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(axon)
        nodes = []
        y = -40.0
        while y < L - 40:
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.4, depth=seg - gapw, location=(x, y + seg / 2, 0),
                                                rotation=(math.pi / 2, 0, 0))
            s = bpy.context.object
            s.modifiers.new("B", "BEVEL").width = 1.2
            s.modifiers["B"].segments = 4
            s.data.materials.append(myel)
            for p in s.data.polygons:
                p.use_smooth = True
            nodes.append(y + seg)
            y += seg
        hop = max(1, int(SHOT.get("hop", 2)))                 # frames per node: the signal leaps
        for rep in range(0, N, hop * len(nodes) + int(0.6 * FPS)):
            for j, ny in enumerate(nodes):
                fr = 1 + rep + j * hop
                if fr > N:
                    break
                bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.7, location=(x, ny - gapw / 2, 0),
                                                 rotation=(math.pi / 2, 0, 0))
                ring = bpy.context.object
                ring.data.materials.append(fast)
                for f_, s_ in ((fr - 1, 0.01), (fr, 1.4), (fr + 5, 0.01)):
                    ring.scale = (s_, s_, s_)
                    ring.keyframe_insert("scale", frame=max(1, f_))
    if xs[1] is not None:
        x = xs[1]
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.7, depth=L, location=(x, L / 2 - 40, 0),
                                            rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(axon)
        crawl = float(SHOT.get("crawl", 5.0))                 # um per second on screen (~1/100 of the fast one)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.05, depth=6, location=(x, -30, 0),
                                            rotation=(math.pi / 2, 0, 0))
        band = bpy.context.object
        band.data.materials.append(slow)
        key_loc(band, [(1, (x, -30, 0)), (N, (x, -30 + crawl * T, 0))])
        linear(band)
    plasma_dust(150, ((-30, 30), (-50, 300), (-20, 20)), rgb=(0.4, 0.8, 1.0))
    area_light((20, -30, 30), (0, 20, 0), 6000, (1.0, 0.8, 0.6), 24)
    area_light((-30, 0, -5), (0, 20, 0), 2500, (0.3, 0.7, 1.0), 20)
    if portrait() and mode == "race":
        key_loc(cam, [(1, (3, -52, 46)), (N, (3, -14, 42))])
        key_loc(tgt, [(1, (0, 4, 0)), (N, (0, 42, 0))])
    elif portrait():
        key_loc(cam, [(1, (2, -26, 20)), (N, (2, 4, 18))])
        key_loc(tgt, [(1, (0, -4, 0)), (N, (0, 26, 0))])
    elif mode == "race":
        key_loc(cam, [(1, (34, -60, 22)), (N, (30, -20, 18))])
        key_loc(tgt, [(1, (0, -6, 0)), (N, (0, 30, 0))])
    else:
        key_loc(cam, [(1, (16, -30, 8)), (N, (14, 0, 7))])
        key_loc(tgt, [(1, (0, -14, 0)), (N, (0, 14, 0))])
    smooth(cam)
    smooth(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.6, 0.7)


# ---------------------------------------------------------------- 8. DNA on its spools (units: nm)
def _frame(path, i):
    a = path[max(0, i - 1)]
    b = path[min(len(path) - 1, i + 1)]
    t = (b - a).normalized()
    up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    n = t.cross(up).normalized()
    return t, n, t.cross(n)


def _dna_path(nucs, linker=7.0):
    """Centre line: 1.65 left-handed superhelical turns (radius ~4.2 nm, ~2.4 nm rise per turn) round each octamer,
    straight linker DNA between them."""
    pts = []
    for ci, (c, axis_rot) in enumerate(nucs):
        turns = 1.65
        n = int(turns * 60)
        loop = []
        for k in range(n + 1):
            th = -2 * math.pi * turns * k / n                 # negative = left-handed
            z = -1.98 + 2.4 * turns * k / n * (1 if True else 1)
            loop.append(Vector((4.2 * math.cos(th), 4.2 * math.sin(th), z)))
        R = axis_rot.to_matrix()
        loop = [c + R @ p for p in loop]
        if pts:
            a, b = pts[-1], loop[0]
            for k in range(1, 12):
                pts.append(a.lerp(b, k / 12))
        pts += loop
    out = [pts[0]]                                            # resample to even ~0.34 nm steps (one base pair)
    for p in pts[1:]:
        while (p - out[-1]).length >= 0.34:
            out.append(out[-1] + (p - out[-1]).normalized() * 0.34)
    return out


def shot_dna(cam, tgt):
    """Beads on a string: histone octamers (8 histones) each wrapped by DNA (two backbones + base pairs).
    Options: mode 'spool' (close, one nucleosome) | 'string' (pull back over the chain)."""
    from micro_anatomy import _tubes
    from mathutils import Euler
    world((0.004, 0.005, 0.014))
    mode = SHOT.get("mode", "spool")
    hist = [_mat(f"H{k}", c, rough=0.45, sss=0.6, sss_s=1.0, emit=c, emit_s=0.35) for k, c in
            enumerate(((0.95, 0.55, 0.25), (0.35, 0.7, 0.95), (0.9, 0.35, 0.5), (0.5, 0.85, 0.45)))]
    nucs = []
    for i in range(7):
        c = Vector((i * 13.0, math.sin(i * 1.7) * 6, (i % 2) * 5.0))
        nucs.append((c, Euler((random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), random.uniform(0, 6)))))
    for i, (c, rot) in enumerate(nucs):
        root = empty(f"oct{i}", c)
        root.rotation_euler = rot
        for k in range(8):                                    # two layers of four histones
            a = k % 4 * math.pi / 2 + (0.4 if k >= 4 else 0)
            p = (1.6 * math.cos(a), 1.6 * math.sin(a), -1.0 if k < 4 else 1.0)
            blob(f"h{i}_{k}", 1.5, p, (1.0, 1.0, 0.85), hist[k % 4], lump=0.14, lump_scale=1.6, subdiv=3, parent=root)
    h1 = _mat("H1", (0.75, 0.75, 0.78), rough=0.45, sss=0.5, emit=(0.8, 0.8, 0.85), emit_s=0.25)
    for i, (c, rot) in enumerate(nucs):                       # linker histone H1 where DNA enters and leaves
        R = rot.to_matrix()
        blob(f"h1_{i}", 1.1, tuple(c + R @ Vector((5.2, 0.0, 0.0))), (1.0, 1.3, 1.0), h1, lump=0.12, lump_scale=1.5,
             subdiv=3)
    path = _dna_path(nucs)
    s1, s2, rungs = [], [], []
    bases = [_mat(f"B{k}", c, rough=0.4, emit=c, emit_s=0.8) for k, c in
             enumerate(((1.0, 0.75, 0.2), (0.3, 0.9, 0.5), (1.0, 0.35, 0.35), (0.4, 0.6, 1.0)))]
    rung_sets = [[] for _ in range(4)]
    for i in range(len(path)):
        t, n, b = _frame(path, i)
        th = 2 * math.pi * i / 10.4                           # 10.4 base pairs per helical turn
        u1 = n * math.cos(th) + b * math.sin(th)
        u2 = n * math.cos(th + 2.4) + b * math.sin(th + 2.4)
        p1, p2 = path[i] + u1 * 1.0, path[i] + u2 * 1.0
        s1.append((tuple(p1), 0.22))
        s2.append((tuple(p2), 0.22))
        mid = p1.lerp(p2, 0.5)
        rung_sets[i % 4].append([(tuple(p1.lerp(mid, 0.12)), 0.11), (tuple(mid), 0.11)])
        rung_sets[(i + 2) % 4].append([(tuple(mid), 0.11), (tuple(p2.lerp(mid, 0.12)), 0.11)])
    bb = _mat("Backbone", (0.55, 0.68, 0.9), rough=0.3, sss=0.3, emit=(0.6, 0.8, 1.0), emit_s=0.12)
    anchor = empty("DNA")
    _tubes("bb1", [s1], bb, anchor, res=6, smooth=False)
    _tubes("bb2", [s2], bb, anchor, res=6, smooth=False)
    for k in range(4):
        _tubes(f"bp{k}", rung_sets[k], bases[k], anchor, res=2)
    soup_n = 160
    gm = glow("NDust", (0.4, 0.8, 1.0), 2.5)
    for i in range(soup_n):
        p = Vector((random.uniform(-30, 110), random.uniform(-40, 40), random.uniform(-30, 30)))
        blob(f"nd{i}", random.uniform(0.05, 0.18), p, (1, 1, 1), gm, lump=0, subdiv=1)
    area_light((-20, -40, 40), (40, 0, 0), 1.6e4, (1.0, 0.88, 0.75), 30)
    area_light((60, 40, -10), (40, 0, 0), 5e3, (0.4, 0.7, 1.0), 26)
    c0 = nucs[2][0]
    if mode == "spool":
        key_loc(cam, [(1, c0 + Vector((-14, -24, 10))), (N, c0 + Vector((6, -26, 6)))])
        key_loc(tgt, [(1, c0), (N, c0)])
        cam.data.dof.aperture_fstop = SHOT.get("fstop", 4.0)
    else:
        mid = nucs[3][0]
        key_loc(cam, [(1, c0 + Vector((-6, -26, 8))), (N, mid + Vector((10, -78, 34)))])
        key_loc(tgt, [(1, c0), (N, mid)])
        cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)
    smooth(cam)
    smooth(tgt)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- 9. the nucleus: 2 m of DNA in a few um
def shot_nucleus(cam, tgt):
    """A cell cut open, its nucleus packed with a tangle of chromatin; the camera dives in. Option: dive."""
    from micro_anatomy import _tubes
    world((0.006, 0.006, 0.016))
    cm = _mat("CellM", (0.6, 0.75, 0.9), rough=0.3, trans=0.6, alpha=0.18)
    cm.use_backface_culling = False
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=30)
    bpy.context.object.data.materials.append(cm)
    nm = _mat("NucEnv", (0.55, 0.4, 0.85), rough=0.35, trans=0.5, alpha=0.3, sss=0.3)
    nm.use_backface_culling = False
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=9)
    bpy.context.object.data.materials.append(nm)
    chrom = glow("Chromatin", (1.0, 0.55, 0.85), 3.5)
    strands = []
    for c in range(46):                                       # 46 chromosomes, each its own territory
        p = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        p = p.normalized() * random.uniform(0, 6.5)
        pts = []
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        for k in range(160):
            d = (d + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.7).normalized()
            q = p + d * 0.35
            if q.length > 8.3:
                d = -d
                q = p + d * 0.35
            p = q
            pts.append((tuple(p), 0.07))
        strands.append(pts)
    _tubes("chrom", strands, chrom, empty("Chr"), res=2, smooth=True)
    org = _mat("Organelle", (0.9, 0.5, 0.35), rough=0.4, sss=0.6)
    for i in range(30):
        p = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized() * random.uniform(12, 26)
        blob(f"org{i}", random.uniform(1.0, 2.2), p, (2.0, 1, 1), org, lump=0.1, subdiv=2)
    area_light((-40, -60, 50), (0, 0, 0), 1.5e4, (1.0, 0.9, 0.8), 40)
    area_light((50, 30, -20), (0, 0, 0), 5e3, (0.5, 0.7, 1.0), 30)
    if SHOT.get("dive", True):
        key_loc(cam, [(1, (30, -95, 40)), (N, (3, -16, 4))])
    else:
        key_loc(cam, [(1, (8, -30, 10)), (N, (4, -22, 6))])
    key_loc(tgt, [(1, (0, 0, 0)), (N, (0, 0, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)
    bloom(0.5, 0.8)


def shot_clot(cam, tgt):
    """A cut in a vessel wall: collagen exposed, platelets arrive, stick, turn spiky and pile up; fibrin threads grow
    across and trap red cells. Option: stage 'stick' | 'plug' | 'mesh' (how far along the shot starts)."""
    from micro_anatomy import _tubes
    world((0.03, 0.006, 0.005))
    off = {"stick": 0.0, "plug": 0.35, "mesh": 0.6}[SHOT.get("stage", "stick")] * N
    wm = wall_mat("Endo")
    for side in (-1, 1):                                      # the wall, torn between x = -5 and x = 5
        bpy.ops.mesh.primitive_cube_add(size=1, location=(side * 36, 0, -2))
        w_ = bpy.context.object
        w_.scale = (62, 120, 4)
        bv = w_.modifiers.new("B", "BEVEL")
        bv.width, bv.segments = 1.5, 5
        w_.data.materials.append(wm)
    col = _mat("Collagen", (0.95, 0.85, 0.6), rough=0.4, sss=0.5, emit=(1.0, 0.8, 0.4), emit_s=0.25)
    fib = []
    for k in range(26):
        y0 = random.uniform(-40, 40)
        fib.append([((random.uniform(-5, 5), y0 + j * 2.2, -3.5 + 0.6 * math.sin(j + k)), 0.45) for j in range(10)])
    _tubes("collagen", fib, col, empty("Col"), res=4, smooth=True)
    pm = _mat("PltS", (0.95, 0.8, 0.5), rough=0.4, sss=0.5, emit=(1.0, 0.75, 0.35), emit_s=0.35)
    flat, round_ = (1, 1, 0.35), (1.15, 1.15, 1.0)
    for i in range(70):
        dest = Vector((random.gauss(0, 3.5), random.uniform(-30, 30), random.uniform(0.5, 1.5) + abs(random.gauss(0, 2.5))))
        start = dest + Vector((-60 - random.uniform(0, 30), random.uniform(-6, 6), random.uniform(4, 14)))
        arrive = int(6 + i * (N * 0.9 / 70) - off)         # frame it reaches the cut (<= 1: already stuck)
        stuck = arrive <= 1
        o = blob(f"pl{i}", 1.3, dest if stuck else start, round_ if stuck else flat, pm, lump=0, subdiv=2)
        if not stuck:
            fa = min(N, arrive)
            key_loc(o, [(1, start), (fa, dest), (N, dest)])
            for fr, sc in ((1, flat), (fa, flat), (min(N, fa + 8), round_)):
                o.scale = sc
                o.keyframe_insert("scale", frame=fr)
        for j in range(5):                                    # spikes come out when it sticks
            d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.3, 1))).normalized()
            sp = blob(f"pls{i}_{j}", 0.35, tuple(d * 1.2), (1, 1, 3.0), pm, lump=0, subdiv=1, parent=o)
            sp.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            if not stuck:
                for fr, s_ in ((1, 0.01), (fa, 0.01), (min(N, fa + 10), 1.0)):
                    sp.scale = (s_, s_, 3.0 * s_)
                    sp.keyframe_insert("scale", frame=fr)
    f_mesh = int(N * 0.55 - off)
    fibrin_mesh(f_mesh)
    for i in range(22):                                       # red cells drift in and get caught in the mesh
        dest = Vector((random.uniform(-10, 10), random.uniform(-26, 26), random.uniform(2, 7)))
        start = dest + Vector((-70, random.uniform(-5, 5), random.uniform(3, 10)))
        o = rbc(f"tr{i}", start, _rand_rot())
        fa = f_mesh + int(i * N * 0.02)
        if fa <= 1:
            o.location = dest
        else:
            key_loc(o, [(1, start), (min(N, fa), dest), (N, dest)])
    plasma_dust(140, ((-80, 40), (-50, 50), (0, 30)))
    area_light((-30, -60, 50), (0, 0, 0), 1.4e4, (1.0, 0.86, 0.72), 30)
    area_light((40, 30, 20), (0, 0, 0), 5e3, (0.5, 0.7, 1.0), 24)
    key_loc(cam, [(1, (-34, -62, 34)), (N, (-20, -50, 24))])
    key_loc(tgt, [(1, (0, -4, 2)), (N, (0, 0, 2))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 6.3)
    bloom(0.4, 0.9)


def build(cam, tgt):
    import micro_body_v2 as V2                                 # 29 Nov council accuracy pass
    V2.bind(globals())
    globals().update(hero_cell=V2.hero_cell, fibrin_mesh=V2.fibrin_mesh)
    v2 = {"body_spleen": V2.shot_spleen, "body_chase": V2.shot_chase, "body_nerve": V2.shot_nerve,
          "body_nucleus": V2.shot_nucleus, "body_capillary": V2.shot_capillary, "body_arm": V2.shot_arm}
    if KIND in v2:
        return v2[KIND](cam, tgt)
    {"body_clot": shot_clot, "body_vessel": shot_vessel, "body_capillary": shot_capillary, "body_spleen": shot_spleen,
     "body_census": shot_census, "body_marrow": shot_marrow, "body_chase": shot_chase, "body_nerve": shot_nerve,
     "body_dna": shot_dna, "body_nucleus": shot_nucleus}[KIND](cam, tgt)
