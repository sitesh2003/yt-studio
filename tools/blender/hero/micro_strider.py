"""Water strider science shots for the hybrid Shorts (Blender + Cycles; the live-action hook is Veo).
First used by strider_skin (Why It Works + main + Hindi, one render). Look "cycles" (micro.py).

Sources (checked 12 Dec 2026):
- Gao & Jiang 2004, Nature 432:36: the legs carry thousands of oriented needle-shaped microsetae with fine nanogrooves
  that trap air, so the legs are strongly water-repellent; one leg can push about 15 times the insect's weight
  into the water before the surface breaks.
- Hu, Chan & Bush 2003, Nature 424:663: the strider rows with its middle legs and the momentum goes into
  hemispherical vortices shed under the surface (not into the capillary waves).

Kinds (prefix ws_):
  ws_pond   mode 'dimple'  low angle at the water line: each foot presses a dent, the bright-rimmed dark shadows below
            mode 'final'   high view of the pond: strider, dents and their shadows on the sand
            mode 'row'     under-water view: the middle legs sweep back, two half-ring whirlpools roll away behind
  ws_leg    mode 'hairs'   macro of one leg: thousands of slanted hairs, a silvery air layer, the water bent round it
  ws_load   mode 'load'    a cutaway of the water: one leg, the dent deepens as 1..15 strider bodies stack on it
Units: millimetres. Water surface at z = 0.
"""
import math
import random

from mathutils import Vector

KINDS = ("ws_pond", "ws_leg", "ws_load")
FLOOR = -9.0


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def M(name, base, rough=0.4, metal=0.0, trans=0.0, ior=1.45, coat=0.0, emit=None, es=0.0, alpha=1.0, sss=0.0):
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
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Subsurface Weight"].default_value = sss
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def water_mat():
    m = M("Water", (0.93, 0.98, 1.0), rough=0.0, trans=1.0, ior=1.333)
    return m


