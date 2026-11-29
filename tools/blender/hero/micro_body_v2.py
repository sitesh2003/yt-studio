"""Accuracy pass on the body scenes (29 Nov 2026, council checklist: research/council/2026-11-29.md).

Replaces these shots of micro_body.py (same kinds, same options plus new ones); micro_body imports this module and
uses its functions. Units: micrometres, except the nucleosome (nm).
  - spleen: venous-sinus wall of elongated endothelial STAVE cells held by RING fibres; slits between staves
    (~0.6 um across here; red cells pass slits down to ~0.28 um, Moreau et al. 2023, PNAS 120:e2300095120);
    young cells cross edge-on, pinched into a dumbbell; a stiff old cell is held and engulfed by a macrophage
    (irregular body with pseudopods), seen from the red-pulp cord side.
  - neutrophil: ~12 um, see-through cytoplasm showing a 4-lobed nucleus joined by thin bridges and many granules,
    a flat leading edge (lamellipodium) and rear uropod, turning up a chemical gradient released by a rod
    bacterium; engulfs it into a phagosome.
  - nerves: thinly myelinated A-delta fibre (segments made by Schwann cells, each with its nucleus, nodes of
    Ranvier between) beside a Remak bundle - several bare C axons inside one Schwann cell.
  - nucleus: double membrane with nuclear pores, a nucleolus, chromatin territories.
  - capillary: a cut-away wall of endothelial cells (junction lines, flat nuclei), basement membrane, a pericyte.
  - clot: fibrin as a branching mesh.
"""
import math
import random

import bmesh
from mathutils import Vector

G = {}


def bind(g):
    """Share micro.py's helpers and micro_body's shared pieces (rbc, _mat, plasma_dust, ...)."""
    mine = set(MINE)                                            # never overwrite this module's own scenes
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


# ---------------------------------------------------------------- shared
def hero_mat():
    """The recurring red cell: same red, a little brighter, with a fine glowing rim so the eye can follow it."""
    m = bpy.data.materials.get("RBChero")
    if m:
        return m
    m = bpy.data.materials.new("RBChero")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.75, 0.05, 0.04, 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.65
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.18, 0.1)
    b.inputs["Subsurface Scale"].default_value = 0.8
    b.inputs["Coat Weight"].default_value = 0.4
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.7
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.45, 0.25, 1)
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    m["look_v2"] = 1
    return m


def hero_cell(name, loc, rot=(0, 0, 0)):
    o = rbc(name, loc, rot, own_mesh=True)
    o.data.materials.clear()
    o.data.materials.append(hero_mat())
    return o


