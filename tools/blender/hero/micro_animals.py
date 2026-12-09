"""Animal and physics Shorts for 17-20 Dec (council 08 Dec 2026, research/council/2026-12-08.md). Look v2.

Sources (checked 08 Dec): Patek & Caldwell 2005 J Exp Biol 208:3655 (impact 400-1,501 N, cavitation peak 504 N,
two peaks 390-480 us apart); Patek, Korff & Caldwell 2004 Nature 428:819 (spring-loaded strike, cavitation);
Hutchinson et al. 2003 Nature 422:493 (Asian elephants to 6.8 m/s, no aerial phase, running mechanics);
Gart et al. 2015 PNAS 112:15798 (19 dogs; the tongue accelerates up, a water column follows, jaws close on it);
Levin, da Silveira & Rizzato 2006 Am J Phys 74:815 (1.7 m copper pipe, 6 g magnet, 22.9 s).

Kinds (everything procedural, nothing downloaded):
  an_shrimp  mode 'strike' (side view: the club hits a snail shell, the shell bursts, a bubble flashes) |
             'bubble' (close: the cavitation bubble grows and collapses, a second shock ring) | 'spring' (the club cocked)
  an_elephant mode 'run' (tracking side view at speed, a glow under every planted foot) | 'feet' (low, slow, the feet) |
             'bounce' (the body's centre traced as a bouncing line)
  an_dog     mode 'lap' (side view over a bowl: tongue down, curls back, column up, jaws snap) | 'slow' (closer, slower)
  an_magnet  mode 'race' (clear pipe vs copper pipe, both magnets let go at once) | 'eddy' (cut-away copper, the
             current rings above and below the magnet, pushing back)
Units: shrimp cm, elephant m, dog cm, magnet cm.
"""
import math
import random

import bmesh
from mathutils import Vector

KINDS = ("an_shrimp", "an_elephant", "an_dog", "an_magnet")


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


