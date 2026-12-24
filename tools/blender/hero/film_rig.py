"""The film cast, part two (17 Dec 2026): the body on bones, clothes cut from the body, hair, and the acting.

actor() gives the same handle as toon.toon(), so every acting helper (arm, hands, grip, mood, gaze, blink, nod, speech)
works on these people too; toon.py sends calls for them to the functions here.
"""
import json
import math
import pathlib

import bpy
import numpy as np
from mathutils import Matrix, Vector

import toon as T
from film import SAREE, brow_mat, brows, denture, eye, hair_cap, hair_mat, jewels, on_face, paint, person, ridge, skin_mat, skull, smooth, submesh, wisps

FING = ("index", "middle", "ring", "pinky")


# ------------------------------------------------------------------ bones
def frame(z, yref):
    z = Vector(z).normalized()
    y = Vector(yref)
    y = (y - z * y.dot(z)).normalized()
    return Matrix((y.cross(z), y, z)).transposed()


def arm_frames(P, s):
    """Rest frames of one arm: z runs along each bone; in the hand, y points to the thumb side and the palm faces -s * x."""
    d = "l" if s > 0 else "r"
    J = {k[2:]: Vector(v) for k, v in P["J"].items() if k.startswith(d + "-")}
    sh, el, wr = J["shoulder"], J["elbow"], J["hand"]
    F = {"Up": (frame(el - sh, (0, 1, 0)), sh), "Lo": (frame(wr - el, (0, 1, 0)), el)}
    hf = frame((J["finger-3-1"] + J["finger-4-1"]) / 2 - wr, J["finger-2-1"] - J["finger-5-1"])
    F["Wr"] = (hf, wr)
    for k in range(4):
        q = [J[f"finger-{k + 2}-{i}"] for i in (1, 2, 3, 4)]
        for i in range(3):
            F[f"F{k}{i}"] = (frame(q[i + 1] - q[i], hf.col[1]), q[i])
    q = [J[f"finger-1-{i}"] for i in (1, 2, 3, 4)]
    inv = hf.inverted()
    for i in range(3):
        F[f"T{i}"] = (hf @ (inv @ (q[i + 1] - q[i])).normalized().to_track_quat("Z", "Y").to_matrix(), q[i])
    return F


def weights(P):
    """The published joint weights, with the forearm split so that a turning hand twists it evenly."""
    n = len(P["co"])
    W = {}

    def add(k, ix, w):
        W.setdefault(k, np.zeros(n))
        np.add.at(W[k], ix, w)
    for k, v in P["W"].items():
        if not v:
            continue
        ix, w = np.array([int(q[0]) for q in v]), np.array([q[1] for q in v], float)
        side = {"_l": "L", "_r": "R"}.get(k[-2:], "")
        b = k[:-2] if side else k
        if b == "head":
            add("Head", ix, w)
        elif b == "neck_01":
            add("Neck", ix, w)
        elif b == "upperarm":
            add("Up" + side, ix, w)
        elif b == "hand":
            add("Wr" + side, ix, w)
        elif b == "lowerarm":
            d = side.lower()
            a0, a1 = P["J"][d + "-elbow"], P["J"][d + "-hand"]
            t = np.clip((P["co"][ix] - a0) @ (a1 - a0) / ((a1 - a0) @ (a1 - a0)), 0, 1)
            add("Lo" + side, ix, w * np.clip(1 - 2 * t, 0, 1))
            add("Tw1" + side, ix, w * (1 - np.abs(2 * t - 1)))
            add("Tw2" + side, ix, w * np.clip(2 * t - 1, 0, 1))
        elif b[:-3] in FING:
            add(f"F{FING.index(b[:-3])}{int(b[-1]) - 1}{side}", ix, w)
        elif b.startswith("thumb"):
            add(f"T{int(b[-1]) - 1}{side}", ix, w)
        else:
            add("Trunk", ix, w)
    tot = sum(W.values())
    W["Trunk"] = W.get("Trunk", 0) + (tot < 1e-4)
    tot = np.maximum(sum(W.values()), 1e-6)
    return {k: v / tot for k, v in W.items()}


def armful(P, side=None):
    ks = [k for k in P["WV"] if k[-1] in "LR" and (side is None or k[-1] == side)]
    return sum(P["WV"][k] for k in ks) > 0.5


def skin_to(P, o):
    used = np.array(o["verts"])
    for k, w in P["WV"].items():
        ww = w[used]
        ix = np.nonzero(ww > 0.002)[0]
        if len(ix):
            g = o.vertex_groups.new(name=k)
            for i in ix:
                g.add([int(i)], float(ww[i]), "REPLACE")
    m = o.modifiers.new("arm", "ARMATURE")
    m.object = P["rig"]
    o.modifiers.move(len(o.modifiers) - 1, 0)                        # bend first, then smooth
    return o


def lift(P, o):
    """The saree on the shoulder rises with the arm, so the sleeve never comes through it."""
    from mathutils.kdtree import KDTree
    ix = P["groups"]["body"]
    t = KDTree(len(ix))
    for i in ix:
        t.insert(P["co"][i], int(i))
    t.balance()
    arms = [k for k in P["WV"] if k[-1] in "LR"]
    vg = {k: o.vertex_groups.new(name=k) for k in arms + ["Trunk"]}
    for v in o.data.vertices:
        near = t.find_n(v.co, 60)
        d = np.array([1 / (n[2] + 0.03) for n in near])
        d /= d.sum()
        rest, up = 1.0, smooth(0.80, 0.87, v.co.z)
        for k in arms:
            w = float(sum(q * P["WV"][k][n[1]] for q, n in zip(d, near)) * up)
            if w > 0.002:
                vg[k].add([v.index], w, "REPLACE")
                rest -= w
        vg["Trunk"].add([v.index], rest, "REPLACE")
    m = o.modifiers.new("arm", "ARMATURE")
    m.object = P["rig"]
    o.modifiers.move(len(o.modifiers) - 1, 0)


