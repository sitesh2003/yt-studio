"""The story cast (17 Dec 2026): our own soft 3D toy-style Indian characters, built in code, with faces that act.

Why not the MakeHuman people: tested 17 Dec 2026, they look like game characters in jeans. A family story needs a saree,
a shirt, a bindi and a face that reads on a phone. Everything here is ours (no kit, no likeness of anyone, not modelled
on any other channel's characters).

    a = toon("sudha", SUDHA, loc, turn)
    arm(a, "R", [(1, (x, y, z)), (30, (...))])      # wrist targets in the character's own space, metres
    mood(a, [(1, "calm"), (40, "shock")]); blink(a, N); nod(a, [(1, 0, 0, 0), (20, 8, 0, 0)])
    grip(a, "R", [(1, "relax"), (30, "hold")])      # finger poses; bake_hands and bake_mouth run once at the end
Own space: +z up, the character faces -y. Head centre z = 1.22, shoulders 0.87, hands hang at about 0.47.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

SKIN = {"a": (0.50, 0.245, 0.13), "b": (0.42, 0.195, 0.10), "c": (0.56, 0.29, 0.165), "d": (0.36, 0.17, 0.09)}

SUDHA = dict(kind="saree", skin="a", hair="bun", hair_rgb=(0.030, 0.024, 0.022), grey=True, cloth=(0.86, 0.40, 0.02),
             trim=(0.50, 0.02, 0.10), blouse=(0.50, 0.02, 0.10), bindi=True, lash=True)
BETA = dict(kind="shirt", skin="b", hair="short", hair_rgb=(0.012, 0.010, 0.010), cloth=(0.02, 0.30, 0.34),
            trim=(0.85, 0.85, 0.8), legs=(0.035, 0.05, 0.11), glasses=True)
PADOSI = dict(kind="shirt", skin="d", hair="bald", hair_rgb=(0.16, 0.15, 0.145), cloth=(0.78, 0.74, 0.62),
              trim=(0.5, 0.45, 0.35), legs=(0.16, 0.10, 0.06), moustache=True, wide=1.16)
OFFICER = dict(kind="saree", skin="c", hair="bun", hair_rgb=(0.012, 0.010, 0.010), cloth=(0.03, 0.12, 0.42),
               trim=(0.75, 0.75, 0.8), blouse=(0.80, 0.80, 0.85), bindi=True, lash=True, glasses=True)
THUG = dict(kind="shirt", skin="b", hair="hood", hair_rgb=(0.012, 0.010, 0.010), cloth=(0.055, 0.055, 0.07),
            trim=(0.12, 0.12, 0.14), legs=(0.02, 0.02, 0.025))

# mood -> brow raise (m), brow tilt (deg, + worried, - angry), mouth curve (-1 sad .. +1 smile), mouth open, eye open
MOODS = {"calm": (0, 2, 0.35, 0, 1.0), "happy": (0.012, 3, 1.0, 0.45, 0.82), "worry": (0.012, 17, -0.7, 0.0, 1.05),
         "shock": (0.035, 10, -0.35, 0.85, 1.28), "firm": (-0.006, -9, 0.0, 0.0, 0.88), "sly": (0.004, -15, 0.85, 0.0, 0.62),
         "sad": (0.006, 20, -1.0, 0.0, 0.74), "proud": (0.014, 2, 0.9, 0.0, 0.8)}


def mat(name, rgb, rough=0.5, metal=0.0, sss=0.0, coat=0.0, emit=0.0, fabric=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.03
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    if fabric:                                             # a woven surface: fine bump and soft sheen
        b.inputs["Sheen Weight"].default_value = 0.35
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 260 * fabric
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.22
        bp.inputs["Distance"].default_value = 0.002
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def link(o, parent, m=None):
    if not o.users_collection:
        bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    if m:
        o.data.materials.append(m)
    if o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent, e.location = parent, loc
    return e


def ball(name, r, loc, m, parent, seg=40, rot=(0, 0, 0)):
    """An ellipsoid with radii r (a number or 3 numbers)."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
    o.location, o.rotation_euler = loc, rot
    return link(o, parent, m)


def torus(name, R, r, loc, rot, m, parent):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=56, minor_segments=12)
    t = bpy.context.object
    t.name, t.location, t.rotation_euler = name, loc, rot
    return link(t, parent, m)