def sand_mat():
    m = bpy.data.materials.get("Sand")
    if m:
        return m
    m = bpy.data.materials.new("Sand")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 12.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.36, 0.28, 0.17, 1)
    ramp.color_ramp.elements[1].color = (0.74, 0.62, 0.42, 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 9.0
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def shadow_mat():
    """The dent's shadow on the sand. The dent is a lens: it bends light away from the middle (a dark core) into a
    bright halo round it. Spherical gradient: 1 at the centre, 0 at the edge; soft edges, see-through outside."""
    m = bpy.data.materials.get("DentShadow")
    if m:
        return m
    m = bpy.data.materials.new("DentShadow")
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeValToRGB")
    e = col.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.9, 0.66, 1)
    e[1].position, e[1].color = 0.30, (0.035, 0.03, 0.022, 1)
    e.new(0.07).color = (1.0, 0.9, 0.66, 1)
    e.new(0.16).color = (0.05, 0.045, 0.035, 1)
    al = nt.nodes.new("ShaderNodeValToRGB")              # how much of the shadow shows (soft outer edge)
    a_ = al.color_ramp.elements
    a_[0].position, a_[0].color = 0.0, (0, 0, 0, 1)
    a_[1].position, a_[1].color = 0.10, (0.85, 0.85, 0.85, 1)
    nt.links.new(grad.outputs["Fac"], col.inputs["Fac"])
    nt.links.new(grad.outputs["Fac"], al.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(col.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(al.outputs["Color"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def sky(strength=0.55, sun_tilt=22, sun_rot=30, sun_e=3.2, col=(0.42, 0.58, 0.85)):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(sun_tilt), 0, math.radians(sun_rot)))
    L = bpy.context.object.data
    L.energy = sun_e
    L.angle = math.radians(0.6)
    L.color = (1.0, 0.95, 0.86)
    return bpy.context.object


def sun_offset(sun, z_drop):
    """Where a point at the surface lands on the floor along the sun's rays (shadow position)."""
    d = sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    t = z_drop / max(0.2, -d.z)
    return Vector((d.x * t, d.y * t, 0))


def grid(name, size, subdiv, z=0.0, hole=None):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=subdiv, y_subdivisions=subdiv, size=size, location=(0, 0, z))
    o = bpy.context.object
    o.name = name
    if hole:
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        kill = [f for f in bm.faces if all(abs(v.co.x) < hole and abs(v.co.y) < hole for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    return o


def dent(water, at_obj, depth_keys, name):
    """A dent in the water under at_obj (an empty: its scale sets the dent's footprint), keyed [(frame, depth_mm)]."""
    tex = bpy.data.textures.new(name, "BLEND")
    tex.progression = "QUADRATIC_SPHERE"
    dm = water.modifiers.new(name, "DISPLACE")
    dm.texture = tex
    dm.texture_coords = "OBJECT"
    dm.texture_coords_object = at_obj
    dm.mid_level = 0.0
    dm.direction = "Z"
    for f, d in depth_keys:
        dm.strength = -d
        dm.keyframe_insert("strength", frame=f)
    return dm


def tube_curve(name, pts, r, mat, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.use_endpoint_u = True
    sp.order_u = 3
    for i, p in enumerate(sp.points):
        p.radius = 1.0 - 0.45 * i / max(1, len(pts) - 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


# leg layout (x to the side, y forward): root on the body, knee, foot start, foot end (feet lie on the water)
LEGS = {
    "front": [(0.55, 3.0, 2.1), (2.4, 5.2, 3.1), (2.6, 6.6, -0.12), (2.9, 7.8, -0.12)],
    "mid":   [(0.8, 0.9, 2.0), (6.5, 2.2, 4.6), (11.5, 0.6, -0.36), (14.6, -1.6, -0.36)],
    "hind":  [(0.7, -0.9, 1.9), (4.4, -3.8, 3.6), (6.4, -9.0, -0.32), (7.0, -12.4, -0.32)],
}
DEPTH = {"front": 0.35, "mid": 0.6, "hind": 0.55}


def strider(water, sun=None, row=None, shadows=True):
    """The insect on the water. row = (f_start, f_end) sweeps the middle legs back once. Returns the body root."""
    chit = M("Chitin", (0.05, 0.035, 0.025), rough=0.42, coat=0.6)
    belly = M("Belly", (0.62, 0.62, 0.66), rough=0.55, coat=0.2)          # the silvery hair coat underneath
    root = bpy.data.objects.new("StriderRoot", None)
    bpy.context.scene.collection.objects.link(root)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24, location=(0, 0.2, 2.1))
    body = bpy.context.object
    body.scale = (0.95, 4.6, 0.75)
    body.data.materials.append(chit)
    bpy.ops.object.shade_smooth()
    body.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=(0, 0.0, 1.75))
    under = bpy.context.object
    under.scale = (0.8, 4.0, 0.45)
    under.data.materials.append(belly)
    bpy.ops.object.shade_smooth()
    under.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, segments=32, ring_count=16, location=(0, 5.0, 2.3))
    head = bpy.context.object
    head.scale = (1.0, 1.3, 0.85)
    head.data.materials.append(chit)
    bpy.ops.object.shade_smooth()
    head.parent = root
    for s in (-1, 1):                                                       # eyes and antennae
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(s * 0.48, 5.3, 2.45))
        e = bpy.context.object
        e.data.materials.append(M("Eye", (0.12, 0.09, 0.07), rough=0.15, coat=1.0))
        bpy.ops.object.shade_smooth()
        e.parent = root
        tube_curve("ant", [(s * 0.25, 5.9, 2.5), (s * 0.8, 7.0, 2.9), (s * 1.3, 8.2, 2.7)], 0.05, chit, root)
    feet = []
    for leg, pts in LEGS.items():
        for s in (-1, 1):
            P = [(s * x, y, z) for x, y, z in pts]
            piv = bpy.data.objects.new(f"piv_{leg}{s}", None)                # the leg swings about its root
            bpy.context.scene.collection.objects.link(piv)
            piv.location = P[0]
            piv.parent = root
            loc = [Vector(p) - Vector(P[0]) for p in P]
            tube_curve(f"leg_{leg}{s}", [tuple(v) for v in loc], 0.16 if leg != "front" else 0.2, chit, piv)
            ft = bpy.data.objects.new(f"foot_{leg}{s}", None)
            bpy.context.scene.collection.objects.link(ft)
            mid = (loc[2] + loc[3]) / 2
            ft.location = mid
            ft.parent = piv
            seg = loc[3] - loc[2]
            ft.rotation_euler = (0, 0, math.atan2(seg.y, seg.x))
            ft.scale = (seg.length * 0.5 + 1.3, 1.25, 1.0)
            feet.append((leg, s, piv, ft))
            if row and leg == "mid":
                f0, f1 = row
                for f, a in ((1, 0), (f0, 0), (f0 + (f1 - f0) * 0.6, -0.62 * s), (f1, -0.62 * s), (f1 + 30, 0)):
                    piv.rotation_euler = (0, 0, a)
                    piv.keyframe_insert("rotation_euler", frame=int(f))
                smooth(piv)
    floor_drop = 0.0 - FLOOR
    for leg, s, piv, ft in feet:
        dent(water, ft, [(1, DEPTH[leg])], f"dent_{leg}{s}")
        if shadows and sun is not None:
            bpy.ops.mesh.primitive_circle_add(vertices=48, fill_type="NGON", radius=1.0)
            sh = bpy.context.object
            sh.name = f"shadow_{leg}{s}"
            sh.data.materials.append(shadow_mat())
            off = sun_offset(sun, floor_drop)
            sh.location = (off.x, off.y, FLOOR + 0.03)       # + the foot's x, y (offset copy below)
            sh.scale = (ft.scale.x * 1.2, ft.scale.y * 1.35, 1)   # a lens: the shadow is bigger than the dent
            c = sh.constraints.new("COPY_LOCATION")
            c.target = ft
            c.use_z = False
            c.use_offset = True
            r = sh.constraints.new("COPY_ROTATION")
            r.target = ft
            r.use_x = r.use_y = False
    return root, feet


def pond(sun):
    w = grid("Water", 70, 420)
    w.data.materials.append(water_mat())
    bpy.ops.object.shade_smooth()
    # the open pond round the dented patch: a true square ring that meets the patch edge exactly
    # (a coarse grid "with a hole" kept its 250 mm centre cell, doubling the surface and painting a black band)
    a, b = 35.0, 50000.0
    vs = [(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0), (-b, -b, 0), (b, -b, 0), (b, b, 0), (-b, b, 0)]
    fs = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new("WaterOuter")
    me.from_pydata(vs, [], fs)
    me.validate()
    outer = bpy.data.objects.new("WaterOuter", me)
    bpy.context.scene.collection.objects.link(outer)
    outer.data.materials.append(water_mat())
    f = grid("Sand", 400000, 2, z=FLOOR)
    f.data.materials.append(sand_mat())
    bank = M("Bank", (0.10, 0.22, 0.07), rough=0.8)       # the pond's far bank (as in the live-action hook)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=260, depth=120, location=(0, 0, 40), end_fill_type="NOTHING")
    bk = bpy.context.object
    bk.data.materials.append(bank)
    tex = bpy.data.textures.new("bankn", "CLOUDS")
    tex.noise_scale = 18
    dm = bk.modifiers.new("d", "DISPLACE")
    dm.texture = tex
    dm.strength = 25
    random.seed(3)
    peb = M("Pebble", (0.42, 0.38, 0.33), rough=0.6)
    for _ in range(60):                                                     # a few pebbles for scale
        r = random.uniform(0.3, 1.4)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r,
                                              location=(random.uniform(-60, 60), random.uniform(-60, 80), FLOOR + r * 0.3))
        o = bpy.context.object
        o.scale = (1, random.uniform(0.6, 1.2), random.uniform(0.4, 0.7))
        o.data.materials.append(peb)
        bpy.ops.object.shade_smooth()
    return w