def arc_tube(name, radius_at, y0, y1, a0, a1, mat, rings=80, segs=48, thick=0.0):
    """An open tube (angles a0..a1 only, so the camera can look in), radius_at(y)."""
    bm = bmesh.new()
    rows = []
    for i in range(rings + 1):
        y = y0 + (y1 - y0) * i / rings
        r = radius_at(y)
        rows.append([bm.verts.new((r * math.cos(a), y, r * math.sin(a)))
                     for a in (a0 + (a1 - a0) * j / segs for j in range(segs + 1))])
    for a, b_ in zip(rows, rows[1:]):
        for j in range(segs):
            bm.faces.new((a[j], a[j + 1], b_[j + 1], b_[j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.data.materials.append(mat)
    if thick:
        sol = o.modifiers.new("T", "SOLIDIFY")
        sol.thickness = thick
    return o


def endothelium_mat(name="EndoCells", base=(0.72, 0.42, 0.42), cell=1.0, stretch=(1, 3, 1), size=0.35):
    """Endothelial lining: flat cells with darker junction lines, elongated along the flow (object Y)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.3)
    b.inputs["Subsurface Scale"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (cell / stretch[0], cell / stretch[1], cell / stretch[2])
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = size
    nt.links.new(mp.outputs["Vector"], v.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.inputs["From Max"].default_value = 0.06
    nt.links.new(v.outputs["Distance"], edge.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (base[0] * 0.45, base[1] * 0.35, base[2] * 0.4, 1)   # junctions
    mix.inputs["B"].default_value = (*base, 1)
    nt.links.new(edge.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    nt.links.new(edge.outputs["Result"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m["look_v2"] = 1
    return m


# ---------------------------------------------------------------- spleen: stave cells, ring fibres, slits
def _dumbbell_key(o):
    """Shape key: the cell pinched in the middle along local X (the direction it crosses the slit), squeezed thin
    along local Z (the slit's narrow way) - the dumbbell red cells take when crossing a splenic slit."""
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Squeeze")
    for v in k.data:
        x, y, z = v.co
        pinch = 1.0 - 0.82 * math.exp(-(x / 1.4) ** 2)
        v.co = (x * 1.25, y * 0.42 * (0.55 + 0.45 * pinch), z * pinch)
    return k


def shot_spleen(cam, tgt):
    """Seen from the red-pulp cord: the sinus wall of parallel stave cells (along Y) bound by ring fibres (along X);
    slits between staves. Cells cross into the sinus (toward -Z). Options: old (a stiff cell held + macrophage),
    hero (our red cell crosses first)."""
    world((0.02, 0.006, 0.008))
    stave_m = endothelium_mat("Stave", (0.78, 0.5, 0.54), cell=1.0, stretch=(1, 6, 1), size=0.55)
    ring_m = _mat("RingFibre", (0.88, 0.8, 0.62), rough=0.45, sss=0.4)
    W, GAP = 2.6, 0.6                                          # stave width, slit width (um)
    xs = [(-6 + i) * (W + GAP) for i in range(13)]
    for i, x in enumerate(xs):                                  # staves: long rounded bars, slightly irregular
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=120, location=(x, 0, 0),
                                            rotation=(math.pi / 2, 0, 0))
        st = bpy.context.object
        st.scale = (W / 2, 0.75, 1.0)
        st.data.materials.append(stave_m)
        bpy.ops.object.shade_smooth()
        nuc = random.uniform(-25, 25)                           # each stave cell bulges at its nucleus
        blob(f"stn{i}", 1.0, (x, nuc, 0.55), (W * 0.42, 3.2, 0.55), stave_m, lump=0.05, subdiv=3)
    for k in range(-14, 15):                                    # ring fibres behind the staves (sinus side)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.45, depth=46, location=(0, k * 3.4, -1.05),
                                            rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(ring_m)
    # red-pulp cord: a loose web of reticular fibres on the camera side
    from micro_anatomy import _tubes
    web = []
    for k in range(40):
        a = Vector((random.uniform(-30, 30), random.uniform(-40, 40), random.uniform(4, 30)))
        b = a + Vector((random.uniform(-12, 12), random.uniform(-12, 12), random.uniform(-8, 8)))
        web.append([(tuple(a), 0.18), (tuple(a.lerp(b, 0.5) + Vector((0, 0, 1.5))), 0.16), (tuple(b), 0.14)])
    _tubes("reticular", web, _mat("Reticular", (0.8, 0.72, 0.6), rough=0.5), empty("Ret"), res=2, smooth=True)
    # sinus lumen behind the wall: cells already through, drifting along the sinus
    for i in range(26):
        p = Vector((random.uniform(-20, 20), random.uniform(-40, 40), random.uniform(-14, -5)))
        o = rbc(f"sin{i}", p, (random.uniform(-0.4, 0.4), math.pi / 2 + random.uniform(-0.5, 0.5), random.uniform(0, 6)))
        key_loc(o, [(1, p), (N, p + Vector((0, 6 * N / FPS, 0)))])
        linear(o)
    # cells crossing: each lines up edge-on with a slit, squeezes through as a dumbbell, relaxes beyond
    slits = [(xs[i] + xs[i + 1]) / 2 for i in range(len(xs) - 1)]
    plan = [(5, -6.0, 0.06), (7, 5.0, 0.24), (3, 12.0, 0.42), (8, -14.0, 0.58), (6, 18.0, 0.74)]
    for j, (si, y, t0) in enumerate(plan):
        x = slits[si]
        hero = SHOT.get("hero") and j == 0
        o = hero_cell(f"cr{j}", (x, y, 9)) if hero else rbc(f"cr{j}", (x, y, 9), own_mesh=True)
        k = _dumbbell_key(o)
        f_line = int(N * t0)
        f_mid = f_line + int(0.7 * FPS)
        f_out = f_mid + int(0.7 * FPS)
        edge_on = (math.pi / 2, 0, math.pi / 2)                 # local X -> world -Z (crossing), local Z -> world X
        drift = (random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), random.uniform(0, 6))
        steps = [(1, (x + 4, y - 3, 14), drift, 0.0), (f_line, (x, y, 4.2), edge_on, 0.0),
                 (f_line + 6, (x, y, 2.6), edge_on, 0.6), (f_mid, (x, y, 0.0), edge_on, 1.0),
                 (f_out - 6, (x, y, -2.6), edge_on, 0.6), (f_out, (x, y, -4.4), edge_on, 0.0),
                 (N, (x, y + 4, -6.5), edge_on, 0.0)]
        for fr, p, r, kv in steps:
            if fr > N:
                break
            fr = max(1, fr)
            o.location, o.rotation_euler, k.value = p, r, kv
            o.keyframe_insert("location", frame=fr)
            o.keyframe_insert("rotation_euler", frame=fr)
            k.keyframe_insert("value", frame=fr)
    if SHOT.get("old", True):
        x = slits[4]
        old = rbc("old", (x - 6, -24, 16), (0.3, 0.2, 1.0), old=True)
        fa = int(N * 0.22)
        key_loc(old, [(1, (x - 6, -24, 16)), (fa, (x, -22, 4.6)), (N, (x, -22, 4.4))])
        old.rotation_euler = (math.pi / 2, 0, math.pi / 2)
        old.keyframe_insert("rotation_euler", frame=fa)
        mm = _mat("Macro", (0.82, 0.8, 0.72), rough=0.55, sss=0.7, sss_r=(1, 0.9, 0.7), sss_s=2.0)
        mac = empty("macroR", (x - 22, -34, 14))
        blob("macB", 7.5, (0, 0, 0), (1.2, 0.9, 0.8), mm, lump=2.0, lump_scale=0.35, subdiv=5, parent=mac)
        pods = []
        for j in range(6):                                      # pseudopods reaching out, longest toward the cell
            d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.6, 0.6))).normalized()
            if j < 2:
                d = (Vector((x, -22, 4.4)) - Vector((x - 22, -34, 14))).normalized() + d * 0.25
            pd = blob(f"pod{j}", 1.4, tuple(d * 6.5), (1, 1, 3.2), mm, lump=0.5, lump_scale=0.4, subdiv=3, parent=mac)
            pd.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            pods.append(pd)
        fm, fe = int(N * 0.45), int(N * 0.88)
        key_loc(mac, [(1, (x - 24, -36, 15)), (fm, (x - 10, -27, 9)), (fe, (x - 1.5, -22.5, 6.5))])
        smooth(mac)
        for pd in pods[:2]:
            for fr, s_ in ((1, 0.6), (fm, 1.3), (fe, 0.4)):
                pd.scale = (1, 1, 3.2 * s_)
                pd.keyframe_insert("scale", frame=fr)
        for fr, sc in ((1, 1.0), (fm, 1.0), (fe, 0.0)):
            old.scale = (sc, sc, sc)
            old.keyframe_insert("scale", frame=fr)
    plasma_dust(150, ((-40, 40), (-40, 30), (-14, 30)))
    area_light((-30, -40, 50), (0, 0, 0), 9000, (1.0, 0.86, 0.74), 26)
    area_light((30, 20, 14), (0, 0, 0), 4500, (0.5, 0.7, 1.0), 20)
    area_light((0, 0, -30), (0, 0, 0), 2500, (1.0, 0.5, 0.45), 30)          # glow from the sinus behind the slits
    key_loc(cam, [(1, (10, -27, 17)), (N, (5, -22, 12))])
    key_loc(tgt, [(1, (0, -8, 1)), (N, (0, -10, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 6.3)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- neutrophil chasing a bacterium up a gradient
def _neutrophil(name):
    root = empty(name)
    skin = bpy.data.materials.get("NeutroSkin")
    if not skin:
        skin = _mat("NeutroSkin", (0.86, 0.88, 0.94), rough=0.35, alpha=0.3, sss=0.2)
        skin.use_backface_culling = False
    blob(name + "b", 5.6, (0, 0, 0), (1.0, 1.05, 0.62), skin, lump=1.0, lump_scale=0.35, subdiv=5, parent=root)
    # leading edge: a thin ruffled sheet in front (+Y), rear uropod
    blob(name + "lam", 4.2, (0, 5.2, -1.6), (1.35, 0.6, 0.16), skin, lump=0.45, lump_scale=0.3, subdiv=4, parent=root)
    blob(name + "uro", 1.6, (0, -5.8, 0.4), (0.8, 1.2, 0.8), skin, lump=0.3, subdiv=3, parent=root)
    nm = _mat("NeutroNuc", (0.42, 0.18, 0.55), rough=0.5, sss=0.5, emit=(0.5, 0.25, 0.75), emit_s=0.35)
    lobes = [(-2.1, -0.8, 0.2), (-0.6, 0.7, 0.4), (1.1, 0.3, 0.1), (2.3, -1.2, 0.3)]
    for i, p in enumerate(lobes):                               # 4 lobes ...
        blob(f"{name}l{i}", 1.25, p, (1, 0.85, 0.75), nm, lump=0.15, subdiv=3, parent=root)
    from micro_anatomy import _tubes
    _tubes(name + "br", [[(lobes[i], 0.3), (lobes[i + 1], 0.3)] for i in range(3)], nm, root, res=3)   # ... thin bridges
    gm = _mat("Granule", (0.95, 0.9, 0.75), rough=0.3, emit=(1.0, 0.85, 0.55), emit_s=0.6)
    for i in range(140):                                        # granules filling the cytoplasm
        while True:
            p = Vector((random.uniform(-4.6, 4.6), random.uniform(-4.6, 4.6), random.uniform(-2.6, 2.6)))
            if (p.x / 4.8) ** 2 + (p.y / 5.0) ** 2 + (p.z / 2.9) ** 2 < 1:
                break
        blob(f"{name}g{i}", random.uniform(0.14, 0.24), tuple(p), (1, 1, 1), gm, lump=0, subdiv=1, parent=root)
    return root


def shot_chase(cam, tgt):
    """On a blood smear among red cells: a rod bacterium leaks a chemical (glowing specks fading with distance);
    the neutrophil turns up that gradient, leading edge first. Option: engulf (ends with the bacterium inside a
    phagosome), hero (not used)."""
    world((0.72, 0.7, 0.66), 0.35)
    gm = _mat("Smear", (0.86, 0.8, 0.74), rough=0.6)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -3.6))
    bpy.context.object.data.materials.append(gm)
    for i in range(90):
        while True:
            p = Vector((random.uniform(-70, 70), random.uniform(-50, 80), -2.5))
            if abs(p.x) > 11 or p.y < -40 or p.y > 50:
                break
        rbc(f"sm{i}", p, (random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), random.uniform(0, 6)))
    bm_ = _mat("Bact", (0.25, 0.72, 0.3), rough=0.35, sss=0.4, emit=(0.3, 1.0, 0.35), emit_s=1.6)
    bac = blob("bact", 1.0, (0, 0, 0), (0.55, 1.4, 0.55), bm_, lump=0, subdiv=3)
    path = []
    p = Vector((0, 0, -1.6))
    for k in range(int(N / 4) + 2):
        p = p + Vector((math.sin(k * 0.55) * 1.0 + random.uniform(-0.5, 0.5), 0.75, 0))
        path.append((1 + k * 4, p.copy()))
    engulf = bool(SHOT.get("engulf"))
    stop = int(N * 0.7) if engulf else N + 1
    neu = _neutrophil("neu")
    neu.location = (0, -20, 0)
    lag = int(2.2 * FPS)
    last = None
    for fr, q in path:
        if fr > N:
            break
        held = [x for x in path if x[0] < stop][-1][1] if fr >= stop else q
        bac.location = held
        bac.keyframe_insert("location", frame=fr)
        nb = [x for x in path if x[0] <= fr - lag] or [path[0]]
        aim = nb[-1][1] if fr < stop else held
        pos = Vector((aim.x, aim.y - 7.5, 0)) if fr < stop else Vector((held.x, held.y, 0))
        if last is not None and (pos - last).length > 1e-3:
            neu.rotation_euler = (pos - last).to_track_quat("Y", "Z").to_euler()
            neu.keyframe_insert("rotation_euler", frame=fr)
        neu.location = pos
        neu.keyframe_insert("location", frame=fr)
        last = pos
    if engulf:                                                  # inside: a phagosome bubble round the bacterium
        ph = blob("phago", 1.9, (0, 0, 0), (0.8, 1.2, 0.8), _mat("Phago", (0.95, 0.95, 1.0), rough=0.2, alpha=0.3, trans=0.5),
                  lump=0, subdiv=3)
        held = [x for x in path if x[0] < stop][-1][1]
        ph.location = held
        for fr, s_ in ((1, 0.0), (stop, 0.0), (min(N, stop + int(0.8 * FPS)), 1.0)):
            ph.scale = (0.8 * s_ + 1e-3, 1.2 * s_ + 1e-3, 0.8 * s_ + 1e-3)
            ph.keyframe_insert("scale", frame=fr)
    cm = glow("Chemo", (0.55, 1.0, 0.65), 3.0)                  # the gradient: specks thick near the bacterium
    for i in range(180):
        fr0 = random.randint(-N, N)
        src_ = dict(path).get(max(1, min(N, fr0 - fr0 % 4 + 1)), path[0][1])
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)).normalized()
        sp = blob(f"ch{i}", 0.12, tuple(src_), (1, 1, 1), cm, lump=0, subdiv=1)
        a, b = max(1, fr0), min(N, fr0 + int(3 * FPS))
        if b <= a:
            sp.hide_render = True
            continue
        key_loc(sp, [(a, src_ + d * 1.5 * max(0, (a - fr0)) / FPS * 4), (b, src_ + d * 12)])
        linear(sp)
        for fr, s_ in ((a, 1.0), (b, 0.05)):
            sp.scale = (s_, s_, s_)
            sp.keyframe_insert("scale", frame=fr)
    area_light((-40, -50, 70), (0, 0, 0), 1.8e4, (1.0, 0.95, 0.88), 50)
    area_light((50, 30, 30), (0, 0, 0), 5e3, (0.6, 0.75, 1.0), 30)
    end_y = path[min(len(path) - 1, N // 4)][1].y
    key_loc(cam, [(1, (10, -32, 22)), (N, (8, end_y - 22, 18))])
    key_loc(tgt, [(1, (0, -10, -1)), (N, (0, end_y - 4, -1))])
    smooth(cam)
    smooth(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)


# ---------------------------------------------------------------- nerves: A-delta (thin myelin) vs a Remak bundle
def shot_nerve(cam, tgt):
    """Options: mode 'race' | 'myelin' | 'bare'. A-delta: axon + thin myelin segments (Schwann cells, each with its
    nucleus), nodes of Ranvier where the signal appears in jumps. C: five bare axons inside one Remak Schwann cell,
    a slow continuous wave on one of them. Speeds on screen are slowed, labels carry the real figures."""
    world((0.004, 0.006, 0.018))
    mode = SHOT.get("mode", "race")
    portrait_ = SC.render.resolution_y > SC.render.resolution_x
    axon = organic("Axon2", (0.85, 0.45, 0.3), (1.0, 0.5, 0.25), 0.4, sss=1.0, noise=0.6)
    myel = _mat("Myelin", (0.92, 0.9, 0.82), rough=0.3, sss=0.7, sss_r=(1, 0.95, 0.85), sss_s=1.5, coat=0.3)
    schw = _mat("SchwannNuc", (0.55, 0.42, 0.7), rough=0.45, sss=0.5)
    remak = _mat("Remak", (0.85, 0.78, 0.7), rough=0.35, trans=0.45, alpha=0.4, sss=0.4)
    remak.use_backface_culling = False
    fast = glow("PulseFast", (0.45, 0.95, 1.0), 14.0)
    slow = glow("PulseSlow", (1.0, 0.55, 0.2), 10.0)
    L, seg, node = 320, 24.0, 1.2
    xa, xc = {"race": (-6, 6), "myelin": (0, None), "bare": (None, 0)}[mode]
    T = N / FPS
    if xa is not None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.75, depth=L, location=(xa, L / 2 - 40, 0),
                                            rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(axon)
        nodes, y = [], -40.0
        while y < L - 40:
            bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.45, depth=seg - node, location=(xa, y + seg / 2, 0),
                                                rotation=(math.pi / 2, 0, 0))
            s = bpy.context.object
            bv = s.modifiers.new("B", "BEVEL")
            bv.width, bv.segments = 0.6, 4
            s.data.materials.append(myel)
            bpy.ops.object.shade_smooth()
            a = random.uniform(0, 6.28)                          # this segment's Schwann cell nucleus
            a = random.choice((0.6, 1.2, 2.0, 2.6))              # on the side the camera sees
            blob(f"sn{len(nodes)}", 1.0, (xa + 1.55 * math.cos(a), y + seg / 2, 1.55 * math.sin(a)), (0.7, 3.2, 0.7),
                 schw, lump=0.05, subdiv=3)
            nodes.append(y + seg)
            y += seg
        hop = max(1, int(SHOT.get("hop", 2)))
        for rep in range(0, N, hop * len(nodes) + int(0.6 * FPS)):
            for j, ny in enumerate(nodes):
                fr = 1 + rep + j * hop
                if fr > N:
                    break
                bpy.ops.mesh.primitive_torus_add(major_radius=0.95, minor_radius=0.4, location=(xa, ny - node / 2, 0),
                                                 rotation=(math.pi / 2, 0, 0))
                ring = bpy.context.object
                ring.data.materials.append(fast)
                for f_, s_ in ((fr - 1, 0.01), (fr, 1.5), (fr + 5, 0.01)):
                    ring.scale = (s_, s_, s_)
                    ring.keyframe_insert("scale", frame=max(1, f_))
    if xc is not None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=2.3, depth=L, location=(xc, L / 2 - 40, 0),
                                            rotation=(math.pi / 2, 0, 0))
        rm = bpy.context.object
        rm.scale = (1.0, 1.0, 0.85)
        rm.data.materials.append(remak)
        blob("remakN", 1.0, (xc, 30, 2.0), (1.4, 4.0, 0.6), schw, lump=0.05, subdiv=3)
        offs = [(0, 0), (1.1, 0.5), (-1.1, 0.4), (0.6, -0.9), (-0.7, -0.8)]
        for k, (ox, oz) in enumerate(offs):                     # five bare C axons inside one Schwann cell
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.33, depth=L, location=(xc + ox, L / 2 - 40, oz),
                                                rotation=(math.pi / 2, 0, 0))
            bpy.context.object.data.materials.append(axon)
        crawl = float(SHOT.get("crawl", 5.0))
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=5, location=(xc, -30, 0),
                                            rotation=(math.pi / 2, 0, 0))
        band = bpy.context.object
        band.data.materials.append(slow)
        key_loc(band, [(1, (xc, -30, 0)), (N, (xc, -30 + crawl * T, 0))])
        linear(band)
    plasma_dust(150, ((-30, 30), (-50, 300), (-20, 20)), rgb=(0.4, 0.8, 1.0))
    area_light((20, -30, 30), (0, 20, 0), 6000, (1.0, 0.8, 0.6), 24)
    area_light((-30, 0, -5), (0, 20, 0), 2500, (0.3, 0.7, 1.0), 20)
    if portrait_ and mode == "race":
        key_loc(cam, [(1, (3, -48, 40)), (N, (3, -12, 37))])
        key_loc(tgt, [(1, (0, 4, 0)), (N, (0, 40, 0))])
    elif portrait_:
        key_loc(cam, [(1, (2, -22, 15)), (N, (2, 6, 13))])
        key_loc(tgt, [(1, (0, -2, 0)), (N, (0, 26, 0))])
    elif mode == "race":
        key_loc(cam, [(1, (28, -52, 18)), (N, (25, -16, 15))])
        key_loc(tgt, [(1, (0, -4, 0)), (N, (0, 30, 0))])
    else:
        key_loc(cam, [(1, (13, -26, 7)), (N, (11, 2, 6))])
        key_loc(tgt, [(1, (0, -12, 0)), (N, (0, 14, 0))])
    smooth(cam)
    smooth(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.6, 0.7)