def grid(name, rows, m, parent, closed=False, thick=0.0):
    """A surface from rows of points; closed joins each row into a ring."""
    n = len(rows[0])
    me = bpy.data.meshes.new(name)
    f = []
    for i in range(len(rows) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    me.from_pydata([tuple(p) for r in rows for p in r], [], f)
    o = link(bpy.data.objects.new(name, me), parent, m)
    if thick:
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset = thick, 0
    return o


def tube(name, pts, rad, m, parent, res=10):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", rad, 4, True
    cu.resolution_u = res
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (*p, 1)
    sp.use_endpoint_u, sp.order_u = True, min(4, len(pts))
    return link(bpy.data.objects.new(name, cu), parent, m)


# ------------------------------------------------------------------ body shapes
def _prof(prof, z):
    if z <= prof[0][0]:
        return prof[0][1]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z <= z1:
            t = (z - z0) / (z1 - z0)
            return r0 + (r1 - r0) * t * t * (3 - 2 * t)
    return prof[-1][1]


SAREE = [(0.03, 0.285), (0.25, 0.262), (0.48, 0.262), (0.62, 0.212), (0.76, 0.222), (0.86, 0.195), (0.93, 0.125),
         (0.98, 0.075), (1.02, 0.07)]
TORSO = [(0.40, 0.205), (0.50, 0.215), (0.64, 0.205), (0.78, 0.222), (0.87, 0.200), (0.935, 0.125), (0.98, 0.078),
         (1.02, 0.07)]
DEPTH = 0.80


def _surf(prof, th, z, off=0.0, wide=1.0):
    """A point on the body: th = 0 faces front (-y), +th turns to the character's left (+x)."""
    r = _prof(prof, z) * wide + off
    return Vector((r * math.sin(th), -r * DEPTH * math.cos(th), z))


def _ring(n):
    return [2 * math.pi * j / n for j in range(n)]


def _saree(root, c, nm, SAREE=SAREE, waist=0.64, top=0.945, over=None):
    cl = mat(nm + "Saree", c["cloth"], 0.55, fabric=1.0)
    tr = mat(nm + "Trim", c["trim"], 0.4, fabric=1.0)
    gold = mat("Zari", (0.83, 0.52, 0.12), 0.28, 0.9)
    bl = mat(nm + "Blouse", c["blouse"], 0.55, fabric=1.0)

    def pleat(th, z):
        low = 1 - (z - 0.03) / 0.61
        th = (th + math.pi) % (2 * math.pi) - math.pi
        front = math.exp(-((th - 0.08) / 0.42) ** 2)
        return 0.013 * front * math.sin(th * 46) * (0.35 + 0.65 * low) + 0.006 * (1 - front) * math.sin(th * 13 + 1) * low
    zs = [0.03 + (waist - 0.03) * i / 69 for i in range(70)]              # the waistband stands just proud of the blouse
    grid(nm + "Skirt", [[_surf(SAREE, th, z, pleat(th, z) * min(1, (waist + 0.005 - z) / 0.12) + 0.007 * ease((z - 0.45) / 0.12)) for th in _ring(220)] for z in zs], cl, root, closed=True)
    for k, (z0, z1, mm) in enumerate(((0.03, 0.085, tr), (0.09, 0.103, gold))):      # the border at the hem
        grid(f"{nm}Hem{k}", [[_surf(SAREE, th, z, 0.003 + pleat(th, z)) for th in _ring(220)]
                             for z in [z0 + (z1 - z0) * i / 4 for i in range(5)]], mm, root, closed=True)
    grid(nm + "Choli", [[_surf(SAREE, th, waist - 0.04 + (top + 0.005 - waist + 0.04) * i / 24) for th in _ring(96)] for i in range(25)], bl, root, closed=True)
    # the pallu: from the right hip, across the chest, over the left shoulder, hanging down the back
    front = [_surf(SAREE, -1.5 + 2.28 * i / 43, waist - 0.04 + (top - 0.01 - waist + 0.04) * (i / 43) ** 1.25, 0.016) for i in range(44)]
    film = over is not None
    over = over or [Vector((0.135, -0.045, 0.952)), Vector((0.142, 0.0, 0.960)), Vector((0.142, 0.055, 0.948))]
    back = [_surf(SAREE, math.pi * 0.80, top - 0.045 - 0.60 * k / 19, 0.022) for k in range(20)]
    spine, nf = front + over + back, len(front)
    wid = [0.12 + 0.02 * math.sin(i * 0.3) - 0.035 * max(0, i - 34) / 9 for i in range(nf)] + [0.080] * 3 + [0.085 + 0.06 * k / 19 for k in range(20)]
    if film:                                                         # it starts as a tuck at the waist, not as a corner
        wid = [w * (0.25 + 0.75 * ease(i / 9)) for i, w in enumerate(wid)]
    rows = []
    for i, p in enumerate(spine):
        tan = (spine[min(len(spine) - 1, i + 1)] - spine[max(0, i - 1)]).normalized()
        nrm = Vector((0.25, 0, 1)) if nf <= i < nf + 3 else Vector((p.x, p.y / DEPTH, 0.0))
        side = tan.cross(nrm.normalized()).normalized()
        row = []
        for j in range(25):
            u = j / 24 * 2 - 1
            q = p + side * u * wid[i]
            if not nf <= i < nf + 3:                                 # lie on the body, then fold like cloth
                q = _surf(SAREE, math.atan2(q.x, -q.y / DEPTH), min(q.z, top), 0.015 + 0.006 * math.sin(u * 11 + i * 0.12))
            row.append(q)
        rows.append(row)
    for nm2, j0, j1, mm in (("Pallu", 2, 22, cl), ("PalluA", 0, 2, tr), ("PalluB", 22, 24, tr)):
        grid(nm + nm2, [r[j0:j1 + 1] for r in rows], mm, root, thick=0.007)
    return bl


def _shirt(root, c, nm):
    w = c.get("wide", 1.0)
    cl = mat(nm + "Shirt", c["cloth"], 0.6, fabric=1.0)
    tr = mat(nm + "Trim", c["trim"], 0.5)
    lg = mat(nm + "Legs", c["legs"], 0.7, fabric=1.0)
    grid(nm + "Torso", [[_surf(TORSO, th, z, 0.004 * math.sin(6 * th + z * 20) * (1 - i / 49), w) for th in _ring(120)]
                        for i, z in enumerate([0.40 + 0.55 * i / 49 for i in range(50)])], cl, root, closed=True)
    ball(nm + "Hip", (0.200 * w, 0.160 * w, 0.06), (0, 0, 0.415), lg, root)
    leg = [(0.04, 0.085), (0.2, 0.092), (0.36, 0.105), (0.46, 0.11)]
    for s in (-1, 1):
        grid(f"{nm}Leg{s}", [[Vector((s * 0.105 * w + _prof(leg, z) * math.cos(t), _prof(leg, z) * math.sin(t), z)) for t in _ring(48)]
                             for z in [0.04 + 0.42 * i / 20 for i in range(21)]], lg, root, closed=True)
        ball(f"{nm}Shoe{s}", (0.085, 0.14, 0.055), (s * 0.105 * w, -0.045, 0.045), mat(nm + "Shoe", (0.04, 0.025, 0.02), 0.35), root)
    if c["hair"] != "hood":                                          # collar and a button line
        for s in (-1, 1):
            ball(f"{nm}Collar{s}", (0.062, 0.016, 0.034), (s * 0.058, -0.100 * w, 0.945), cl, root, 24, (0.5, s * 0.62, s * 0.35))
        for k in range(5):
            ball(f"{nm}Btn{k}", (0.010, 0.005, 0.010), _surf(TORSO, 0, 0.50 + 0.095 * k, 0.004, w), tr, root, 16)
    else:
        for s in (-1, 1):
            tube(f"{nm}String{s}", [_surf(TORSO, s * 0.16, z, 0.008) for z in (0.90, 0.84, 0.77, 0.71)], 0.006, tr, root)
    return cl


# ------------------------------------------------------------------ head
HR = Vector((0.262, 0.238, 0.262))


def _cheek(z):
    return 1.0 + 0.07 * math.exp(-((z + 0.09) / 0.10) ** 2) - 0.05 * max(0, z / HR.z)


def _face_y(x, z):
    """The front surface of the head at face height z (head space)."""
    k = 1 - (x / (HR.x * _cheek(z))) ** 2 - (z / HR.z) ** 2
    return -HR.y * math.sqrt(max(0.0, k))


MZ = -0.128


def _lips(w, h, cv, n=24):
    """Upper and lower lip lines: half width w, opening h (the jaw drops, so most of it goes down), curve cv."""
    up, lo = [], []
    for k in range(n + 1):
        u = k / n * 2 - 1
        z0 = MZ + cv * 0.027 * (u * u - 0.45)
        o = (1 - u * u) ** 0.62 if abs(u) < 1 else 0.0
        up.append((w * u, z0 + 0.22 * h * o))
        lo.append((w * u, z0 - 0.78 * h * o))
    return up, lo


def _mouth(a, c, nm):
    """A real mouth: a ring of lip, a dark inside, upper teeth and a tongue, all morphing together (17 Dec 2026)."""
    h = a["head"]
    SHAPES = {"Basis": (0.056, 0, 0.0), "smile": (0.066, 0, 1.0), "sad": (0.052, 0, -1.0), "open": (0.058, 0.092, 0.0),
              "wide": (0.071, 0.010, 0.10), "round": (0.030, 0.030, 0.0)}
    on = lambda x, z, d: Vector((x, _face_y(x, z) - d, z))

    def lip(w, hh, cv):
        up, lo = _lips(w, hh, cv)
        path = up + lo[::-1][1:-1]
        ctr = Vector((0, MZ - 0.28 * hh))
        rows = []
        m = len(path)
        for k in range(m + 1):
            x, z = path[k % m]
            x0, z0 = path[(k - 1) % m]
            x1, z1 = path[(k + 1) % m]
            t = Vector((x1 - x0, z1 - z0))
            t = t.normalized() if t.length > 1e-6 else Vector((1, 0))
            nn = Vector((-t.y, t.x))
            r = 0.0062 * (0.75 + 0.45 * (1 - (x / max(w, 1e-3)) ** 2)) * (1.12 if z < ctr.y else 1.0)
            rows.append([on(x + nn.x * r * math.cos(q), z + nn.y * r * math.cos(q), 0.004 + r * math.sin(q)) for q in _ring(10)])
        return rows

    def between(f0, f1, d):
        def go(w, hh, cv):
            up, lo = _lips(w, hh, cv)
            return [[on(x, z + (zl - z) * (f0(hh) + (f1(hh) - f0(hh)) * q / 6), d) for (x, z), (_, zl) in zip(up, lo)] for q in range(7)]
        return go
    rgb = (0.36, 0.045, 0.05) if c.get("lash") else tuple(v * 0.50 for v in SKIN[c["skin"]])
    parts = [("Lip", lip, mat(nm + "LipC", rgb, 0.36, coat=0.2), True),
             ("MouthIn", between(lambda q: 0.0, lambda q: 1.0, 0.0022), mat("MouthIn", (0.055, 0.004, 0.006), 0.6), False),
             ("Teeth", between(lambda q: 0.04, lambda q: 0.30, 0.0036), mat("Teeth", (0.86, 0.84, 0.79), 0.25), False),
             ("Tongue", between(lambda q: 0.70, lambda q: 1.0, 0.0034), mat("Tongue", (0.52, 0.10, 0.10), 0.35), False)]
    a["mouth"] = []
    for k, fn, m, ring in parts:
        o = grid(nm + k, fn(*SHAPES["Basis"]), m, h, closed=ring)
        for key, v in SHAPES.items():
            sk_ = o.shape_key_add(name=key)
            for q, p in zip(sk_.data, [p for r in fn(*v) for p in r]):
                q.co = p
        a["mouth"].append(o)


def _head(a, c, nm):
    h = a["head"]
    sk = mat(nm + "Skin", SKIN[c["skin"]], 0.46, sss=0.35)
    hair = mat(nm + "Hair", c["hair_rgb"], 0.36, coat=0.15)
    o = ball(nm + "Head", tuple(HR), (0, 0, 0), sk, h, 64)
    for v in o.data.vertices:
        v.co.x *= _cheek(v.co.z)
    for s in (-1, 1):
        ball(f"{nm}Ear{s}", (0.030, 0.045, 0.058), (s * 0.262, 0.015, -0.01), sk, h, 24)
    ball(nm + "Nose", (0.034, 0.036, 0.030), (0, _face_y(0, -0.035) - 0.012, -0.035), sk, h, 24)
    a["eyes"], a["pupils"], a["brows"] = [], [], []
    white = mat("EyeWhite", (0.86, 0.86, 0.84), 0.18, coat=0.6)
    iris = mat("Iris", (0.045, 0.018, 0.008), 0.12, coat=1.0)
    dark = mat("Pupil", (0.003, 0.003, 0.003), 0.08, coat=1.0)
    spark = mat("Spark", (1, 1, 1), 0.2, emit=1.4)
    for s in (-1, 1):
        x, z = s * 0.094, 0.030
        e = empty(f"{nm}Eye{s}", h, (x, _face_y(x, z) + 0.012, z))
        e.rotation_euler.z = s * 0.28
        ball(f"{nm}White{s}", (0.050, 0.026, 0.058), (0, 0, 0), white, e, 32)
        g = empty(f"{nm}Gaze{s}", e)
        ball(f"{nm}Iris{s}", (0.031, 0.012, 0.036), (0, -0.019, 0), iris, g, 32)
        ball(f"{nm}Pup{s}", (0.018, 0.008, 0.021), (0, -0.0262, 0), dark, g, 24)
        ball(f"{nm}Spk{s}", (0.0075, 0.004, 0.0085), (-0.010, -0.0318, 0.013), spark, g, 16)
        # the lash line rides on the eye, so a blink closes to a dark curve
        tube(f"{nm}Lash{s}", [(0.054 * math.sin(t), -0.026 * abs(math.cos(t)) ** 0.5 - 0.002, 0.060 * math.cos(t))
                              for t in [-1.25 + 2.5 * i / 8 for i in range(9)]], 0.0055 if c.get("lash") else 0.0038,
             mat("Lash", (0.008, 0.006, 0.006), 0.5), e)
        a["eyes"].append(e)
        a["pupils"].append(g)
        bx, bz = s * 0.096, 0.118
        b = empty(f"{nm}Brow{s}", h, (bx, _face_y(bx, bz) - 0.006, bz))
        b.rotation_euler.z = s * 0.30
        tube(f"{nm}BrowT{s}", [(-0.045, 0.004, -0.008), (-0.015, 0, 0.006), (0.018, 0, 0.006), (0.046, 0.004, -0.008)],
             0.0068 if c.get("lash") else 0.0095, hair, b)
        a["brows"].append((b, s, bz))
    _mouth(a, c, nm)
    if c.get("bindi"):
        ball(nm + "Bindi", (0.013, 0.005, 0.013), (0, _face_y(0, 0.100) - 0.002, 0.100), mat("Bindi", (0.55, 0.005, 0.012), 0.35), h, 20)
        gold = mat("Gold", (0.90, 0.58, 0.16), 0.2, 1.0)
        for s in (-1, 1):                                            # jhumka earrings
            ball(f"{nm}Stud{s}", 0.011, (s * 0.287, -0.005, -0.055), gold, h, 16)
            ball(f"{nm}Jh{s}", (0.019, 0.019, 0.020), (s * 0.287, -0.005, -0.088), gold, h, 20)
        ball(nm + "Nath", 0.0055, (0.030, _face_y(0.03, -0.04) - 0.018, -0.038), gold, h, 12)
        tube(nm + "Chain", [(0.092 * math.sin(t), -0.085 * math.cos(t) - 0.015, 0.962 - 0.045 * math.cos(t))
                            for t in [-1.5 + 3 * i / 10 for i in range(11)]], 0.0045, gold, a["body"])
    if c.get("glasses"):
        rim = mat("Frames", (0.02, 0.018, 0.018), 0.25, coat=0.5)
        y0 = _face_y(0, 0.03)
        for s in (-1, 1):
            torus(f"{nm}Rim{s}", 0.072, 0.0055, (s * 0.094, _face_y(0.094, 0.03) - 0.034, 0.022), (math.pi / 2, 0, s * 0.22), rim, h)
            tube(f"{nm}Temple{s}", [(s * 0.164, -0.222, 0.03), (s * 0.255, -0.13, 0.035), (s * 0.280, 0.0, 0.03)], 0.0045, rim, h)
        tube(nm + "Bridge", [(-0.024, y0 - 0.022, 0.03), (0, y0 - 0.028, 0.038), (0.024, y0 - 0.022, 0.03)], 0.005, rim, h)
    if c.get("moustache"):
        for s in (-1, 1):
            ball(f"{nm}Mo{s}", (0.042, 0.014, 0.015), (s * 0.034, _face_y(0.034, -0.082) - 0.004, -0.082), hair, h, 24, (0, s * 0.28, s * 0.14))
    _hair(h, c, nm, hair)


def _cap(name, h, m, limit, puff=1.06, parting=False, ridge=0.006):
    """Hair as a shell over the skull: limit(angle) = how far down it comes (head-space z) at each angle round the head."""
    rows = []
    for i in range(34):
        ring = []
        for th in _ring(140):
            ph = math.acos(max(-1, min(1, limit(th) / (HR.z * puff)))) * i / 33
            k = (1 - 0.022 * (i / 33) ** 8) * (1 + ridge * math.sin(th * 34) * math.sin(ph))
            x = HR.x * _cheek(HR.z * puff * math.cos(ph)) * puff * math.sin(ph) * math.sin(th) * k
            y = -HR.y * puff * math.sin(ph) * math.cos(th) * k
            z = HR.z * puff * math.cos(ph)
            if parting and y < 0.12:
                z -= 0.013 * math.exp(-(x / 0.012) ** 2)
            ring.append(Vector((x, y, z)))
        rows.append(ring)
    return grid(name, rows, m, h, closed=True)


def _hair(h, c, nm, m):
    def step(th, a0, w):                                             # 0 at the front, 1 past angle a0 + w (pi = back)
        return min(1, max(0, (abs((th + math.pi) % (2 * math.pi) - math.pi) - a0) / w))
    if c["hair"] == "bun":
        _cap(nm + "Cap", h, m, lambda th: 0.165 - 0.20 * step(th, 0.50, 0.9) - 0.10 * step(th, 1.7, 1.0), 1.055, True)
        ball(nm + "Bun", (0.125, 0.105, 0.115), (0, 0.262, 0.045), m, h, 40)
        g = torus(nm + "Gajra", 0.122, 0.021, (0, 0.268, 0.045), (math.pi / 2, 0, 0), mat("Gajra", (0.86, 0.85, 0.76), 0.6), h)
        g.modifiers.new("ss", "SUBSURF").render_levels = 2           # a string of white flowers round the bun
        dt = g.modifiers.new("d", "DISPLACE")
        tx = bpy.data.textures.new(nm + "Fl", "VORONOI")
        tx.noise_scale = 0.02
        dt.texture, dt.strength, dt.texture_coords = tx, 0.014, "LOCAL"
        if c.get("grey"):                                            # grey streaks at the temples
            gm = mat("GreyHair", (0.42, 0.41, 0.40), 0.4)
            for s in (-1, 1):
                for k in range(4):
                    a0 = 0.50 + 0.13 * k
                    tube(f"{nm}Grey{s}{k}", [(s * HR.x * 1.066 * math.sin(p) * math.sin(a0 + p * 0.25),
                                              -HR.y * 1.066 * math.sin(p) * math.cos(a0 + p * 0.25), HR.z * 1.062 * math.cos(p))
                                             for p in [0.35 + 0.55 * i / 7 for i in range(8)]], 0.0042, gm, h)
    elif c["hair"] == "short":
        _cap(nm + "Cap", h, m, lambda th: 0.135 + 0.02 * math.sin(th * 2 + 0.5) - 0.17 * step(th, 0.75, 0.6) - 0.10 * step(th, 1.8, 0.8),
             1.085, ridge=0.012)
        for k in range(6):                                           # thick soft locks swept to one side
            x = -0.135 + 0.054 * k
            ball(f"{nm}Fr{k}", (0.050, 0.040, 0.085), (x + 0.02, -0.165 + 1.9 * x * x, 0.212 - 1.3 * x * x), m, h, 28, (-0.85, 0.55 - 2.0 * x, 0))
    elif c["hair"] == "bald":                                        # a fringe of hair round the sides
        for s in (-1, 1):
            ball(f"{nm}Side{s}", (0.045, 0.135, 0.085), (s * 0.225, 0.075, 0.045), m, h, 32)
        ball(nm + "Back", (0.20, 0.07, 0.09), (0, 0.195, 0.025), m, h, 32)
    elif c["hair"] == "hood":
        cl = mat(nm + "Shirt", c["cloth"], 0.6, fabric=1.0)
        _cap(nm + "Fr", h, m, lambda th: 0.12 - 0.10 * step(th, 0.7, 0.5), 1.05)
        rows = []
        for i in range(40):                                          # the hood: an open shell from the face round to the back
            ph = 0.95 + (math.pi - 0.95) * i / 39
            r = math.sin(ph)
            rows.append([Vector((0.345 * r * math.cos(b), -0.335 * math.cos(ph) - 0.02, 0.350 * r * math.sin(b) + 0.005)) for b in _ring(72)])
        grid(nm + "Hood", rows, cl, h, closed=True, thick=0.02)
        torus(nm + "HoodRim", 0.285, 0.020, (0, -0.215, 0.005), (math.pi / 2, 0, 0), cl, h)


# ------------------------------------------------------------------ the whole character
CAST = []                                                            # everyone in this shot, for the final bake


def toon(nm, c, loc=(0, 0, 0), turn=0.0):
    a = {"name": nm, "c": c, "moods": [(1, "calm")]}
    CAST.append(a)
    a["root"] = empty(nm + "Root", None, loc)
    a["root"].rotation_euler.z = turn
    a["body"] = empty(nm + "Body", a["root"])
    a["neck"] = empty(nm + "Neck", a["body"], (0, 0, 1.22))
    a["head"] = empty(nm + "HeadE", a["neck"])
    sk = mat(nm + "Skin", SKIN[c["skin"]], 0.46, sss=0.35)
    grid(nm + "NeckM", [[Vector((0.068 * math.cos(t), 0.062 * math.sin(t), z)) for t in _ring(32)] for z in (0.90, 0.95, 1.0, 1.04)],
         sk, a["body"], closed=True)
    a["sleeve"] = _saree(a["body"], c, nm) if c["kind"] == "saree" else _shirt(a["body"], c, nm)
    _head(a, c, nm)
    a["arms"] = {}
    for s, side in ((1, "L"), (-1, "R")):
        _arm_parts(a, s, side, sk)
        arm(a, side, [(1, (s * 0.30, -0.05, 0.47))])
    mood(a, [(1, "calm")])
    return a


UP, LO = 0.225, 0.215


def _limb(name, r0, r1, ln, m, parent):
    """A tapered capsule along +z."""
    ring = lambda r, z: [Vector((r * math.cos(t), r * math.sin(t), z)) for t in _ring(32)]
    q = [math.pi / 2 * i / 8 for i in range(9)]
    rows = [ring(max(0.0005, r0 * math.sin(p)), -r0 * math.cos(p)) for p in q]
    rows += [ring(r0 + (r1 - r0) * i / 12, ln * i / 12) for i in range(1, 12)]
    rows += [ring(max(0.0005, r1 * math.cos(p)), ln + r1 * math.sin(p)) for p in q]
    return grid(name, rows, m, parent, closed=True)


def _arm_parts(a, s, side, sk):
    nm, c = a["name"], a["c"]
    u, l, w = (empty(f"{nm}{k}{side}", a["body"]) for k in ("Up", "Lo", "Wr"))
    saree, hood = c["kind"] == "saree", c["hair"] == "hood"
    _limb(f"{nm}UpM{side}", 0.050, 0.042, UP, sk if saree else a["sleeve"], u)
    _limb(f"{nm}SlM{side}", 0.064, 0.056, UP * (0.55 if saree else 0.98), a["sleeve"], u)
    _limb(f"{nm}LoM{side}", 0.042, 0.033, LO, a["sleeve"] if hood else sk, l)
    if not saree:
        _limb(f"{nm}CuffM{side}", 0.054, 0.048, LO * (0.86 if hood else 0.35), a["sleeve"], l)
    ball(f"{nm}Palm{side}", (0.022, 0.045, 0.050), (0, 0, 0.040), sk, w, 32)
    ball(f"{nm}Heel{side}", (0.021, 0.024, 0.032), (-s * 0.006, 0.026, 0.030), sk, w, 24)          # the base of the thumb
    nail = mat(nm + "Nail", (0.50, 0.03, 0.05) if c.get("lash") else tuple(min(1, v * 1.55) for v in SKIN[c["skin"]]), 0.2, coat=0.7)
    fin = []
    for k, (ln, rr) in enumerate(((0.93, 1.0), (1.03, 1.02), (0.97, 1.0), (0.80, 0.90))):          # index, middle, ring, little
        par, at, js = w, (0, 0.0335 - 0.0222 * k, 0.074 - 0.004 * abs(k - 1.2)), []
        for q, (L_, r0, r1) in enumerate(((0.032, 0.0118, 0.0108), (0.024, 0.0107, 0.0100), (0.017, 0.0099, 0.0086))):
            e = empty(f"{nm}J{side}{k}{q}", par, at)
            _limb(f"{nm}F{side}{k}{q}", r0 * rr, r1 * rr, L_ * ln, sk, e)
            js.append(e)
            par, at = e, (0, 0, L_ * ln)
        ball(f"{nm}Nail{side}{k}", (0.0026, 0.0062 * rr, 0.0085), (s * 0.0078 * rr, 0, 0.0135), nail, e, 16)
        fin.append(js)
    tb = empty(f"{nm}TJ{side}0", w, (-s * 0.010, 0.036, 0.022))
    tb.rotation_mode = "QUATERNION"
    _limb(f"{nm}T{side}0", 0.0150, 0.0122, 0.034, sk, tb)
    t2 = empty(f"{nm}TJ{side}1", tb, (0, 0, 0.034))
    t2.rotation_mode = "QUATERNION"
    _limb(f"{nm}T{side}1", 0.0121, 0.0100, 0.024, sk, t2)
    ball(f"{nm}NailT{side}", (0.0070, 0.0028, 0.0098), (0, 0.0092, 0.020), nail, t2, 16)
    if c.get("bindi"):
        for k in range(3):                                           # bangles
            torus(f"{nm}Bangle{side}{k}", 0.041, 0.0045, (0, 0, LO - 0.030 - 0.013 * k), (0, 0, 0),
                  mat("Gold", (0.90, 0.58, 0.16), 0.2, 1.0) if k != 1 else mat(nm + "Bg", c["trim"], 0.2, coat=0.6), l)
    a["arms"][side] = dict(s=s, u=u, l=l, w=w, fin=fin, th=(tb, t2))
    a.setdefault("grips", {})[side] = [(1, "relax")]


# curl of index, middle, ring, little finger, then how far the thumb closes over the palm, then finger spread
POSE = {"relax": (0.24, 0.30, 0.35, 0.40, 0.30, 0.2), "open": (0.02, 0.0, 0.02, 0.05, 0.0, 1.0), "flat": (0.08, 0.08, 0.10, 0.12, 0.15, 0.3),
        "hold": (0.10, 0.11, 0.13, 0.16, 1.0, 0.1), "take": (0.16, 0.14, 0.16, 0.20, 0.25, 0.5), "fist": (0.95, 1.0, 1.0, 1.0, 0.9, 0.0),
        "point": (0.02, 0.92, 1.0, 1.0, 0.9, 0.0), "two": (0.0, 0.0, 1.0, 1.0, 1.0, 0.8), "one": (0.0, 0.98, 1.0, 1.0, 1.0, 0.0),
        "wrap": (0.62, 0.66, 0.70, 0.74, 0.95, 0.0), "clasp": (0.45, 0.48, 0.50, 0.52, 0.5, 0.0), "claw": (0.42, 0.45, 0.48, 0.5, 0.35, 1.0)}


def grip(a, side, keys):
    """keys = [(frame, pose name)]: the pose is reached ON that frame."""
    a["grips"][side] = keys


def bake_hands(a, n):
    """The fingers move joint by joint: each starts a moment after the last, and none is ever perfectly still."""
    if a.get("film"):
        import film_rig
        return film_rig.bake_hands(a, n)
    for side, A in a["arms"].items():
        s, ks = A["s"], []
        for i, (f, p) in enumerate(a["grips"][side]):
            if i and f - 9 > ks[-1][0]:
                ks.append((f - 9, *ks[-1][1:]))
            ks.append((f, *POSE[p]))
        d0, d1 = Vector((-s * 0.30, 0.80, 0.55)).normalized(), Vector((-s * 0.50, -0.40, 0.95)).normalized()
        for f in range(1, n + 4, 2):
            for k, js in enumerate(A["fin"]):
                v = _lin(ks, f - 0.9 * k)
                c = v[k] + 0.025 * math.sin(f / 13.0 + k * 1.3 + s)
                for q, (e, mx) in enumerate(zip(js, (72, 88, 58))):
                    e.rotation_euler = (math.radians((1.5 - k) * -4.5 * v[5]) if q == 0 else 0, math.radians(-s * mx * c), 0)
                    e.keyframe_insert("rotation_euler", frame=f)
            t = _lin(ks, f)[4] + 0.02 * math.sin(f / 15.0 + s)
            d = d0.lerp(d1, max(0, min(1, t))).normalized()
            tb, t2 = A["th"]
            tb.rotation_quaternion = d.to_track_quat("Z", "Y")
            tb.keyframe_insert("rotation_quaternion", frame=f)
            ax = Vector((0, 0, 1)).rotation_difference(tb.rotation_quaternion.inverted() @ Vector((s * 0.05, -0.10, 1.0)).normalized())
            t2.rotation_quaternion = ax.__class__().slerp(ax, 0.55 * max(0, t))
            t2.keyframe_insert("rotation_quaternion", frame=f)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def track(keys, f):
    """Smooth value between keyed tuples at frame f."""
    if f <= keys[0][0]:
        return Vector(keys[0][1])
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            return Vector(v0).lerp(Vector(v1), ease((f - f0) / max(1, f1 - f0)))
    return Vector(keys[-1][1])


def arm(a, side, keys, point=None, palm=None, flare=0.6):
    """Two-bone reach, baked each frame. point = [(f, direction)] the fingers point along;
    palm = [(f, direction)] the palm faces (default: inwards, towards the body)."""
    if a.get("film"):
        import film_rig
        return film_rig.arm(a, side, keys, point, palm, flare)
    A = a["arms"][side]
    s = A["s"]
    sh = Vector((s * 0.190 * a["c"].get("wide", 1.0), 0.0, 0.868))
    for o in (A["u"], A["l"], A["w"]):
        o.animation_data_clear()
        o.rotation_mode = "QUATERNION"
    prev = {}
    for f in range(keys[0][0], keys[-1][0] + 1):
        d = track(keys, f) - sh
        L = min(d.length, (UP + LO) * 0.995)
        d = d.normalized()
        T = sh + d * L
        ca = (UP ** 2 + L ** 2 - LO ** 2) / (2 * UP * L)
        pole = Vector((s * flare, 0.45, -0.75))                      # elbows fall down, out and a little back
        pole = (pole - d * pole.dot(d)).normalized()
        el = sh + d * UP * ca + pole * UP * math.sqrt(max(0.0, 1 - ca ** 2))
        fd = Vector(track(point, f)).normalized() if point else (T - el).normalized()
        for o, p, q in ((A["u"], sh, el - sh), (A["l"], el, T - el), (A["w"], T, fd)):
            zq = q.normalized().to_track_quat("Z", "Y")
            if o is A["w"]:
                z = q.normalized()                                   # hand space: z = fingers, the palm faces -s * x
                x = -s * Vector(track(palm, f) if palm else (-s, -0.15, 0.1))
                x = (x - z * x.dot(z)).normalized()
                zq = Matrix((x, z.cross(x), z)).transposed().to_quaternion()
            if o.name in prev and prev[o.name].dot(zq) < 0:
                zq.negate()
            prev[o.name] = zq.copy()
            o.location, o.rotation_quaternion = p, zq
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)