def rig(P, a, frames, piv):
    ar = bpy.data.armatures.new(a["name"] + "Rig")
    o = bpy.data.objects.new(a["name"] + "Rig", ar)
    bpy.context.scene.collection.objects.link(o)
    o.parent = a["body"]
    o.hide_render = True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    rest = {"Trunk": Matrix.Identity(4), "Neck": Matrix.Translation(piv[0]), "Head": Matrix.Translation(piv[1])}
    for side, F in frames.items():
        for k, (r, q) in F.items():
            rest[k + side] = Matrix.Translation(q) @ r.to_4x4()
        rest["Tw1" + side] = rest["Tw2" + side] = rest["Lo" + side]
    for k, m in rest.items():
        b = ar.edit_bones.new(k)
        b.head, b.tail = (0, 0, 0), (0, 0.03, 0)
        b.matrix = m
    bpy.ops.object.mode_set(mode="OBJECT")
    for k in rest:
        if k != "Trunk":
            o.pose.bones[k].constraints.new("COPY_TRANSFORMS").target = a["drive"][k]
    P["rig"] = o


# ------------------------------------------------------------------ clothes made from the body
def normals(P):
    n = np.zeros_like(P["co"])
    for f in P["faces"]:
        p = P["co"][list(f)]
        k = np.cross(p[2] - p[0], p[-1] - p[1])
        for v in f:
            n[v] += k
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def cloth_mat(name, rgb, trim, band=0.009):
    """Woven cloth that ends in a clean edge where the value "Cut" passes zero, with a trim along that edge."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = T.mat(name, rgb, 0.72, fabric=1.0)
    nt = m.node_tree
    L = nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Cut"
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.0
    L(at.outputs["Fac"], gt.inputs[0])
    L(gt.outputs[0], b.inputs["Alpha"])
    if band:
        lt = nt.nodes.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        lt.inputs[1].default_value = band
        L(at.outputs["Fac"], lt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        src = b.inputs["Base Color"].links
        if src:
            L(src[0].from_socket, mx.inputs[6])
        else:
            mx.inputs[6].default_value = (*rgb, 1)
        mx.inputs[7].default_value = (*trim, 1)
        L(lt.outputs[0], mx.inputs[0])
        L(mx.outputs[2], b.inputs["Base Color"])
    return m


def garment(P, name, cut, off, m, parent, relax=6):
    """Cloth made from the body itself, pushed out by `off` metres, so it bends with the arms. cut > 0 is cloth."""
    b = np.zeros(len(P["co"]), bool)
    b[P["groups"]["body"]] = True
    off = np.broadcast_to(np.asarray(off, float), (len(P["co"]),))
    o = submesh(dict(P, co=P["co"] + P["N"] * off[:, None]), name, b & (cut > -0.03), m, parent, 2, keys=False)
    skin_to(P, o)
    at = o.data.attributes.new("Cut", "FLOAT", "POINT")
    at.data.foreach_set("value", cut[np.array(o["verts"])].astype(np.float32))
    if relax:
        sm = o.modifiers.new("relax", "SMOOTH")
        sm.factor, sm.iterations = 0.5, relax
        o.modifiers.move(len(o.modifiers) - 1, 1)
    return o


def along(P, s, j0, j1):
    d = "l" if s > 0 else "r"
    a0, a1 = P["J"][f"{d}-{j0}"], P["J"][f"{d}-{j1}"]
    return (P["co"] - a0) @ (a1 - a0) / np.linalg.norm(a1 - a0)


def cut_field(P, neck, sleeve, hem):
    """Metres inside the cloth: neck = (half width, depth in front, depth behind); sleeve = ("up" | "lo", metres); hem = lowest z."""
    co = P["co"]
    nz = P["J"]["neck"][2] - 0.002
    rx, rf, rb = neck
    rz = rb + (rf - rb) * (1 - smooth(-0.05, 0.02, co[:, 1]))
    f = (np.hypot(co[:, 0] / rx, np.minimum(co[:, 2] - nz, 0) / rz) - 1) * np.minimum(rx, rz)
    f = np.where(co[:, 2] > nz + 0.035, -0.05, f)
    for s, side in ((1, "L"), (-1, "R")):
        e = sleeve[1] - (along(P, s, "shoulder", "elbow") if sleeve[0] == "up" else along(P, s, "elbow", "hand"))
        f = np.where(armful(P, side), np.minimum(f, e), f)
    return np.where(armful(P), f, np.minimum(f, co[:, 2] - hem))


def wrist_r(P, side):
    d = side.lower()
    j0, j1 = P["J"][d + "-elbow"], P["J"][d + "-hand"]
    ln = np.linalg.norm(j1 - j0)
    ax = (j1 - j0) / ln
    b = np.zeros(len(P["co"]), bool)
    b[P["groups"]["body"]] = True
    q = P["co"][b & armful(P, side)] - j0
    t = q @ ax
    q = q[np.abs(t - (ln - 0.025)) < 0.010]
    return float(np.linalg.norm(q - np.outer(q @ ax, ax), axis=1).max())


def drape(P, nm):
    """Lay the saree on this body: never inside it, bridging the hollows like cloth, and snug at the waist."""
    from mathutils.bvhtree import BVHTree
    b = np.zeros(len(P["co"]), bool)
    b[P["groups"]["body"]] = True
    b &= ~(sum(P["WV"][k] for k in P["WV"] if k[-1] in "LR") > 0.85)
    t = BVHTree.FromPolygons([Vector(v) for v in P["co"]], [f for f in P["faces"] if all(b[v] for v in f)])

    def rb(th, z):
        d = Vector((math.sin(th), -math.cos(th), 0))
        h = t.ray_cast(Vector((0, 0, z)) + d * 0.5, -d, 0.5)
        return (h[0].xy.length if h[0] else 0.0)
    for k, off in (("Pallu", 0.0125), ("PalluA", 0.0135), ("PalluB", 0.0135)):
        o = bpy.data.objects[nm + k]
        for v in o.data.vertices:
            q = v.co
            if q.z < 0.895 and abs(q.x) < 0.2:
                th = math.atan2(q.x, -q.y)
                r = max(rb(th + i * 0.16, q.z + j * 0.018) * (1 - 0.03 * (abs(i) + abs(j))) for i in (-1, 0, 1) for j in (-1, 0, 1))
                r0 = q.xy.length
                if r0 < r + off:
                    q.x *= (r + off) / r0
                    q.y *= (r + off) / r0
            near = t.find_nearest(q)
            if near[0] is not None:
                gap = (q - near[0]).dot(near[1])
                off2 = off + 0.006 * smooth(0.84, 0.88, q.z)
                if gap < off2 and (q - near[0]).length < 0.05:
                    v.co = q + near[1] * float(off2 - gap)
        m = o.modifiers.new("soft", "SMOOTH")
        m.factor, m.iterations = 0.5, 5
        o.modifiers.move(len(o.modifiers) - 1, 0)
    for v in bpy.data.objects[nm + "Skirt"].data.vertices:           # the waistband meets the blouse
        w = T.ease((v.co.z - 0.50) / 0.09)
        if w > 0:
            r0 = v.co.xy.length
            r = r0 + (rb(math.atan2(v.co.x, -v.co.y), v.co.z) + 0.009 - r0) * w
            v.co.x *= r / r0
            v.co.y *= r / r0


def motifs(nm, rgb=(0.80, 0.50, 0.12)):
    """Small gold motifs in rows on the saree, following the cloth."""
    m = bpy.data.materials[nm + "Saree"]
    nt = m.node_tree
    L = nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Weave"
    fr = nt.nodes.new("ShaderNodeVectorMath")
    fr.operation = "FRACTION"
    ds = nt.nodes.new("ShaderNodeVectorMath")
    ds.operation = "DISTANCE"
    ds.inputs[1].default_value = (0.5, 0.5, 0)
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = 0.13
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    src = b.inputs["Base Color"].links
    if src:
        L(src[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = b.inputs["Base Color"].default_value
    mx.inputs[7].default_value = (*rgb, 1)
    L(at.outputs["Vector"], fr.inputs[0])
    L(fr.outputs[0], ds.inputs[0])
    L(ds.outputs["Value"], lt.inputs[0])
    L(lt.outputs[0], mx.inputs[0])
    L(mx.outputs[2], b.inputs["Base Color"])
    for k, cols, du, dv in (("Skirt", 220, 36 / 220, 17 / 70), ("Pallu", 21, 4 / 21, 0.48)):
        me = bpy.data.objects[nm + k].data
        n = len(me.vertices)
        i = np.arange(n)
        rows_ = np.stack([(i % cols) * du + 0.5 * ((i // cols * dv).astype(int) % 2) * 0, (i // cols) * dv, np.zeros(n)], 1)
        me.attributes.new("Weave", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rows_.astype(np.float32).ravel())


def dress_saree(P, a, c, cut):
    nm = a["name"]
    garment(P, nm + "Blouse", cut, 0.0045, cloth_mat(nm + "BlouseC", c["blouse"], (0.83, 0.52, 0.12), 0.006), a["body"], 4)
    T._saree(a["body"], c, nm, SAREE, 0.595, 0.905, [Vector((0.082, -0.035, 0.902)), Vector((0.088, 0.0, 0.906)), Vector((0.088, 0.04, 0.900))])
    bpy.data.objects.remove(bpy.data.objects[nm + "Choli"], do_unlink=True)
    drape(P, nm)
    for k in ("Pallu", "PalluA", "PalluB"):
        lift(P, bpy.data.objects[nm + k])
    motifs(nm, c.get("motif", (0.80, 0.50, 0.12)))
    jewels(P, nm, a["hs"], a["body"], c.get("bindi_rgb", (0.50, 0.010, 0.016)))
    gold = T.mat("JewelGold", (0.90, 0.56, 0.14), 0.22, 0.95)
    for side, A in a["arms"].items():
        r = wrist_r(P, side)
        for k in range(4):
            T.torus(f"{nm}Bangle{side}{k}", r + 0.0045, 0.0021, (0, 0, A["lo"] - 0.018 - 0.0062 * k), (0.06 * (k % 2), 0.05, 0),
                    gold if k % 2 else T.mat(nm + "Bg", c["trim"], 0.15, coat=0.8), A["l"])


def surface(P, keep):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([Vector(v) for v in P["co"]], [f for f in P["faces"] if all(keep[v] for v in f)])


HEM, FLARE, LOW = 0.566, 0.70, 0.415                                  # the body's own ring at HEM is drawn down to LOW


def hang(P):
    """The body's shape as a shirt sees it: straight down from the chest and belly, past the hips, never between the legs."""
    co = P["co"].copy()
    b = np.zeros(len(co), bool)
    b[P["groups"]["body"]] = True
    trunk = b & ~armful(P)
    t = surface(P, trunk)
    memo = {}

    def rb(k, z):
        q = (k % 72, round(z, 2))
        if q not in memo:
            th = math.radians(q[0] * 5)
            d = Vector((math.sin(th), -math.cos(th), 0))
            h = t.ray_cast(Vector((0, 0.0, q[1])) + d * 0.5, -d, 0.5)
            memo[q] = h[0].xy.length if h[0] else 0.0
        return memo[q]

    def fall(th, z):
        out = 0
        k0 = math.degrees(th) / 5
        for k in (math.floor(k0), math.floor(k0) + 1):
            w = 1 - abs(k0 - k)
            r = max(rb(k + i, z2) * (1 - 0.02 * abs(i)) * (1 - 0.30 * max(0, z2 - z)) for i in (-1, 0, 1) for z2 in np.arange(max(z, 0.47), 0.80, 0.03))
            out += w * r
        return out
    for i in np.nonzero(trunk & (co[:, 2] < 0.80) & (co[:, 2] > HEM - 0.06))[0]:
        x, y, z = co[i]
        z1 = FLARE - (FLARE - z) * (FLARE - LOW) / (FLARE - HEM) if z < FLARE else z
        r0 = math.hypot(x, y)
        w = float(1 - smooth(0.76, 0.80, z))
        r = r0 + (max(r0, fall(math.atan2(x, -y), z1)) - r0) * w
        co[i] = (x * r / r0, y * r / r0, z1)
    return dict(P, co=co)


