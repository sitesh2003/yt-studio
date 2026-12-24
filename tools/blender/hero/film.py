"""The film cast (17 Dec 2026): people with natural bodies, real faces and real hands, in the warm look of a family film.

Owner, 17 Dec 2026: the toy people were not right for a real-life story; "make it like all age groups will love a lot".
Built from the MPFB / MakeHuman base mesh (CC0): its face shapes give real eyelids, lips, teeth, a tongue and jointed hands.
Everything that makes the look is ours: the proportions (warp), eyes, skin, hair, saree and clothes.

Space is the same as toon.py (metres, +z up, facing -y, shoulders at 0.868), so the same scenes can use either cast.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

UNITS = {"open": "mouth-open", "smile": "mouth-corner-puller", "sad": "mouth-depression", "press": "mouth-compression", "pucker": "mouth-pursing",
         "wide": "mouth-retraction", "part": "mouth-parling", "up": "mouth-elevation", "stretch": "mouth-depression-retraction",
         "blinkL": "eye-left-closure", "blinkR": "eye-right-closure", "wideL": "eye-left-opened-up", "wideR": "eye-right-opened-up",
         "squintL": "eye-left-slit", "squintR": "eye-right-slit", "downL": "eyebrows-left-down", "downR": "eyebrows-right-down",
         "innerL": "eyebrows-left-inner-up", "innerR": "eyebrows-right-inner-up", "upL": "eyebrows-left-up", "upR": "eyebrows-right-up",
         "outerL": "eyebrows-left-extern-up", "outerR": "eyebrows-right-extern-up"}
S = 0.868 / 1.342


def _services():
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=False)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    return HumanService, TargetService


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def person(nm, macro, face, head=1.55, eye=1.30, hand=1.12):
    """shape_person, kept on disk: the same numbers always give the same person, and shaping one takes a while."""
    import hashlib
    import inspect
    import pathlib
    import pickle
    key = hashlib.sha1((repr((sorted(macro.items()), sorted(face.items()), head, eye, hand)) + inspect.getsource(shape_person)).encode()).hexdigest()[:16]
    d = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets" / "story" / "cache"
    f = d / f"person_{key}.pkl"                                      # our own files, written below
    if f.exists():
        return dict(pickle.loads(f.read_bytes()), nm=nm)
    P = shape_person(nm, macro, face, head, eye, hand)
    d.mkdir(parents=True, exist_ok=True)
    f.write_bytes(pickle.dumps(P))
    return P


def shape_person(nm, macro, face, head, eye, hand):
    """The shaped mesh as arrays: coordinates and every expression as a key, joints, groups, faces and UVs."""
    H, TS = _services()
    m = TS.get_default_macro_info_dict()
    race = macro.pop("race", {"asian": 0.25, "caucasian": 0.60, "african": 0.15})
    m.update(macro)
    m["race"] = race
    o = H.create_human(macro_detail_dict=m, mask_helpers=False)
    for t, v in face.items():
        names = [t.replace("*", s) for s in "lr"] if "*" in t else [t]
        for n in names:
            p = TS.target_full_path(n)
            if not p:
                raise RuntimeError("no target " + n)
            TS.load_target(o, p, weight=v, name="f_" + n)
    TS.bake_targets(o)
    base = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", base)
    base = base.reshape(-1, 3)
    import pathlib
    unit_dir = pathlib.Path(TS.target_full_path("nose-hump-incr")).parents[1] / "expression" / "units" / "caucasian"
    keys = {}
    for k, f in UNITS.items():
        TS.load_target(o, str(unit_dir / f"{f}.target.gz"), weight=0.0, name=k)
        kb = o.data.shape_keys.key_blocks[k]
        c = np.empty(len(base) * 3)
        kb.data.foreach_get("co", c)
        keys[k] = c.reshape(-1, 3)
    gname = {g.index: g.name for g in o.vertex_groups}
    groups = {}
    for v in o.data.vertices:
        for g in v.groups:
            if g.weight > 0.5:
                groups.setdefault(gname[g.group], []).append(v.index)
    groups = {k: np.array(v) for k, v in groups.items()}
    faces = [tuple(p.vertices) for p in o.data.polygons]
    uvl = o.data.uv_layers[0].data
    uvs = [[tuple(uvl[i].uv) for i in p.loop_indices] for p in o.data.polygons]
    bpy.data.objects.remove(o, do_unlink=True)

    eyes = {s: base[groups[f"joint-{s}-eye"]].mean(0) for s in "lr"}
    neck = base[groups["joint-neck"]].mean(0)
    lift = base[groups["joint-l-shoulder"]].mean(0)[2]
    k_ = 0.868 / lift                                                # every height of person ends with the shoulders at 0.868

    def warp(c):
        c = c.copy()
        for s in "lr":                                               # larger eyes: lids, lashes and eyeball grow together
            d = np.linalg.norm((c - eyes[s]) * np.array([1.0, 0.75, 1.15]), axis=1)
            w = (1 / (1 + (d / 0.036) ** 4))[:, None]                # no edge: a soft fall, or the face shows a ring
            c = c + (c - eyes[s]) * (eye - 1) * w
        w = smooth(neck[2] - 0.010, neck[2] + 0.075, c[:, 2])
        near = 1 - smooth(0.15, 0.22, np.abs(c[:, 0]))               # never the shoulders or arms
        w = (w * near)[:, None]
        piv = np.array([0, neck[1] - 0.015, neck[2] + 0.010])
        c = c + (c - piv) * (head - 1) * w
        for s, sg in (("l", 1), ("r", -1)):                          # slightly larger hands read better on a phone
            h = base[groups[f"joint-{s}-hand"]].mean(0)
            f3 = base[groups[f"joint-{s}-finger-3-4"]].mean(0)
            ax = (f3 - h) / np.linalg.norm(f3 - h)
            t = smooth(-0.01, 0.03, (c - h) @ ax) * (c[:, 0] * sg > 0.25)
            c = c + (c - h) * (hand - 1) * t[:, None]
        return c * k_
    J = {}
    wb = warp(base)
    for g, ix in groups.items():
        if g.startswith("joint-"):
            J[g[6:]] = wb[ix].mean(0)
    import json
    data = pathlib.Path(TS.target_full_path("nose-hump-incr")).parents[2]
    wj = json.loads((data / "rigs" / "standard" / "weights.game_engine.json").read_text(encoding="utf-8"))["weights"]
    return dict(W=wj, nm=nm, co=wb, keys={k: warp(c) for k, c in keys.items()}, groups=groups, faces=faces, uvs=uvs, J=J, k=k_, head=head, eye=eye)


def submesh(P, name, pick, m, parent, subsurf=2, keys=True):
    """Make an object from the faces whose vertices are all in `pick` (a boolean per vertex)."""
    fs = [i for i, f in enumerate(P["faces"]) if all(pick[v] for v in f)]
    used = sorted({v for i in fs for v in P["faces"][i]})
    new = {v: k for k, v in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(P["co"][v]) for v in used], [], [tuple(new[v] for v in P["faces"][i]) for i in fs])
    uv = me.uv_layers.new(name="UV")
    uv.data.foreach_set("uv", np.array([c for i in fs for c in P["uvs"][i]], np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.data.materials.append(m)
    if keys:
        o.shape_key_add(name="Basis")
        for k, c in P["keys"].items():
            if np.abs(c[used] - P["co"][used]).max() < 1e-6:
                continue
            kb = o.shape_key_add(name=k)
            kb.value = 0
            kb.data.foreach_set("co", c[used].ravel())
    if subsurf:
        s = o.modifiers.new("ss", "SUBSURF")
        s.levels = s.render_levels = subsurf
    o["verts"] = used
    return o


# ------------------------------------------------------------------ the look: skin, eyes, hair
import toon as T  # noqa: E402

SAREE = [(0.02, 0.212), (0.22, 0.190), (0.42, 0.183), (0.54, 0.166), (0.62, 0.138), (0.72, 0.146), (0.80, 0.138), (0.855, 0.108), (0.885, 0.070),
         (0.91, 0.056), (0.94, 0.054)]
TORSO = [(0.40, 0.150), (0.50, 0.152), (0.62, 0.146), (0.74, 0.152), (0.82, 0.142), (0.865, 0.108), (0.893, 0.068), (0.91, 0.057), (0.94, 0.054)]


def skin_mat(nm):
    """Skin from a painted colour on each vertex (lips, blush, lids, knuckles), with fine pores and light passing through."""
    m = bpy.data.materials.new(nm + "FilmSkin")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Paint"
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.56
    b.inputs["Subsurface Weight"].default_value = 0.45
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.32, 0.16)
    b.inputs["Subsurface Scale"].default_value = 0.012
    b.inputs["Specular IOR Level"].default_value = 0.30
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 420
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    bp.inputs["Distance"].default_value = 0.001
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def paint(o, P, rgb, lip, blush=0.35, beard=0.0):
    used = np.array(o["verts"])
    c = P["co"][used]
    col = np.tile(np.array(rgb, float), (len(used), 1))
    J = P["J"]

    def spot(at, r, to, amount):
        d = np.linalg.norm((c - np.array(at)) / np.array(r), axis=1)
        w = (np.exp(-d ** 2) * amount)[:, None]
        col[:] = col * (1 - w) + np.array(to) * w
    warm = np.array(rgb) * np.array([1.18, 0.72, 0.66])
    ey = J["l-eye"]
    mz = P["co"][P["groups"]["lips"]].mean(0)
    h = abs(ey[2] - mz[2])
    for s in (-1, 1):
        spot((s * ey[0] * 1.30, ey[1] - 0.005, ey[2] - 0.55 * h), (0.030, 0.06, 0.024), warm, blush)
        spot((s * ey[0], ey[1], ey[2] + 0.004), (0.030, 0.03, 0.022), np.array(rgb) * 0.74, 0.35)
        spot((s * 0.13, 0, ey[2] - 0.01), (0.03, 0.05, 0.04), warm, 0.35)
    spot((0, mz[1] - 0.02, mz[2] + 0.42 * h), (0.017, 0.03, 0.016), warm, 0.5)
    if beard:
        spot((0, mz[1], mz[2] - 0.2 * h), (0.07, 0.07, 0.030), np.array(rgb) * 0.55, beard)
    is_lip = np.isin(used, P["groups"]["lips"])
    col[is_lip] = col[is_lip] * 0.25 + np.array(lip) * 0.75
    nails = np.isin(used, P["groups"]["fingernails"])
    col[nails] = np.array(lip) if sum(lip) < 0.75 and lip[0] > 2.2 * lip[1] else np.array(rgb) * 1.35
    at = o.data.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.c_[col, np.ones(len(col))].ravel())


def eye(P, s, nm, head, iris=(0.075, 0.028, 0.010)):
    """An eyeball that turns, with a deep iris, a wet front and a catch light."""
    g = P["groups"][f"helper-{'l' if s > 0 else 'r'}-eye"]
    c0 = (P["co"][g].max(0) + P["co"][g].min(0)) / 2
    r = float(np.ptp(P["co"][g], axis=0)[0]) / 2
    e = T.empty(f"{nm}Gaze{s}", head, tuple(c0))
    e.rotation_mode = "XYZ"
    T.ball(f"{nm}White{s}", r, (0, 0, 0), T.mat("FilmWhite", (0.80, 0.79, 0.77), 0.22, sss=0.1), e, 48)
    k = 0.62                                                         # a wide iris is what makes film eyes warm
    ring = lambda rr, out: [Vector((rr * r * math.cos(t), -math.sqrt(max(0, 1 - rr * rr)) * r - out, rr * r * math.sin(t))) for t in T._ring(48)]
    m = bpy.data.materials.new(f"{nm}Iris{s}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Paint"
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.10
    b.inputs["Coat Weight"].default_value = 1.0
    rows = [ring(x, 0.0008) for x in (0.001, 0.12, 0.25, 0.30, 0.36, 0.44, 0.50, k - 0.03, k)]
    o = T.grid(f"{nm}IrisM{s}", rows, m, e, closed=True)
    pal = [(0.002,) * 3] * 3 + [tuple(v * 0.35 for v in iris), tuple(v * 2.2 for v in iris), tuple(v * 1.5 for v in iris), iris, tuple(v * 0.25 for v in iris), (0.02, 0.012, 0.01)]
    at2 = o.data.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    at2.data.foreach_set("color", np.array([(*[v * (0.80 + 0.35 * math.sin(j * 2.1 + i)) if 3 < i < 7 else v for v in pal[i]], 1) for i in range(9) for j in range(48)]).ravel())
    T.ball(f"{nm}Spark{s}", r * 0.11, (-0.26 * r, -0.965 * r, 0.30 * r), T.mat("Spark", (1, 1, 1), 0.2, emit=1.6), e, 16)
    T.ball(f"{nm}Spark2{s}", r * 0.05, (0.22 * r, -0.985 * r, -0.22 * r), T.mat("Spark", (1, 1, 1), 0.2, emit=1.6), e, 12)
    return e, r, Vector(c0)


def skull(P):
    """Distance from the head's centre to the skin, in any direction: hair is laid on this."""
    from mathutils.bvhtree import BVHTree
    b = np.zeros(len(P["co"]), bool)
    b[P["groups"]["body"]] = True
    b[P["groups"]["ears"]] = False
    z0 = P["J"]["neck"][2] - 0.02
    fs = [f for f in P["faces"] if all(b[v] for v in f) and P["co"][f[0]][2] > z0]
    t = BVHTree.FromPolygons([Vector(v) for v in P["co"]], fs)
    top = P["co"][P["groups"]["scalp"]].max(0)[2]
    eyez = P["J"]["l-eye"][2]
    wide = max(abs(P["co"][f[0]][0]) for f in fs if P["co"][f[0]][2] > eyez + 0.03) + 0.002
    c = Vector((0, float(P["J"]["head"][1]) + 0.004, top - 0.125 * P["head"] / 1.75))

    def r(d):
        hit = t.ray_cast(c + d * 0.4, -d, 0.4)
        if hit[0] and abs(hit[0].x) < wide:
            return (hit[0] - c).length
        near = t.find_nearest(c + d * 0.105)                         # behind the ear there is no skin: use the skin beside it
        return min(0.118, (near[0] - c).length) if near[0] else 0.105
    return c, r