def half_ring(name, R, r, mat, seg=48, ring=16):
    """A vortex ring cut in half by the water surface (Hu, Chan & Bush 2003: hemispherical vortices)."""
    verts, faces = [], []
    for i in range(seg + 1):
        u = math.pi + math.pi * i / seg                      # only the half below the surface (z < 0)
        for j in range(ring):
            v = 2 * math.pi * j / ring
            x = (R + r * math.cos(v)) * math.cos(u)
            z = (R + r * math.cos(v)) * math.sin(u)
            y = r * math.sin(v)
            verts.append((x, y, z))
    for i in range(seg):
        for j in range(ring):
            a = i * ring + j
            b = i * ring + (j + 1) % ring
            faces.append((a, b, b + ring, a + ring))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def vortex(at, f0, s):
    """A half ring shed at `at` (world) on frame f0, rolling backward (-y) and spreading; tracer beads circle its core."""
    glass = M("VortexCore", (0.3, 0.6, 1.0), rough=0.3, emit=(0.35, 0.75, 1.0), es=2.5)
    bead = M("Tracer", (0.8, 0.95, 1.0), emit=(0.6, 0.9, 1.0), es=5.0)
    R, r = 2.0, 0.26
    o = half_ring(f"vortex{s}", R, r, glass)
    o.rotation_euler = (0, 0, 0)
    for f, sc, y in ((1, 0.001, 0), (f0, 0.25, 0), (f0 + 20, 1.0, -5), (N, 1.35, -5 - (N - f0 - 20) * 0.22)):
        f = int(max(1, min(N, f)))
        o.scale = (sc, sc, sc)
        o.location = (at.x, at.y + y, 0.0)
        o.keyframe_insert("scale", frame=f)
        o.keyframe_insert("location", frame=f)
    # tracer beads: spin round the core (poloidal), riding along with the ring
    for k in range(10):
        u = math.pi + math.pi * (k + 0.5) / 10
        for j in range(3):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, segments=12, ring_count=6)
            b = bpy.context.object
            b.data.materials.append(bead)
            b.parent = o
            ph = 2 * math.pi * j / 3
            for fr in range(1, N + 1, 2):
                v = ph + 0.35 * max(0, fr - f0)
                rr = 0.75 + 0.15 * math.sin(v * 0.5)
                b.location = ((R + rr * math.cos(v)) * math.cos(u), rr * math.sin(v), (R + rr * math.cos(v)) * math.sin(u))
                b.keyframe_insert("location", frame=fr)
            b.hide_render = False