def dress_shirt(P, a, c, cut):
    """A shirt with a collar and buttons, or a hooded top; trousers and shoes."""
    nm, co = a["name"], P["co"]
    hood = c["hair"] == "hood"
    b = np.zeros(len(co), bool)
    b[P["groups"]["body"]] = True
    loose = 0.010 + (0.004 if hood else 0)
    m = cloth_mat(nm + "ShirtC", c["cloth"], c.get("edge", tuple(v * 0.75 for v in c["cloth"])), 0.010)
    P1 = hang(P)
    garment(P1, nm + "Shirt", cut, loose, m, a["body"], 14)
    legs = np.where(armful(P), -1.0, np.minimum(co[:, 2] - 0.030, 0.53 - co[:, 2]))
    garment(P, nm + "Legs", legs, 0.011 + 0.010 * (1 - smooth(0.05, 0.40, co[:, 2])), cloth_mat(nm + "LegsC", c["legs"], c["legs"], 0), a["body"], 14)
    shoe = T.mat(nm + "Shoe", (0.035, 0.022, 0.016), 0.35, coat=0.3)
    for s in (-1, 1):
        q = co[b & (co[:, 2] < 0.045) & (co[:, 0] * s > 0)]
        lo, hi = q.min(0), q.max(0)
        T.ball(f"{nm}Shoe{s}", ((hi[0] - lo[0]) / 2 + 0.010, (hi[1] - lo[1]) / 2 + 0.012, 0.040), ((hi[0] + lo[0]) / 2, (hi[1] + lo[1]) / 2, 0.026), shoe, a["body"])
    t = surface(P1, b & ~armful(P) & (P["co"][:, 2] > HEM - 0.01))
    nz = P["J"]["neck"][2]
    if hood:
        for s in (-1, 1):                                            # the cords of the hood
            pts = []
            for z in (nz - 0.035, nz - 0.07, nz - 0.11, nz - 0.15):
                h = t.ray_cast(Vector((s * 0.030, -1, z)), Vector((0, 1, 0)))
                pts.append(h[0] + Vector((0, -0.017, 0)))
            T.tube(f"{nm}Cord{s}", pts, 0.0032, T.mat(nm + "CordC", (0.6, 0.6, 0.62), 0.6), a["body"])
        rows = [[], [], [], [], []]                                  # the folds where the hood meets the top
        for i in range(48):
            th = 2 * math.pi * i / 48
            d = Vector((math.sin(th), -math.cos(th), 0))
            up = 0.030 * (1 - math.cos(th)) / 2
            for row, (z, r) in zip(rows, ((nz - 0.030, 0.092), (nz + 0.002, 0.090), (nz + 0.020, 0.082), (nz + 0.016, 0.070), (nz - 0.02, 0.066))):
                row.append(Vector((0, 0.006, z + up - 0.012 * math.cos(th))) + d * (r + 0.004 * math.sin(th * 5)))
        o = T.grid(nm + "Cowl", rows, T.mat(nm + "HoodC", c["cloth"], 0.75, fabric=1.0), a["body"], closed=True)
        o.modifiers.new("ss", "SUBSURF").render_levels = 2
        return
    cm = T.mat(nm + "CollarC", tuple(min(1, v * 1.06) for v in c["cloth"]), 0.7, fabric=1.0)
    rows = [[], [], [], []]                                          # up the neck, over the fold, down and out on the shirt
    for i in range(61):
        th = math.radians(14 + (360 - 28) * i / 60)
        d = Vector((math.sin(th), -math.cos(th), 0))
        pt = 1 - smooth(0.0, 0.55, min(th, 2 * math.pi - th) - math.radians(14))
        for row, (z, off, push) in zip(rows, ((nz - 0.018, 0.006, 0), (nz + 0.012, 0.007, 0), (nz + 0.011, 0.012, 0), (nz - 0.020 - 0.020 * pt, 0.014, 1))):
            z = z - 0.012 * pt - 0.004
            h = t.ray_cast(Vector((0, -0.01, z)) + d * 0.5, -d, 0.5)
            r = min(h[0].xy.length if h[0] else 0.07, 0.10)
            row.append(Vector((0, 0, z)) + d * (r + off))
    o = T.grid(nm + "Collar", rows, cm, a["body"], thick=0.0025)
    o.modifiers.new("ss", "SUBSURF").render_levels = 2
    btn = T.mat(nm + "Btn", c.get("trim", (0.9, 0.9, 0.86)), 0.25, coat=0.5)
    for k in range(6):
        h = t.ray_cast(Vector((0, -1, nz - 0.065 - 0.066 * k)), Vector((0, 1, 0)))
        if h[0]:
            T.ball(f"{nm}Btn{k}", (0.0052, 0.0020, 0.0052), h[0] + Vector((0, -0.0118, 0)), btn, a["body"], 16)
    if c.get("pocket"):
        h = t.ray_cast(Vector((0.060, -1, nz - 0.125)), Vector((0, 1, 0)))
        T.ball(nm + "Pen", (0.0032, 0.0032, 0.016), h[0] + Vector((0, -0.014, 0.0)), T.mat("PenBlue", (0.02, 0.06, 0.40), 0.2, coat=0.6), a["body"], 16)


