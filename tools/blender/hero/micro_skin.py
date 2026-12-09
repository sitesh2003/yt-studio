"""Skin science shots for the hybrid Shorts (owner, 09 Dec 2026: Blender top notch for the science, Veo for real life).
First used by finger_prune. Rendered with look "cycles" (micro.py).

Sources (checked 09 Dec 2026):
- Wilder-Smith & Chow 2003, Microvasc Res 66:68: water immersion and a numbing cream (EMLA) cause near-identical
  digit skin wrinkling and drop in digit blood flow (25 volunteers): wrinkling follows vasoconstriction.
- O'Riain 1973, BMJ 3:615: denervated fingers do not wrinkle in warm water; the wrinkle test of nerve function.

Kinds:
  sk_block  mode 'relax'   smooth fingertip skin, full vessels, slow push-in
            mode 'squeeze' a nerve pulse arrives, the vessels narrow, the pad loses volume, the skin folds
            mode 'compare' two blocks: nerve intact (folds) vs nerve cut (a gap in the nerve; stays smooth)
            mode 'final'   folded skin, narrow vessels, slow push-in to the folds
Units: mm-ish (block 8 wide). The block's wrinkle depth K (0 smooth .. 1 folded) and vessel radius are keyframed.
"""
import math
import random

from mathutils import Vector

KINDS = ("sk_block",)


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def M(name, base, rough=0.4, sss=0.0, rad=(1, .4, .2), trans=0.0, ior=1.45, coat=0.0, emit=None, es=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = rad
    b.inputs["Subsurface Scale"].default_value = 0.15
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


W = D = 4.0
TOP, MID = 0.9, 0.55


def key_k(fr_k):
    """[(frame, K), ...] -> eased curve of the fold depth."""
    return sorted(fr_k)


def k_at(curve, f):
    if f <= curve[0][0]:
        return curve[0][1]
    for (f0, k0), (f1, k1) in zip(curve, curve[1:]):
        if f <= f1:
            t = (f - f0) / max(1, f1 - f0)
            t = t * t * (3 - 2 * t)
            return k0 + (k1 - k0) * t
    return curve[-1][1]


def block(x, curve, nerve_cut=False, seed=7):
    """One skin cutaway at x. curve = [(frame, K)]. Returns the epidermis object."""
    random.seed(seed)
    epi = M("Epidermis", (0.80, 0.52, 0.40), rough=0.32, sss=0.55, coat=0.35)
    der = M("Dermis", (0.74, 0.32, 0.30), rough=0.5, sss=0.75, rad=(1, .3, .2))
    res = M("Resin", (0.96, 0.98, 1.0), rough=0.02, trans=1.0, ior=1.45)
    ves = M("Vessel", (0.72, 0.04, 0.03), rough=0.25, sss=0.6, rad=(1, .1, .05), coat=0.5)
    nrv = M("Nerve", (0.95, 0.80, 0.35), rough=0.35, sss=0.4, coat=0.3)
    pulse = M("Pulse", (1.0, 0.85, 0.3), emit=(1.0, 0.8, 0.25), es=40.0)

    def slab(name, z0, z1, m, fold):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=200, y_subdivisions=200, size=1, location=(x, 0, z1))
        o = bpy.context.object
        o.name = name
        o.scale = (W, D, 1)
        bpy.ops.object.transform_apply(scale=True)
        if fold:
            tex = bpy.data.textures.new(name + "_t", "VORONOI")
            tex.distance_metric = "DISTANCE"
            tex.noise_scale = 0.9
            dm = o.modifiers.new("fold", "DISPLACE")
            dm.texture = tex
            dm.mid_level = 0.0
            dm.texture_coords = "GLOBAL" if False else "LOCAL"
            for f, k in curve:
                dm.strength = -0.04 - 0.34 * k
                dm.keyframe_insert("strength", frame=f)
            sub = o.modifiers.new("s", "SUBSURF")
            sub.levels = sub.render_levels = 1
        so = o.modifiers.new("sol", "SOLIDIFY")
        so.thickness = z1 - z0
        so.offset = -1
        so.use_even_offset = True
        o.data.materials.append(m)
        bpy.ops.object.shade_smooth()
        return o

    e = slab("Epidermis", MID, TOP, epi, True)
    slab("Dermis", 0.0, MID, der, False)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, -1.2))
    r = bpy.context.object
    r.scale = (W, D, 2.4)
    bpy.ops.object.transform_apply(scale=True)
    bv = r.modifiers.new("b", "BEVEL")
    bv.width = 0.04
    bv.segments = 4
    r.data.materials.append(res)

    # vessels: they stay inside the block (clamped), radius keyed by K (narrow when folded)
    def tube(points, r0):
        cu = bpy.data.curves.new("v", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_resolution = 6
        cu.use_fill_caps = True
        sp = cu.splines.new("NURBS")
        sp.points.add(len(points) - 1)
        for p, c in zip(sp.points, points):
            p.co = (*c, 1)
        sp.use_endpoint_u = True
        sp.order_u = 4
        for i, p in enumerate(sp.points):
            p.radius = 1.0 - 0.6 * i / max(1, len(points) - 1)
        for f, k in curve:
            cu.bevel_depth = r0 * (1.0 - 0.55 * k)
            cu.keyframe_insert("bevel_depth", frame=f)
        o = bpy.data.objects.new("vessel", cu)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(ves)

    lim = W / 2 - 0.25

    def branch(p, d, r0, depth):
        pts = [p]
        for _ in range(5):
            p = p + d * 0.35 + Vector((random.uniform(-.1, .1), random.uniform(-.1, .1), 0))
            p.x = max(x - lim, min(x + lim, p.x))
            p.y = max(-lim, min(lim, p.y))
            if p.z > 0.4:
                p.z = 0.4
                d = Vector((d.x, d.y, 0)).normalized() if (abs(d.x) + abs(d.y)) > 1e-3 else Vector((1, 0, 0))
            pts.append(p.copy())
        tube(pts, r0)
        if depth > 0:
            for s in (-1, 1):
                nd = (d + Vector((s * 0.55, random.uniform(-.4, .4), 0.15))).normalized()
                branch(p, nd, r0 * 0.62, depth - 1)

    for vx in (-1.0, 0.9):
        branch(Vector((x + vx, random.uniform(-.5, .5), -2.3)), Vector((0, 0, 1)), 0.13, 3)

    # the nerve: comes up the back of the block and runs under the dermis to the vessels
    pts = [Vector((x - 1.6, 1.4, -2.3)), Vector((x - 1.5, 1.3, -1.0)), Vector((x - 1.2, 1.1, 0.1)),
           Vector((x - 0.3, 0.6, 0.25)), Vector((x + 0.8, 0.2, 0.3))]
    cut_at = 2 if nerve_cut else None
    segs = [pts] if cut_at is None else [pts[:cut_at + 1], pts[cut_at + 1:]]
    for k_, sp_pts in enumerate(segs):
        if cut_at is not None and k_ == 0:
            sp_pts = sp_pts[:-1] + [sp_pts[-2].lerp(sp_pts[-1], 0.6)]      # the cut: a visible gap
        if cut_at is not None and k_ == 1:
            sp_pts = [pts[cut_at].lerp(pts[cut_at + 1], 0.55)] + sp_pts
        cu = bpy.data.curves.new("n", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.07
        cu.bevel_resolution = 6
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(sp_pts) - 1)
        for p, c in zip(sp.points, sp_pts):
            p.co = (*c, 1)
        o = bpy.data.objects.new("nerve", cu)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(nrv)

    # signal pulses travel up the nerve while K rises; a cut nerve stops them at the gap
    f_go, f_end = curve[0][0], curve[-1][0]
    stop = (cut_at + 0.55) / (len(pts) - 1) if cut_at is not None else 1.0
    if curve[-1][1] > curve[0][1] or nerve_cut:
        for j in range(3):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12)
            s = bpy.context.object
            s.data.materials.append(pulse)
            span = max(12, (f_end - f_go) // 2)
            for fr in range(1, N + 1):
                u = (fr - f_go - j * span * 0.4) / span
                vis = 0.0 <= u <= stop
                u = min(max(u, 0.0), stop)
                seg = min(len(pts) - 2, int(u * (len(pts) - 1)))
                t = u * (len(pts) - 1) - seg
                s.location = pts[seg].lerp(pts[seg + 1], t)
                s.scale = (1, 1, 1) if vis else (0.001, 0.001, 0.001)
                s.keyframe_insert("location", frame=fr)
                s.keyframe_insert("scale", frame=fr)
    return e


def studio():
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -2.41))
    bpy.context.object.data.materials.append(M("Floor", (0.07, 0.07, 0.08), rough=0.35))

    def area(loc, rot, size, e, col=(1, 1, 1)):
        bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
        L = bpy.context.object.data
        L.size, L.energy, L.color = size, e, col
    area((-6, -6, 8), (math.radians(45), 0, math.radians(-45)), 5, 3500)
    area((5, 6, 4), (math.radians(-65), 0, math.radians(140)), 3, 2200, (.8, .9, 1))
    area((0, -8, -1), (math.radians(95), 0, 0), 4, 500)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.025, 1)