def P(name, base, rough=0.4, metal=0.0, alpha=1.0, coat=0.0, emit=None, es=0.0, sss=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if sss and "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = sss
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "DITHERED"
    return m


def meta(name, parts, m, parent=None, res=0.4):
    """Metaball body from [(co, r, (sx, sy, sz)), ...]; parts fuse like flesh."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res
    mb.render_resolution = res / 2
    mb.threshold = 0.5
    for co, r, sz in parts:
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = co
        e.radius = r * 1.7
        e.size_x, e.size_y, e.size_z = sz
        e.stiffness = 2.0
    o = bpy.data.objects.new(name, mb)
    SC.collection.objects.link(o)
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def lathe(name, profile, mat, segs=64):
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


def show_at(o, fr_on, fr_off=None):
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=max(1, fr_on))
    if fr_off:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=fr_off)


def key_scale(o, frames_vals):
    for fr, s in frames_vals:
        o.scale = (s, s, s) if isinstance(s, (int, float)) else s
        o.keyframe_insert("scale", frame=fr)


def specks(n, box, mat, r=0.05, name="sp"):
    """Drifting particles in the water or air, so the eye reads depth and motion."""
    (x0, x1), (y0, y1), (z0, z1) = box
    for i in range(n):
        p = Vector((random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1)))
        o = blob(f"{name}{i}", r * random.uniform(0.6, 1.4), tuple(p), (1, 1, 1), mat, lump=0, subdiv=1)
        key_loc(o, [(1, p), (N, p + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 1.5))) * r * 20)])
        linear(o)


# ================================================================ mantis shrimp (cm)
def spotted(name, base, spot, scale=2.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.9
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (*spot, 1)
    ramp.color_ramp.elements[1].position = 0.2
    ramp.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def shrimp(name):
    """A peacock mantis shrimp ~13 cm long along +X, the front of the head at local x = 6, belly at z = 0.
    The raptorial arm hangs folded under the head and swings FORWARD (+X) about its pivot's Y axis.
    Returns (root, arm pivot)."""
    root = empty(name)
    body = spotted("ShrimpBody", (0.1, 0.45, 0.2), (0.05, 0.2, 0.08), 3.0)
    head_m = spotted("ShrimpHead", (0.12, 0.55, 0.3), (0.9, 0.5, 0.1), 4.0)
    red = P("ShrimpRed", (0.85, 0.15, 0.08), rough=0.3, coat=0.8)
    segs = [((1.4 - k * 1.25, 0, 1.0 - k * 0.04), 0.95 - k * 0.06, (1.15, 1.3, 0.62)) for k in range(7)]
    meta(name + "abd", segs, body, root, res=0.2)
    for k in range(6):                                     # the hard rim of each abdominal plate
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.07, location=(0.8 - k * 1.25, 0, 1.0 - k * 0.04))
        t = bpy.context.object
        t.rotation_euler = (0, math.pi / 2, 0)
        t.scale = ((0.62 - k * 0.03), (1.3 - k * 0.07), 1)
        t.data.materials.append(red if k % 2 else head_m)
        t.parent = root
    for sy in (-1, 1):                                     # tail fan
        blob(name + "fan", 0.9, (-7.8, sy * 0.9, 0.75), (1.3, 0.7, 0.12), red, lump=0, parent=root)
    blob(name + "telson", 0.9, (-8.1, 0, 0.75), (1.3, 0.8, 0.14), head_m, lump=0, parent=root)
    meta(name + "head", [((3.4, 0, 1.15), 1.15, (1.35, 1.0, 0.75)), ((5.0, 0, 1.25), 0.75, (1.1, 0.8, 0.65))], head_m, root, res=0.2)
    eye = P("ShrimpEye", (0.08, 0.3, 0.15), rough=0.12, coat=1.0, emit=(0.2, 0.7, 0.4), es=0.3)
    stalk = P("Stalk", (0.85, 0.7, 0.3), rough=0.4)
    for sy in (-1, 1):                                     # the famous stalked eyes
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.13, depth=1.1, location=(5.7, sy * 0.3, 2.0),
                                            rotation=(sy * 0.3, 0.3, 0))
        bpy.context.object.data.materials.append(stalk)
        bpy.context.object.parent = root
        blob(name + "eye", 0.32, (5.9, sy * 0.5, 2.5), (1.0, 0.8, 1.2), eye, lump=0, parent=root)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.05, location=(5.9, sy * 0.5, 2.5))
        bpy.context.object.data.materials.append(P("EyeBand", (0.9, 0.75, 0.2), rough=0.3))   # the mid-band
        bpy.context.object.parent = root
    for sy in (-1, 1):                                     # antennae with the orange scales
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.04, depth=4.0, location=(7.4, sy * 0.6, 2.1),
                                            rotation=(0, 1.25, sy * 0.35))
        bpy.context.object.data.materials.append(stalk)
        bpy.context.object.parent = root
        blob(name + "scale", 0.5, (6.5, sy * 1.0, 1.55), (1.0, 0.45, 0.1), P("Scale", (1.0, 0.45, 0.1), coat=0.6), lump=0, parent=root)
    for k in range(5):                                     # walking legs, red
        for sy in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=1.3, location=(1.8 - k * 0.9, sy * 0.85, 0.35),
                                                rotation=(sy * 0.6, 0, 0))
            bpy.context.object.data.materials.append(red)
            bpy.context.object.parent = root
    # raptorial arm, a jackknife: the merus (upper arm) points forward and down from under the head and stays put;
    # the club hangs from its tip (the elbow) folded BACK along it, and the strike swings it up and forward
    sh = empty(name + "shoulder", (5.0, -1.05, 1.0))
    sh.parent = root
    sh.rotation_euler = (0, 1.92, 0)                       # local +Z along the merus: forward (+X) and a little down
    meta(name + "merus", [((0, 0, 0.45), 0.36, (0.75, 0.7, 1.35)), ((0, 0, 1.2), 0.33, (0.7, 0.65, 1.2))], head_m, sh, res=0.1)
    piv = empty(name + "elbow", (0, 0, 1.6))
    piv.parent = sh
    blob(name + "club", 0.5, (0.0, 0, 0.95), (0.8, 0.7, 1.35), P("Club", (0.95, 0.35, 0.22), rough=0.25, coat=1.0), lump=0, parent=piv)
    blob(name + "heel", 0.36, (0.0, 0, 1.65), (0.95, 0.85, 0.75), P("Heel", (0.97, 0.9, 0.8), rough=0.18, coat=1.0), lump=0, parent=piv)
    return root, piv


def snail(name, loc):
    """A sea snail shell (cm): stacked whorls shrinking to the apex, banded. Returns the shell root."""
    m = bpy.data.materials.get("SnailShell")
    if not m:
        m = bpy.data.materials.new("SnailShell")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Coat Weight"].default_value = 0.5
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.inputs["Scale"].default_value = 1.2
        wv.inputs["Distortion"].default_value = 3.0
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (0.9, 0.82, 0.62, 1)
        mix.inputs["B"].default_value = (0.42, 0.2, 0.08, 1)
        nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    root = empty(name, loc)
    for k in range(5):
        r = 1.45 * 0.7 ** k
        blob(f"{name}w{k}", r, (0.35 * k, 0, r * 0.85 + 0.55 * k), (1.1, 1.0, 0.85), m, lump=0.02, parent=root)
    return root


ARM_REST, ARM_HIT = -3.07, -0.61        # elbow angle (radians about Y, in the merus frame): folded back, struck forward


def shot_shrimp(cam, tgt):
    mode = SHOT.get("mode", "strike")
    world((0.004, 0.03, 0.06), 0.8)
    sand = P("Sand", (0.32, 0.28, 0.21), rough=0.9)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    bpy.context.object.data.materials.append(sand)
    for i in range(30):                                    # rubble and coral heads behind, so it reads as a reef
        x, y = random.uniform(-25, 25), random.uniform(4, 40)
        blob(f"peb{i}", random.uniform(0.6, 3.0), (x, y, 0.2), (1, 1, random.uniform(0.5, 1.2)),
             P("Coral" if i % 3 else "Rock", (0.45, 0.22, 0.35) if i % 3 else (0.3, 0.3, 0.28), rough=0.8), lump=0.3, subdiv=2)
    specks(35, ((-8, 10), (-8, 12), (0.5, 9)), glow("Mote", (0.7, 0.9, 1.0), 0.5), r=0.04)
    root, piv = shrimp("ms")
    root.location = (-6, 0, 0)                             # head front at world x = 0; arm pivot at world (-1, -1.05)
    sh_loc = Vector((3.7, -1.05, 0))                       # the snail sits where the struck heel lands (~x 2.2)
    shell = snail("snail", tuple(sh_loc))
    bub_at = Vector((2.25, -1.05, 1.0))
    strikes = [F(f) for f in SHOT.get("strikes", [0.04])]
    shock = glow("Shock", (0.6, 0.85, 1.0), 3.0)
    piv.rotation_euler = (0, ARM_REST, 0)
    piv.keyframe_insert("rotation_euler", frame=1)
    for si, fs in enumerate(strikes):
        piv.rotation_euler = (0, ARM_REST, 0)
        piv.keyframe_insert("rotation_euler", frame=max(1, fs - 2))
        piv.rotation_euler = (0, ARM_HIT, 0)                # the snap: two frames
        piv.keyframe_insert("rotation_euler", frame=fs)
        piv.rotation_euler = (0, ARM_HIT - 0.08, 0)
        piv.keyframe_insert("rotation_euler", frame=fs + 6)
        piv.rotation_euler = (0, ARM_REST, 0)
        piv.keyframe_insert("rotation_euler", frame=fs + 26)
        b = blob(f"bub{si}", 0.6, tuple(bub_at), (1, 1, 1),
                 P("Bubble", (0.9, 0.97, 1.0), rough=0.02, alpha=0.4, coat=1.0, emit=(0.8, 0.95, 1.0), es=2.0), lump=0, subdiv=3)
        key_scale(b, [(1, 0.01), (fs, 0.05), (fs + 4, 1.0), (fs + 9, 0.02)])
        show_at(b, fs, fs + 10)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.025, location=tuple(bub_at))
        ring = bpy.context.object
        ring.rotation_euler = (math.pi / 2, 0, 0)
        ring.data.materials.append(shock)
        key_scale(ring, [(fs + 9, 0.2), (fs + 24, 3.2)])
        show_at(ring, fs + 9, fs + 25)
        lt = bpy.data.lights.new("Flash", "POINT")
        lt.color = (0.75, 0.9, 1.0)
        lo = bpy.data.objects.new("Flash", lt)
        SC.collection.objects.link(lo)
        lo.location = tuple(bub_at + Vector((0, -1.2, 0.6)))
        for fr, e in ((1, 0), (fs - 1, 0), (fs, 300), (fs + 4, 60), (fs + 9, 600), (fs + 12, 0)):
            lt.energy = e
            lt.keyframe_insert("energy", frame=max(1, fr))
    f0 = strikes[0]
    if SHOT.get("burst", True):                            # the shell bursts on the first strike
        for ch in shell.children:
            ch.hide_render = False
            ch.keyframe_insert("hide_render", frame=1)
            ch.hide_render = True
            ch.keyframe_insert("hide_render", frame=f0 + 1)
        frag = bpy.data.materials["SnailShell"]
        for i in range(40):
            d = Vector((random.uniform(0.3, 1.0), random.uniform(-1, 0.6), random.uniform(0.1, 1.0))).normalized()
            p0 = sh_loc + Vector((random.uniform(-1.2, 1.2), random.uniform(-1, 1), random.uniform(0.3, 2.6)))
            o = blob(f"frag{i}", random.uniform(0.12, 0.38), tuple(p0), (1, 0.7, 0.3), frag, lump=0.05, subdiv=1)
            show_at(o, f0 + 1)
            key_loc(o, [(f0 + 1, p0), (min(N, f0 + 45), p0 + d * random.uniform(3, 7) + Vector((0, 0, -0.8)))])
            o.rotation_euler = (0, 0, 0)
            o.keyframe_insert("rotation_euler", frame=f0 + 1)
            o.rotation_euler = (random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(-6, 6))
            o.keyframe_insert("rotation_euler", frame=min(N, f0 + 45))
    area_light((-6, -14, 22), (1, 0, 1), 2600, (0.75, 0.9, 1.0), 16)    # sunlight through water
    area_light((10, -4, 6), (2, -1, 1.5), 700, (1.0, 0.85, 0.6), 6)      # warm rim from the front
    if mode == "bubble":
        key_loc(cam, [(1, (1.4, -6.5, 1.1)), (N, (1.7, -5.4, 1.05))])
        key_loc(tgt, [(1, tuple(bub_at + Vector((0.2, 0, 0))))])
        cam.data.dof.aperture_fstop = 2.8
    elif mode == "spring":
        key_loc(cam, [(1, (0.4, -8.0, 1.2)), (N, (0.6, -6.8, 1.15))])
        key_loc(tgt, [(1, (1.0, -1.0, 1.0))])
        cam.data.dof.aperture_fstop = 4.0
    else:                                                  # strike: head, arm and shell, side on
        key_loc(cam, [(1, (1.8, -12.5, 1.3)), (N, (1.9, -10.5, 1.25))])
        key_loc(tgt, [(1, (1.8, 0, 1.55))])
        cam.data.dof.aperture_fstop = 5.6
    smooth(cam)
    bloom(0.6, 0.8)


# ================================================================ elephant (m)
SPEED = 6.8         # m/s, Hutchinson et al. 2003
STRIDE_HZ = 2.0     # strides a second at top speed (fits ~3.4 m strides)
DUTY = 0.42         # each foot on the ground 42% of a stride; four feet a quarter apart -> never airborne


def leg_reach(o):
    """How far below its pivot a metaball leg reaches (the evaluated mesh's lowest point)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    z = min((v.co.z for v in me.vertices), default=-1.9)
    ev.to_mesh_clear()
    return -z


def elephant(name):
    """An Asian elephant ~2.6 m at the shoulder, facing +X. Returns (root, body, trunk pivot, [(hip, phase)], leg length)."""
    skin = bpy.data.materials.get("EleSkin")
    if not skin:
        skin = bpy.data.materials.new("EleSkin")
        skin.use_nodes = True
        nt = skin.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.85
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 1.5
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.2, 0.18, 0.17, 1)
        ramp.color_ramp.elements[1].color = (0.36, 0.32, 0.3, 1)
        nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.5
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 22
        vor.feature = "DISTANCE_TO_EDGE"
        nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    root = empty(name)
    body = empty(name + "body", (0, 0, 0))
    body.parent = root
    meta(name + "torso", [((0, 0, 2.2), 0.62, (1.7, 0.95, 0.95)),
                          ((0.55, 0, 2.3), 0.58, (1.2, 0.95, 1.0)),
                          ((-0.75, 0, 2.15), 0.56, (1.1, 0.95, 0.95)),
                          ((1.55, 0, 2.55), 0.42, (1.0, 0.85, 1.05)),    # head
                          ((1.7, 0, 3.0), 0.22, (0.9, 0.7, 0.6)),        # twin domes of an Asian elephant
                          ((1.95, 0, 2.4), 0.26, (0.8, 0.75, 0.9))], skin, body, res=0.1)
    tk = empty(name + "trunkpiv", (2.05, 0, 2.3))
    tk.parent = body
    pts = []
    for k in range(16):                                    # one smooth tapering trunk, curling forward at the tip
        t = k / 15
        pts.append(((0.22 * t + 0.25 * t ** 3, 0, -1.6 * t), 0.17 - 0.09 * t, (1, 1, 1)))
    meta(name + "trunk", pts, skin, tk, res=0.05)
    for sy in (-1, 1):                                     # ears, smaller than an African's
        ear = blob(name + "ear", 0.48, (1.35, sy * 0.62, 2.55), (0.22, 0.75, 1.0), skin, lump=0.03, parent=body)
        ear.rotation_euler = (0, 0.15, sy * 0.35)
        blob(name + "eye", 0.045, (1.86, sy * 0.4, 2.62), (1, 1, 1), P("EleEye", (0.03, 0.02, 0.01), rough=0.1, coat=1.0), lump=0, parent=body)
    blob(name + "tail", 0.06, (-1.55, 0, 1.75), (0.5, 0.5, 5.0), skin, lump=0, parent=body)
    legs = []
    L = None
    for x, sy, ph in ((-0.8, 1, 0.0), (0.85, 1, 0.25), (-0.8, -1, 0.5), (0.85, -1, 0.75)):
        pv = empty(name + "hip", (x, sy * 0.42, 2.0))
        pv.parent = body
        lg = meta(name + "leg", [((0, 0, -0.2), 0.3, (1, 1, 1.6)), ((0, 0, -0.8), 0.27, (1, 1, 1.7)),
                                 ((0, 0, -1.4), 0.27, (1, 1, 1.5))], skin, pv, res=0.06)
        for k in (-1, 0, 1):                               # three small toenails at the front of the foot
            blob(name + "nail", 0.07, (0.24, k * 0.12, -1.78), (0.9, 1.1, 0.6), P("Nail", (0.7, 0.66, 0.58), rough=0.5), lump=0, parent=pv)
        if L is None:
            L = leg_reach(lg)
        legs.append((pv, ph))
    for pv, _ in legs:                                     # hips at the height that puts the soles on the ground
        pv.location.z = L - 0.02
    return root, body, tk, legs, L


def gait(root, body, tk, legs, slow=1.0, glow_mat=None, L=1.9):
    """Move at SPEED (times `slow`, the playback rate), legs swinging, the body bouncing twice a stride."""
    T = N / FPS
    v = SPEED * slow
    key_loc(root, [(1, (0, 0, 0)), (N, (v * T, 0, 0))])
    linear(root)
    hz = STRIDE_HZ * slow
    amp = math.asin(min(0.95, (SPEED / STRIDE_HZ * DUTY) / 2 / L))     # stance sweep half-angle
    pads = []
    for pv, ph in legs:
        stance = []
        for fr in range(1, N + 1):
            t = (fr - 1) / FPS
            u = (t * hz + ph) % 1.0
            if u < DUTY:                                   # stance: foot planted, leg sweeps back
                a = -amp + 2 * amp * (u / DUTY)
                lift = 1.0 / max(0.85, math.cos(a))
                stance.append(fr)
            else:                                          # swing: leg shortens and swings forward
                w = (u - DUTY) / (1 - DUTY)
                a = amp - 2 * amp * (0.5 - 0.5 * math.cos(math.pi * w))
                lift = 1.0 - 0.18 * math.sin(math.pi * w)
            pv.rotation_euler = (0, a, 0)
            pv.keyframe_insert("rotation_euler", frame=fr)
            pv.scale = (1, 1, lift)
            pv.keyframe_insert("scale", frame=fr)
        if glow_mat:                                       # a glow on the ground under each planted foot
            runs, start = [], None
            for fr in range(1, N + 2):
                on = fr in stance
                if on and start is None:
                    start = fr
                if not on and start is not None:
                    runs.append((start, fr))
                    start = None
            for i, (a_, b_) in enumerate(runs):
                t0 = (a_ - 1) / FPS
                # foot x at plant time: root x + hip offset + forward reach
                hip_x = pv.location.x
                x = v * t0 + hip_x + L * math.sin(amp)
                bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.36, depth=0.02, location=(x, pv.location.y, 0.012))
                pad = bpy.context.object
                pad.data.materials.append(glow_mat)
                show_at(pad, a_, b_)
                pads.append(pad)
    for fr in range(1, N + 1, 2):                          # bounce: twice a stride, lowest mid-stance
        t = (fr - 1) / FPS
        body.location = (0, 0, 0.06 * math.cos(4 * math.pi * hz * t))
        body.keyframe_insert("location", frame=fr)
        tk.rotation_euler = (0, 0.12 * math.sin(2 * math.pi * hz * t), 0)
        tk.keyframe_insert("rotation_euler", frame=fr)
    return pads