DRESS = {"saree": dress_saree, "shirt": dress_shirt}


def glasses(P, nm, hs, rgb=(0.02, 0.015, 0.012), r=0.0245):
    m = T.mat(nm + "Frame", rgb, 0.18, coat=0.8)
    ey = P["J"]["l-eye"]
    b = np.zeros(len(P["co"]), bool)
    b[P["groups"]["body"]] = True
    t = surface(P, b & (P["co"][:, 2] > P["J"]["neck"][2]))
    near = [t.ray_cast(Vector((s * ey[0] + 1.14 * r * math.cos(q), -1, ey[2] + 0.92 * r * math.sin(q))), Vector((0, 1, 0)))[0] for s in (-1, 1) for q in np.arange(0, 6.28, 0.2)]
    y = min(h.y for h in near if h) - 0.0035                         # the whole frame stands clear of the nose and the brow
    ear = P["co"][P["groups"]["ears"]]
    for s in (-1, 1):
        ring = [Vector((s * ey[0] + 1.14 * r * math.cos(t) * (1 if abs(math.cos(t)) < 0.7 else 0.98), y + 0.10 * abs(math.cos(t)) * r * (1 if s * math.cos(t) > 0 else -0.3), ey[2] - 0.002 + 0.92 * r * math.sin(t)))
                for t in [2 * math.pi * k / 48 for k in range(49)]]
        T.tube(f"{nm}Rim{s}", ring, 0.0019, m, hs)
        e = ear[ear[:, 0] * s > 0]
        top = e[e[:, 2].argmax()]
        p0 = Vector((s * (ey[0] + 1.14 * r), y + 0.003, ey[2] + 0.004))
        T.tube(f"{nm}Temple{s}", [p0, Vector((s * (abs(top[0]) + 0.004), (p0.y + top[1]) / 2, ey[2] + 0.006)), Vector((s * (abs(top[0]) + 0.002), top[1] + 0.01, ey[2] + 0.006))], 0.0018, m, hs)
    g = ey[0] - 1.14 * r
    T.tube(nm + "Bridge", [Vector((-g, y, ey[2] + 0.004)), Vector((0, y - 0.004, ey[2] + 0.009)), Vector((g, y, ey[2] + 0.004))], 0.0019, m, hs)