def build(cam, tgt):
    mode = SHOT.get("mode", "relax")
    studio()
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = tgt
    cam.data.dof.aperture_fstop = 5.6
    if mode == "compare":
        block(-2.6, [(1, 0.0), (int(N * 0.25), 0.0), (int(N * 0.8), 1.0)], seed=7)
        block(2.6, [(1, 0.0), (N, 0.0)], nerve_cut=True, seed=11)
        key_loc(cam, [(1, (0.0, -17.5, 7.0)), (N, (0.0, -16.5, 6.5))])
        key_loc(tgt, [(1, (0, 0, -0.5)), (N, (0, 0, -0.4))])
        cam.data.lens = 32
    else:
        curve = {"relax": [(1, 0.0), (N, 0.0)],
                 "squeeze": [(1, 0.0), (int(N * 0.3), 0.0), (int(N * 0.85), 1.0)],
                 "final": [(1, 1.0), (N, 1.0)]}[mode]
        block(0.0, curve)
        start = {"relax": (7.5, -11.0, 5.2), "squeeze": (6.8, -10.0, 4.6), "final": (5.0, -8.0, 4.4)}[mode]
        end = {"relax": (6.4, -9.4, 4.4), "squeeze": (6.0, -8.8, 4.0), "final": (3.6, -6.0, 3.0)}[mode]
        key_loc(cam, [(1, start), (N, end)])
        key_loc(tgt, [(1, (0, 0, -0.5)), (N, (0, 0, 0.2 if mode == "final" else -0.3))])
        cam.data.lens = 60 if mode == "final" else 42
    smooth(cam)
    smooth(tgt)
