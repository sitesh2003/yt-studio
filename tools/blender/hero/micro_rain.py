"""Why It Works long film (29 Nov 2026): "Why Don't Raindrops Hit Like Bullets?" - scenes for micro.py, look v2.

Physics and shapes:
  - terminal speeds of drops in still air (Gunn & Kinzer 1949, J Meteorol 6:243): ~4.0 m/s at 1 mm, ~6.5 m/s at
    2 mm, ~9.1 m/s at 5 mm;  speed vs time v(t) = vT tanh(g t / vT) (quadratic drag, textbook);
  - drag F = 1/2 rho C A v^2, terminal speed vT = sqrt(2 m g / (rho C A)) (OpenStax University Physics 6.4);
  - drop shape: spheres below ~1 mm radius, flattening to a 'hamburger bun' with a dent, then a bag that breaks up
    (USGS Water Science School; equilibrium axis ratio after Beard & Chuang 1987, J Atmos Sci 44:1509);
  - bag breakup of large drops into 1-4 mm fragments (Villermaux & Bossa 2009, Nature Physics 5:697).
Units: mm in the drop scenes, m in the skydiver scene.

Kinds: rain_fall, rain_shapes, rain_breakup, rain_graph, rain_skydiver, rain_density, rain_energy.
"""
import math
import random

import bmesh
from mathutils import Vector

KINDS = ("rain_fall", "rain_shapes", "rain_breakup", "rain_graph", "rain_skydiver", "rain_density", "rain_energy")


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


VT = {0.5: 2.06, 1.0: 4.03, 2.0: 6.49, 3.0: 8.06, 4.0: 8.83, 5.0: 9.09}     # Gunn & Kinzer 1949 (m/s)


def axis_ratio(d_mm):
    D = d_mm / 10.0
    return max(0.55, min(1.0, 1.0048 + 0.0057 * D - 2.628 * D ** 2 + 3.682 * D ** 3 - 1.677 * D ** 4))


def water_mat():
    m = bpy.data.materials.get("RainWater")
    if m:
        return m
    m = bpy.data.materials.new("RainWater")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.93, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (0.55, 0.8, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.08
    m["look_v2"] = 1
    return m


def drop(name, d_mm, loc=(0, 0, 0)):
    """A raindrop of equivalent diameter d (mm): its equilibrium shape - sphere when small, flattened base, and a
    dent in the base for the largest."""
    r = d_mm / 2.0
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r)
    ar = axis_ratio(d_mm)
    flat = max(0.0, (d_mm - 1.0) / 4.0)                       # 0 at 1 mm, 1 at 5 mm
    for v in bm.verts:
        x, y, z = v.co
        z *= ar
        if z < 0:                                             # the base flattens (air pressure from below)
            z *= 1.0 - 0.55 * flat
            rr = math.hypot(x, y) / r
            z += 0.18 * r * flat * max(0.0, 1 - rr * 1.6) ** 2 * (1 if d_mm >= 3.5 else 0)   # the dent
        s = 1.0 / math.sqrt(ar) ** 0.5                        # keep roughly the same volume
        v.co = (x * s, y * s, z)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(water_mat())
    return o


def arrow(name, base, direction, length, rgb, radius=0.12):
    """A force arrow (shaft + head) as one object whose length can be keyed through scale Z."""
    root = empty(name, base)
    root.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    m = glow(name + "M", rgb, 4.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=1.0, location=(0, 0, 0.5))
    sh = bpy.context.object
    sh.data.materials.append(m)
    sh.parent = root
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radius * 2.6, radius2=0, depth=radius * 5, location=(0, 0, 1.0))
    hd = bpy.context.object
    hd.data.materials.append(m)
    hd.parent = root
    root.scale = (1, 1, max(1e-3, length))
    return root, sh, hd


def key_arrow(root, frames_lengths):
    for fr, L in frames_lengths:
        root.scale = (1, 1, max(1e-3, L))
        root.keyframe_insert("scale", frame=fr)