def moustache(P, nm, hs, face, rgb, drop=0.007):
    """A sculpted moustache on the upper lip: two soft halves that meet under the nose. Speech moves it with the lip."""
    lip = P["co"][P["groups"]["lips"]]
    z0, lw = lip.max(0)[2], np.abs(lip[:, 0]).max()
    line = []
    for i in range(61):
        u = 2 * i / 60 - 1
        a = abs(u)
        w = lw * 0.20 * (0.78 + 0.35 * math.sin(math.pi * min(1, a * 1.3 + 0.1))) * min(1, math.sqrt((1 - a) / 0.30))
        line.append((u * lw * 1.02, z0 + lw * 0.19 - drop * max(0, a - 0.35) ** 1.3 * 1.6, max(w, 0.00012)))
    return ridge(P, nm + "Moustache", hs, brow_mat(nm + "M", rgb), face, line, 0.80)


# ------------------------------------------------------------------ hair
def off_front(th, w0, w1):
    return min(1, max(0, (abs((th + math.pi) % (2 * math.pi) - math.pi) - w0) / (w1 - w0)))


def hair_bun(P, a, c):
    nm, hs = a["name"], a["hs"]
    m = hair_mat(nm, c["hair_rgb"])
    dev = lambda th: (th + math.pi) % (2 * math.pi) - math.pi
    lim = lambda th: 0.93 - 0.09 * math.exp(-dev(th) ** 2 / 0.03) + 0.58 * T.ease(off_front(th, 0.15, 1.35)) + 0.42 * T.ease(off_front(th, 1.45, 2.4))
    puff = lambda th, t: 0.013 + 0.013 * math.sin(math.pi * min(1, t * 1.15)) * (0.6 + 0.4 * abs(math.sin(th)))
    g = c.get("grey", 0)
    hair_cap(P, nm + "Cap", m, hs, lim, puff, part=0.0, grey=(lambda th, t: g * math.exp(-((abs(dev(th)) - 0.62) / 0.10) ** 2) * t ** 2) if g else None)
    wisps(P, nm + "Wisps", m, hs, lim, puff)
    cc, _ = skull(P)
    T.ball(nm + "Bun", (0.062, 0.050, 0.058), (0, cc.y + 0.155, cc.z - 0.015), m, hs, 48)