def hair_mat(nm, rgb, grey=0.0):
    m = bpy.data.materials.new(nm + "FilmHair")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (150, 2.2, 1)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.35, (*[v * 0.55 for v in rgb], 1)
    e[1].position, e[1].color = 0.70, (*[v * 2.1 for v in rgb], 1)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Paint"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = (0.42, 0.40, 0.38, 1)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L = nt.links.new
    L(uv.outputs[0], mp.inputs[0])
    L(mp.outputs[0], nz.inputs["Vector"])
    L(nz.outputs["Fac"], cr.inputs[0])
    L(at.outputs["Fac"], mul.inputs[0])
    L(nz.outputs["Fac"], mul.inputs[1])
    L(mul.outputs[0], mx.inputs[0])
    L(cr.outputs[0], mx.inputs[6])
    L(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.40
    bp.inputs["Distance"].default_value = 0.0014
    L(nz.outputs["Fac"], bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.46
    b.inputs["Anisotropic"].default_value = 0.6
    return m


def comb(d):
    """Hair is drawn from the hairline to the bun: u = which strand, v = how far along it."""
    return (math.atan2(d.x, d.z) / (2 * math.pi) + 0.5, math.acos(max(-1, min(1, d.y))) / math.pi)


def wisps(P, name, m, head, limit, puff, n=2600, seed=3, reach=0.020):
    """Fine hairs across the hairline, so the hair grows out of the skin and does not sit on it like a cap."""
    import random
    rnd = random.Random(seed)
    c, r = skull(P)
    vs, fs, uv = [], [], []
    for _ in range(n):
        th = rnd.uniform(-math.pi, math.pi)
        ph = limit(th % (2 * math.pi)) + rnd.triangular(-0.06, reach, -0.01)
        d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph)))
        u, v = comb(d)
        a, b = (u - 0.5) * 2 * math.pi, v * math.pi
        ln, rows = rnd.uniform(0.16, 0.34), []
        a += rnd.uniform(-0.03, 0.03)
        for k in range(6):
            t = k / 5
            bb = max(0.05, b - ln * t)
            q = Vector((math.sin(bb) * math.sin(a), math.cos(bb), math.sin(bb) * math.cos(a)))
            pos = c + q * (r(q) + 0.0006 + 0.0115 * t ** 0.8)
            side = q.cross(Vector((math.cos(bb) * math.sin(a), -math.sin(bb), math.cos(bb) * math.cos(a)))).normalized()
            w = 0.00036 * (0.25 + 0.75 * math.sin(math.pi * min(1, 0.15 + t)))
            rows.append((pos - side * w, pos + side * w))
            uv += [comb(q)] * 2
        i0 = len(vs)
        for p0, p1 in rows:
            vs += [p0, p1]
        fs += [(i0 + 2 * k, i0 + 2 * k + 1, i0 + 2 * k + 3, i0 + 2 * k + 2) for k in range(5)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    o = bpy.data.objects.new(name, me)
    T.link(o, head, m)
    l = me.uv_layers.new(name="UV")
    ix = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", ix)
    l.data.foreach_set("uv", np.array(uv, np.float32)[ix].ravel())
    return o


def on_face(P, x, z):
    """The point of the skin straight in front of (x, z), and the way it faces."""
    from mathutils.bvhtree import BVHTree
    b = np.zeros(len(P["co"]), bool)
    b[P["groups"]["body"]] = True
    z0 = P["J"]["neck"][2] - 0.04
    t = BVHTree.FromPolygons([Vector(v) for v in P["co"]], [f for f in P["faces"] if all(b[v] for v in f) and P["co"][f[0]][2] > z0])
    h = t.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
    n = h[1] if h[1].y < 0 else -h[1]
    return h[0], n


def jewels(P, nm, head, root, bindi=(0.50, 0.010, 0.016)):
    """Bindi, nose pin, jhumka earrings and a thin gold chain with black beads."""
    gold = T.mat("JewelGold", (0.90, 0.56, 0.14), 0.22, 0.95)
    ey = P["J"]["l-eye"]
    q, n = on_face(P, 0, ey[2] + 0.024)
    o = T.ball(nm + "Bindi", (0.0054, 0.0054, 0.0011), q, T.mat("Bindi", bindi, 0.5), head, 24)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = n.to_track_quat("Z", "Y")
    lip = P["co"][P["groups"]["lips"]]
    nz = lip.max(0)[2] + 0.30 * (ey[2] - lip.max(0)[2])
    q, n = on_face(P, 0.0165, nz)
    T.ball(nm + "NosePin", 0.0021, q + n * 0.0008, gold, head, 16)
    ear = P["co"][P["groups"]["ears"]]
    for s in (-1, 1):
        e = ear[ear[:, 0] * s > 0]
        low = e[e[:, 2] < e[:, 2].min() + 0.008]
        at = Vector((low[:, 0].mean() + s * 0.003, low[:, 1].min() + 0.001, low[:, 2].mean()))
        T.ball(f"{nm}Stud{s}", 0.0048, at, gold, head, 20)
        bell = [(0.0015, 0.0), (0.0060, -0.003), (0.0092, -0.009), (0.0100, -0.0125), (0.0094, -0.0135), (0.0015, -0.0120)]
        T.grid(f"{nm}Jhumka{s}", [[at + Vector((r * math.cos(t), r * math.sin(t), z - 0.0065)) for t in T._ring(28)] for r, z in bell], gold, head, closed=True)
        for k in range(10):
            t = k * math.pi / 5
            T.ball(f"{nm}Drop{s}{k}", 0.0016, at + Vector((0.0090 * math.cos(t), 0.0090 * math.sin(t), -0.0215)), gold, head, 10)
    black = T.mat("JewelBlack", (0.01, 0.01, 0.012), 0.2, coat=1.0)
    for k in range(64):                                              # the chain lies on the neck and dips to the front
        t = 2 * math.pi * k / 64
        z = 0.934 - 0.020 * math.cos(t)
        d = Vector((math.sin(t), -math.cos(t) * T.DEPTH, 0))
        from mathutils.bvhtree import BVHTree
        if k == 0:
            b = np.zeros(len(P["co"]), bool)
            b[P["groups"]["body"]] = True
            tree = BVHTree.FromPolygons([Vector(v) for v in P["co"]], [f for f in P["faces"] if all(b[v] for v in f) and 0.88 < P["co"][f[0]][2] < 1.0])
        h = tree.ray_cast(Vector((0, 0, z)) + d * 0.3, -d, 0.3)
        if h[0]:
            T.ball(f"{nm}Bead{k}", 0.0021 if k % 4 else 0.0027, h[0] + d.normalized() * 0.0016, black if k % 4 else gold, root, 10)


def hair_cap(P, name, m, head, limit, puff, grey=None, part=None, nphi=40, nth=180):
    """Hair laid on the skull. limit(th) = how far down it comes, as an angle from the crown; th = 0 in front, pi behind."""
    c, r = skull(P)
    rows, uvs, gr = [], [], []
    for i in range(nphi):
        row = []
        for j in range(nth):
            th = 2 * math.pi * j / nth
            t = i / (nphi - 1)
            ph = max(0.004, limit(th) * t)
            d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph)))
            lift = puff(th, t) * (1 - t ** 10 * 0.95)
            cu = comb(d)[0]
            lift += (0.0005 * math.sin(cu * 210) + 0.0005 * math.sin(cu * 430 + 1)) * min(1, (1 - t) * 8)      # combed locks
            q = c + d * (r(d) + lift)
            if part is not None and q.y < c.y + 0.03:
                q.z -= 0.0055 * math.exp(-((q.x - part) / 0.0035) ** 2) * min(1, (c.y + 0.03 - q.y) / 0.03)
            row.append(q)
            uvs.append(comb(d))
            gr.append(grey(th, t) if grey else 0.0)
        rows.append(row)
    o = T.grid(name, rows, m, head, closed=True)
    uv = o.data.uv_layers.new(name="UV")
    me = o.data
    ix = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", ix)
    q = np.array(uvs, np.float32)[ix].reshape(-1, 4, 2)              # every face here has four corners
    wrap = np.ptp(q[:, :, 0], axis=1) > 0.5                          # no smear where the ring closes
    q[wrap, :, 0] += (q[wrap, :, 0] < 0.5)
    uv.data.foreach_set("uv", q.ravel())
    at = o.data.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.array([(g, g, g, 1) for g in gr]).ravel())
    o.modifiers.new("ss", "SUBSURF").render_levels = 1
    return o