def mood(a, keys, dur=7):
    """keys = [(frame, mood)]: hold each mood, change over `dur` frames."""
    if a.get("film"):
        import film_rig
        return film_rig.mood(a, keys, dur)
    ks = []
    for i, (f, m) in enumerate(keys):
        if i:
            ks.append((max(1, f - dur), keys[i - 1][1]))
        ks.append((f, m))
    for f, m in ks:
        up, tilt, cv, op, eye = MOODS[m]
        for b, s, bz in a["brows"]:
            b.location.z = bz + up
            b.rotation_euler.y = math.radians(s * tilt)
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
        for e in a["eyes"]:
            e.scale.z = eye
            e.keyframe_insert("scale", frame=f)
    a["moods"], a["mood_keys"] = keys, ks


def _mood_at(a, f):
    return [m for k, m in a["moods"] if k <= max(f, a["moods"][0][0])][-1]


def talk(a, *_):
    """Kept so old calls still work: lips now follow the spoken words (bake_mouth)."""


VOW = {"ा": (1.0, 0.10, 0), "आ": (1.0, 0.10, 0), "ॉ": (0.75, 0, 0.45), "ऑ": (0.75, 0, 0.45), "ि": (0.26, 0.85, 0), "ी": (0.28, 1.0, 0), "इ": (0.26, 0.85, 0),
       "ई": (0.28, 1.0, 0), "े": (0.45, 0.85, 0), "ए": (0.45, 0.85, 0), "ै": (0.62, 0.65, 0), "ऐ": (0.62, 0.65, 0), "ु": (0.12, 0, 0.95), "ू": (0.12, 0, 1.0),
       "उ": (0.12, 0, 0.95), "ऊ": (0.12, 0, 1.0), "ो": (0.36, 0, 0.90), "ओ": (0.36, 0, 0.90), "ौ": (0.55, 0, 0.70), "औ": (0.55, 0, 0.70), "अ": (0.62, 0.15, 0),
       "ृ": (0.25, 0.5, 0), "ँ": None, "ं": None}