# ---------------------------------------------------------------- nucleus: envelope, pores, nucleolus, chromatin
def shot_nucleus(cam, tgt):
    from micro_anatomy import _tubes
    world((0.006, 0.006, 0.016))
    cm = _mat("CellM", (0.6, 0.75, 0.9), rough=0.3, trans=0.6, alpha=0.16)
    cm.use_backface_culling = False
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=30)
    bpy.context.object.data.materials.append(cm)
    env = _mat("NucEnv", (0.62, 0.5, 0.9), rough=0.35, alpha=0.32, sss=0.3)
    env.use_backface_culling = False
    for r in (9.0, 9.45):                                       # the double membrane
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r)
        bpy.context.object.data.materials.append(env)
    pore = _mat("Pore", (0.95, 0.85, 0.55), rough=0.4, emit=(1.0, 0.8, 0.45), emit_s=1.1)
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(220):                                        # nuclear pores spread over the envelope
        z = 1 - 2 * (i + 0.5) / 220
        rr = math.sqrt(1 - z * z)
        n = Vector((rr * math.cos(golden * i), rr * math.sin(golden * i), z))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.07, location=tuple(n * 9.25))
        t = bpy.context.object
        t.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        t.data.materials.append(pore)
    nucleolus = organic("Nucleolus", (0.38, 0.16, 0.42), (0.6, 0.25, 0.6), 0.3, sss=0.5, noise=1.5, rough=0.5)
    blob("nucleolus", 2.3, (2.5, -1.0, 1.2), (1, 0.9, 0.85), nucleolus, lump=0.4, lump_scale=0.6, subdiv=4)
    chrom = _mat("Chromatin", (0.8, 0.45, 0.75), rough=0.45, sss=0.4, emit=(0.95, 0.55, 0.85), emit_s=0.5)
    strands = []
    for c in range(46):                                         # 46 chromosomes, each in its own territory
        p = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized() * random.uniform(0, 6.5)
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        pts = []
        for k in range(150):
            d = (d + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.7).normalized()
            q = p + d * 0.33
            if q.length > 8.3 or (q - Vector((2.5, -1.0, 1.2))).length < 2.5:
                d = -d
                q = p + d * 0.33
            p = q
            pts.append((tuple(p), 0.08))
        strands.append(pts)
    _tubes("chrom", strands, chrom, empty("Chr"), res=2, smooth=True)
    mito = _mat("Mito", (0.9, 0.5, 0.35), rough=0.4, sss=0.6)
    er = _mat("ER", (0.55, 0.65, 0.85), rough=0.4, alpha=0.6, trans=0.3)
    for i in range(26):
        p = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized() * random.uniform(13, 26)
        o = blob(f"mt{i}", 1.0, tuple(p), (2.4, 0.9, 0.9), mito, lump=0.08, subdiv=3)
        o.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
    for i in range(6):                                          # rough ER sheets hugging the nucleus
        a = i * math.pi / 3
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=11.5 + i * 0.9)
        e = bpy.context.object
        e.scale = (1, 1, 0.25)
        e.rotation_euler = (a * 0.6, a, 0)
        e.data.materials.append(er)
        bs = e.modifiers.new("C", "BOOLEAN")
        bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 20, math.sin(a) * 20, 0))
        cut = bpy.context.object
        cut.scale = (26, 26, 40)
        cut.hide_render = True
        cut.hide_viewport = True
        bs.object, bs.operation = cut, "INTERSECT"
    area_light((-40, -60, 50), (0, 0, 0), 1.5e4, (1.0, 0.9, 0.8), 40)
    area_light((50, 30, -20), (0, 0, 0), 5e3, (0.5, 0.7, 1.0), 30)
    if SHOT.get("dive", True):
        key_loc(cam, [(1, (30, -95, 40)), (N, (3, -17, 4))])
    else:
        key_loc(cam, [(1, (8, -30, 10)), (N, (4, -22, 6))])
    key_loc(tgt, [(1, (0, 0, 0)), (N, (0, 0, 0))])
    smooth(cam)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)
    bloom(0.5, 0.8)