def hair_short(P, a, c):
    """A short cut with a side parting: fuller on top, close above the ears and at the neck. `recede` lifts the hairline."""
    nm, hs = a["name"], a["hs"]
    m = hair_mat(nm, c["hair_rgb"])
    dev = lambda th: (th + math.pi) % (2 * math.pi) - math.pi
    rc = c.get("recede", 0.0)
    lim = lambda th: 0.84 - rc * (1 - 0.35 * math.exp(-dev(th) ** 2 / 0.05)) * (1 - off_front(th, 0.6, 1.2)) + 0.62 * T.ease(off_front(th, 0.45, 1.30)) + 0.34 * T.ease(off_front(th, 1.60, 2.5))
    full = c.get("full", 0.020)
    puff = lambda th, t: 0.006 + full * (1 - T.ease((t - 0.25) / 0.75) * (0.35 if abs(dev(th)) < 0.6 else 0.9)) + (0.010 * math.exp(-(dev(th) / 0.6) ** 2) * t * (1 - t) * 4 if full > 0.012 else 0)
    g = c.get("grey", 0)
    hair_cap(P, nm + "Cap", m, hs, lim, puff, part=0.028 if full > 0.012 else None, grey=(lambda th, t: g * (0.5 + 0.5 * off_front(th, 0.6, 1.3))) if g else None)
    wisps(P, nm + "Wisps", m, hs, lim, puff, 3000, reach=0.024)