EN_VOW = {"a": (0.95, 0.15, 0), "e": (0.45, 0.85, 0), "i": (0.28, 0.95, 0), "o": (0.40, 0, 0.90), "u": (0.14, 0, 1.0), "y": (0.28, 0.9, 0)}


def syllables_en(w):
    """26 Dec 2026: an English word as mouth shapes, from its letters: each vowel group opens the mouth, b/m/p shut the lips
    first, f/v bite, w rounds. Close enough for a 3D cast at phone size (the hits' characters move no better)."""
    import re
    w = w.lower()
    out = []
    for m in re.finditer(r"([^aeiouy]*)([aeiouy]+)", w):
        cons, vow = m.group(1), m.group(2)
        if vow == "e" and m.end() == len(w) and out:                 # silent final e
            continue
        shut = bool(cons) and cons[-1] in "bmp"
        v = EN_VOW[vow[0]]
        if "w" in cons or vow in ("oo", "ou", "ow"):
            v = (0.20, 0, 1.0)
        elif cons[-1:] in ("f", "v"):
            v = (0.18, 0.5, 0)
        out.append([shut, v])
    return out or [[False, (0.4, 0.2, 0)]]


def syllables(w):
    """A written Hindi word as mouth shapes: [(starts with the lips shut, (open, wide, round))]."""
    if w and w.isascii():
        return syllables_en(w)
    out = []
    i = 0
    while i < len(w):
        ch = w[i]
        if ch in VOW and VOW[ch] and not out or ch in "आअइईउऊएऐओऔऑ":
            out.append([False, VOW[ch]])
        elif "क" <= ch <= "ह":
            shut = ch in "पफबभम"
            j = i + 1
            if j < len(w) and w[j] == "़":
                j += 1
            if j < len(w) and w[j] == "्":                           # a joined consonant shares the next vowel
                i = j + 1
                if shut:
                    out.append([True, (0.05, 0, 0)])
                continue
            v = VOW.get(w[j]) if j < len(w) else None
            last = j >= len(w)
            out.append([shut, v or ((0.14, 0.1, 0) if last and len(out) else (0.58, 0.15, 0))])
        i += 1
    return out or [[False, (0.4, 0.2, 0)]]