def shot_pond(cam, tgt):
    mode = SHOT.get("mode", "dimple")
    sun = sky()
    w = pond(sun)
    row = (int(N * 0.18), int(N * 0.42)) if mode == "row" else None
    root, feet = strider(w, sun, row=row, shadows=True)
    w.parent = root if mode == "row" else None                # the dents ride with the insect
    if mode == "row":
        f0, f1 = row
        for f, y in ((1, 0), (f0, 0), (f1, 9), (N, 15)):
            root.location = (0, y, 0)
            root.keyframe_insert("location", frame=f)
        smooth(root)
        for leg, s, piv, ft in feet:
            if leg == "mid":
                bpy.context.scene.frame_set(f1)
                at = ft.matrix_world.translation.copy()
                bpy.context.scene.frame_set(1)
                vortex(Vector((at.x, at.y - 1.0, 0)), f1, s)
        key_loc(cam, [(1, (30.0, -22.0, 11.0)), (N, (26.0, -12.0, 9.5))])
        key_loc(tgt, [(1, (0, -4, -2.0)), (N, (0, 5, -2.0))])
        cam.data.lens = 32
        cam.data.dof.aperture_fstop = 8
    elif mode == "dimple":
        key_loc(cam, [(1, (19.0, -27.0, 3.2)), (N, (14.5, -21.0, 2.2))])
        key_loc(tgt, [(1, (6.4, -10.0, -1.2)), (N, (6.6, -10.6, -1.6))])
        cam.data.lens = 50
        cam.data.dof.aperture_fstop = 6
    else:                                                     # final: the pond from above, dents and shadows
        key_loc(cam, [(1, (2.0, -12.0, 64.0)), (N, (1.5, -9.0, 48.0))])   # near-vertical: no pond edge in frame
        key_loc(tgt, [(1, (0, -2, FLOOR * 0.55)), (N, (0, -1, FLOOR * 0.6))])
        cam.data.lens = 40
        cam.data.dof.aperture_fstop = 11
    smooth(cam)
    smooth(tgt)