# ---------------------------------------------------------------- capillary: cut-away endothelium, pericyte
def shot_capillary(cam, tgt):
    """A capillary (~5-6 um lumen) narrower than a red cell (7.8 um), cut open on the camera side: endothelial cells
    with junctions and flat nuclei, a basement membrane, a pericyte wrapping it. Cells arrive from a wider vessel,
    deform into a cup (the 'parachute') and pass single file. Options: count, speed, look_y, hero."""
    world((0.012, 0.005, 0.007))
    Rc = 2.9

    def r_at(y):
        if y > -30:
            return Rc
        t = min(1.0, (-30 - y) / 26.0)
        return Rc + (14 - Rc) * t * t * (3 - 2 * t)

    endo = endothelium_mat("CapEndo", (0.82, 0.52, 0.55), cell=1.0, stretch=(1, 3.5, 1), size=0.45)
    endo.use_backface_culling = False
    bmem = _mat("BaseMem", (0.85, 0.78, 0.62), rough=0.5, alpha=0.55, trans=0.3)
    bmem.use_backface_culling = False
    a0, a1 = math.radians(70), math.radians(290)                # the +X side (toward the camera) is cut away
    arc_tube("capWall", lambda y: r_at(y) + 0.25, -60, 130, a0, a1, endo, thick=0.35)
    arc_tube("capBM", lambda y: r_at(y) + 0.75, -60, 130, a0 + 0.08, a1 - 0.08, bmem, thick=0.08)
    em = _mat("EndoN", (0.6, 0.35, 0.5), rough=0.5, sss=0.6)
    for i in range(9):                                          # flat endothelial nuclei bulging into the wall
        y = -20 + i * 17 + random.uniform(-4, 4)
        a = random.uniform(a0 + 0.5, a1 - 0.5)
        r = r_at(y) + 0.45
        o = blob(f"endo{i}", 1.0, (math.cos(a) * r, y, math.sin(a) * r), (1.0, 2.8, 0.45), em, lump=0.05, subdiv=3)
        o.rotation_euler = (0, -a + math.pi / 2, 0)
    pm = _mat("Pericyte", (0.72, 0.58, 0.48), rough=0.5, sss=0.6)
    from micro_anatomy import _tubes
    py = 40.0
    blob("pericyte", 1.6, (-math.cos(0.3) * (Rc + 1.4), py, -math.sin(0.3) * (Rc + 1.4)), (1.4, 2.4, 0.7), pm, lump=0.1, subdiv=3)
    arms = []
    for k in range(5):                                          # its processes wrap round the tube
        ys = py + (k - 2) * 3.5
        arms.append([((math.cos(a) * (Rc + 1.25), ys + 0.4 * math.sin(a * 2), math.sin(a) * (Rc + 1.25)), 0.32)
                     for a in [math.pi + 0.3 + t * 0.3 for t in range(-6, 7)]])
    _tubes("periArms", arms, pm, empty("Peri"), res=3, smooth=True)
    v = float(SHOT.get("speed", 12.0))
    T = N / FPS
    gap = 9.0
    n = int(SHOT.get("count", 16))
    for i in range(n):
        y0 = -64 + i * gap - v * T * 0.4
        hero = SHOT.get("hero") and i == n // 2
        o = (hero_cell if hero else (lambda nm, l, r=(0, 0, 0): rbc(nm, l, r, own_mesh=True)))(
            f"cap{i}", (0, y0, 0), (random.uniform(0, 3), random.uniform(0, 3), 0))
        k = fold_key(o)
        y1 = y0 + v * T

        def frame_at(y):
            return 1 + (y - y0) / max(1e-3, (y1 - y0)) * (N - 1)

        key_loc(o, [(1, (0, y0, 0)), (N, (0, y1, 0))])
        linear(o)
        fa, fb = frame_at(-40), frame_at(-30)
        for fr, val, rot in ((1, 0.0, o.rotation_euler[:]), (fa, 0.0, o.rotation_euler[:]),
                             (fb, 1.0, (math.pi / 2, 0, 0)), (N, 1.0, (math.pi / 2, 0, 0.6))):
            fr = int(max(1, min(N, fr)))
            k.value = val
            k.keyframe_insert("value", frame=fr)
            o.rotation_euler = rot
            o.keyframe_insert("rotation_euler", frame=fr)
    plasma_dust(160, ((-12, 12), (-70, 120), (-12, 12)), rgb=(1.0, 0.75, 0.6), s=(0.04, 0.1))
    yc = float(SHOT.get("look_y", -18))
    area_light((-20, -30, 30), (0, 0, 0), 7000, (1.0, 0.86, 0.72), 18)
    area_light((25, 10, -10), (0, 0, 0), 3200, (0.5, 0.7, 1.0), 14)
    area_light((16, yc - 6, 10), (0, yc + 6, 0), 2600, (1.0, 0.9, 0.82), 10)     # into the cut-open side
    key_loc(cam, [(1, (22, yc - 10, 6)), (N, (19, yc + 6, 4))])
    key_loc(tgt, [(1, (0, yc - 4, 0)), (N, (0, yc + 10, 0))])
    linear(cam)
    linear(tgt)
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 5.6)
    bloom(0.4, 0.9)