def savanna():
    world((0.45, 0.55, 0.7), 0.7)
    m = bpy.data.materials.new("Dirt")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.3, 0.22, 0.14, 1)
    ramp.color_ramp.elements[1].color = (0.46, 0.36, 0.24, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=600, location=(60, 0, 0))
    bpy.context.object.data.materials.append(m)
    grass = P("Grass", (0.35, 0.42, 0.15), rough=0.8)
    for i in range(260):                                   # tufts and stones, so speed reads
        x, y = random.uniform(-20, 140), random.choice([random.uniform(-14, -1.5), random.uniform(1.5, 40)])
        o = blob(f"tuft{i}", random.uniform(0.12, 0.35), (x, y, 0.08), (1, 1, random.uniform(0.6, 1.8)), grass, lump=0.3, subdiv=1)
    for i in range(30):
        blob(f"tree{i}", random.uniform(1.5, 3.0), (random.uniform(-10, 160), random.uniform(25, 60), random.uniform(3, 5)),
             (1.6, 1.6, 0.6), P("Canopy", (0.2, 0.3, 0.12), rough=0.8), lump=0.3, subdiv=2)
    area_light((-40, -60, 80), (40, 0, 0), 1.6e5, (1.0, 0.93, 0.8), 60)


def shot_elephant(cam, tgt):
    mode = SHOT.get("mode", "run")
    savanna()
    slow = float(SHOT.get("slow", 1.0 if mode == "run" else 0.4))
    root, body, tk, legs, L = elephant("el")
    pad = glow("FootDown", (0.3, 1.0, 0.55), 6.0) if SHOT.get("pads", mode != "bounce") else None
    gait(root, body, tk, legs, slow, pad, L)
    T = N / FPS
    v = SPEED * slow
    if mode == "bounce":                                   # the body's centre traced as a glowing bouncing line
        tr = glow("Trace", (1.0, 0.8, 0.2), 8.0)
        hz = STRIDE_HZ * slow
        for fr in range(1, N + 1, 2):
            t = (fr - 1) / FPS
            o = blob(f"tr{fr}", 0.06, (v * t, -0.0, 2.0 + 0.06 * 4 * math.cos(4 * math.pi * hz * t)), (1, 1, 1), tr, lump=0, subdiv=1)
            show_at(o, fr)
    if mode == "feet":
        key_loc(cam, [(1, (0.6, -4.6, 0.45)), (N, (v * T + 0.6, -4.3, 0.45))])
        key_loc(tgt, [(1, (0.2, 0, 0.5)), (N, (v * T + 0.2, 0, 0.5))])
        cam.data.dof.aperture_fstop = 5.6
    elif mode == "bounce":
        key_loc(cam, [(1, (0.2, -9.5, 2.0)), (N, (v * T + 0.2, -9.0, 2.0))])
        key_loc(tgt, [(1, (0.0, 0, 1.7)), (N, (v * T, 0, 1.7))])
        cam.data.dof.aperture_fstop = 8.0
    else:                                                  # run: tracking, slightly ahead, low and close for power
        key_loc(cam, [(1, (3.2, -7.5, 1.6)), (N, (v * T + 1.8, -8.5, 1.8))])
        key_loc(tgt, [(1, (0.6, 0, 1.6)), (N, (v * T + 0.4, 0, 1.6))])
        cam.data.dof.aperture_fstop = 5.6
    linear(cam)
    linear(tgt)