def shot_leg(cam, tgt):
    """Macro of a leg on the water: slanted microsetae and the trapped air layer (Gao & Jiang 2004)."""
    sky(strength=0.5, sun_tilt=35, sun_rot=60, sun_e=3.5)
    L = 30.0
    chit = M("Chitin", (0.05, 0.035, 0.025), rough=0.42, coat=0.6)
    hairm = M("Seta", (0.16, 0.12, 0.08), rough=0.3, coat=0.4)
    air = M("AirLayer", (0.92, 0.95, 1.0), rough=0.03, trans=1.0, ior=1.0 / 1.333)
    R = 1.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=L, location=(0, 0, R * 0.35), rotation=(0, math.radians(90), 0))
    leg = bpy.context.object
    leg.data.materials.append(chit)
    bpy.ops.object.shade_smooth()
    # hairs: one mesh of thin cones, each slanted ~25 degrees from the leg toward its tip
    random.seed(5)
    verts, faces = [], []
    n_h = 4200
    for i in range(n_h):
        x = random.uniform(-L / 2, L / 2)
        th = random.uniform(0, 2 * math.pi)
        n = Vector((0, math.cos(th), math.sin(th)))
        base = Vector((x, 0, R * 0.35)) + n * R
        d = (n * math.sin(math.radians(24)) + Vector((1, 0, 0)) * math.cos(math.radians(24))).normalized()
        ln = random.uniform(0.45, 0.7)
        side = d.cross(n).normalized()
        up = d.cross(side).normalized()
        k0 = len(verts)
        rad = 0.028
        for j in range(5):
            a = 2 * math.pi * j / 5
            verts.append(tuple(base + (side * math.cos(a) + up * math.sin(a)) * rad))
        verts.append(tuple(base + d * ln))
        for j in range(5):
            faces.append((k0 + j, k0 + (j + 1) % 5, k0 + 5))
    me = bpy.data.meshes.new("Setae")
    me.from_pydata(verts, [], faces)
    hs = bpy.data.objects.new("Setae", me)
    bpy.context.scene.collection.objects.link(hs)
    hs.data.materials.append(hairm)
    # the air layer held in the hairs (silvery under water)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R + 0.5, depth=L, location=(0, 0, R * 0.35), rotation=(0, math.radians(90), 0))
    a = bpy.context.object
    a.data.materials.append(air)
    bpy.ops.object.shade_smooth()
    a.hide_render = True                    # shown only through the water: see the clip plane below
    bpy.data.objects.remove(a)
    # the water bent down round the leg (a long dent), clear and refracting
    w = grid("Water", 80, 480)
    w.data.materials.append(water_mat())
    bpy.ops.object.shade_smooth()
    e = bpy.data.objects.new("trench", None)
    bpy.context.scene.collection.objects.link(e)
    e.scale = (L * 0.62, 3.6, 1)
    dent(w, e, [(1, 1.35)], "trench")
    f = grid("Sand", 400, 2, z=-14)
    f.data.materials.append(sand_mat())
    key_loc(cam, [(1, (9.0, -16.0, 4.2)), (N, (4.5, -8.5, 2.2))])
    key_loc(tgt, [(1, (2.0, 0, 0.6)), (N, (1.0, 0, 0.7))])
    cam.data.lens = 55
    cam.data.dof.aperture_fstop = 5.6
    smooth(cam)
    smooth(tgt)