def ridge(P, name, head, m, body, line, bulge=0.62, nv=14):
    """A soft raised shape on the skin, such as a brow or a moustache. line = [(x, z, half width)]. Every point is tied to the skin
    round it, so all expressions and speech move it."""
    from mathutils.bvhtree import BVHTree
    used = np.array(body["verts"])
    c = P["co"][used]
    tree = BVHTree.FromPolygons([Vector(v) for v in c], [tuple(p.vertices) for p in body.data.polygons])
    rows = []
    for x, z, w in line:
        row = []
        for j in range(nv):                                          # a low cushion: flat underneath, round on top
            t = 2 * math.pi * j / nv
            zz = z + w * math.cos(t)
            hit = tree.ray_cast(Vector((x, -1, zz)), Vector((0, 1, 0)))
            q = hit[0] if hit[0] else Vector((x, float(P["J"]["l-eye"][1]) - 0.03, zz))
            row.append(q + Vector((0, -bulge * w * max(-0.35, math.sin(t)), 0)))
        rows.append(row)
    o = T.grid(name, rows, m, head, closed=True)
    base = np.array([tuple(v.co) for v in o.data.vertices])
    d2 = ((base[:, None, :] - c[None]) ** 2).sum(2)
    near = np.argsort(d2, axis=1)[:, :12]
    wt = 1 / (np.sqrt(np.take_along_axis(d2, near, 1)) + 0.004)
    wt /= wt.sum(1, keepdims=True)
    o.shape_key_add(name="Basis")
    for k, kc in P["keys"].items():
        d = ((kc[used] - c)[near] * wt[:, :, None]).sum(1)
        if np.abs(d).max() < 2e-5:
            continue
        kb = o.shape_key_add(name=k)
        kb.value = 0
        kb.data.foreach_set("co", (base + d).ravel())
    o.modifiers.new("ss", "SUBSURF").render_levels = 2
    return o