# ================================================================ dog (cm)
SURF = -10.0                         # water surface height
MOUTH = Vector((5.4, 0.0, 0.45))      # where the tongue leaves the mouth (the jaw hinge is the head's origin)


def fur_mat():
    fur = bpy.data.materials.get("Fur")
    if fur:
        return fur
    fur = bpy.data.materials.new("Fur")
    fur.use_nodes = True
    nt = fur.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.6
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.5, 0.28, 0.12, 1)       # a tan dog
    ramp.color_ramp.elements[1].color = (0.78, 0.52, 0.28, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    st = nt.nodes.new("ShaderNodeTexWave")
    st.inputs["Scale"].default_value = 6
    st.inputs["Distortion"].default_value = 14
    nt.links.new(st.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return fur


def dog_head(name):
    """A dog's head side on, facing +X, origin at the jaw hinge. Returns (root, jaw pivot)."""
    fur = fur_mat()
    root = empty(name)
    meta(name + "skull", [((-6.0, 0, 4.0), 2.6, (1.2, 1.0, 1.05)),     # cranium
                          ((-2.0, 0, 2.6), 2.2, (1.3, 1.0, 1.0)),       # cheek
                          ((2.0, 0, 1.9), 1.7, (1.6, 0.85, 0.9)),       # muzzle, deep enough to hold the closed jaw
                          ((5.2, 0, 1.8), 1.2, (1.2, 0.8, 0.85)),       # muzzle tip
                          ((-10.5, 0, -1.5), 2.6, (1.2, 1.0, 1.8))], fur, root, res=0.25)
    blob(name + "nose", 0.85, (7.0, 0, 2.3), (1.0, 1.1, 0.8), P("Nose", (0.03, 0.025, 0.025), rough=0.25, coat=0.8), lump=0.05, parent=root)
    blob(name + "mouth", 1.0, (2.8, 0, 0.95), (3.0, 0.6, 0.45), P("MouthIn", (0.25, 0.04, 0.05), rough=0.5), lump=0, parent=root)
    for sy in (-1, 1):
        blob(name + "eye", 0.55, (-2.6, sy * 2.15, 4.3), (1, 1, 1), P("DogEye", (0.1, 0.05, 0.02), rough=0.05, coat=1.0), lump=0, parent=root)
        ear = blob(name + "ear", 2.0, (-7.2, sy * 2.9, 3.0), (0.55, 0.22, 1.35), P("Ear", (0.42, 0.22, 0.1), rough=0.8), lump=0.04, parent=root)
        ear.rotation_euler = (sy * 0.25, 0.35, 0)
    jaw = empty(name + "jawpiv", (-2.5, 0, 0.9))
    jaw.parent = root
    meta(name + "jaw", [((4.0, 0, -0.1), 1.4, (2.2, 0.8, 0.75)), ((7.0, 0, 0.0), 1.0, (1.25, 0.75, 0.7))], fur, jaw, res=0.2)
    return root, jaw


def tongue_curve(name, mat, n=12):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.55
    cu.bevel_resolution = 4
    cu.resolution_u = 6
    sp = cu.splines.new("POLY")
    sp.points.add(n - 1)
    o = bpy.data.objects.new(name, cu)
    SC.collection.objects.link(o)
    o.data.materials.append(mat)
    o.scale = (1, 2.0, 1)                                  # a broad flat strap, not a tube
    return o, sp


def tongue_shape(reach, curl, n=12):
    """Points from the mouth down; the last stretch curls BACK and up (a ladle, opening upwards)."""
    length = 2.0 + 13.5 * reach
    pts, p = [], MOUTH.copy()
    for k in range(n):
        s = k / (n - 1)
        th = curl * 2.6 * max(0.0, (s - 0.62) / 0.38) ** 1.4
        pts.append(p.copy())
        p = p + Vector((-math.sin(th) * 0.45 + 0.12, 0, -math.cos(th))) * (length / (n - 1))
    return pts


def shot_dog(cam, tgt):
    mode = SHOT.get("mode", "lap")
    world((0.16, 0.13, 0.1), 0.7)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -20))
    bpy.context.object.data.materials.append(P("Floor", (0.55, 0.45, 0.35), rough=0.5))
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 40, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(P("KitchenWall", (0.62, 0.66, 0.6), rough=0.9))
    steel = P("BowlSteel", (0.75, 0.76, 0.8), rough=0.15, metal=1.0)
    bowl = lathe("bowl", [(9, -20), (10, -20), (13.5, -9.2), (13.9, -8.8), (13.4, -8.8), (9.6, -19.0), (0, -19.0)], steel)
    bowl.location.x = 5
    water = P("Water", (0.55, 0.78, 0.95), rough=0.03, alpha=0.6, coat=1.0, emit=(0.4, 0.7, 1.0), es=0.25)
    surf = lathe("surf", [(0, SURF), (12.9, SURF), (12.9, SURF - 0.05), (0, SURF - 0.05)], water)
    surf.location.x = 5
    root, jaw = dog_head("dg")
    tongue_m = P("Tongue", (0.88, 0.36, 0.42), rough=0.3, coat=0.5, sss=0.4)
    tg, sp = tongue_curve("tongue", tongue_m)
    col = lathe("column", [(0.0, 0.0), (2.0, 0.0), (1.2, 0.35), (1.0, 1.0), (0.0, 1.0)], water, segs=48)
    slow = float(SHOT.get("slow", 0.22 if mode == "slow" else 0.35))   # real laps ~3-4 a second; slowed to read
    lap_hz = 3.5 * slow
    for fr in range(1, N + 1):
        t = (fr - 1) / FPS
        u = (t * lap_hz + SHOT.get("phase", 0.35)) % 1.0
        # 0-.3 tongue down, curling into the water; .3-.55 it whips up and the column follows; .55-.7 the jaws
        # snap on the column as it pinches off; .7-1 tongue back in, the jaw opens again
        if u < 0.3:
            reach, curl = u / 0.3, min(1.0, u / 0.2)
        elif u < 0.55:
            reach, curl = 1 - (u - 0.3) / 0.25, 1.0
        else:
            reach, curl = 0.0, max(0.0, 1 - (u - 0.55) / 0.2)
        pts = tongue_shape(reach, curl)
        for k, (pt, q) in enumerate(zip(sp.points, pts)):
            pt.co = (q.x, q.y, q.z, 1.0)
            pt.radius = 1.0 - 0.35 * (k / 11)
            pt.keyframe_insert("co", frame=fr)
        low = min(pts, key=lambda v: v.z)
        if 0.3 <= u < 0.68:                                # the column: from the surface up to the tongue tip
            top = MOUTH.z - 1.0 if u >= 0.5 else low.z
            h = max(0.05, top - SURF)
            w_ = 1.0 if u < 0.55 else max(0.08, 1 - (u - 0.55) / 0.13)
        else:
            h, w_ = 0.02, 0.5
        col.location = (low.x if u < 0.5 else MOUTH.x - 0.6, 0, SURF)
        col.keyframe_insert("location", frame=fr)
        col.scale = (w_, w_, h)
        col.keyframe_insert("scale", frame=fr)
        bite = 0.0 if u < 0.5 else math.sin(math.pi * min(1.0, (u - 0.5) / 0.35))
        jaw.rotation_euler = (0, 0.38 * (1 - bite), 0)     # open (down) while lapping, snaps shut on the column
        jaw.keyframe_insert("rotation_euler", frame=fr)
    area_light((-25, -35, 40), (4, 0, -4), 9000, (1.0, 0.95, 0.88), 30)   # window light
    area_light((35, -10, 10), (5, 0, -8), 2500, (0.75, 0.88, 1.0), 20)
    if mode == "slow":                                     # close on the tongue and the water
        key_loc(cam, [(1, (5.0, -21, -4.0)), (N, (5.0, -18.5, -4.3))])
        key_loc(tgt, [(1, (4.5, 0, -4.8))])
        cam.data.dof.aperture_fstop = 5.6
    else:                                                  # head and bowl together
        key_loc(cam, [(1, (2.0, -34, -2)), (N, (2.5, -30, -2.5))])
        key_loc(tgt, [(1, (2.5, 0, -4.0))])
        cam.data.dof.aperture_fstop = 8.0
    smooth(cam)
    bloom(0.4, 0.85)