def air_stream(n, box, up_speed, rgb=(0.65, 0.85, 1.0), s=(0.02, 0.06), around=None):
    """Air molecules streaming up past a falling object (its frame of reference); they part round it."""
    m = glow("AirM", rgb, 2.2)
    (x0, x1), (y0, y1), (z0, z1) = box
    T = N / FPS
    for i in range(n):
        p = Vector((random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1) - up_speed * T))
        o = blob(f"air{i}", random.uniform(*s), p, (1, 1, 4.0 if up_speed > 2 else 1.0), m, lump=0, subdiv=1)
        q = p + Vector((0, 0, up_speed * T))
        if around:
            c, R = around
            mid = (p + q) / 2
            d = Vector((mid.x - c[0], mid.y - c[1], 0))
            if d.length < R * 1.6:
                push = d.normalized() * (R * 1.6 - d.length) if d.length > 1e-4 else Vector((R, 0, 0))
                key_loc(o, [(1, p), (N // 2, mid + push), (N, q)])
                continue
        key_loc(o, [(1, p), (N, q)])
        linear(o)


def sky_world():
    world((0.12, 0.15, 0.2), 0.7)


# ---------------------------------------------------------------- 1. one drop: weight vs drag
def shot_fall(cam, tgt):
    """The camera falls with the drop. Weight (down, constant) and drag (up, grows as v^2) until they match.
    Options: d (mm, default 3), start 'rest' (drag grows from zero) | 'terminal' (already balanced), arrows (bool)."""
    sky_world()
    d = float(SHOT.get("d", 3.0))
    if SHOT.get("hail"):                                       # a hailstone: solid, layered ice (it cannot break up)
        ice = bpy.data.materials.get("Ice") or _ice()
        o = blob("hail", d / 2, (0, 0, 0), (1, 1, 0.96), ice, lump=d * 0.03, lump_scale=d * 0.2, subdiv=5)
    else:
        o = drop("drop", d)
    vt = VT.get(d, 8.06)
    L = 3.2 * d / 3.0                                         # weight arrow length on screen
    start = SHOT.get("start", "terminal")
    T = N / FPS
    tau = vt / 9.81                                            # time constant of the approach to terminal speed
    slow = float(SHOT.get("slow", 0.35))                       # shown slowed so the change can be seen
    if SHOT.get("arrows", True):
        w, _, _ = arrow("W", (0, 0, -d * 0.45), (0, 0, -1), L, (1.0, 0.75, 0.2), radius=0.09 * d / 3)
        dr, _, _ = arrow("D", (0, 0, d * 0.4), (0, 0, 1), L, (0.4, 0.85, 1.0), radius=0.09 * d / 3)
        keys = []
        for fr in range(1, N + 1, 3):
            t = (fr - 1) / FPS * slow
            v = vt if start == "terminal" else vt * math.tanh(t / tau)
            keys.append((fr, L * (v / vt) ** 2))
        key_arrow(dr, keys)
    up = 6.0 * d / 3.0 if start == "terminal" else 3.0 * d / 3.0
    air_stream(220, ((-6 * d / 3, 6 * d / 3), (-6 * d / 3, 6 * d / 3), (-8 * d / 3, 8 * d / 3)), up, around=((0, 0), d / 2))
    o.rotation_euler = (0, 0, 0)
    for fr in range(1, N + 1, 8):                              # a gentle wobble, as real drops oscillate
        o.scale = (1 + 0.02 * math.sin(fr * 0.4), 1 + 0.02 * math.sin(fr * 0.4 + 1), 1 - 0.02 * math.sin(fr * 0.4))
        o.keyframe_insert("scale", frame=fr)
    area_light((-6, -8, 10), (0, 0, 0), 180 * (d / 3) ** 2, (1.0, 0.96, 0.9), 6)
    area_light((8, 4, 2), (0, 0, 0), 70 * (d / 3) ** 2, (0.6, 0.8, 1.0), 6)
    sc = d / 3.0 * float(SHOT.get("dist", 1.5))
    key_loc(cam, [(1, (7 * sc, -14 * sc, 2 * sc)), (N, (5 * sc, -11 * sc, 1.2 * sc))])
    key_loc(tgt, [(1, (0, 0, 0))])
    smooth(cam)
    cam.data.clip_start = 0.01
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 4.0)
    bloom(0.4, 0.85)


# ---------------------------------------------------------------- 2. the line-up of shapes
def shot_shapes(cam, tgt):
    """Drops of 0.5, 1, 2, 3, 4 and 5 mm side by side at their real relative sizes and shapes; a teardrop outline
    appears first and is crossed out (option: teardrop)."""
    sky_world()
    sizes = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
    x = -11.0
    for s in sizes:
        x += s / 2 + 1.4
        drop(f"d{s}", s, (x, 0, 0))
        x += s / 2
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.03, depth=0.6, location=(x - s / 2, 0, -3.2))
        bpy.context.object.data.materials.append(glow("Tick", (0.9, 0.9, 1.0), 2.0))
    if SHOT.get("teardrop"):
        bm = bmesh.new()                                      # the cartoon teardrop everyone draws
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.4)
        for v in bm.verts:
            if v.co.z > 0:
                k = v.co.z / 1.4
                v.co.x *= (1 - k) ** 1.4
                v.co.y *= (1 - k) ** 1.4
                v.co.z *= 1.9
        me = bpy.data.meshes.new("tear")
        bm.to_mesh(me)
        bm.free()
        tear = bpy.data.objects.new("tear", me)
        SC.collection.objects.link(tear)
        tear.location = (0, -3, 4.5)
        tear.data.materials.append(_tear_mat())
        for fr, s_ in ((1, 1.0), (int(N * 0.4), 1.0), (int(N * 0.55), 0.0)):
            tear.scale = (s_, s_, s_)
            tear.keyframe_insert("scale", frame=fr)
    area_light((-8, -12, 12), (0, 0, 0), 600, (1.0, 0.96, 0.9), 10)
    area_light((10, 6, 3), (0, 0, 0), 220, (0.6, 0.8, 1.0), 10)
    key_loc(cam, [(1, (-2, -26, 4)), (N, (1, -22, 2.5))])
    key_loc(tgt, [(1, (0, 0, 0)), (N, (2, 0, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 11.0)
    bloom(0.4, 0.85)


def _ice():
    m = bpy.data.materials.new("Ice")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Transmission Weight"].default_value = 0.45
    b.inputs["IOR"].default_value = 1.31
    b.inputs["Subsurface Weight"].default_value = 0.4
    b.inputs["Subsurface Radius"].default_value = (0.8, 0.9, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")                    # growth layers: clear and cloudy shells
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.75, 0.85, 0.95, 1)
    mix.inputs["B"].default_value = (0.97, 0.98, 1.0, 1)
    nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    m["look_v2"] = 1
    return m


def _tear_mat():
    m = bpy.data.materials.get("Tear") or glow("Tear", (0.5, 0.75, 1.0), 1.2)
    return m


# ---------------------------------------------------------------- 3. bag breakup of a 6 mm drop
def shot_breakup(cam, tgt):
    """A 6 mm drop flattens, its middle is blown up into a thin bag with a thick rim, the bag bursts into a mist of
    tiny drops and the rim into a ring of 1-4 mm drops (Villermaux & Bossa 2009)."""
    sky_world()
    R = 3.0
    wm = water_mat()
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=R)
    me = bpy.data.meshes.new("big")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("big", me)
    SC.collection.objects.link(o)
    o.data.materials.append(wm)
    o.shape_key_add(name="Basis")
    k1 = o.shape_key_add(name="Pancake")
    k2 = o.shape_key_add(name="Bag")
    for v1, v2 in zip(k1.data, k2.data):
        x, y, z = v1.co
        rr = math.hypot(x, y) / R
        v1.co = (x * 1.55, y * 1.55, z * 0.32)
        # bag: thin dome blown upward from the middle, mass gathered in a rim torus
        rim = max(0.0, rr - 0.75) / 0.25
        h = (1 - rr ** 2) * 1.6 * R * (1 if z > -0.2 * R else 0.9)
        v2.co = (x * (2.4 - 0.4 * rim), y * (2.4 - 0.4 * rim), z * 0.12 + h)
    f1, f2, f3 = int(N * 0.25), int(N * 0.55), int(N * 0.62)
    for fr, a, b in ((1, 0, 0), (f1, 1, 0), (f2, 0, 1)):
        k1.value, k2.value = a, b
        k1.keyframe_insert("value", frame=fr)
        k2.keyframe_insert("value", frame=fr)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=f3)
    for i in range(170):                                      # the burst: bag mist (tiny) + rim drops (1-4 mm)
        rim = i < 26
        a = random.uniform(0, 6.28)
        p0 = Vector((math.cos(a) * 2.2 * R, math.sin(a) * 2.2 * R, 0)) if rim else \
            Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.2, 1))).normalized() * random.uniform(1, 2.2) * R * Vector((1, 1, 1.6))
        d = random.uniform(1.0, 4.0) if rim else random.uniform(0.15, 0.6)
        f = drop(f"frag{i}", d, tuple(p0))
        f.hide_render = True
        f.keyframe_insert("hide_render", frame=1)
        f.hide_render = False
        f.keyframe_insert("hide_render", frame=f3)
        out = (Vector((p0.x, p0.y, 0)).normalized() if rim else p0.normalized()) * random.uniform(3, 7)
        key_loc(f, [(f3, p0), (N, p0 + out + Vector((0, 0, random.uniform(-2, 3))))])
    area_light((-10, -14, 16), (0, 0, 2), 1100, (1.0, 0.96, 0.9), 14)
    area_light((14, 8, 4), (0, 0, 2), 400, (0.6, 0.8, 1.0), 12)
    air_stream(200, ((-14, 14), (-14, 14), (-14, 18)), 9.0)
    key_loc(cam, [(1, (14, -30, 9)), (N, (18, -36, 12))])
    key_loc(tgt, [(1, (0, 0, 1)), (N, (0, 0, 4))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)
    bloom(0.4, 0.85)


# ---------------------------------------------------------------- 4. speed against time: with air vs without
def shot_graph(cam, tgt):
    """Axes in 3D; the no-air line v = g t climbs straight off the top; the real drop's curve
    v = vT tanh(g t / vT) bends over to a flat ceiling at vT. Option: d (mm), noair (draw the straight line)."""
    from micro_anatomy import _tubes
    world((0.01, 0.012, 0.02))
    d = float(SHOT.get("d", 5.0))
    vt = VT.get(d, 9.09)
    tmax, vmax = 4.0, 20.0
    X, Y = 24.0, 14.0
    ax = glow("Axis", (0.85, 0.88, 0.95), 2.0)
    _tubes("axes", [[((0, 0, 0), 0.06), ((X, 0, 0), 0.06)], [((0, 0, 0), 0.06), ((0, 0, Y), 0.06)]], ax, empty("A"), res=3)
    ticks = [[((X * t / tmax, 0, -0.4), 0.04), ((X * t / tmax, 0, 0), 0.04)] for t in range(1, 5)]
    ticks += [[((-0.4, 0, Y * v / vmax), 0.04), ((0, 0, Y * v / vmax), 0.04)] for v in (5, 10, 15, 20)]
    _tubes("ticks", ticks, ax, empty("Tk"), res=2)
    _tubes("vtline", [[((0, 0, Y * vt / vmax), 0.03), ((X, 0, Y * vt / vmax), 0.03)]],
           glow("VtLine", (0.4, 0.85, 1.0), 1.0), empty("Vt"), res=2)
    def curve(name, fn, rgb, t_end):
        pts = []
        for i in range(121):
            t = t_end * i / 120
            v = fn(t)
            if v > vmax:
                break
            pts.append(((X * t / tmax, 0, Y * v / vmax), 0.13))
        o = _tubes(name, [pts], glow(name + "M", rgb, 5.0), empty(name + "E"), res=4, smooth=True)
        for fr, val in ((1, 0.0), (int(N * 0.85), 1.0)):
            o.data.bevel_factor_end = val
            o.data.keyframe_insert("bevel_factor_end", frame=fr)
        return o
    curve("real", lambda t: vt * math.tanh(9.81 * t / vt), (0.4, 0.85, 1.0), tmax)
    if SHOT.get("noair", True):
        curve("noair", lambda t: 9.81 * t, (1.0, 0.45, 0.3), tmax)
    area_light((-10, -20, 20), (X / 2, 0, Y / 2), 1500, (1.0, 0.95, 0.9), 16)
    key_loc(cam, [(1, (X * 0.42, -36, Y * 0.48)), (N, (X * 0.5, -32, Y * 0.5))])
    key_loc(tgt, [(1, (X * 0.48, 0, Y * 0.45))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 16.0)
    bloom(0.5, 0.8)


# ---------------------------------------------------------------- 5. the skydiver (units: m)
def _mannequin(name, pose):
    """A physics mannequin 1.8 m tall: one smooth metaball body (torso, pelvis, neck, limbs with elbows and knees,
    hands, feet) plus a helmet. pose 'belly' (stable spread, face down) or 'head' (head-down dive)."""
    root = empty(name)
    mb = bpy.data.metaballs.new(name + "MB")
    mb.resolution, mb.render_resolution, mb.threshold = 0.05, 0.022, 0.6

    def el(co, r, sz=(1, 1, 1)):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co, e.radius = co, r
        e.size_x, e.size_y, e.size_z = sz
        e.stiffness = 2.0

    def limb(pts, r0, r1, n=14):
        r0, r1 = r0 * 1.45, r1 * 1.45                          # metaball radius > visible radius at threshold 0.6
        for (a_, b_), (ra, rb) in zip(zip(pts, pts[1:]), ((r0, (r0 + r1) / 2), ((r0 + r1) / 2, r1))):
            A, B = Vector(a_), Vector(b_)
            for k in range(n + 1):
                t = k / n
                el(tuple(A.lerp(B, t)), ra + (rb - ra) * t)
    if pose == "belly":                                       # body along +Y, face down (-Z), limbs spread and bent
        el((0, 0.45, 0), 0.28, (1.15, 1.25, 0.75)); el((0, 0.1, 0), 0.26, (1.05, 0.9, 0.7)); el((0, 0.72, -0.02), 0.1)
        head = (0, 0.86, -0.04)
        for sx in (1, -1):
            limb([(sx * 0.2, 0.62, 0), (sx * 0.48, 0.72, 0.1), (sx * 0.62, 0.98, 0.14)], 0.06, 0.045)
            el((sx * 0.64, 1.05, 0.15), 0.05, (0.8, 1.2, 0.5)) if False else el((sx * 0.64, 1.05, 0.15), 0.075, (0.8, 1.2, 0.5))  # hand
            limb([(sx * 0.11, -0.05, 0), (sx * 0.3, -0.45, 0.06), (sx * 0.38, -0.78, 0.3)], 0.085, 0.055)
            el((sx * 0.38, -0.84, 0.38), 0.055, (0.8, 1.4, 0.6))                    # foot
    else:                                                     # head-down: body along -Z, arms tight to the body
        el((0, 0, -0.45), 0.28, (1.15, 0.75, 1.25)); el((0, 0, -0.1), 0.26, (1.05, 0.7, 0.9)); el((0, 0, -0.72), 0.1)
        head = (0, 0, -0.86)
        for sx in (1, -1):
            limb([(sx * 0.2, 0, -0.62), (sx * 0.24, 0.03, -0.32), (sx * 0.2, 0.05, -0.05)], 0.06, 0.045)
            el((sx * 0.2, 0.05, 0.0), 0.05, (0.8, 0.5, 1.2))
            limb([(sx * 0.1, 0, 0.05), (sx * 0.12, 0, 0.47), (sx * 0.1, 0.02, 0.88)], 0.085, 0.055)
            el((sx * 0.1, 0.06, 0.94), 0.055, (0.8, 1.4, 0.6))
    body = bpy.data.objects.new(name + "Body", mb)
    SC.collection.objects.link(body)
    body.data.materials.append(_mat_suit())
    body.parent = root
    hm = bpy.data.materials.get("Helmet") or glow("Helmet", (0.92, 0.92, 0.95), 0.2)
    blob(name + "helmet", 0.135, head, (1, 1.05, 1), hm, lump=0, subdiv=4, parent=root)
    return root


def _mat_suit():
    return bpy.data.materials.get("Suit") or _suit()


def _suit():
    m = bpy.data.materials.new("Suit")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.42, 0.12, 1)
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Sheen Weight"].default_value = 0.5
    return m


def shot_skydiver(cam, tgt):
    """Belly-down (more area, ~200 km/h) beside head-down (less area, ~350 km/h) (OpenStax College Physics 5.2);
    weight and drag arrows on each; air streaming up past them. Option: only 'belly' | 'head'."""
    sky_world()
    only = SHOT.get("only")
    xs = {"belly": -1.6, "head": 1.6}
    for pose, x in xs.items():
        if only and only != pose:
            continue
        mq = _mannequin(pose, pose)
        mq.location = (x if not only else 0, 0, 0)
        w, _, _ = arrow(pose + "W", (mq.location.x, 0, -0.35), (0, 0, -1), 1.3, (1.0, 0.75, 0.2), radius=0.04)
        dr, _, _ = arrow(pose + "D", (mq.location.x, 0, 0.3), (0, 0, 1), 1.3, (0.4, 0.85, 1.0), radius=0.04)
    air_stream(260, ((-4, 4), (-2, 2), (-4, 4)), 6.0 if not only else 5.0, s=(0.006, 0.018))
    area_light((-4, -6, 6), (0, 0, 0), 600, (1.0, 0.96, 0.9), 4)
    area_light((5, 3, 1), (0, 0, 0), 200, (0.6, 0.8, 1.0), 4)
    key_loc(cam, [(1, (2.5, -6.0, 3.8)), (N, (1.6, -5.0, 3.0))])
    key_loc(tgt, [(1, (0, 0, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)
    bloom(0.4, 0.85)


# ---------------------------------------------------------------- 6. thin air vs dense air
def shot_density(cam, tgt):
    """Two columns of air: dense (sea level, many molecules) and thin (high up, few). The same 3 mm drop falls a
    little faster through the thin column (vT ~ 1/sqrt(rho))."""
    sky_world()
    gm = glow("Mol", (0.65, 0.85, 1.0), 2.4)
    for x, n in ((-6, 420), (6, 150)):
        for i in range(n):
            p = (x + random.uniform(-3.5, 3.5), random.uniform(-3, 3), random.uniform(-10, 10))
            blob(f"m{x}_{i}", 0.06, p, (1, 1, 1), gm, lump=0, subdiv=1)
    for x, v in ((-6, 1.0), (6, 1.25)):
        o = drop(f"dd{x}", 3.0, (x, 0, 9))
        key_loc(o, [(1, (x, 0, 9)), (N, (x, 0, 9 - 12 * v))])
        linear(o)
    area_light((-8, -14, 14), (0, 0, 0), 900, (1.0, 0.96, 0.9), 12)
    key_loc(cam, [(1, (0, -30, 2)), (N, (0, -27, 1))])
    key_loc(tgt, [(1, (0, 0, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 11.0)
    bloom(0.4, 0.85)


# ---------------------------------------------------------------- 7. where the energy goes
def shot_energy(cam, tgt):
    """A drop at terminal speed: it keeps losing height, so energy has to go somewhere - into the air: a swirling
    wake of air molecules that glow warmer behind it."""
    sky_world()
    d = 3.0
    drop("drop", d)
    w, _, _ = arrow("W", (0, 0, -1.4), (0, 0, -1), 3.2, (1.0, 0.75, 0.2), radius=0.09)
    dr, _, _ = arrow("D", (0, 0, 1.2), (0, 0, 1), 3.2, (0.4, 0.85, 1.0), radius=0.09)
    cold = glow("AirCold", (0.6, 0.85, 1.0), 2.0)
    warm = glow("AirWarm", (1.0, 0.55, 0.25), 6.0)
    for i in range(260):                                      # wake: molecules swirl in vortices above the drop
        ring = random.uniform(0.8, 2.2)
        a0 = random.uniform(0, 6.28)
        zc = random.uniform(1.5, 12)
        p = Vector((ring * math.cos(a0), ring * math.sin(a0), 1.6 + zc % 10.0))
        o = blob(f"w{i}", random.uniform(0.07, 0.14), p, (1, 1, 1), warm if zc % 10.0 < 5 else cold, lump=0, subdiv=1)
        for fr in range(1, N + 1, 6):
            t = (fr - 1) / FPS
            a = a0 + t * (2.5 / ring)
            o.location = (ring * math.cos(a), ring * math.sin(a), 1.6 + (zc + 1.8 * t) % 10.0)   # the wake trails just above
            o.keyframe_insert("location", frame=fr)
    air_stream(160, ((-6, 6), (-6, 6), (-8, 8)), 6.0, around=((0, 0), d / 2))
    area_light((-6, -8, 10), (0, 0, 0), 180, (1.0, 0.96, 0.9), 6)
    area_light((8, 4, 2), (0, 0, 0), 70, (0.6, 0.8, 1.0), 6)
    key_loc(cam, [(1, (8, -14, 4)), (N, (6, -12, 6))])
    key_loc(tgt, [(1, (0, 0, 1)), (N, (0, 0, 2.5))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.4, 0.85)


def build(cam, tgt):
    {"rain_fall": shot_fall, "rain_shapes": shot_shapes, "rain_breakup": shot_breakup, "rain_graph": shot_graph,
     "rain_skydiver": shot_skydiver, "rain_density": shot_density, "rain_energy": shot_energy}[KIND](cam, tgt)