# ---------------------------------------------------------------- fibrin: a branching mesh
def fibrin_mesh(f_mesh, n_nodes=70, box=((-14, 14), (-32, 32), (0, 8))):
    from micro_anatomy import _tubes
    fm = _mat("Fibrin", (0.93, 0.91, 0.84), rough=0.35, sss=0.4)
    (x0, x1), (y0, y1), (z0, z1) = box
    nodes = [Vector((random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1))) for _ in range(n_nodes)]
    edges = set()
    for i, a in enumerate(nodes):                               # each branch point joins its 3 nearest neighbours
        near = sorted(range(len(nodes)), key=lambda j: (nodes[j] - a).length)[1:4]
        for j in near:
            edges.add(tuple(sorted((i, j))))
    for k, (i, j) in enumerate(sorted(edges)):
        a, b = nodes[i], nodes[j]
        mid = a.lerp(b, 0.5) + Vector((random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6)))
        r = random.uniform(0.08, 0.16)
        o = _tubes(f"fib{k}", [[(tuple(a), r), (tuple(mid), r), (tuple(b), r)]], fm, empty(f"F{k}"), res=2, smooth=True)
        f0 = f_mesh + int(random.uniform(0, 0.3) * N)
        if f0 <= 1:
            continue
        for fr, v in ((1, 0.0), (f0, 0.0), (min(N, f0 + int(1.0 * FPS)), 1.0)):
            o.data.bevel_factor_end = v
            o.data.keyframe_insert("bevel_factor_end", frame=max(1, min(N, fr)))