# ================================================================ magnet in a copper pipe (cm)
PIPE_L = 170.0                     # Levin et al.: 1.7 m pipe
T_PASS = 22.9                      # one 6 g magnet, seconds


def copper_mat():
    return P("Copper", (0.95, 0.5, 0.3), rough=0.22, metal=1.0, coat=0.3)


def pipe(name, x, mat, cut=False):
    """A vertical pipe, radius 1.6 cm (shown fatter than the paper's 0.79 cm so it reads on a phone).
    cut=True: the front half removed, so the magnet inside shows."""
    bm = bmesh.new()
    segs, r0, r1 = 48, 1.6, 1.85
    js = range(segs // 2 + 1) if cut else range(segs)
    def ring(r, z):
        return [bm.verts.new((x + r * math.cos(math.pi * j / (segs / 2)), r * math.sin(math.pi * j / (segs / 2)), z)) for j in js]
    rings = [ring(r0, 0), ring(r0, PIPE_L), ring(r1, PIPE_L), ring(r1, 0)]
    n = len(list(js))
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for j in range(n if not cut else n - 1):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.data.materials.append(mat)
    o.modifiers.new("S", "SOLIDIFY").thickness = 0.05
    return o


def magnet(name, loc):
    """A 6 g neodymium disc magnet (radius 0.63 cm, 1.3 cm tall in the paper; drawn 1.2 x so it reads),
    nickel plated, with a red N half and a blue S half shown as thin bands."""
    root = empty(name, loc)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.25, depth=1.6, location=(0, 0, 0))
    m = bpy.context.object
    m.data.materials.append(P("Nickel", (0.8, 0.8, 0.82), rough=0.15, metal=1.0))
    m.parent = root
    for z, rgb in ((0.84, (0.9, 0.15, 0.1)), (-0.84, (0.15, 0.35, 0.95))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.26, depth=0.1, location=(0, 0, z))
        bpy.context.object.data.materials.append(P(f"Pole{z}", rgb, rough=0.3, emit=rgb, es=0.8))
        bpy.context.object.parent = root
    return root