def speech_keys(words, a0, fps):
    """words (this character's, this shot) -> [(frame, open, wide, round)]."""
    ks = []
    for w in words:
        f0, f1 = (w["start"] - a0) * fps + 1, (w["end"] - a0) * fps + 1
        sy = [q for t in w["text"].split() for q in syllables(t.strip("।,.?!"))]
        st = (f1 - f0) / len(sy)
        if not ks or f0 - ks[-1][0] > 5:
            ks += [(f0 - 2.5, 0, 0, 0)]
        for k, (shut, v) in enumerate(sy):
            b = f0 + st * k
            if shut:
                ks.append((b, 0, 0.05, 0.1))
            ks.append((b + st * (0.50 if shut else 0.40), *v))
            if not shut and st > 3.5:                                # the jaw comes part of the way back between sounds
                ks.append((b + st * 0.92, v[0] * 0.40, v[1] * 0.7, v[2] * 0.7))
        ks.append((f1 + 2.5, 0.03, 0, 0))
    return sorted(ks)


def _lin(ks, f):
    if f <= ks[0][0]:
        return ks[0][1:]
    for p, q in zip(ks, ks[1:]):
        if f <= q[0]:
            t = ease((f - p[0]) / max(1e-3, q[0] - p[0]))
            return tuple(x + (y - x) * t for x, y in zip(p[1:], q[1:]))
    return ks[-1][1:]