def brows(P, nm, head, m, body, thick=0.0042, span=1.0):
    """Sculpted eyebrows: one soft, tapered shape each."""
    ey, out = P["J"]["l-eye"], []
    for s in (-1, 1):
        line = []
        for i in range(44):
            u = i / 43
            w = thick * 1.18 * (1 - 0.62 * u ** 1.6) * min(1, math.sqrt(u / 0.07)) * min(1, math.sqrt((1 - u) / 0.16))
            line.append((s * ey[0] * (0.44 + 1.22 * span * u), ey[2] + P["browz"] + 0.0075 * math.sin(math.pi * min(1, u * 1.05) * 0.85) - 0.010 * max(0, u - 0.6), max(w, 0.00012)))
        out.append(ridge(P, f"{nm}Brow{s}", head, m, body, line))
    return out


def brow_mat(nm, rgb):
    """Combed brow: fine lines along the shape, soft edges of light."""
    m = T.mat(nm + "BrowHair", rgb, 0.62)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc, mp, nz, bp = (nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "Bump"))
    mp.inputs["Scale"].default_value = (260, 60, 900)
    mp.inputs["Rotation"].default_value = (0, 0.5, 0)
    nz.inputs["Scale"].default_value = 1.0
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.0006
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs[0])
    L(mp.outputs[0], nz.inputs["Vector"])
    L(nz.outputs["Fac"], bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def denture(P, nm, head, back=0.0):
    """Separate, rounded teeth in their gums. The lower row turns with the jaw: its movement is fitted to the face shapes."""
    tooth, gum = T.mat("FilmTooth", (0.86, 0.83, 0.76), 0.20, sss=0.25, coat=0.5), T.mat("FilmGum", (0.50, 0.13, 0.12), 0.30, sss=0.3, coat=0.3)
    out = []
    for part, up in (("helper-upper-teeth", True), ("helper-lower-teeth", False)):
        g = P["groups"][part]
        c = P["co"][g]
        lip = P["co"][P["groups"]["lips"]]                           # measured from this person's own lips
        lw = np.abs(lip[:, 0]).max()
        W, y0 = lw * 1.14, lip[:, 1].min() + lw * (back + (0.66 if up else 0.70))
        edge = lip[:, 2].mean() - lw * (0.30 if up else 0.16)
        sc = 0.80 * lw / 0.0354
        wid = np.array([0.0094, 0.0078, 0.0080, 0.0076, 0.0082] if up else [0.0062, 0.0064, 0.0070, 0.0074, 0.0080]) * sc
        hgt = np.array([0.0125, 0.0115, 0.0122, 0.0108, 0.0100] if up else [0.0100, 0.0100, 0.0104, 0.0098, 0.0094]) * sc
        dep = lw * 1.75
        arch = lambda a: Vector((W * math.sin(a), y0 + dep * (1 - math.cos(a)), 0))
        vt, ft, vg, fg = [], [], [], []
        for s in (-1, 1):
            a = 0.0
            for k in range(5):
                a1 = a
                while (arch(a1) - arch(a)).length < wid[k] and a1 < 1.5:
                    a1 += 0.004
                m, tan = arch((a + a1) / 2), (arch(a1) - arch(a)).normalized()
                nrm = Vector((tan.y, -tan.x, 0))
                a = a1
                lo = (0.0006 if k == 1 else 0.0) * sc                # the second tooth is a little shorter
                i0, nu, nv = len(vt), 20, 13
                for i in range(nv):                                  # a rounded box, narrower at the gum
                    ph = -math.pi / 2 + math.pi * i / (nv - 1)
                    sp, cp = math.copysign(abs(math.sin(ph)) ** 0.55, math.sin(ph)), abs(math.cos(ph)) ** 0.45
                    for j in range(nu):
                        t = 2 * math.pi * j / nu
                        ct, st = (math.copysign(abs(q) ** 0.62, q) for q in (math.cos(t), math.sin(t)))
                        away = (sp + 1) / 2                          # 0 at the biting edge, 1 in the gum
                        q = m + tan * (ct * cp * wid[k] * 0.492 * (1 - 0.16 * away)) * s + nrm * (st * cp * 0.0030 * sc * (0.75 + 0.35 * away))
                        z = lo + (sp + 1) / 2 * hgt[k]
                        vt.append((q.x * s, q.y, edge + z if up else edge - z))
                ft += [(i0 + i * nu + j, i0 + i * nu + (j + 1) % nu, i0 + (i + 1) * nu + (j + 1) % nu, i0 + (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)]
        n, r = 60, 14
        for i in range(n):
            a = -1.35 + 2.70 * i / (n - 1)
            p, nr = arch(a), Vector((math.sin(a), -math.cos(a), 0))
            for j in range(r):
                t = 2 * math.pi * j / r
                scal = 0.0007 * sc * abs(math.sin(a * 11))
                z = 0.0132 * sc + scal + 0.0050 * sc * math.sin(t)
                q = p + nr * ((0.0036 if up else 0.0026) * sc * math.cos(t) - (0 if up else 0.0030 * sc))
                vg.append((q.x, q.y, edge + z if up else edge - z + 0.0050 * sc))
        fg = [(i * r + j, i * r + (j + 1) % r, (i + 1) * r + (j + 1) % r, (i + 1) * r + j) for i in range(n - 1) for j in range(r)]
        A = np.c_[c, np.ones(len(c))]
        shapes = [("Teeth", vt, ft, tooth), ("Gum", vg, fg, gum)]
        if not up:                                                   # the tongue rests behind the lower teeth and goes with the jaw
            vv, nu, nv = [], 32, 18
            for i in range(nv):
                ph = -math.pi / 2 + math.pi * i / (nv - 1)
                for j in range(nu):
                    t = 2 * math.pi * j / nu
                    x, y = math.cos(ph) * math.cos(t), math.cos(ph) * math.sin(t)
                    vv.append((x * lw * 0.60, y0 + lw * (0.78 + 0.66 * y), edge + lw * (0.02 + 0.20 * math.sin(ph) - 0.05 * math.exp(-(x / 0.16) ** 2) + 0.06 * y)))
            shapes.append(("Tongue", vv, [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)],
                           T.mat("FilmTongue", (0.62, 0.16, 0.15), 0.35, sss=0.3, coat=0.3)))
        for tag, vs, fs, mm in shapes:
            me = bpy.data.meshes.new(f"{nm}{tag}{'U' if up else 'D'}")
            me.from_pydata(vs, [], fs)
            me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
            o = bpy.data.objects.new(me.name, me)
            T.link(o, head, mm)
            o.shape_key_add(name="Basis")
            B = np.c_[np.array(vs), np.ones(len(vs))]
            for key, kc in P["keys"].items():
                d = kc[g] - c
                if np.abs(d).max() < 2e-5:
                    continue
                M = np.linalg.lstsq(A, d, rcond=None)[0]             # turn and slide, never bend
                kb = o.shape_key_add(name=key)
                kb.value = 0
                kb.data.foreach_set("co", (np.array(vs) + B @ M).ravel())
            out.append(o)
    return out