def hood_up(P, a, c):
    """The hood of the top, drawn over the head, with dark hair just showing under it."""
    nm, hs = a["name"], a["hs"]
    hair_short(P, a, dict(c, hair_rgb=c["hair_rgb"], full=0.004))
    dev = lambda th: (th + math.pi) % (2 * math.pi) - math.pi
    lim = lambda th: 0.66 + 1.92 * T.ease(off_front(th, 0.62, 1.30))
    puff = lambda th, t: 0.026 + 0.012 * off_front(th, 1.0, 2.6) + 0.010 * t
    m = T.mat(nm + "HoodC", c["cloth"], 0.75, fabric=1.0)
    o = hair_cap(P, nm + "Hood", m, hs, lim, lambda th, t: puff(th, t) / max(0.05, 1 - t ** 10 * 0.95))
    sm = o.modifiers.new("soft", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 10
    o.modifiers.move(len(o.modifiers) - 1, 0)
    so = o.modifiers.new("t", "SOLIDIFY")
    so.thickness, so.offset = 0.007, 0


HAIR = {"bun": hair_bun, "short": hair_short, "hood": hood_up}


# ------------------------------------------------------------------ the whole person
def head_parts(P, nm, hs, back=0.0):
    """Lashes, teeth and tongue, on the same shape keys as the face."""
    n = len(P["co"])
    g = lambda *q: np.isin(np.arange(n), np.concatenate([P["groups"][x] for x in q]))
    tv, up = np.concatenate([P["groups"]["helper-upper-teeth"], P["groups"]["helper-lower-teeth"], P["groups"]["helper-tongue"]]), P["groups"]["helper-upper-teeth"]
    for arr in [P["co"], *P["keys"].values()]:                       # bring the teeth to where an open mouth shows them
        arr[tv] += np.array([0, -0.0035, 0])
        arr[up] += np.array([0, -0.0020, -0.0105])
    return [*denture(P, nm, hs, back),
            submesh(P, nm + "Lash", g("helper-l-eyelashes-2", "helper-r-eyelashes-2"), T.mat("FilmLash", (0.006, 0.004, 0.004), 0.5), hs)]


def actor(nm, c, loc=(0, 0, 0), turn=0.0):
    P = person(nm, dict(c["macro"]), c["face"], head=c.get("head", 1.75), eye=c.get("eye", 1.5), hand=c.get("hand", 1.15))
    P["browz"] = c.get("browz", 0.029)
    P["WV"] = weights(P)
    P["N"] = normals(P)
    a = {"name": nm, "c": c, "film": True, "P": P, "moods": [(1, "calm")], "drive": {}, "blinks": [], "gz": [(1, 0, 0)], "arms": {}, "grips": {}}
    T.CAST.append(a)
    a["root"] = T.empty(nm + "Root", None, loc)
    a["root"].rotation_euler.z = turn
    a["body"] = T.empty(nm + "Body", a["root"])
    nz = float(P["J"]["neck"][2])
    piv = (Vector((0, 0.0, nz)), Vector((0, -0.005, nz + 0.050)))
    a["neck0"] = piv[0]
    a["neck"] = T.empty(nm + "Neck", a["body"], piv[0])
    a["head"] = T.empty(nm + "HeadE", a["neck"], piv[1] - piv[0])
    hs = a["hs"] = T.empty(nm + "HeadS", a["head"], -piv[1])         # head space = the person's own space
    a["drive"].update(Neck=a["neck"], Head=a["head"])
    frames = {}
    for s, side in ((1, "L"), (-1, "R")):
        F = frames[side] = arm_frames(P, s)
        em = {k: T.empty(f"{nm}{k}{side}", a["body"]) for k in ("Up", "Lo", "Tw1", "Tw2", "Wr")}
        inv, wr = F["Wr"][0].inverted(), F["Wr"][1]
        fin = []
        for k in range(5):                                           # four fingers, then the thumb
            nk = [f"F{k}{i}" if k < 4 else f"T{i}" for i in range(3)]
            par, at, js = em["Wr"], inv @ (F[nk[0]][1] - wr), []
            for i in range(3):
                e = em[nk[i]] = T.empty(f"{nm}J{side}{k}{i}", par, at)
                js.append(e)
                if i < 2:
                    par, at = e, (0, 0, (F[nk[i + 1]][1] - F[nk[i]][1]).length)
            fin.append(js)
        for e in fin[4]:
            e.rotation_mode = "QUATERNION"
        a["arms"][side] = dict(s=s, u=em["Up"], l=em["Lo"], w=em["Wr"], tw=(em["Tw1"], em["Tw2"]), fin=fin[:4], th=tuple(fin[4]),
                               rest={k: F[k][0] for k in ("Up", "Lo", "Wr")}, sh=F["Up"][1].copy(), up=(F["Lo"][1] - F["Up"][1]).length, lo=(wr - F["Lo"][1]).length)
        a["grips"][side] = [(1, "relax")]
        a["drive"].update({k + side: e for k, e in em.items()})
    rig(P, a, frames, piv)
    if c["kind"] == "saree":
        cut = cut_field(P, (0.066, 0.040, 0.045), ("up", a["arms"]["L"]["up"] * 0.58), 0.565)
    else:
        cut = cut_field(P, (0.052, 0.020, 0.012), ("lo", a["arms"]["L"]["lo"] * 0.97) if c["hair"] == "hood" else ("up", a["arms"]["L"]["up"] * 0.80), HEM)
    body = np.zeros(len(P["co"]), bool)
    body[P["groups"]["body"]] = True
    seen = body & (cut < 0.016) & ((P["co"][:, 2] > 0.60) | armful(P))
    face = submesh(P, nm + "Skin", seen, skin_mat(nm), a["body"])
    skin_to(P, face)
    paint(face, P, c["skin_rgb"], c["lip_rgb"], c.get("blush", 0.4), c.get("beard", 0))
    parts = [face] + head_parts(P, nm, hs, c.get("teeth_back", 0.0))
    parts += brows(P, nm, hs, brow_mat(nm, c.get("brow_rgb", (0.014, 0.009, 0.007))), face, c.get("brow", 0.0036))
    a["mouth"] = parts
    a["gaze"] = [eye(P, s, nm, hs, c.get("iris", (0.075, 0.028, 0.010)))[0] for s in (-1, 1)]
    DRESS[c["kind"]](P, a, c, cut)
    HAIR[c["hair"]](P, a, c)
    if c.get("glasses"):
        glasses(P, nm, hs, c.get("frame_rgb", (0.02, 0.015, 0.012)))
    if c.get("moustache"):
        parts.append(moustache(P, nm, hs, face, c["moustache"]))
    for s, side in ((1, "L"), (-1, "R")):
        arm(a, side, [(1, (s * 0.235, -0.05, 0.50))])
    mood(a, [(1, "calm")])
    return a


# ------------------------------------------------------------------ acting
def arm(a, side, keys, point=None, palm=None, flare=0.6):
    """Two-bone reach like toon.arm, with the elbow behind, and the forearm twisting along its length as the hand turns."""
    A = a["arms"][side]
    s, sh, up, lo = A["s"], A["sh"], A["up"], A["lo"]
    for o in (A["u"], A["l"], *A["tw"], A["w"]):
        o.animation_data_clear()
        o.rotation_mode = "QUATERNION"
    R0l, R0w = A["rest"]["Lo"], A["rest"]["Wr"]
    ax = R0l.col[2].copy()
    prev, last = {}, 0.0
    for f in range(int(keys[0][0]), int(keys[-1][0]) + 1):
        d = T.track(keys, f) - sh
        L = min(d.length, (up + lo) * 0.998)
        d = d.normalized()
        end = sh + d * L
        ca = max(-1, min(1, (up ** 2 + L ** 2 - lo ** 2) / (2 * up * L)))
        pole = Vector((s * flare, 0.45, -0.75))
        pole = (pole - d * pole.dot(d)).normalized()
        el = sh + d * up * ca + pole * up * math.sqrt(max(0.0, 1 - ca ** 2))
        Fu, Fl = frame(el - sh, pole), frame(end - el, pole)
        fd = Vector(T.track(point, f)).normalized() if point else (end - el).normalized()
        x = -s * Vector(T.track(palm, f) if palm else (-s, -0.15, 0.1))
        x = (x - fd * x.dot(fd)).normalized()
        Fw = Matrix((x, fd.cross(x), fd)).transposed()
        q = ((Fl @ R0l.transposed()).transposed() @ (Fw @ R0w.transposed())).to_quaternion()
        tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w)
        tw = last + (tw - last + math.pi) % (2 * math.pi) - math.pi
        last = tw
        Dl = Fl @ R0l.transposed()
        poses = [(A["u"], sh, Fu), (A["l"], el, Fl), (A["w"], end, Fw)]
        poses += [(e, el, Dl @ Matrix.Rotation(tw * h, 3, ax) @ R0l) for e, h in zip(A["tw"], (0.45, 0.90))]
        for o, p, m in poses:
            zq = m.to_quaternion()
            if o.name in prev and prev[o.name].dot(zq) < 0:
                zq.negate()
            prev[o.name] = zq.copy()
            o.location, o.rotation_quaternion = p, zq
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)