def lab_room():
    world((0.05, 0.055, 0.07), 0.5)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0))
    bpy.context.object.data.materials.append(P("Bench", (0.12, 0.12, 0.14), rough=0.45))
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 60, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(P("Wall", (0.07, 0.08, 0.11), rough=0.9))
    area_light((-60, -120, 220), (0, 0, 90), 1.4e6, (1.0, 0.96, 0.9), 120)
    area_light((120, -60, 60), (0, 0, 80), 4e5, (0.8, 0.88, 1.0), 80)


def shot_magnet(cam, tgt):
    mode = SHOT.get("mode", "race")
    lab_room()
    v = PIPE_L / T_PASS                                    # 7.4 cm/s, steady (terminal speed reached at once)
    t_off = float(SHOT.get("t_offset", 0.0))               # seconds already fallen when the shot starts
    if mode == "eddy":
        pipe("cu", 0, copper_mat(), cut=True)
        z0 = PIPE_L * 0.55 - v * t_off
        mg = magnet("mag", (0, 0, z0))
        key_loc(mg, [(1, (0, 0, z0)), (N, (0, 0, z0 - v * N / FPS))])
        linear(mg)
        # induced current rings: above the magnet (it's leaving) one way, below (it's coming) the other
        for side, rgb in ((1, (0.3, 0.75, 1.0)), (-1, (1.0, 0.6, 0.15))):
            rm = glow(f"Ring{side}", rgb, 6.0)
            for k in range(3):
                bpy.ops.mesh.primitive_torus_add(major_radius=1.72, minor_radius=0.09, location=(0, 0, side * (1.7 + 1.1 * k)))
                r = bpy.context.object
                r.data.materials.append(rm)
                r.parent = mg
                ins = emis_input(rm)
            for k in range(10):                            # charges running round the ring: shows the direction
                o = blob(f"q{side}{k}", 0.18, (0, 0, 0), (1, 1, 1), glow(f"Q{side}", rgb, 12.0), lump=0, subdiv=1)
                o.parent = mg
                for fr in range(1, N + 1, 2):
                    a = 2 * math.pi * (k / 10 + side * fr / FPS * 0.6)
                    o.location = (1.72 * math.cos(a), 1.72 * math.sin(a), side * 1.7)
                    o.keyframe_insert("location", frame=fr)
        key_loc(cam, [(1, (5, -15, z0 + 2)), (N, (4, -12, z0 - v * N / FPS + 1.5))])
        key_loc(tgt, [(1, (0, 0, z0)), (N, (0, 0, z0 - v * N / FPS))])
        cam.data.dof.aperture_fstop = 4.0
        linear(cam)
        linear(tgt)
        bloom(0.6, 0.8)
        return
    # race: a clear plastic pipe (left) and a copper pipe (right), both 1.7 m; the magnets let go at frame 1
    clear = P("Acrylic", (0.85, 0.95, 1.0), rough=0.02, alpha=0.06, coat=1.0)
    pipe("plastic", -6, clear)
    pipe("copper", 6, copper_mat(), cut=SHOT.get("cut", True))
    g = 981.0
    a = magnet("free", (-6, 0, PIPE_L - 2))
    fall_fr = []
    for fr in range(1, N + 1):
        t = (fr - 1) / FPS + t_off
        z = max(0.85, PIPE_L - 2 - 0.5 * g * t * t)
        a.location = (-6, 0, z)
        a.keyframe_insert("location", frame=fr)
    b = magnet("braked", (6, 0, PIPE_L - 2 - v * t_off))
    key_loc(b, [(1, (6, 0, PIPE_L - 2 - v * t_off)), (N, (6, 0, PIPE_L - 2 - v * (t_off + N / FPS)))])
    linear(b)
    fr_ = SHOT.get("frame", "top")
    if fr_ == "bottom":                                    # the free magnet has landed; the other is still far up
        key_loc(cam, [(1, (0, -42, 12)), (N, (0, -36, 11))])
        key_loc(tgt, [(1, (0, 0, 9)), (N, (0, 0, 8))])
    elif fr_ == "whole":                                   # the whole 1.7 m in a portrait frame
        key_loc(cam, [(1, (0, -180, 90)), (N, (0, -168, 90))])
        key_loc(tgt, [(1, (0, 0, 88)), (N, (0, 0, 88))])
    else:                                                  # top: both let go side by side, close
        key_loc(cam, [(1, (0, -40, 160)), (N, (0, -34, 157))])
        key_loc(tgt, [(1, (0, 0, 158)), (N, (0, 0, 154))])
    cam.data.dof.aperture_fstop = 16.0
    smooth(cam)


def build(cam, tgt):
    {"an_shrimp": shot_shrimp, "an_elephant": shot_elephant, "an_dog": shot_dog, "an_magnet": shot_magnet}[KIND](cam, tgt)