# ---------------------------------------------------------------- the arm: why a vein looks blue (units: cm)
def shot_arm(cam, tgt):
    """A forearm (units: cm) with a vein ~2 mm under the skin. Skin scatters red light further than blue (subsurface
    radius red > green > blue, as in real skin), so above the dark-red blood the skin reads bluish-grey next to the
    skin around it - the effect Kienle et al. 1996 describe. Option: cut (a window opens in the skin over the vein
    and shows the dark red vein itself)."""
    import look
    world((0.06, 0.055, 0.055), 0.8)
    skin = look.skin("ArmSkin", (0.66, 0.44, 0.33), unit_cm=1.0)
    b_ = skin.node_tree.nodes["Principled BSDF"]
    b_.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.2)
    b_.inputs["Subsurface Scale"].default_value = 0.26                  # ~2.6 mm for red, far less for blue
    for n_ in skin.node_tree.nodes:
        if n_.type == "BUMP":
            n_.inputs["Strength"].default_value = 0.08
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=3.4, depth=26, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    arm = bpy.context.object
    arm.scale = (1.0, 0.78, 1.0)                                 # local Y is world Z after the rotation
    bv = arm.modifiers.new("B", "BEVEL")
    bv.width, bv.segments = 1.2, 8
    arm.data.materials.append(skin)
    bpy.ops.object.shade_smooth()
    blood = _mat("VeinBlood", (0.22, 0.012, 0.02), rough=0.5)          # deoxygenated blood: dark red
    from micro_anatomy import _tubes
    top = 3.4 * 0.78
    vein = [((0.6 * math.sin(y / 4.0) + 0.22 * math.sin(y / 1.6), y, top - 0.22), 0.21) for y in [k * 0.5 for k in range(-16, 17)]]
    branch = [((0.6 * math.sin(-3 / 4.0) + k * 0.16, -3 + k * 0.6, top - 0.24), 0.13) for k in range(0, 12)]
    _tubes("vein", [vein, branch], blood, empty("V"), res=6, smooth=True)
    # what the eye sees: the vein's line through the skin, a slight ridge that reads blue-grey against the skin
    # (an illustration of the perceived colour; the cut below shows the real dark-red blood)
    seen = bpy.data.materials.get("VeinSeen") or look.skin("VeinSeen", (0.53, 0.5, 0.56), unit_cm=1.0)
    ridge = [((x, y, top - 0.18), r * 1.1) for (x, y, _), r in vein]
    ridge_b = [((x, y, top - 0.16), r * 1.1) for (x, y, _), r in branch]
    _tubes("veinSeen", [ridge, ridge_b], seen, empty("VS"), res=6, smooth=True)
    if SHOT.get("cut"):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.3, 0.8, top + 0.1))
        win = bpy.context.object
        win.hide_render = True
        win.hide_viewport = True
        bo = arm.modifiers.new("Cut", "BOOLEAN")
        bo.object, bo.operation, bo.solver = win, "DIFFERENCE", "EXACT"
        f0, f1 = int(N * 0.15), int(N * 0.55)
        vs = bpy.data.objects["veinSeen"]                      # the seen colour goes as the skin opens
        for fr, h in ((1, False), (f0 + 3, True)):
            vs.hide_render = h
            vs.keyframe_insert("hide_render", frame=fr)
        for fr, sc in ((1, (0.001, 0.001, 0.9)), (f0, (0.001, 0.001, 0.9)), (f1, (1.9, 4.6, 0.9))):
            win.scale = sc
            win.keyframe_insert("scale", frame=fr)
        flesh = _mat("Flesh", (0.6, 0.12, 0.1), rough=0.5, sss=0.6, sss_r=(1, 0.3, 0.2), sss_s=0.1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=3.15, depth=25.8, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
        core = bpy.context.object
        core.scale = (1.0, 0.76, 1.0)
        core.data.materials.append(flesh)
        bpy.ops.object.shade_smooth()
    area_light((-8, -4, 16), (0, 0, top), 900, (1.0, 0.96, 0.9), 12)
    area_light((11, 3, 7), (0, 0, top), 300, (0.85, 0.9, 1.0), 10)
    key_loc(cam, [(1, (6.5, -4.5, 9.0)), (N, (5.0, -3.0, 7.4))])
    key_loc(tgt, [(1, (0.2, 0.4, top - 0.3)), (N, (0.2, 0.8, top - 0.3))])
    smooth(cam)
    cam.data.clip_start = 0.01
    cam.data.dof.aperture_fstop = SHOT.get("fstop", 8.0)


MINE = {k for k in list(globals()) if not k.startswith("__")}