def bake_hands(a, n):
    for side, A in a["arms"].items():
        s, ks = A["s"], []
        for i, (f, p) in enumerate(a["grips"][side]):
            if i and f - 9 > ks[-1][0]:
                ks.append((f - 9, *ks[-1][1:]))
            ks.append((f, *T.POSE[p]))
        d0, d1 = Vector((-s * 0.42, 0.62, 0.72)).normalized(), Vector((-s * 0.72, 0.12, 0.72)).normalized()
        for f in range(1, n + 4, 2):
            for k, js in enumerate(A["fin"]):
                v = T._lin(ks, f - 0.9 * k)
                q = v[k] + 0.02 * math.sin(f / 13.0 + k * 1.3 + s)
                for i, (e, mx) in enumerate(zip(js, (70, 88, 60))):
                    e.rotation_euler = (math.radians((1.5 - k) * -5.0 * v[5]) if i == 0 else 0, math.radians(-s * mx * q), 0)
                    e.keyframe_insert("rotation_euler", frame=f)
            t = max(0, min(1, T._lin(ks, f)[4] + 0.02 * math.sin(f / 15.0 + s)))
            q0 = d0.lerp(d1, t).normalized().to_track_quat("Z", "Y")
            A["th"][0].rotation_quaternion = q0
            A["th"][0].keyframe_insert("rotation_quaternion", frame=f)
            turn = Vector((0, 0, 1)).rotation_difference(q0.inverted() @ Vector((s * 0.10, -0.12, 1.0)).normalized())
            for e, amt in zip(A["th"][1:], (0.30, 0.38)):
                e.rotation_quaternion = turn.__class__().slerp(turn, amt * t)
                e.keyframe_insert("rotation_quaternion", frame=f)


FEEL = {"calm": dict(smile=0.28), "happy": dict(smile=0.85, open=0.28, squintL=0.35, squintR=0.35, upL=0.25, upR=0.25),
        "worry": dict(innerL=0.95, innerR=0.95, sad=0.35, press=0.15), "shock": dict(wideL=1, wideR=1, upL=0.8, upR=0.8, innerL=0.5, innerR=0.5, open=0.62),
        "firm": dict(downL=0.55, downR=0.55, press=0.35), "sly": dict(downL=0.45, downR=0.2, outerR=0.7, smile=0.65, squintL=0.45, squintR=0.45),
        "sad": dict(innerL=1, innerR=1, sad=0.75, blinkL=0.22, blinkR=0.22), "proud": dict(smile=0.75, upL=0.35, upR=0.35, blinkL=0.1, blinkR=0.1)}
FKEYS = sorted({k for v in FEEL.values() for k in v} | {"wide", "pucker"})


def mood(a, keys, dur=7):
    ks = []
    for i, (f, m) in enumerate(keys):
        if i:
            ks.append((max(1, f - dur), keys[i - 1][1]))
        ks.append((f, m))
    a["moods"], a["mood_keys"] = keys, ks


def bake_face(a, n, words, a0, fps):
    """Feeling, speech, blinking and gaze added together, one value per frame."""
    sp = T.speech_keys(words, a0, fps) if words else None
    mk = [(f, *[FEEL[m].get(k, 0.0) for k in FKEYS]) for f, m in a["mood_keys"]]
    gz = sorted(a["gz"])
    for f in range(1, n + 3):
        v = dict(zip(FKEYS, T._lin(mk, f)))
        o = w = r = 0.0
        if sp:
            o, w, r = T._lin(sp, f)
            live = max(0.0, 1 - min(abs(f - k[0]) for k in sp) / 8)
            v["smile"] *= 1 - 0.45 * live
            v["press"] *= 1 - live
            v["open"] = max(0.62 * o, v["open"] * (1 - live))
            v["wide"] = 0.45 * w
            v["pucker"] = 0.95 * r
            for s in "LR":                                           # the brows lift a little on the strong syllables
                v["up" + s] = min(1, v["up" + s] + 0.18 * max(0, o - 0.5))
        gx, gy = T._lin(gz, f)
        b = max([0.0] + [max(0, 1 - abs(f - (q + 3)) / 3.2) ** 0.7 for q in a["blinks"]])
        for s in "LR":
            v["blink" + s] = min(1.0, max(v["blink" + s] + 0.22 * max(0, -gy), b))
            v["wide" + s] *= 1 - b
            v["squint" + s] *= 1 - b
        for m in a["mouth"]:
            kb = m.data.shape_keys.key_blocks
            for k, x in v.items():
                if k in kb:
                    kb[k].value = max(0.0, min(1.0, x))
                    kb[k].keyframe_insert("value", frame=f)
        for e in a["gaze"]:
            e.rotation_euler = (math.radians(-15 * gy + 0.5 * math.sin(f / 7.0)), 0, math.radians(23 * gx + 0.7 * math.sin(f / 11.0)))
            e.keyframe_insert("rotation_euler", frame=f)
        if sp:
            a["neck"].rotation_euler.x = math.radians(3.0 * o - 0.8)
            a["neck"].rotation_euler.z = math.radians(2.2 * math.sin(f / 9.0) * min(1, o * 2))
            a["neck"].keyframe_insert("rotation_euler", frame=f)