def water_block(nx=200, ny=90, X=17.0, Y0=0.0, Y1=16.0, Z=-10.0, dmax=3.2, leg_y=(-1.0, 13.0), w=2.7):
    """A block of water cut open at y = Y0. Its top carries a shape key 'dent' (the full dent, dmax deep) shaped
    like a trench under a leg lying along y; the cut face shows the dent's profile."""
    import bmesh
    bm = bmesh.new()
    top = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = -X + 2 * X * i / nx
            y = Y0 + (Y1 - Y0) * j / ny
            top[i, j] = bm.verts.new((x, y, 0.0))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]))
    ring = [top[i, 0] for i in range(nx + 1)] + [top[nx, j] for j in range(1, ny + 1)] + \
           [top[i, ny] for i in range(nx - 1, -1, -1)] + [top[0, j] for j in range(ny - 1, 0, -1)]
    low = [bm.verts.new((v.co.x, v.co.y, Z)) for v in ring]
    n = len(ring)
    for k in range(n):
        bm.faces.new((ring[(k + 1) % n], ring[k], low[k], low[(k + 1) % n]))
    bm.faces.new(list(reversed(low)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("WaterBlock")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("WaterBlock", me)
    bpy.context.scene.collection.objects.link(o)
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="dent")
    y0, y1 = leg_y
    for v, kv in zip(me.vertices, sk.data):
        x, y, z = v.co
        if z > -0.001:
            along = 1.0
            kv.co.z = -dmax * math.exp(-(x / w) ** 2) * along
    for p in me.polygons:
        p.use_smooth = True
    return o, sk


def shot_load(cam, tgt):
    """A cutaway: one leg on a block of water; strider bodies stack on it one by one, 1..15 (Gao & Jiang 2004)."""
    sky(strength=0.45, sun_tilt=28, sun_rot=-35, sun_e=2.6, col=(0.10, 0.13, 0.18))
    bpy.ops.object.light_add(type="AREA", location=(-12, -20, 14), rotation=(math.radians(55), 0, math.radians(-30)))
    bpy.context.object.data.size, bpy.context.object.data.energy = 14, 1800
    bpy.ops.object.light_add(type="AREA", location=(14, 10, 6), rotation=(math.radians(-70), 0, math.radians(130)))
    bpy.context.object.data.size, bpy.context.object.data.energy = 10, 900
    chit = M("Chitin", (0.05, 0.035, 0.025), rough=0.42, coat=0.6)
    ghost = M("BodyGhost", (0.95, 0.55, 0.15), rough=0.35, coat=0.4, emit=(1.0, 0.55, 0.12), es=0.5)
    wm = M("WaterBlock", (0.30, 0.62, 0.95), rough=0.03, trans=0.75, ior=1.333)
    dmax = 3.2
    w, sk = water_block(dmax=dmax)
    w.data.materials.append(wm)
    steps = 15
    f_a, f_b = int(N * 0.10), int(N * 0.86)
    frames = [int(f_a + (f_b - f_a) * (i + 1) / steps) for i in range(steps)]
    base = 0.25 / dmax                                       # the insect's own weight already dents it a little
    keys = [(1, base)] + [(f, base + (1 - base) * (i + 1) / steps) for i, f in enumerate(frames)]
    for f, k in keys:
        sk.value = k
        sk.keyframe_insert("value", frame=f)
    # the leg lies along y in the trench, poking out of the cut face; it rides down with the dent
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.45, depth=15, location=(0, 6.0, 0), rotation=(math.radians(90), 0, 0))
    leg = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    leg.data.materials.append(chit)
    bpy.ops.object.shade_smooth()
    for f, k in keys:
        leg.location = (0, 6.0, 0.45 - dmax * k)
        leg.keyframe_insert("location", frame=f)
    # a small stand on the leg; each body that lands is one insect's weight
    def child(o, local):
        o.parent = leg
        o.matrix_parent_inverse.identity()
        o.location = local
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.12, depth=1.4)
    child(bpy.context.object, (0, -3.0, 1.1))
    bpy.context.object.data.materials.append(M("Pan", (0.85, 0.86, 0.9), rough=0.25, metal=0.8))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.7, depth=0.2)
    child(bpy.context.object, (0, -3.0, 1.85))
    bpy.context.object.data.materials.append(bpy.data.materials["Pan"])
    for i, f in enumerate(frames):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16)
        b = bpy.context.object
        b.data.materials.append(ghost)
        bpy.ops.object.shade_smooth()
        child(b, (0, -3.0, 2.25 + i * 0.62))
        z_rest = 2.25 + i * 0.62
        for fr, z, sc in ((1, 30, 0.001), (max(1, f - 7), 30, 0.001), (max(1, f - 6), 14, 1.0), (f, z_rest, 1.0)):
            b.location = (0, -3.0, z)
            b.scale = (1.3 * sc, 0.55 * sc, 0.3 * sc)
            b.keyframe_insert("location", frame=fr)
            b.keyframe_insert("scale", frame=fr)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 0), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(M("Back", (0.035, 0.045, 0.06), rough=0.7))
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -10.02))
    bpy.context.object.data.materials.append(sand_mat())
    key_loc(cam, [(1, (9.0, -25.0, 2.0)), (N, (7.0, -22.0, 4.5))])
    key_loc(tgt, [(1, (0, 2, -1.5)), (N, (0, 2, 2.0))])
    cam.data.lens = 36
    cam.data.dof.aperture_fstop = 11
    smooth(cam)
    smooth(tgt)


def build(cam, tgt):
    cam.data.clip_end = 600000
    if KIND == "ws_leg":
        return shot_leg(cam, tgt)
    if KIND == "ws_load":
        return shot_load(cam, tgt)
    return shot_pond(cam, tgt)