def bake_mouth(a, n, words, a0, fps):
    """One value per frame: the mood's smile or frown, with the spoken shapes on top, and a small move of the head."""
    if a.get("film"):
        import film_rig
        return film_rig.bake_face(a, n, words, a0, fps)
    sp = speech_keys(words, a0, fps) if words else None
    mk = [(f, MOODS[m][2], MOODS[m][3]) for f, m in a["mood_keys"]]
    for f in range(1, n + 3):
        cv, op = _lin(mk, f) if len(mk) > 1 else mk[0][1:]
        o = w = r = 0.0
        if sp:
            o, w, r = _lin(sp, f)
            near = min(abs(f - k[0]) for k in sp)
            live = max(0.0, 1 - near / 8)
            cv *= 1 - 0.45 * live
            o = max(o, op * (1 - live))
        else:
            o = op
        vals = {"open": o, "wide": w, "round": r, "smile": max(0, cv) * (1 - 0.7 * r), "sad": max(0, -cv) * (1 - 0.7 * r)}
        for m in a["mouth"]:
            for k, v in vals.items():
                kb = m.data.shape_keys.key_blocks[k]
                kb.value = min(1.0, v)
                kb.keyframe_insert("value", frame=f)
        if sp:
            a["neck"].rotation_euler.x = math.radians(2.6 * o - 0.8)
            a["neck"].rotation_euler.z = math.radians(1.6 * math.sin(f / 9.0) * min(1, o * 2))
            a["neck"].keyframe_insert("rotation_euler", frame=f)


def blink(a, n, seed=3, first=None):
    random.seed(seed)
    f = first or random.randint(14, 45)
    while f < n - 6:
        if a.get("film"):
            a["blinks"].append(f)
            f += random.randint(55, 100)
            continue
        op = MOODS[_mood_at(a, f)][4]
        for e in a["eyes"]:
            for df, v in ((0, op), (2, 0.07), (4, 0.07), (6, op)):
                e.scale.z = v
                e.keyframe_insert("scale", frame=f + df)
        f += random.randint(55, 100)


def gaze(a, keys):
    """keys = [(frame, x, z)] with -1..1 (x > 0 = the character's left)."""
    if a.get("film"):
        a["gz"] = list(keys)
        return
    for f, x, z in keys:
        for g in a["pupils"]:
            g.location = (0.015 * x, 0.004 * abs(x), 0.014 * z)
            g.keyframe_insert("location", frame=f)


def nod(a, keys):
    """Head turn: keys = [(frame, pitch, roll, yaw)] in degrees; pitch > 0 looks down, yaw > 0 turns to its left."""
    for f, p, r, y in keys:
        a["head"].rotation_euler = (math.radians(p), math.radians(r), math.radians(y))
        a["head"].keyframe_insert("rotation_euler", frame=f)


def breathe(a, n, amp=0.006, period=70, lean=0.0):
    for f in range(1, n + 12, 6):
        t = 2 * math.pi * f / period
        a["neck"].location.z = (a["neck0"].z if "neck0" in a else 1.22) + (0.4 if "neck0" in a else 1) * amp * math.sin(t)
        a["neck"].keyframe_insert("location", frame=f)
        a["body"].rotation_euler = (math.radians(lean), math.radians(0.9 * math.sin(t / 2.3)), math.radians(1.2 * math.sin(t / 3.1)))
        a["body"].keyframe_insert("rotation_euler", frame=f)
