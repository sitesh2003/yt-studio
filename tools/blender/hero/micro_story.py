"""Story Shorts (17 Dec 2026): toy-style people (toon.py) in built rooms, acting out one real rule. Look "cycles".
First used by fraud_five_days_hi (make_story_fraud.py holds the script and the sources). Kinds start with st_.

Frame plan (portrait): the label sits over the top fifth and the captions at 61% of the height, so faces are kept
between 25% and 55% and props that must be read go at 25-55% or below 68%. Events are timed on the spoken words.
"""
import json
import math
import pathlib
import random

import toon as T
from mathutils import Matrix, Vector
from toon import arm, ball, blink, breathe, ease, empty, gaze, grid, grip, mat, mood, nod, talk, toon, torus, tube

SIZE = 1.22
FILM = True                                                          # the film cast (film_rig.py); False = the first toy cast
if FILM:
    import film_cast

    def toon(nm, c, loc=(0, 0, 0), turn=0.0):  # noqa: F811
        a = film_cast.cast(nm, c, loc, turn)
        for o in bpy.data.objects:                                   # skin and cloth sleep while the acting is worked out
            if o.type == "MESH":
                o.hide_viewport = True
        a["root"].scale = (SIZE,) * 3                                # as tall as the rooms and tables were built for
        return a

ASSETS = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets"


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


# ------------------------------------------------------------------ time
# Hindi cue word -> the English word that carries the same beat (angithi Short, 24 Dec 2026)
SAID_EN = {"पाँच": "five", "सुबह": "morning", "बंद": "closed", "कार्बन": "carbon", "रंग": "colour", "सोते": "sleeping",
           "लक्षण": "die", "चक्कर": "dizz", "उल्टी": "sick", "कभी": "never", "सोने": "put", "बाहर": "outside",
           "एक": "once", "फ़ोन": "help", "घरवालों": "family"}


def said(word, nth=1, default=0.5):
    """The frame on which a word of this shot is spoken."""
    d = pathlib.Path(args.spec).parent
    ws = json.loads((d / "words.json").read_text(encoding="utf-8"))
    a, b = json.loads((d / "scenes.json").read_text(encoding="utf-8"))[args.shot]
    hit = [w for w in ws if a - 0.01 <= w["start"] < b and w["text"].strip("।,.?!").startswith(word)]
    if not hit and word in SAID_EN:                                  # the English cut of a Hindi-timed scene
        hit = [w for w in ws if a - 0.01 <= w["start"] < b and w["text"].strip("।,.?!").lower().startswith(SAID_EN[word])]
    return max(1, int((hit[nth - 1]["start"] - a) * FPS) + 1) if len(hit) >= nth else int(N * default)


def pop_in(o, f, dur=9, size=1.0):
    """Appears at frame f with a small overshoot."""
    for df, s in ((-1, 0.001), (0, 0.001), (int(dur * 0.65), 1.14), (dur, 1.0)):
        if f + df < 1:
            continue
        o.scale = (s * size,) * 3
        o.keyframe_insert("scale", frame=f + df)


def gone_at(o, f):
    """Out of the picture from frame f: a close-up must not show half a sign."""
    for q in [o] + list(o.children_recursive):
        for g, h in ((1, False), (f - 1, False), (f, True)):
            q.hide_render = h
            q.keyframe_insert("hide_render", frame=g)


def move(o, keys, what="location"):
    for f, v in keys:
        setattr(o, what, v)
        o.keyframe_insert(what, frame=max(1, int(f)))
    smooth(o)


# ------------------------------------------------------------------ things
def box(name, size, loc, m, parent=None, bevel=0.012, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o.location, o.rotation_euler = loc, rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = min(bevel, min(size) * 0.45), 4
    return T.link(o, parent, m)


def pic_mat(tex, emit=0.0, rough=0.5):
    m = bpy.data.materials.get("Pic" + tex)
    if m:
        return m
    m = bpy.data.materials.new("Pic" + tex)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(ASSETS / "story" / f"{tex}.png"))
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(im.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


def picture(name, tex, w, h, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, emit=0.0):
    """A flat picture standing up, facing -y."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV")
    for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[k].uv = c
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    return T.link(o, parent, pic_mat(tex, emit))


def board(name, tex, w, h, loc, rot=(0, 0, 0), parent=None, rim=(0.9, 0.88, 0.82), emit=0.12, thick=0.035):
    """A chunky sign: a rounded slab with the picture set on its front."""
    r = empty(name, parent, loc)
    r.rotation_euler = rot
    box(name + "B", (w + 0.03, thick, h + 0.03), (0, 0, 0), mat("Rim%s" % (rim,), rim, 0.4), r, 0.014)
    picture(name + "P", tex, w, h, (0, -thick / 2 - 0.0012, 0), parent=r, emit=emit)
    return r


def phone(name, parent, tex="call", s=1.0, emit=1.2):
    """A toy phone; screen towards local -y."""
    r = empty(name, parent)
    box(name + "B", (0.092 * s, 0.014 * s, 0.180 * s), (0, 0, 0), mat("PhoneBody", (0.02, 0.02, 0.025), 0.25, coat=0.6), r, 0.006 * s)
    picture(name + "S", tex, 0.080 * s, 0.164 * s, (0, -0.0078 * s, 0), parent=r, emit=emit)
    return r


def hold_phone(a, side, tex="call"):
    """The phone against the palm. Hand space: z = fingers, the palm faces -s * x."""
    s = a["arms"][side]["s"]
    p = phone(a["name"] + "Phone", a["arms"][side]["w"], tex)
    p.location = (-s * 0.0235, -0.004, 0.102)
    grip(a, side, [(1, "hold")])
    p.rotation_euler = (0, 0, math.radians(-90 * s))                 # the screen looks away from the palm
    return p


def at_ear(a, side):
    s = a["arms"][side]["s"]
    if a.get("film"):
        return (s * 0.150, -0.105, 0.975), (-0.10 * s, 0.42, 1.0), (-s, 0.05, 0.0)
    return (s * 0.345, -0.075, 1.055), (0.05 * -s, 0.10, 1.0), (-s, -0.05, 0.0)


NL, NW = 0.185, 0.081                                               # a note, at the size these hands need


def note(name, parent=None, loc=(0, 0, 0), curl=0.25):
    """One ₹500 note: a thin sheet that bends. Keys: "curl" (a lasting bend) and "flap" (a wave, for a note in the air)."""
    nx, ny = 14, 3
    flat = [(NL * (i / nx - 0.5), NW * (j / ny - 0.5), 0.0) for j in range(ny + 1) for i in range(nx + 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(flat, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)])
    uv = me.uv_layers.new(name="UV")
    for lp in me.loops:
        x, y, _ = flat[lp.vertex_index]
        uv.data[lp.index].uv = (x / NL + 0.5, y / NW + 0.5)
    o = bpy.data.objects.new(name, me)
    o.location = loc
    T.link(o, parent, pic_mat("cash", 0.0, 0.62))
    o.shape_key_add(name="Basis")
    for key, fn in (("curl", lambda x: 0.9 * x * x / NL), ("flap", lambda x: 0.022 * math.sin(x / NL * 2 * math.pi * 1.1))):
        k = o.shape_key_add(name=key)
        for q, (x, y, _) in zip(k.data, flat):
            q.co = (x * (0.97 if key == "flap" else 0.985), y, fn(x))
    o.data.shape_keys.key_blocks["curl"].value = curl
    o.data.shape_keys.key_blocks["flap"].value = 0.0
    return o


def flutter(o, f0, f1, seed=0):
    kb = o.data.shape_keys.key_blocks["flap"]
    if f0 > 3:
        kb.value = 0.0
        kb.keyframe_insert("value", frame=f0 - 2)
    for f in range(max(1, f0), f1 + 1, 2):
        kb.value = 0.5 + 0.5 * math.sin(f / 2.1 + seed)
        kb.keyframe_insert("value", frame=f)
    kb.value = 0.0
    kb.keyframe_insert("value", frame=f1 + 4)


def fan(name, n=9, spread=((1, 7.0),)):
    """Notes held together at one end and fanned out at the other. Local: x = length, z = the face; the grip is at x = -0.06.
    spread = [(frame, degrees between notes)]."""
    r = empty(name)
    for k in range(n):
        piv = empty(f"{name}P{k}", r, (-0.06, 0, 0.0013 * (k - n / 2)))
        note(f"{name}N{k}", piv, (0.06, 0, 0), 0.10)
        for f, d in spread:
            piv.rotation_euler.z = math.radians(-(k - (n - 1) / 2) * d)
            piv.keyframe_insert("rotation_euler", frame=max(1, f))
    return r


def stack(name, n, loc, seed=1):
    """Notes lying in a pile, edges not quite square."""
    random.seed(seed)
    r = empty(name, None, loc)
    for k in range(n):
        o = note(f"{name}S{k}", r, (random.uniform(-0.005, 0.005), random.uniform(-0.004, 0.004), 0.0016 * k), random.uniform(0, 0.03))
        o.rotation_euler.z = random.uniform(-0.05, 0.05)
    return r


# ------------------------------------------------------------------ giving and taking
HELD = []


def face(p, x=(1, 0, 0), n=(0, -1, 0)):
    """A placing: at world point p, local x along x, local z (the printed side) facing n."""
    n = Vector(n).normalized()
    x = Vector(x)
    x = (x - n * x.dot(n)).normalized()
    return Matrix.Translation(Vector(p)) @ Matrix((x, n.cross(x), n)).transposed().to_4x4()


def held(o, segs):
    """Who holds o, and when: segs = [(frame, who, side, (ref frame, world placing) or None)] or [(frame, "put", placing)].
    At a hand-over the new hand takes o exactly where it is, so it never jumps; with a placing, it turns in the fingers
    to reach that placing on the ref frame. Baked in build(), after every arm is animated."""
    HELD.append((o, segs))


def bake_held():
    if not HELD:
        return
    ref = sorted({s[3][0] for _, segs in HELD for s in segs if s[1] != "put" and len(s) > 3 and s[3]})
    wr = lambda s: s[1]["arms"][s[2]]["w"].matrix_world.copy()
    at_ref = {}
    for f in ref:
        SC.frame_set(f)
        for o, segs in HELD:
            for k, s in enumerate(segs):
                if s[1] != "put" and len(s) > 3 and s[3] and s[3][0] == f:
                    at_ref[(o.name, k)] = wr(s).inverted() @ s[3][1]
    st = {o.name: dict(k=-1, rel=None, m=None) for o, _ in HELD}

    def mix(a, b, t):
        la, qa, sa = a.decompose()
        lb, qb, _ = b.decompose()
        return Matrix.LocRotScale(la.lerp(lb, t), qa.slerp(qb, t), sa)
    for f in range(1, N + 3):
        SC.frame_set(f)
        for o, segs in HELD:
            q = st[o.name]
            while q["k"] + 1 < len(segs) and segs[q["k"] + 1][0] <= f:
                q["k"] += 1
                s = segs[q["k"]]
                q["f0"] = f
                if s[1] == "put":
                    q["from"] = q["m"] or s[2]
                else:
                    q["rel"] = wr(s).inverted() @ q["m"] if q["m"] else at_ref[(o.name, q["k"])]
            s = segs[q["k"]]
            if s[1] == "put":
                q["m"] = mix(q["from"], s[2], ease((f - q["f0"]) / 10))
            else:
                g = at_ref.get((o.name, q["k"]))
                span = max(1, (s[3][0] if g and s[3][0] > q["f0"] else q["f0"] + 12) - q["f0"])
                rel = mix(q["rel"], g, ease((f - q["f0"]) / span)) if g else q["rel"]
                q["m"] = wr(s) @ rel
            o.rotation_mode = "QUATERNION"
            l_, r_, _ = q["m"].decompose()
            if "r" in q and q["r"].dot(r_) < 0:
                r_.negate()
            q["r"] = r_
            o.location, o.rotation_quaternion = l_, r_
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)


def at(a, p, fingers, palm, pose="hold", gap=None):
    """The wrist placing that puts the pinch of this hand on world point p: use it as a key in hands()."""
    bpy.context.view_layer.update()
    inv = a["root"].matrix_world.inverted()
    gap = gap or (0.128 if a.get("film") else 0.112)
    z = Vector(fingers).normalized()
    n = Vector(palm)
    n = (n - z * n.dot(z)).normalized()
    r = inv.to_3x3().normalized()
    return inv @ (Vector(p) - z * gap - n * 0.024), r @ z, r @ n, pose


def hands(a, side, keys):
    """keys = [(frame, (wrist, fingers, palm, pose))] in the character's space; at() makes them from world points."""
    ks = keys + [(N + 2, keys[-1][1])]
    arm(a, side, [(f, tuple(k[0])) for f, k in ks], point=[(f, tuple(k[1])) for f, k in ks], palm=[(f, tuple(k[2])) for f, k in ks])
    grip(a, side, [(f, k[3]) for f, k in keys])


def light(name, loc, at, e, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = e, size, col
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def ambient(rgb, e):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*rgb, 1), e


def asset(aid, loc, scale=1.0, rot_z=0.0):
    f = next((ASSETS / "polyhaven" / "models" / aid).glob("*.blend"))
    with bpy.data.libraries.load(str(f), link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = empty(aid, None, loc)
    for o in dst.objects:
        if o is None or o.type not in {"MESH", "EMPTY"}:
            continue
        bpy.context.scene.collection.objects.link(o)
        if o.parent is None:
            o.parent = root
    root.scale, root.rotation_euler.z = (scale,) * 3, rot_z
    return root


def wood(name="Floor", a=(0.30, 0.15, 0.07), b=(0.42, 0.23, 0.11), plank=True):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value = (*a, 1), (*b, 1)
    br.inputs["Mortar"].default_value = (*[x * 0.35 for x in a], 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = (1.1, 0.14) if plank else (9, 9)
    br.inputs["Mortar Size"].default_value = 0.004 if plank else 0.0
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nz, mp2 = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (2.0, 26.0, 26.0)
    nt.links.new(tc.outputs["Object"], mp2.inputs["Vector"])
    nt.links.new(mp2.outputs["Vector"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 0.45
    nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.42
    return m


# ------------------------------------------------------------------ sets
def home(evening=False, wall=(0.62, 0.50, 0.33), key=1.0, sofa=True):
    """A small Indian living room: two-tone wall, window with a grille, sofa, shelf, plant, picture."""
    SC.render.film_transparent = False
    ambient((0.85, 0.80, 0.75) if not evening else (0.55, 0.42, 0.45), 0.34 if not evening else 0.22)
    box("FloorB", (7, 5, 0.1), (0, 0.4, -0.05), wood(), None, 0)
    w1, w2 = mat("WallUp", wall, 0.85), mat("WallLow", tuple(x * y for x, y in zip(wall, (0.35, 0.62, 0.80))), 0.8)
    Y = 1.55
    box("Wall", (7, 0.1, 2.4), (0, Y, 2.1), w1, None, 0)
    box("WallL", (7, 0.12, 0.9), (0, Y, 0.45), w2, None, 0)
    box("Dado", (7, 0.15, 0.04), (0, Y, 0.92), mat("Cream", (0.80, 0.72, 0.58), 0.5), None, 0.01)
    box("Skirt", (7, 0.15, 0.10), (0, Y, 0.05), mat("Cream", (0.80, 0.72, 0.58), 0.5), None, 0.01)
    # window on the left
    sky = mat("SkyPane", (0.55, 0.78, 1.0) if not evening else (1.0, 0.40, 0.14), 0.4, emit=2.2 if not evening else 2.6)
    fr = mat("Frame", (0.22, 0.10, 0.05), 0.45)
    wx, wz = -0.98, 1.72
    box("Pane", (0.80, 0.02, 0.90), (wx, Y - 0.055, wz), sky, None, 0)
    for x, z, sx, sz in ((0, 0.47, 0.92, 0.07), (0, -0.47, 0.92, 0.07), (-0.43, 0, 0.07, 1.0), (0.43, 0, 0.07, 1.0)):
        box("Fr", (sx, 0.07, sz), (wx + x, Y - 0.075, wz + z), fr, None, 0.008)
    for k in range(5):
        tube("Grille", [(wx - 0.30 + 0.15 * k, Y - 0.085, wz - 0.45), (wx - 0.30 + 0.15 * k, Y - 0.085, wz + 0.45)], 0.008, mat("Iron", (0.03, 0.03, 0.03), 0.4, 0.8), None)
    for s in (-1, 1):                                                # curtains
        rows = [[Vector((wx + s * (0.50 + 0.14 * (u - 0.5)), Y - 0.11 + 0.022 * math.sin(u * 22), z)) for u in [k / 40 for k in range(41)]]
                for z in (1.0, 1.4, 1.8, 2.34)]
        grid("Curtain", rows, mat("CurtainM", (0.55, 0.06, 0.05), 0.7, fabric=0.6), None, thick=0.006)
    tube("Rod", [(wx - 0.68, Y - 0.12, 2.35), (wx + 0.68, Y - 0.12, 2.35)], 0.014, mat("Brass", (0.75, 0.5, 0.18), 0.3, 1.0), None)
    board("Art", "art", 0.42, 0.53, (0.62, Y - 0.08, 1.80), rim=(0.16, 0.07, 0.03), emit=0)
    # sofa
    sf = mat("Sofa", (0.05, 0.22, 0.24), 0.75, fabric=0.7)
    if sofa:
        box("SofaSeat", (1.7, 0.60, 0.26), (0.15, 1.12, 0.28), sf, None, 0.06)
        box("SofaBack", (1.7, 0.20, 0.55), (0.15, 1.37, 0.62), sf, None, 0.08)
    for s in (-1, 1) if sofa else ():
        box("SofaArm", (0.20, 0.64, 0.40), (0.15 + s * 0.88, 1.12, 0.42), sf, None, 0.08)
        box("Cushion", (0.34, 0.14, 0.34), (0.15 + s * 0.55, 1.20, 0.57), mat("CushionM", (0.80, 0.33, 0.04), 0.7, fabric=0.7), None, 0.06,
            (-0.25, 0.12 * s, 0))
    try:
        asset("potted_plant_02", (1.42, 1.18, 0), 1.0, 0.6)
    except Exception as e:
        print("plant skipped", e)
    rug = [[Vector((0.95 * r * math.cos(t), 0.2 + 0.62 * r * math.sin(t), 0.008)) for t in T._ring(80)] for r in (0.001, 0.5, 0.82, 1.0)]
    grid("Rug", rug[:3], mat("RugIn", (0.52, 0.10, 0.07), 0.9, fabric=0.4), None, closed=True)
    grid("Rug2", rug[2:], mat("RugOut", (0.80, 0.62, 0.34), 0.9, fabric=0.4), None, closed=True)
    light("Key", (1.5, -2.6, 2.7), (0, 0, 1.0), 105 * key, 1.4, (1.0, 0.90, 0.78) if not evening else (1.0, 0.74, 0.52))
    light("Win", (-1.9, 0.9, 2.2), (0, 0, 0.9), 70 if not evening else 95, 0.9, (0.75, 0.88, 1.0) if not evening else (1.0, 0.46, 0.20))
    light("Back", (1.6, 1.2, 2.5), (0, 0, 1.1), 42, 0.6, (1.0, 0.92, 0.82))


def table(x, y, w, d, h, name="Tbl"):
    m = wood("TableWood", (0.24, 0.10, 0.04), (0.26, 0.11, 0.045), plank=False)
    box(name, (w, d, 0.05), (x, y, h - 0.025), m, None, 0.018)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + "L", (0.05, 0.05, h - 0.05), (x + sx * (w / 2 - 0.06), y + sy * (d / 2 - 0.05), (h - 0.05) / 2), m, None, 0.01)


def shot_cam(cam, tgt, keys, lens=50, fstop=5.6, focus=None):
    """keys = [(frame, camera, target)]."""
    move(cam, [(f, c) for f, c, _ in keys])
    move(tgt, [(f, t) for f, _, t in keys])
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    if focus:
        cam.data.dof.focus_object = focus


LENS = 60.0


def view(p, h=0.8, az=0.0, up=0.06, low=0.10):
    """A camera that sees h metres of height with point p at 40% from the top (clear of the label and the captions).
    az = degrees round to the camera's right; up = how far above the point it stands, as a share of the distance."""
    t = Vector(p) - Vector((0, 0, low * h))
    d = h * LENS / 36.0
    a = math.radians(az)
    return t + Vector((math.sin(a) * d, -math.cos(a) * d, up * d)), t


def face_at(a, f):
    """Where this person's face is on frame f, in the world."""
    SC.frame_set(max(1, int(f)))
    return a["head"].matrix_world @ Vector((0, -0.115, 0.105))


def cuts(cam, tgt, segs):
    """The edit inside one shot: segs = [(first frame, view at the start, view at the end, f-stop)]. Straight cuts between them."""
    cam.data.lens = LENS
    cam.data.dof.focus_object = None
    for o in (cam, tgt, cam.data):
        o.animation_data_clear()
    segs = [(max(1, int(q[0])), *q[1:]) for q in segs]
    for k, (f0, v0, v1, stop) in enumerate(segs):
        f1 = segs[k + 1][0] - 1 if k + 1 < len(segs) else N + 2
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            u = 0.5 * u + 0.5 * ease(u)
            cam.location = v0[0].lerp(v1[0], u)
            tgt.location = v0[1].lerp(v1[1], u)
            cam.data.dof.focus_distance = (cam.location - tgt.location).length
            cam.data.dof.aperture_fstop = stop
            cam.keyframe_insert("location", frame=f)
            tgt.keyframe_insert("location", frame=f)
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    for o in (cam, tgt, cam.data):
        ad = o.animation_data
        if ad and ad.action:
            for fc in curves(ad):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if o is cam.data else "LINEAR"
    CUTS[:] = [q[0] for q in segs[1:]]


CUTS = []


def curves(ad):
    act = ad.action
    if hasattr(act, "fcurves"):
        return act.fcurves
    out = []
    for ly in act.layers:
        for st in ly.strips:
            bag = st.channelbag(ad.action_slot)
            if bag:
                out += list(bag.fcurves)
    return out


def giant_phone(loc, turn):
    """A phone as tall as a person, its screen a window into a dark room."""
    r = empty("Giant", None, loc)
    r.rotation_euler.z = turn
    b = mat("PhoneBody", (0.02, 0.02, 0.025), 0.25, coat=0.6)
    W_, H_ = 0.98, 1.86
    for nm, size, p in (("L", (0.07, 0.10, H_), (-W_ / 2, 0, H_ / 2)), ("R", (0.07, 0.10, H_), (W_ / 2, 0, H_ / 2)),
                        ("T", (W_ + 0.07, 0.10, 0.08), (0, 0, H_)), ("B", (W_ + 0.07, 0.10, 0.10), (0, 0, 0.05))):
        box("G" + nm, size, p, b, r, 0.03)
    dk = mat("Void", (0.012, 0.016, 0.035), 0.8)
    for nm, size, p in (("Bk", (W_, 0.02, H_), (0, 0.62, H_ / 2)), ("SL", (0.02, 0.62, H_), (-W_ / 2, 0.31, H_ / 2)),
                        ("SR", (0.02, 0.62, H_), (W_ / 2, 0.31, H_ / 2)), ("SB", (W_, 0.62, 0.02), (0, 0.31, 0.06)), ("ST", (W_, 0.62, 0.02), (0, 0.31, H_))):
        box("V" + nm, size, p, dk, r, 0)
    gl = mat("ScreenGlow", (0.05, 0.35, 1.0), 0.5, emit=7.0)         # a thin glowing edge, so it reads as a lit screen
    for size, p in (((0.012, 0.012, H_ - 0.12), (-W_ / 2 + 0.042, -0.045, H_ / 2)), ((0.012, 0.012, H_ - 0.12), (W_ / 2 - 0.042, -0.045, H_ / 2)),
                    ((W_ - 0.07, 0.012, 0.012), (0, -0.045, H_ - 0.048)), ((W_ - 0.07, 0.012, 0.012), (0, -0.045, 0.108))):
        box("Glow", size, p, gl, r, 0)
    ld = bpy.data.lights.new("PhoneIn", "AREA")
    ld.energy, ld.size, ld.color = 16, 0.5, (0.35, 0.60, 1.0)
    lo = bpy.data.objects.new("PhoneIn", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent, lo.location, lo.rotation_euler = r, (0, 0.05, 1.78), (math.radians(20), 0, 0)
    return r


# ------------------------------------------------------------------ the twelve shots
def st_hook(cam, tgt):
    home(sofa=False)
    table(-0.22, -0.46, 0.86, 0.34, 0.46)
    g = giant_phone((0.43, 0.42, 0.0), -0.42)
    back = said("पर")
    yank, give = int(back * 0.42), back + 17                         # they let go; he is made to give it back
    th = toon("thug", T.THUG, (-0.02, -0.20, 0.005))
    th["root"].parent = g
    breathe(th, N, lean=4)
    mood(th, [(1, "sly"), (back + 4, "shock"), (give + 26, "sad")])
    nod(th, [(1, 8, 4, -24), (yank + 10, 2, -4, -6), (back, 2, -4, -6), (back + 8, 4, 0, -22), (give + 4, 4, 0, -24), (give + 26, 10, 5, -20)])
    gaze(th, [(1, -0.5, -0.6), (yank + 8, 0, 0), (back, 0, 0), (back + 8, -0.6, -0.5)])
    a = toon("sudha", T.SUDHA, (-0.285, 0.06, 0), 0.34)
    breathe(a, N)
    mood(a, [(1, "shock"), (back + 2, "firm"), (give + 10, "happy")])
    blink(a, N, first=give + 6)
    gaze(a, [(1, 0.9, -0.5), (yank + 8, 0.9, 0.1), (back + 4, 0.8, -0.4), (give, 0.7, -0.6), (give + 14, 0.1, -0.8), (said("कैसे") - 6, 0.0, 0.0)])
    nod(a, [(1, 10, 0, 16), (yank + 8, 0, 0, 18), (back + 6, 6, 0, 18), (give + 16, 12, 0, -4), (said("कैसे") - 4, 0, 5, -14), (N, 1, 5, -16)])
    P = Vector((0.04, -0.20, 0.90))                                  # where the two hands meet
    up = Vector((0, -0.75, 0.65))                                    # the printed side looks at the camera
    tug = [(f, Vector((0.018 * math.sin(f / 2.4), 0, 0.006 * math.sin(f / 1.7)))) for f in range(1, yank, 4)]
    L, R = Vector((-0.062, 0, 0)), Vector((0.062, 0, 0))
    chest = Vector((-0.17, -0.34, 1.00))
    sh = (0.9, -0.30, 0.10)
    hands(a, "L", [(f, at(a, P + L + d, sh, up, "hold")) for f, d in tug] +
          [(yank + 5, at(a, P + L + Vector((-0.03, 0, 0.03)), sh, up, "open")), (back + 4, at(a, P + L + Vector((-0.03, 0, 0)), sh, up, "take")),
           (give - 3, at(a, P + L, sh, up, "hold")), (give + 4, at(a, P + L, sh, up, "hold")), (give + 18, at(a, chest, (0.55, -0.25, 0.80), (-0.35, -0.75, 0.5), "hold"))])
    cnt = [(f, ((-0.02 + 0.035 * (k % 2), -0.315, 0.82 + 0.015 * (k % 2)), (0.75, -0.25, 0.55), (0.2, 0.9, -0.1), "two" if k % 2 else "take"))
           for k, f in enumerate(range(give + 24, said("कैसे") - 6, 7))]
    hands(a, "R", [(1, ((-0.24, -0.28, 0.98), (0.1, -0.2, 1), (0.5, -1, 0), "claw")), (back, ((-0.24, -0.28, 1.00), (0.1, -0.2, 1), (0.5, -1, 0), "claw")),
                   (give + 14, ((-0.10, -0.30, 0.80), (0.75, -0.25, 0.55), (0.2, 0.9, -0.1), "take"))] + cnt +
          [(said("कैसे") + 2, ((-0.26, -0.28, 0.90), (-0.35, -0.5, 0.7), (0.1, -0.3, 1), "open"))])
    t_ = (-0.9, -0.35, 0.05)
    near = at(th, (0.22, -0.14, 0.92), (-0.55, -0.5, 0.65), (-0.2, -0.8, 0.5), "hold")
    scare = lambda s: ((s * 0.31, -0.20, 1.00), (s * 0.1, -0.15, 1), (0, -1, 0), "open")
    hands(th, "R", [(f, at(th, P + R + d, t_, up, "hold")) for f, d in tug] +
          [(yank + 12, near), (back, near), (give - 4, at(th, P + R, t_, up, "hold")), (give + 1, at(th, P + R, t_, up, "open")), (give + 14, scare(-1))])
    hands(th, "L", [(1, ((0.16, -0.36, 0.84), (-0.6, -0.6, 0.2), (-0.3, 0, -1), "claw")), (yank + 10, ((0.12, -0.34, 0.92), (-0.5, -0.4, 0.7), (-0.6, 0.6, 0), "claw")),
                    (back, ((0.12, -0.34, 0.92), (-0.5, -0.4, 0.7), (-0.6, 0.6, 0), "claw")), (back + 10, scare(1))])
    w = fan("Cash", 9, [(1, 5.0), (give + 10, 5.0), (give + 26, 9.0)])
    w.scale = (1.2,) * 3
    held(w, [(1, a, "L", (1, face(P + tug[0][1], (1, 0, 0.05), up))), (yank, th, "R"), (give, a, "L", (give + 18, face(chest + Vector((0.03, -0.01, 0.055)), (0.45, -0.1, 0.9), (-0.1, -1, 0.25))))])
    move(th["root"], [(1, (-0.02, -0.20, 0.005)), (give + 2, (-0.02, -0.20, 0.005)), (give + 11, (-0.01, 0.0, 0.13)), (give + 20, (0, 0.20, 0.10)), (N, (0, 0.24, 0.10))])
    # loose notes stream off the table into the phone; most of them fly home
    random.seed(5)
    inside = Vector((0.50, 0.50, 1.00))
    for k in range(26):
        hp = Vector((-0.50 + 0.28 * (k % 3), -0.46 + random.uniform(-0.02, 0.02), 0.464 + 0.0022 * (k // 3)))
        b = note(f"B{k}", None, hp, 0.05)
        go = -30 + int(k * 3.5)
        rx = [random.uniform(-2.6, 2.6) for _ in range(3)]
        mid = hp.lerp(inside, 0.5) + Vector((random.uniform(-0.12, 0.10), random.uniform(-0.16, 0.05), 0.30 + random.uniform(-0.14, 0.22)))
        r0 = back + 10 + int(k * 2.2)

        def path(u, p0, p1):
            return p0 * (1 - u) ** 2 + mid * 2 * u * (1 - u) + p1 * u ** 2
        for f in range(1, N + 3):
            if f <= back:
                u = ease((f - go) / 34)
            elif k < 22:
                u = min(u_, 1 - ease((f - r0) / 26)) if u_ < 1 else 1 - ease((f - r0) / 26)
            else:
                u = max(u_, ease((f - go) / 34))
            u_ = u if f <= back else u_
            b.location = path(u, hp, inside)
            b.rotation_euler = [r * math.sin(math.pi * u) for r in rx[:2]] + [rx[2] * math.sin(math.pi * u) + 0.06 * (k % 5 - 2)]
            b.scale = (max(0.02, 1 - max(0, u - 0.86) / 0.14),) * 3
            for c in ("location", "rotation_euler", "scale"):
                b.keyframe_insert(c, frame=f)
        flutter(b, max(1, go), min(back, go + 34), k)
        if k < 22:
            flutter(b, r0, r0 + 24, k)
    fa = face_at(a, give + 30)
    cuts(cam, tgt, [(1, view((0.045, -0.1, 1.33), 1.24, 4, low=0.18), view((0.045, -0.1, 1.33), 1.14, 2, low=0.18), 8),
                    (yank + 4, view((0.05, 0.0, 1.32), 1.62, 4, low=0.12), view((0.05, 0.0, 1.32), 1.50, 2, low=0.12), 11),
                    (back - 2, view((0.04, 0.0, 1.33), 1.36, 0, low=0.16), view((0.02, 0.0, 1.33), 1.24, -2, low=0.16), 8),
                    (said("कैसे") - 12, view(fa, 0.92, 2, low=0.12), view(face_at(a, N), 0.80, 2, low=0.10), 5.6)])


def st_thug(cam, tgt):
    ambient((0.05, 0.07, 0.14), 0.45)
    box("Fl", (6, 5, 0.1), (0, 0, 0.01), mat("DarkF", (0.02, 0.02, 0.025), 0.5), None, 0)
    box("Wl", (6, 0.1, 4), (0, 1.1, 2), mat("DarkW", (0.045, 0.05, 0.075), 0.9), None, 0)
    for k in range(9):                                               # sticky notes and strings on the wall
        random.seed(k)
        box("Note", (0.13, 0.006, 0.13), (-0.85 + 0.21 * k, 1.04, 1.62 + 0.30 * random.random()), mat(f"N{k % 3}", [(0.9, 0.7, 0.1), (0.8, 0.2, 0.25), (0.2, 0.6, 0.7)][k % 3], 0.7),
            None, 0, (0, random.uniform(-0.2, 0.2), 0))
    table(0, -0.36, 1.7, 0.50, 0.66)
    a = toon("thug", T.THUG, (0.0, 0.08, 0.06))
    breathe(a, N, lean=-3)
    mood(a, [(1, "sly")])
    blink(a, N, first=50)
    ear, pt, pal = at_ear(a, "L")
    hold_phone(a, "L", "call")
    arm(a, "L", [(1, ear), (N + 2, ear)], point=[(1, pt)], palm=[(1, pal)])
    q = said("ओटीपी")
    arm(a, "R", [(1, (-0.07, -0.42, 0.71)), (q - 14, (-0.07, -0.42, 0.71)), (q, (-0.20, -0.38, 0.95)), (q + 10, (-0.22, -0.40, 0.90)), (N + 2, (-0.20, -0.38, 0.95))],
        palm=[(1, (0, 0, -1)), (q - 14, (0, 0, -1)), (q, (0.4, 0, 1))], point=[(1, (0, -1, 0.1)), (q - 14, (0, -1, 0.1)), (q, (0.1, -1, 0.35))])
    talk(a, said("आज"), N - 6, 4)
    nod(a, [(1, 4, 0, 6), (said("बिजली"), 0, 4, -8), (said("बचना"), 6, -3, 4), (q, -2, 5, -4), (N, 2, 5, -4)])
    gaze(a, [(1, 0.5, -0.2), (said("बिजली"), -0.2, 0), (q, 0, 0.05)])
    grip(a, "R", [(1, "flat"), (q - 14, "flat"), (q - 2, "open"), (q + 6, "claw"), (q + 14, "open"), (q + 22, "claw")])
    # the laptop with the calling list, and a second screen behind
    lp = empty("Lap", None, (-0.42, -0.34, 0.665))
    lp.rotation_euler.z = -0.55
    box("LapB", (0.40, 0.27, 0.018), (0, 0, 0.009), mat("LapM", (0.20, 0.20, 0.22), 0.35, 0.7), lp, 0.006)
    s = board("LapS", "list", 0.38, 0.236, (0, 0.14, 0.14), (-0.22, 0, 0), lp, (0.03, 0.03, 0.035), emit=2.4, thick=0.012)
    board("Mon", "list", 0.62, 0.386, (0.60, 0.55, 1.12), (0, 0, -0.35), None, (0.02, 0.02, 0.025), emit=1.7)
    box("MonL", (0.05, 0.05, 0.55), (0.60, 0.60, 0.72), mat("Iron", (0.03, 0.03, 0.03), 0.4, 0.8), None, 0.01)
    light("Scr", (-0.55, -1.0, 0.95), (0, 0.05, 1.2), 5, 0.4, (0.45, 0.95, 0.85))
    light("Red", (1.3, 0.3, 1.9), (0, 0.1, 1.1), 42, 0.3, (1.0, 0.16, 0.10))
    light("Blue", (-1.4, 0.5, 2.1), (0, 0.1, 1.2), 46, 0.4, (0.20, 0.40, 1.0))
    light("Soft", (0.4, -2.4, 2.2), (0, 0, 1.2), 34, 1.0, (0.95, 0.88, 0.82))
    f1, f2 = face_at(a, said("आज")), face_at(a, N)
    cuts(cam, tgt, [(1, view((0.03, 0, 1.36), 1.55, 8, low=0.10), view((0.03, 0, 1.36), 1.36, 5, low=0.10), 5.6),
                    (said("आज") - 2, view(f1, 0.62, -10), view(f1, 0.54, -7), 4),
                    (said("बचना") - 3, view((-0.02, -0.1, 1.36), 1.16, 4, low=0.14), view((-0.02, -0.1, 1.35), 1.00, 2, low=0.14), 4)])


def st_otp(cam, tgt):
    home()
    gone = said("बीस")
    a = toon("sudha", T.SUDHA, (-0.05, 0, 0), 0.08)
    breathe(a, N)
    mood(a, [(1, "worry"), (gone - 4, "shock")])
    blink(a, gone - 8, first=22)
    talk(a, said("ओटीपी"), said("दिया") + 8, 6)
    ear, pt, pal = at_ear(a, "R")
    p = hold_phone(a, "R", "call")
    low = (-0.16, -0.34, 0.92)
    arm(a, "R", [(1, ear), (gone - 16, ear), (gone, low), (N + 2, low)], point=[(1, pt), (gone - 16, pt), (gone, (0.05, -0.35, 1))],
        palm=[(1, pal), (gone - 16, pal), (gone, (0.2, 1, 0.1))])
    arm(a, "L", [(1, (0.17, -0.24, 0.80)), (gone - 10, (0.17, -0.24, 0.80)), (gone + 4, (0.31, -0.16, 1.10)), (N + 2, (0.31, -0.16, 1.12))],
        palm=[(1, (-1, 0, 0)), (gone - 10, (-1, 0, 0)), (gone + 4, (-1, -0.3, 0))], point=[(1, (-0.5, -0.4, 0.8)), (gone - 10, (-0.5, -0.4, 0.8)), (gone + 4, (-0.1, 0, 1))])
    nod(a, [(1, 4, 4, -6), (said("बता"), 8, 4, -4), (gone - 14, 2, 3, -4), (gone, 10, 0, -8), (N, 6, 0, -6)])
    gaze(a, [(1, 0.4, 0.2), (said("बता"), -0.5, 0.1), (gone - 12, 0, 0), (gone, -0.4, -0.7), (N - 14, -0.4, -0.7), (N - 6, 0, 0)])
    grip(a, "L", [(1, "flat"), (gone - 10, "flat"), (gone + 4, "claw")])
    c = board("Card", "debit", 0.56, 0.262, (0.03, -0.52, 0.72), (-0.14, 0, 0.05), None, (0.80, 0.10, 0.08), emit=0.35)
    pop_in(c, gone)
    k = bpy.data.objects["Key"].data                                 # the lights dip, as the caller threatened
    for f in range(1, said("ओटीपी")):
        k.energy = 105 * (0.35 if (f // 3) % 4 == 1 else 1.0)
        k.keyframe_insert("energy", frame=f)
    k.energy = 105
    k.keyframe_insert("energy", frame=said("ओटीपी"))
    f1, f2 = face_at(a, said("बता")), face_at(a, gone + 8)
    cuts(cam, tgt, [(1, view(f1, 1.10, 8), view(f1, 0.98, 5), 5.6), (said("ओटीपी") - 3, view(f1, 0.62, 14), view(f1, 0.55, 10), 4),
                    (gone - 3, view(f2, 0.70, -3), view(f2, 0.64, -2), 5.6), (gone + 16, view((0.0, -0.1, 1.33), 1.50, 0, low=0.14), view((0.0, -0.1, 1.33), 1.40, 0, low=0.14), 8)])


def st_advice(cam, tgt):
    home(evening=True)
    turn = max(2, said("चुप") - 9)
    a = toon("sudha", T.SUDHA, (0.0, -0.15, 0))
    breathe(a, N)
    mood(a, [(1, "sad")])
    blink(a, N, first=30)
    nod(a, [(1, 10, 0, 0), (12, 9, -3, 14), (turn - 2, 10, -3, 14), (turn + 12, 11, 3, -14), (N, 12, 3, -12)])
    gaze(a, [(1, 0, -0.6), (12, 0.5, -0.3), (turn, 0.4, -0.4), (turn + 12, -0.5, -0.5)])
    for s, side in ((1, "L"), (-1, "R")):
        arm(a, side, [(1, (s * 0.075, -0.255, 0.66)), (N + 2, (s * 0.075, -0.255, 0.65))], point=[(1, (-s * 0.75, -0.45, -0.30))], palm=[(1, (0, 1, 0))])
    for sd in "LR":
        grip(a, sd, [(1, "clasp")])
    b = toon("beta", T.BETA, (0.52, 0.28, 0.0), -0.42)
    b["root"].scale = (1.06,) * 3
    breathe(b, N, period=62)
    mood(b, [(1, "worry")])
    talk(b, said("अब"), said("सकता") + 12, 8)
    blink(b, N, seed=8)
    nod(b, [(f, 4, 0, -10 + 13 * math.sin((f - 14) / 4.2)) for f in range(14, turn, 4)] + [(turn + 6, 5, 0, -8)])
    arm(b, "L", [(1, (0.30, -0.12, 0.55)), (14, (0.33, -0.28, 0.90)), (turn, (0.33, -0.28, 0.88)), (turn + 14, (0.30, -0.06, 0.48)), (N + 2, (0.30, -0.06, 0.48))],
        palm=[(1, (-1, 0, 0)), (14, (0, -0.4, 1)), (turn, (0, -0.4, 1)), (turn + 14, (-1, 0, 0))])
    arm(b, "R", [(1, (-0.30, -0.12, 0.55)), (14, (-0.33, -0.28, 0.90)), (turn, (-0.33, -0.28, 0.88)), (turn + 14, (-0.30, -0.06, 0.48)), (N + 2, (-0.30, -0.06, 0.48))],
        palm=[(1, (1, 0, 0)), (14, (0, -0.4, 1)), (turn, (0, -0.4, 1)), (turn + 14, (1, 0, 0))])
    for sd in "LR":
        grip(b, sd, [(1, "relax"), (14, "open"), (turn, "open"), (turn + 14, "relax")])
    p = toon("padosi", T.PADOSI, (-0.54, 0.26, 0.0), 0.42)
    p["root"].scale = (1.02,) * 3
    breathe(p, N, period=80)
    mood(p, [(1, "calm"), (turn, "firm")])
    talk(p, said("चुप"), N - 5, 9)
    blink(p, N, seed=11)
    hush = said("चुप") + 3
    nod(p, [(1, 3, 0, 8), (turn, 2, 0, 10), (hush, 9, 4, 12), (said("लोग"), 3, -4, 6), (N, 5, -2, 10)])
    arm(p, "R", [(1, (-0.34, -0.05, 0.48)), (turn, (-0.34, -0.05, 0.48)), (hush, (-0.030, -0.215, 0.872)), (hush + 12, (-0.030, -0.215, 0.872)),
                 (said("लोग") + 8, (-0.34, -0.30, 0.86)), (N + 2, (-0.36, -0.28, 0.88))],
        point=[(1, (0, 0, -1)), (turn, (0, -0.2, -1)), (hush, (0.20, 0.02, 1)), (hush + 12, (0.20, 0.02, 1)), (said("लोग") + 8, (-0.3, -0.8, 0.4))],
        palm=[(1, (1, 0, 0)), (turn, (1, 0, 0)), (hush, (0.9, 0.5, 0)), (hush + 12, (0.9, 0.5, 0)), (said("लोग") + 8, (0, 0, 1))])
    grip(p, "R", [(1, "relax"), (turn, "relax"), (hush, "one"), (hush + 12, "one"), (said("लोग") + 8, "open")])
    fb, fp, fa = face_at(b, turn - 8), face_at(p, said("लोग")), face_at(a, N)
    cuts(cam, tgt, [(1, view((0.22, 0.1, 1.40), 1.66, 8, low=0.12), view((0.23, 0.1, 1.41), 1.52, 6, low=0.12), 8), (int(turn * 0.45), view(fb, 0.78, -24), view(fb, 0.70, -20), 5.6),
                    (turn + 6, view(fp, 0.80, 26), view(fp, 0.70, 22), 5.6), (N - 24, view(fa, 0.74, 4, 0.0), view(fa, 0.68, 3, 0.0), 4)])


def st_decide(cam, tgt):
    home(evening=True)
    do = said("मैंने")
    a = toon("sudha", T.SUDHA, (0, 0, 0))
    breathe(a, N)
    mood(a, [(1, "sad"), (said("चुप"), "firm"), (do + 8, "proud")])
    blink(a, N, first=said("नहीं"))
    nod(a, [(1, 15, 0, 6), (said("चुप") - 6, 15, 0, 6), (said("नहीं"), -2, 0, -2), (do + 20, 1, 3, 0), (N, 0, 2, 0)])
    gaze(a, [(1, 0.3, -0.8), (said("चुप") - 4, 0.3, -0.8), (said("नहीं"), 0, 0.05)])
    tie = said("दो")
    arm(a, "R", [(1, (-0.10, -0.25, 0.66)), (said("चुप"), (-0.10, -0.25, 0.66)), (do, (-0.28, -0.08, 0.60)), (tie - 8, (-0.28, -0.08, 0.60)), (tie + 4, (-0.24, -0.32, 0.96)), (N + 2, (-0.24, -0.32, 0.97))],
        point=[(1, (0.7, -0.4, -0.3)), (said("चुप"), (0.7, -0.4, -0.3)), (do, (0, 0, -1)), (tie - 8, (0, -0.1, -1)), (tie + 4, (0, -0.1, 1))],
        palm=[(1, (0, 1, 0)), (do, (1, 0, 0)), (tie - 8, (1, 0, 0)), (tie + 4, (0.2, -1, 0))])
    hip = (0.265, -0.03, 0.585)
    arm(a, "L", [(1, (0.10, -0.25, 0.66)), (said("चुप"), (0.10, -0.25, 0.66)), (do, hip), (N + 2, hip)], flare=1.6,
        point=[(1, (-0.7, -0.4, -0.3)), (said("चुप"), (-0.7, -0.4, -0.3)), (do, (-0.5, -0.8, -0.1))], palm=[(1, (0, 1, 0)), (do, (-1, 0.3, 0))])
    grip(a, "R", [(1, "clasp"), (said("चुप"), "clasp"), (do, "fist"), (tie - 8, "fist"), (tie + 3, "two")])
    grip(a, "L", [(1, "clasp"), (said("चुप"), "clasp"), (do, "wrap")])
    f1 = face_at(a, do)
    cuts(cam, tgt, [(1, view(face_at(a, 1), 0.72, 8, 0.0), view(f1, 0.66, 4, 0.02), 4), (do + 2, view((0, -0.1, 1.34), 1.12, 3), view((-0.02, -0.1, 1.34), 0.96, 0), 5.6)])


def digit(ch, x, y, z, size, m, font):
    cu = bpy.data.curves.new("D" + ch, "FONT")
    cu.body, cu.font, cu.size, cu.extrude, cu.bevel_depth, cu.align_x = ch, font, size, size * 0.11, size * 0.02, "CENTER"
    o = bpy.data.objects.new("D" + ch, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    o.location, o.rotation_euler = (x, y, z), (math.pi / 2, 0, 0)
    return o


def st_1930(cam, tgt):
    home(evening=True)
    table(0, -0.52, 1.50, 0.40, 0.42)
    a = toon("sudha", T.SUDHA, (0, 0, 0))
    breathe(a, N)
    num = said("एक")
    mood(a, [(1, "firm"), (said("सरकारी"), "calm")])
    blink(a, N, first=26)
    ear, pt, pal = at_ear(a, "L")
    hold_phone(a, "L", "call")
    look_at = (0.15, -0.36, 0.95)
    arm(a, "L", [(1, look_at), (num - 2, look_at), (said("पर") + 4, ear), (N + 2, ear)], point=[(1, (-0.1, -0.3, 1)), (num - 2, (-0.1, -0.3, 1)), (said("पर") + 4, pt)],
        palm=[(1, (-0.3, 1, 0.1)), (num - 2, (-0.3, 1, 0.1)), (said("पर") + 4, pal)])
    arm(a, "R", [(1, (-0.02, -0.40, 0.92)), (num + 6, (0.02, -0.42, 0.98)), (num + 14, (-0.02, -0.40, 0.92)), (num + 22, (0.02, -0.42, 0.97)), (said("पर") + 4, (-0.20, -0.22, 0.66)), (N + 2, (-0.20, -0.22, 0.66))],
        point=[(1, (0.6, -0.3, 0.6)), (num + 22, (0.6, -0.3, 0.6)), (said("पर") + 4, (0.5, -0.6, -0.3))])
    talk(a, said("फ़ोन") + 10, N - 4, 12)
    nod(a, [(1, 12, 0, 8), (num + 20, 12, 0, 8), (said("पर") + 8, 1, -3, 3), (said("सरकारी"), 4, 2, -5), (N, 0, 2, -3)])
    gaze(a, [(1, 0.4, -0.8), (num + 20, 0.4, -0.8), (said("पर") + 6, 0, 0)])
    grip(a, "R", [(1, "point"), (num + 22, "point"), (said("पर") + 4, "relax")])
    font = bpy.data.fonts.load(str(pathlib.Path(__file__).resolve().parents[3] / "assets" / "fonts" / "ArchivoBlack-Regular.ttf"))
    red = mat("BigRed", (0.80, 0.035, 0.02), 0.25, coat=0.8)
    for k, ch in enumerate("1930"):
        f0 = num + int(k * 0.30 * FPS)
        x = -0.27 + 0.18 * k
        o = digit(ch, x, -0.56, 0.425, 0.29, red, font)
        move(o, [(max(1, f0 - 8), (x, -0.56, 0.92)), (f0, (x, -0.56, 0.425)), (f0 + 4, (x, -0.56, 0.465)), (f0 + 8, (x, -0.56, 0.425))])
        for f in (1, f0 - 9):
            if f >= 1:
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=f)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=max(1, f0 - 8))
        pop_in(o, f0 - 8, 7)
    f1 = face_at(a, N)
    cuts(cam, tgt, [(1, view((0, -0.2, 1.30), 1.62, -5, low=0.18), view((0, -0.2, 1.30), 1.50, -2, low=0.18), 11), (said("ये") - 3, view(f1, 0.84, 12), view(f1, 0.72, 8), 5.6)])


def bank_room():
    ambient((0.82, 0.88, 0.95), 0.42)
    box("Fl", (6, 5, 0.1), (0, 0, -0.05), mat("BankF", (0.50, 0.50, 0.49), 0.22, coat=0.4), None, 0)
    box("Wl", (6, 0.1, 4), (0, 1.5, 2), mat("BankW", (0.60, 0.67, 0.74), 0.85), None, 0)
    box("WlL", (6, 0.12, 0.9), (0, 1.5, 0.45), mat("BankW2", (0.10, 0.20, 0.38), 0.7), None, 0)
    for x in (-0.85, 0.95):
        box("Sh", (0.6, 0.3, 1.5), (x, 1.3, 0.75), wood("TableWood", (0.24, 0.10, 0.04), (0.26, 0.11, 0.045), plank=False), None, 0.015)
        for k in range(12):
            random.seed(k + int(x * 10))
            box("File", (0.07, 0.2, 0.26), (x - 0.24 + 0.085 * (k % 6), 1.12, 0.72 + 0.42 * (k // 6)),
                mat(f"File{k % 4}", [(0.7, 0.15, 0.1), (0.1, 0.35, 0.5), (0.8, 0.6, 0.15), (0.15, 0.4, 0.25)][k % 4], 0.6), None, 0.006)
    wht, blk = mat("ClockW", (0.88, 0.88, 0.85), 0.4), mat("ClockK", (0.03, 0.03, 0.035), 0.4)
    ball("Clock", (0.135, 0.012, 0.135), (-0.64, 1.42, 1.80), wht, None, 40)
    torus("ClockR", 0.135, 0.013, (-0.64, 1.42, 1.80), (math.pi / 2, 0, 0), blk, None)
    for ln, an in ((0.075, -0.9), (0.105, 0.9)):
        tube("Hand", [(-0.64, 1.40, 1.80), (-0.64 + ln * math.sin(an), 1.40, 1.80 + ln * math.cos(an))], 0.006, blk, None)
    box("Cnt2", (1.6, 0.35, 0.78), (0.55, 1.00, 0.39), mat("CtrM", (0.75, 0.76, 0.78), 0.5), None, 0.02)
    box("Mon", (0.34, 0.03, 0.24), (0.62, 0.95, 1.00), blk, None, 0.01, (0, 0, 0.35))
    box("MonS", (0.04, 0.04, 0.12), (0.62, 0.97, 0.84), blk, None, 0.01)
    pot = mat("Pot", (0.62, 0.25, 0.12), 0.6)
    ball("Pot", (0.085, 0.085, 0.085), (0.20, 0.98, 0.84), pot, None, 32)
    lf = mat("Leaf", (0.05, 0.26, 0.07), 0.5)
    random.seed(4)
    for k in range(16):
        t_ = 2 * math.pi * k / 16 + random.uniform(-0.2, 0.2)
        r_, h_ = random.uniform(0.07, 0.15), random.uniform(0.16, 0.30)
        ball("Leaf", (0.022, 0.010, h_ * 0.45), (0.20 + r_ * 0.6 * math.cos(t_), 0.98 + r_ * 0.6 * math.sin(t_), 0.88 + h_ * 0.5), lf, None, 16, (-0.5 * math.sin(t_), 0.5 * math.cos(t_), t_))
    light("Key", (1.4, -2.6, 2.8), (0, 0, 1.0), 110, 1.5, (1.0, 0.96, 0.90))
    light("Rim", (-1.7, 1.0, 2.5), (0, 0, 1.1), 70, 0.8, (0.8, 0.9, 1.0))
    light("Rim2", (1.8, 0.9, 2.3), (0, 0, 1.1), 40, 0.8, (1.0, 0.9, 0.8))


def counter_pair():
    """Aunty and the officer across a narrow counter, turned so the near hands are the ones that give and take."""
    bank_room()
    board("BankS", "bank", 0.92, 0.25, (0.06, 1.40, 1.92), rim=(0.85, 0.85, 0.88), emit=0.5)
    top = wood("CounterTop", (0.34, 0.17, 0.08), (0.36, 0.18, 0.085), plank=False)
    box("Ctr", (0.14, 1.1, 0.60), (0.03, 0.05, 0.30), mat("CtrM", (0.75, 0.76, 0.78), 0.5), None, 0.02)
    box("CtrT", (0.21, 1.2, 0.04), (0.03, 0.05, 0.62), top, None, 0.015)
    a = toon("sudha", T.SUDHA, (-0.35, 0.0, 0), math.radians(52))
    o = toon("officer", T.OFFICER, (0.38, 0.04, 0), math.radians(-50))
    for c, sd in ((a, 5), (o, 9)):
        breathe(c, N, period=64 + sd)
        blink(c, N, seed=sd)
    return a, o


def st_bank(cam, tgt):
    a, o = counter_pair()
    give, lij = said("बैंक"), said("लीजिए")
    get = lij + 10
    mood(a, [(1, "firm"), (get + 6, "proud")])
    mood(o, [(1, "calm"), (give + 10, "proud")])
    nod(a, [(1, 2, 0, -8), (give, 8, 0, 6), (give + 16, 2, 0, 8), (lij, 8, 0, 6), (get + 18, 14, 0, -10), (N, 4, 2, -30)])
    nod(o, [(1, 2, 0, 8), (give, 10, 0, -6), (give + 18, 14, 0, 4), (lij - 4, 6, 0, -4), (get, 4, 0, -4), (N, 2, 0, 0)])
    gaze(o, [(1, -0.3, 0), (give, -0.2, -0.8), (lij, -0.2, -0.6), (get + 8, -0.4, 0.1)])
    gaze(a, [(1, 0.3, 0), (give, 0.2, -0.7), (give + 14, 0.4, 0), (get, 0.2, -0.7), (said("संभालकर") + 8, 0, -0.6), (N - 8, 0, 0)])
    P, n = Vector((0.0, -0.40, 0.88)), Vector((0, -0.95, 0.30))
    e = Vector((0.095, 0, 0))
    right, left = (0.95, -0.15, 0.10), (-0.95, -0.15, 0.10)
    rest = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")
    resto = ((0.20, -0.25, 0.72), (-0.3, -0.8, 0.2), (-0.4, 0.3, -1), "relax")
    S = Vector((-0.40, -0.42, 0.84))
    hands(a, "R", [(1, at(a, P - e + Vector((-0.22, 0.02, -0.04)), right, n, "hold")), (give, at(a, P - e, right, n, "hold")), (give + 8, at(a, P - e, right, n, "open")),
                   (give + 22, rest), (get - 14, rest), (get - 3, at(a, P - e, right, n, "take")), (get + 2, at(a, P - e, right, n, "hold")), (get + 8, at(a, P - e, right, n, "hold")),
                   (get + 24, at(a, S, (0.6, -0.1, 0.75), (0, -1, 0.2), "hold"))])
    drop = at(o, (0.10, -0.30, 0.67), (-0.75, 0.1, -0.35), (0, -0.5, -0.8), "hold")
    hands(o, "L", [(1, resto), (give - 10, at(o, P + e + Vector((0.10, 0, 0)), left, n, "open")), (give, at(o, P + e, left, n, "take")), (give + 4, at(o, P + e, left, n, "hold")),
                   (give + 10, at(o, P + e, left, n, "hold")), (give + 24, drop), (lij - 16, drop), (lij - 2, at(o, P + e, left, n, "hold")), (get + 4, at(o, P + e, left, n, "hold")), (get + 10, at(o, P + e, left, n, "open")), (get + 26, resto)])
    hands(a, "L", [(1, ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")), (get + 10, ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")),
                   (get + 28, ((0.10, -0.33, 0.78), (-0.7, -0.3, 0.5), (-0.3, 1, 0), "flat"))])
    hands(o, "R", [(1, ((-0.20, -0.28, 0.72), (0.3, -0.8, 0), (0.2, 0, -1), "flat")), (give + 24, ((-0.16, -0.30, 0.73), (0.4, -0.8, 0), (0.2, 0, -1), "flat"))])

    def paper(name, tex, w, h):                                      # local x = width, z = the printed side
        r = empty(name)
        box(name + "B", (w, h, 0.0022), (0, 0, -0.0016), mat("Paper", (0.88, 0.85, 0.78), 0.7), r, 0)
        picture(name + "P", tex, w, h, (0, 0, 0.0002), (-math.pi / 2, 0, 0), r, 0.15)
        return r
    up_ = (1, 0, 0)
    f = paper("Form", "form", 0.215, 0.290)
    held(f, [(1, a, "R", (give, face(P, up_, n))), (give + 6, o, "L"), (give + 26, "put", face((0.06, -0.10, 0.645), (0.9, 0.3, 0), (0, 0, 1)))])
    s = paper("Slip", "slip", 0.235, 0.120)
    k = face((0.06, -0.33, 0.650), (1, 0.1, 0), (0, -0.1, 1))
    held(s, [(1, "put", k), (lij - 16, o, "L", (lij - 2, face(P, up_, n))), (get + 5, a, "R", (get + 24, face(S + Vector((0.085, -0.024, 0.03)), (1, 0, 0.05), (0.05, -1, 0.15))))])
    fo, fa = face_at(o, lij), face_at(a, N)
    cuts(cam, tgt, [(1, view((0.01, 0, 1.33), 1.58, 2, low=0.12), view((0.01, 0, 1.33), 1.48, 0, low=0.12), 8),
                    (give - 8, view((0.0, -0.36, 0.93), 0.62, 6, 0.10), view((0.02, -0.36, 0.93), 0.56, 2, 0.10), 5.6),
                    (lij - 22, view(fo, 0.86, -14), view(fo, 0.78, -10), 5.6),
                    (get - 7, view((0.0, -0.36, 0.92), 0.60, -4, 0.10), view((-0.04, -0.36, 0.92), 0.54, -2, 0.10), 5.6),
                    (get + 16, view(fa, 0.96, 8, low=0.18), view(fa, 0.86, 4, low=0.18), 5.6)])


def st_rule(cam, tgt):
    home()
    flip = said("एक", 1)
    cal = empty("Cal", None, (0.27, 0.22, 1.10))
    cal.scale = (0.80,) * 3
    cal.rotation_euler.z = -0.16
    W_, H_ = 0.66, 0.792
    box("CalBack", (W_ + 0.05, 0.03, H_ + 0.10), (0, 0.03, 0.02), mat("CalB", (0.30, 0.14, 0.06), 0.4), cal, 0.012)
    for s in (-1, 1):                                                # an easel
        box("Leg", (0.035, 0.035, 1.0), (s * 0.30, 0.10, -0.66), mat("CalB", (0.30, 0.14, 0.06), 0.4), cal, 0.006, (0.10, 0, 0))
    picture("New", "cal1", W_, H_, (0, 0.008, 0), parent=cal, emit=0.12)
    piv = empty("Piv", cal, (0, 0.0, H_ / 2))
    picture("Old", "cal0", W_, H_, (0, 0, -H_ / 2), parent=piv, emit=0.12)
    bk = picture("OldBack", "cal0", W_, H_, (0, 0.002, -H_ / 2), (0, 0, math.pi), piv)      # plain paper behind the page
    bk.data.materials.clear()
    bk.data.materials.append(mat("Paper", (0.88, 0.85, 0.78), 0.7))
    move(piv, [(1, (0, 0, 0)), (flip - 4, (0, 0, 0)), (flip + 10, (-1.9, 0.1, 0)), (flip + 22, (-3.4, 0.5, 0.6))], "rotation_euler")
    move(piv, [(1, (0, 0, H_ / 2)), (flip + 6, (0, 0, H_ / 2)), (flip + 24, (0.5, -0.5, 2.6))])     # the old year tears off
    for k in range(11):
        torus(f"Coil{k}", 0.022, 0.005, (-0.295 + 0.059 * k, -0.002, H_ / 2 + 0.006), (0, math.pi / 2, 0), mat("Steel2", (0.7, 0.7, 0.72), 0.2, 1.0), cal)
    a = toon("sudha", T.SUDHA, (-0.31, 0.0, 0), 0.30)
    breathe(a, N)
    blink(a, N, first=30)
    mood(a, [(1, "calm"), (flip + 10, "happy")])
    gaze(a, [(1, 0, 0), (flip - 10, 0.9, 0.1), (said("नया"), 0.9, 0.0), (N - 8, 0, 0)])
    nod(a, [(1, 0, 0, -10), (flip - 10, 0, 0, 22), (said("नया"), 0, 3, 18), (N, 1, 2, -8)])
    arm(a, "L", [(1, (0.28, -0.08, 0.50)), (flip + 14, (0.24, -0.08, 0.52)), (flip + 30, (0.30, -0.17, 0.98)), (N + 2, (0.31, -0.17, 0.98))],
        palm=[(1, (-1, 0, 0)), (flip + 14, (-1, 0, 0)), (flip + 30, (0, -0.5, 1))])
    grip(a, "L", [(1, "relax"), (flip + 14, "relax"), (flip + 30, "open")])
    fa = face_at(a, 6)
    cuts(cam, tgt, [(1, view(fa, 0.84, 4), view(fa, 0.76, 3), 5.6), (flip - 12, view((0.27, 0.2, 1.15), 1.12, 2, 0.02), view((0.27, 0.2, 1.15), 1.02, 0, 0.02), 11),
                    (said("रिज़र्व") - 4, view((0.03, 0.1, 1.34), 1.74, 2, low=0.13), view((0.03, 0.1, 1.34), 1.62, 0, low=0.13), 11)])


def days(y, z, size, step, lit):
    """Five day cubes in a row; each turns over to its green face at lit[k]."""
    for k in range(5):
        e = empty(f"Day{k}", None, ((k - 2) * step, y, z + size / 2))
        box(f"Cube{k}", (size, size, size), (0, 0, 0), mat("CubeM", (0.90, 0.85, 0.74), 0.4), e, 0.018)
        picture(f"CA{k}", f"d{k + 1}", size * 0.90, size * 0.90, (0, -size / 2 - 0.001, 0), parent=e, emit=0.1)
        picture(f"CB{k}", f"d{k + 1}on", size * 0.90, size * 0.90, (0, 0, size / 2 + 0.001), (-math.pi / 2, 0, 0), e, 0.25)
        f = lit[k]
        move(e, [(max(1, f - 1), (0, 0, 0)), (f + 9, (math.pi / 2, 0, 0))], "rotation_euler")
        x0, z0 = (k - 2) * step, z + size / 2
        move(e, [(max(1, f - 1), (x0, y, z0)), (f + 4, (x0, y, z0 + size * 0.28)), (f + 9, (x0, y, z0))])


def st_five(cam, tgt):
    home()
    table(0, -0.50, 1.52, 0.42, 0.42)
    a = toon("sudha", T.SUDHA, (0, 0.02, 0))
    breathe(a, N)
    blink(a, N, first=34)
    five, both, pay = said("पाँच"), said("दोनों"), said("बैंक")
    mood(a, [(1, "calm"), (five, "firm"), (pay + 4, "happy")])
    nod(a, [(1, 0, 0, 0), (five, 9, 0, -10), (five + 24, 9, 0, 10), (both, 0, -3, -12), (both + 14, 0, 3, 12), (pay, 0, 0, 0), (N, 2, 4, 0)])
    gaze(a, [(1, 0, 0), (five, -0.6, -0.8), (five + 24, 0.6, -0.8), (both, -0.9, 0.1), (both + 14, 0.9, 0.1), (pay, 0, 0)])
    days(-0.56, 0.42, 0.120, 0.131, [five + 5 * k for k in range(5)])
    up = {"R": (-0.31, -0.20, 0.96), "L": (0.31, -0.20, 0.96)}
    for side, s, t0 in (("R", -1, both - 2), ("L", 1, both + 11)):
        arm(a, side, [(1, (s * 0.22, -0.22, 0.62)), (t0 - 10, (s * 0.22, -0.22, 0.62)), (t0, up[side]), (N + 2, up[side])],
            palm=[(1, (0, 0.3, -1)), (t0 - 10, (0, 0.3, -1)), (t0, (0, -0.3, 1))], point=[(1, (0, -1, 0)), (t0 - 10, (0, -1, 0)), (t0, (s * 0.5, -0.5, 0.7))])
        grip(a, side, [(1, "flat"), (t0 - 10, "flat"), (t0, "open")])
        b = board("Sg" + side, "s1930" if s < 0 else "sbank", 0.34, 0.34, (s * 0.325, -0.02, 1.43), (0, 0, -s * 0.12), None, emit=0.35)
        pop_in(b, t0 + 2, size=0.80)
    for sd in "RL":
        gone_at(bpy.data.objects["Sg" + sd], pay - 3)
    fa = face_at(a, N)
    cuts(cam, tgt, [(1, view(face_at(a, 5), 0.96, 5), view(face_at(a, 5), 0.86, 3), 5.6), (five - 5, view((0, -0.56, 0.52), 1.32, 0, 0.16), view((0, -0.56, 0.52), 1.22, 0, 0.16), 8),
                    (both - 7, view((0, -0.1, 1.32), 1.66, 0, low=0.16), view((0, -0.1, 1.32), 1.56, 0, low=0.16), 11), (pay - 3, view(fa, 0.90, -4), view(fa, 0.78, -2), 5.6)])


def st_check(cam, tgt):
    bank_room()
    once, chk, ok = said("ज़िंदगी"), said("जाँचेगा"), said("सच्ची")
    top = wood("CounterTop", (0.34, 0.17, 0.08), (0.36, 0.18, 0.085), plank=False)
    box("Desk", (1.5, 0.46, 0.05), (0, -0.46, 0.60), top, None, 0.016)
    box("DeskF", (1.4, 0.04, 0.56), (0, -0.30, 0.30), mat("BankW2", (0.10, 0.20, 0.38), 0.7), None, 0.01)
    a = toon("officer", T.OFFICER, (0, 0.02, 0.06))
    breathe(a, N)
    blink(a, N, first=40)
    mood(a, [(1, "calm"), (chk - 6, "firm"), (ok + 6, "happy")])
    talk(a, 4, said("बार") + 10, 14)
    nod(a, [(1, 0, 0, -5), (said("पच्चीस"), 4, 0, 4), (once, 0, 4, 6), (chk - 10, 1, 0, 0), (chk, 14, 0, -3), (ok - 3, 14, 0, 4), (ok + 10, 1, 4, 0), (N, 4, 3, 0)])
    gaze(a, [(1, 0, 0), (chk - 8, 0, 0), (chk, -0.1, -0.9), (ok - 2, 0.2, -0.9), (ok + 8, 0, 0)])
    f = picture("Form", "form", 0.30, 0.405, (0.0, -0.50, 0.630), (-math.pi / 2 + 0.42, 0, 0), None, 0.08)
    f.location = (0.0, -0.395, 0.722)
    box("Pad", (0.34, 0.012, 0.44), (0.0, -0.3905, 0.7125), mat("PadM", (0.30, 0.14, 0.06), 0.5), None, 0.005, (0.42 - math.pi / 2 + 0.0, 0, 0))
    b1 = board("Once", "once", 0.34, 0.34, (0.33, -0.02, 1.46), (0, 0, -0.12), None, emit=0.35)
    pop_in(b1, once, size=0.85)
    # the magnifying glass travels down the form
    mg = empty("Mag", a["arms"]["R"]["w"], (0.020, 0, 0.10))
    gold = mat("Brass", (0.75, 0.5, 0.18), 0.3, 1.0)
    tube("MagH", [(0, 0, -0.05), (0, 0, 0.04)], 0.011, mat("CalB", (0.30, 0.14, 0.06), 0.4), mg)
    torus("MagR", 0.056, 0.0070, (0, 0, 0.095), (0, math.pi / 2, 0), gold, mg)
    gl = mat("Lens", (0.92, 0.97, 1.0), 0.02)
    gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    gl.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.01
    ball("MagL", (0.006, 0.053, 0.053), (0, 0, 0.095), gl, mg, 32)
    rest = (-0.27, -0.28, 0.72)
    sc1 = [(chk - 14, rest), (chk, (-0.155, -0.255, 0.725)), (chk + 14, (-0.115, -0.265, 0.700)), (ok - 2, (-0.155, -0.275, 0.672)), (ok + 10, rest), (N + 2, rest)]
    arm(a, "R", [(1, rest)] + sc1, point=[(1, (0.1, -0.7, 0.5)), (chk - 14, (0.1, -0.7, 0.5)), (chk, (0.8, -0.50, -0.30)), (ok - 2, (0.8, -0.50, -0.30)), (ok + 10, (0.1, -0.7, 0.5))],
        palm=[(1, (1, 0, 0.2)), (chk - 14, (1, 0, 0.2)), (chk, (0.1, 0.65, -0.8)), (ok - 2, (0.1, 0.65, -0.8)), (ok + 10, (1, 0, 0.2))])
    arm(a, "L", [(1, (0.22, -0.30, 0.70)), (once - 8, (0.22, -0.30, 0.70)), (once + 4, (0.34, -0.22, 0.94)), (chk - 10, (0.34, -0.22, 0.94)), (chk, (0.22, -0.32, 0.70)), (N + 2, (0.22, -0.32, 0.70))],
        palm=[(1, (0, 0, -1)), (once - 8, (0, 0, -1)), (once + 4, (0, -0.4, 1)), (chk - 10, (0, -0.4, 1)), (chk, (0, 0, -1))])
    grip(a, "R", [(1, "wrap")])
    grip(a, "L", [(1, "flat"), (once - 8, "flat"), (once + 4, "open"), (chk - 10, "open"), (chk, "flat")])
    b2 = board("Ok", "ok", 0.34, 0.34, (-0.33, -0.02, 1.46), (0, 0, 0.12), None, emit=0.35)
    pop_in(b2, ok, size=0.85)
    gone_at(b1, ok - 4)
    fa, fe = face_at(a, 6), face_at(a, N)
    cuts(cam, tgt, [(1, view(fa, 0.98, 6), view(fa, 0.88, 4), 5.6), (once - 5, view((0.11, -0.1, 1.40), 1.44, 0), view((0.11, -0.1, 1.40), 1.34, 0), 8),
                    (chk - 7, view((0.0, -0.38, 0.80), 0.78, 0, 0.55), view((0.0, -0.38, 0.79), 0.70, 0, 0.55), 8), (ok - 4, view((-0.11, -0.1, 1.40), 1.44, 0), view((-0.10, -0.1, 1.40), 1.32, 0), 8)])


def st_math(cam, tgt):
    a, o = counter_pair()
    seven, lij, thx = said("सत्रह"), said("लीजिए"), said("धन्यवाद")
    give = lij + 9
    mood(a, [(1, "calm"), (seven, "proud"), (thx, "happy")])         # a listener smiles with the mouth shut
    mood(o, [(1, "calm"), (seven, "proud")])
    nod(o, [(1, 12, 0, 4), (seven - 4, 12, 0, 4), (seven + 8, 2, 0, -6), (give, 6, 0, -4), (N, 2, 3, -4)])
    nod(a, [(1, 6, 0, 6), (seven, 6, 0, 8), (give, 10, 0, 4), (thx, 1, 0, 8), (thx + 18, 12, 0, -10), (N, 3, 4, -28)])
    gaze(o, [(1, 0, -0.8), (seven, 0, -0.7), (seven + 8, -0.4, 0)])
    gaze(a, [(1, 0.2, -0.6), (give, 0.2, -0.8), (thx, 0.4, 0), (thx + 18, 0, -0.8), (N - 8, 0, 0)])
    P, n = Vector((0.0, -0.41, 0.88)), Vector((0, -0.95, 0.30))
    e = Vector((0.062, 0, 0))
    right, left = (0.95, -0.15, 0.10), (-0.95, -0.15, 0.10)
    C = Vector((0.31, -0.35, 0.94))                                  # the officer counts the notes here
    S = Vector((-0.34, -0.44, 0.84))
    hold_c = at(o, C, (-0.75, -0.2, 0.55), (-0.1, -1, 0.3), "hold")
    hands(o, "L", [(1, hold_c), (seven, hold_c), (lij, at(o, P + e, left, n, "hold")), (give + 3, at(o, P + e, left, n, "hold")), (give + 9, at(o, P + e, left, n, "open")),
                   (give + 26, ((0.20, -0.25, 0.72), (-0.3, -0.8, 0.2), (-0.4, 0.3, -1), "relax"))])
    cnt = [(f, at(o, C + Vector((-0.10 - 0.035 * (k % 2), -0.035, 0.075 + 0.02 * (k % 2))), (0.80, 0.05, -0.25), (0.15, 0.75, -0.6), "take" if k % 2 else "hold")) for k, f in enumerate(range(1, seven - 6, 6))]
    hands(o, "R", cnt + [(seven + 6, ((-0.20, -0.26, 0.72), (0.3, -0.8, 0), (0.2, 0, -1), "relax"))])
    rest = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")
    hands(a, "R", [(1, rest), (lij - 8, rest), (give - 4, at(a, P - e, right, n, "take")), (give + 1, at(a, P - e, right, n, "hold")), (give + 7, at(a, P - e, right, n, "hold")),
                   (give + 24, at(a, S, (0.6, -0.1, 0.75), (0, -1, 0.2), "hold"))])
    hands(a, "L", [(1, ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")), (give + 8, ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")),
                   (give + 26, ((0.12, -0.33, 0.80), (-0.7, -0.3, 0.5), (-0.3, 1, 0), "two")), (N - 12, ((0.15, -0.33, 0.83), (-0.7, -0.3, 0.5), (-0.3, 1, 0), "take"))])
    w = fan("Cash", 12, [(1, 0.6), (seven - 8, 6.5), (give, 6.5), (give + 24, 6.0)])
    w.scale = (1.05,) * 3
    flip = lambda p, x: face(p, x, (0, -0.95, 0.30))
    held(w, [(1, o, "L", (1, flip(C + Vector((-0.04, 0, 0.045)), (-0.75, 0, 0.55)))), (lij - 6, o, "L", (lij, flip(P, (-1, 0, 0.08)))), (give + 4, a, "R", (give + 24, flip(S + Vector((0.03, -0.01, 0.06)), (0.55, 0, 0.85))))])
    for k in range(3):                                               # the rest of the till, so the counter is a working one
        stack(f"Till{k}", 8, (0.06 - 0.02 * k, 0.02 + 0.13 * k, 0.643), k + 2)
    fo, fa = face_at(o, 10), face_at(a, thx)
    cuts(cam, tgt, [(1, view(fo, 1.02, -12, low=0.18), view(fo, 0.92, -9, low=0.18), 5.6), (seven - 6, view((0.02, 0, 1.33), 1.55, 2, low=0.12), view((0.01, 0, 1.33), 1.46, 0, low=0.12), 8),
                    (lij - 3, view((0.0, -0.38, 0.93), 0.62, 4, 0.10), view((-0.02, -0.38, 0.93), 0.54, 0, 0.10), 5.6), (thx - 5, view(fa, 0.92, 12, low=0.16), view(face_at(a, N), 0.82, 6, low=0.16), 5.6)])


def st_end(cam, tgt):
    home(sofa=False)
    table(0, -0.50, 1.52, 0.42, 0.42)
    stop, then, five, num, bank = said("किसी"), said("और"), said("पाँच"), said("एक"), said("बैंक")
    g = giant_phone((0.46, 0.62, 0.0), -0.25)                        # the thug, small and beaten, still in his phone
    th = toon("thug", T.THUG, (0, 0.22, 0.10))
    th["root"].parent = g
    breathe(th, N)
    mood(th, [(1, "sly"), (stop + 4, "shock"), (then, "sad")])
    nod(th, [(1, 0, 0, 0), (then, 0, 0, 0), (then + 14, 16, 0, 0)])
    move(g, [(1, (0.46, 0.62, 0.0)), (then, (0.46, 0.62, 0.0)), (then + 16, (1.75, 0.95, 0.0))])
    a = toon("sudha", T.SUDHA, (-0.10, 0.02, 0))
    breathe(a, N)
    blink(a, N, first=then)
    mood(a, [(1, "firm"), (then + 4, "calm"), (num, "happy")])
    talk(a, 3, said("बताइए") + 12, 15)
    talk(a, then + 2, N - 16, 16)
    move(a["root"], [(1, (-0.16, 0.02, 0)), (then, (-0.16, 0.02, 0)), (then + 16, (0, 0.02, 0))])
    flat = (-0.14, -0.40, 0.98)
    up = (-0.31, -0.20, 0.96)
    arm(a, "R", [(1, (-0.24, -0.22, 0.66)), (max(6, stop - 10), (-0.24, -0.22, 0.66)), (stop, flat), (then, flat), (then + 14, (-0.22, -0.24, 0.64)), (num - 10, (-0.22, -0.24, 0.64)), (num + 2, up), (N + 2, up)],
        point=[(1, (0, -1, 0)), (max(6, stop - 10), (0, -1, 0)), (stop, (0, -0.1, 1)), (then, (0, -0.1, 1)), (then + 14, (0, -1, 0)), (num - 10, (0, -1, 0)), (num + 2, (-0.5, -0.5, 0.7))],
        palm=[(1, (0, 0.2, -1)), (max(6, stop - 10), (0, 0.2, -1)), (stop, (0, -1, 0)), (then, (0, -1, 0)), (then + 14, (0, 0.2, -1)), (num - 10, (0, 0.2, -1)), (num + 2, (0, -0.3, 1))])
    arm(a, "L", [(1, (0.265, -0.03, 0.585)), (then, (0.265, -0.03, 0.585)), (then + 14, (0.22, -0.24, 0.64)), (bank - 10, (0.22, -0.24, 0.64)), (bank + 2, (0.31, -0.20, 0.96)), (N + 2, (0.31, -0.20, 0.96))], flare=1.0,
        point=[(1, (-0.5, -0.8, -0.1)), (then, (-0.5, -0.8, -0.1)), (then + 14, (0, -1, 0)), (bank - 10, (0, -1, 0)), (bank + 2, (0.5, -0.5, 0.7))],
        palm=[(1, (-1, 0.3, 0)), (then, (-1, 0.3, 0)), (then + 14, (0, 0.2, -1)), (bank - 10, (0, 0.2, -1)), (bank + 2, (0, -0.3, 1))])
    grip(a, "R", [(1, "relax"), (max(6, stop - 10), "relax"), (stop, "open"), (then, "open"), (then + 14, "flat"), (num - 10, "flat"), (num + 2, "open")])
    grip(a, "L", [(1, "wrap"), (then, "wrap"), (then + 14, "flat"), (bank - 10, "flat"), (bank + 2, "open")])
    nod(a, [(1, 2, 0, 0), (stop, 0, 0, -6), (stop + 8, 0, 0, 6), (stop + 16, 0, 0, -4), (then, 0, 0, 0), (five, 9, 0, 0), (num, 0, -3, -8), (bank, 0, 3, 8), (said("दोनों"), 4, 0, 0), (N, 0, 4, 0)])
    gaze(a, [(1, 0, 0), (then, 0, 0), (five, 0, -0.8), (num - 4, -0.8, 0.1), (bank, 0.8, 0.1), (said("दोनों"), 0, 0)])
    days(-0.56, 0.42, 0.120, 0.131, [five + 4 * k for k in range(5)])
    for nm, s, t in (("s1930", -1, num), ("sbank", 1, bank)):
        b = board("E" + nm, nm, 0.34, 0.34, (s * 0.325, -0.02, 1.43), (0, 0, -s * 0.12), None, emit=0.35)
        pop_in(b, t + 2, size=0.80)
    for nm in ("s1930", "sbank"):
        gone_at(bpy.data.objects["E" + nm], said("बताइए", 2) - 3)
    fa, fe = face_at(a, stop), face_at(a, N)
    cuts(cam, tgt, [(1, view((0.06, 0, 1.36), 1.50, 3), view((0.04, 0, 1.36), 1.32, 2), 8), (stop - 8, view(fa, 0.92, 0), view(fa, 0.82, 0), 5.6),
                    (then - 1, view((0.13, 0, 1.36), 1.60, 2), view((0.04, 0, 1.36), 1.42, 0), 8),
                    (five - 5, view((0, -0.56, 0.52), 1.32, 0, 0.16), view((0, -0.56, 0.52), 1.22, 0, 0.16), 8),
                    (num - 5, view((0, -0.1, 1.32), 1.66, 0, low=0.16), view((0, -0.1, 1.32), 1.54, 0, low=0.16), 11), (said("बताइए", 2) - 3, view(fe, 0.86, 3), view(fe, 0.76, 2), 5.6)])


def build(cam, tgt):
    T.bpy = bpy
    T.CAST.clear()
    HELD.clear()
    if KIND.startswith("st_tp_"):                                     # 29 Dec 2026: temple Shorts (Aastha Ka Vigyan)
        import micro_temple
        micro_temple.install(globals())
        out = getattr(micro_temple, KIND)(cam, tgt)
    else:
        out = globals()[KIND](cam, tgt)
    d = pathlib.Path(args.spec).parent
    ws = json.loads((d / "words.json").read_text(encoding="utf-8"))
    a0, b0 = json.loads((d / "scenes.json").read_text(encoding="utf-8"))[args.shot]
    for c in T.CAST:
        T.bake_mouth(c, N, [w for w in ws if a0 - 0.01 <= w["start"] < b0 and w.get("who") == c["name"]], a0, FPS)
        T.bake_hands(c, N)
    bake_held()
    for o in bpy.data.objects:
        o.hide_viewport = False
    SC.frame_set(1)
    return out


# ------------------------------------------------------------------ angithi in a closed room (24 Dec 2026, make_story_co.py)
# Objects tell this one (a shut room, the glowing brazier, the gas, the quilts); no one is shown lying still.
# The signs have no words, so one render serves the Hindi and the English video. Facts: CDC + PTI 23 Dec 2025.
ROOM_Y = 1.55


def angithi(loc, glow=1.0, name="Ang"):
    """An iron bucket brazier on three short legs, heaped with glowing coal; returns (root, coal material, light)."""
    r = empty(name, None, loc)
    iron = mat("AngIron", (0.05, 0.045, 0.04), 0.55, 0.85)
    tube(name + "Body", [(0, 0, 0.10), (0, 0, 0.30)], 0.17, iron, r, res=2)
    torus(name + "Rim", 0.172, 0.012, (0, 0, 0.30), (0, 0, 0), iron, r)
    for k in range(3):
        t = k * 2.094
        box(name + "Leg", (0.03, 0.03, 0.12), (0.12 * math.cos(t), 0.12 * math.sin(t), 0.05), iron, r, 0.005)
    hot = bpy.data.materials.get("CoalHot") or bpy.data.materials.new("CoalHot")
    hot.use_nodes = True
    nt = hot.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 38.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.50
    ramp.color_ramp.elements[0].color = (0.012, 0.009, 0.008, 1)
    ramp.color_ramp.elements[1].position = 0.66
    ramp.color_ramp.elements[1].color = (1.0, 0.20, 0.02, 1)
    nz.inputs["Scale"].default_value = 5.0
    nz.inputs["Detail"].default_value = 6.0
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"     # each lump hotter or colder
    add.inputs[1].default_value = 0.35
    nt.links.new(oi.outputs["Random"], add.inputs[0])
    nt.links.new(nz.outputs["Fac"], add.inputs[2])
    ramp.color_ramp.elements[0].position = 0.62
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 0.13, 0.005, 1)
    nt.links.new(add.outputs[0], ramp.inputs["Fac"])
    b.inputs["Base Color"].default_value = (0.018, 0.016, 0.015, 1)
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.6 * glow
    b.inputs["Roughness"].default_value = 0.8
    random.seed(7)
    for k in range(52):
        a_, rr = random.uniform(0, 6.28), 0.15 * math.sqrt(random.random())
        u = random.uniform(0.7, 1.3)
        ball(name + "Coal", (0.027 * u, 0.021 * random.uniform(0.7, 1.3), 0.018 * u), (rr * math.cos(a_), rr * math.sin(a_), 0.30 + 0.03 * random.random()), hot, r, seg=7,
             rot=(random.random(), random.random(), random.random()))
    ld = bpy.data.lights.new(name + "Glow", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 30 * glow, (1.0, 0.42, 0.12), 0.12
    lo = bpy.data.objects.new(name + "Glow", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent, lo.location = r, (0, 0, 0.42)
    for f in range(1, N + 3, 6):                                     # the coals breathe a little
        ld.energy = 30 * glow * (0.86 + 0.14 * math.sin(f * 0.7) * math.sin(f * 0.23))
        ld.keyframe_insert("energy", frame=f)
    return r, b, ld


def night_room(morning=False, door_open=False):
    """A small bare room at night: lime-washed walls, a bolted door, a shuttered window, three floor beds with quilts."""
    SC.render.film_transparent = False
    ambient((0.10, 0.12, 0.22), 0.18)
    box("FloorC", (6, 5, 0.1), (0, 0.4, -0.05), mat("Cement", (0.30, 0.28, 0.26), 0.9), None, 0)
    wall = mat("Lime", (0.42, 0.50, 0.58), 0.95)
    box("WallB", (3.62, 0.1, 3.2), (-1.19, ROOM_Y, 1.6), wall, None, 0)              # left of the doorway
    box("WallB2", (1.54, 0.1, 3.2), (2.23, ROOM_Y, 1.6), wall, None, 0)              # right of it
    box("WallB3", (0.84, 0.1, 1.2), (1.04, ROOM_Y, 2.6), wall, None, 0)              # above it
    box("OutSky", (6, 0.1, 4), (1.0, ROOM_Y + 3.0, 1.6), mat("NightSky", (0.10, 0.16, 0.32), 0.5, emit=0.9), None, 0)
    box("Yard", (6, 3.0, 0.1), (1.0, ROOM_Y + 1.5, -0.06), mat("Yard", (0.16, 0.15, 0.14), 0.9), None, 0)
    box("WallL", (0.1, 4, 3.2), (-1.75, -0.4, 1.6), wall, None, 0)
    box("WallR", (0.1, 4, 3.2), (1.75, -0.4, 1.6), wall, None, 0)
    box("Band", (3.62, 0.12, 0.5), (-1.19, ROOM_Y - 0.01, 0.25), mat("LimeLow", (0.20, 0.26, 0.34), 0.9), None, 0)
    wd = mat("DoorWood", (0.20, 0.09, 0.04), 0.6)
    piv = empty("DoorPiv", None, (0.62, ROOM_Y - 0.06, 0))
    box("Door", (0.84, 0.06, 1.98), (0.42, 0, 0.99), wd, piv, 0.01)
    for z in (0.5, 1.0, 1.5):
        box("DoorRib", (0.80, 0.075, 0.05), (0.42, 0, z), mat("DoorRibM", (0.14, 0.06, 0.03), 0.6), piv, 0.005)
    tube("Bolt", [(0.10, -0.05, 1.05), (0.26, -0.05, 1.05)], 0.012, mat("Iron", (0.03, 0.03, 0.03), 0.4, 0.8), piv)
    if door_open:
        piv.rotation_euler.z = -1.75
    # the window: two wooden shutters, shut; a thin crack of light between them
    for s in (-1, 1):
        box("Shutter", (0.34, 0.05, 0.80), (-0.95 + s * 0.175, ROOM_Y - 0.07, 1.60), wd, None, 0.01)
    crack = box("Crack", (0.012, 0.02, 0.76), (-0.95, ROOM_Y - 0.09, 1.60), mat("CrackM", (0.55, 0.70, 1.0), 0.5, emit=3.0 if not morning else 14.0), None, 0)
    # three floor beds, quilts heaped over sleepers (shapes only)
    quilt = [mat("Quilt0", (0.50, 0.06, 0.08), 0.85, fabric=0.6), mat("Quilt1", (0.10, 0.20, 0.42), 0.85, fabric=0.6),
             mat("Quilt2", (0.45, 0.30, 0.05), 0.85, fabric=0.6)]
    beds = []
    for k, x in enumerate((-1.05, -0.10, 0.85)):
        y = 0.62 if k != 1 else 0.82
        box("Mattress", (0.82, 1.75, 0.10), (x, y, 0.05), mat("Mat", (0.78, 0.74, 0.66), 0.9, fabric=0.5), None, 0.04)
        box("Pillow", (0.50, 0.26, 0.10), (x, y + 0.70, 0.15), mat("Pillow", (0.86, 0.84, 0.80), 0.9, fabric=0.5), None, 0.05)
        q = box("Quilt", (0.78, 1.32, 0.20), (x, y - 0.12, 0.17), quilt[k], None, 0.09)
        beds.append(q)
    light("Moon", (-0.95, ROOM_Y - 0.4, 2.6), (0, 0.2, 0.3), 30 if not morning else 110, 1.0, (0.55, 0.70, 1.0))
    light("Fill", (0.6, -2.6, 2.2), (0, 0.5, 0.6), 18, 1.6, (0.55, 0.62, 0.85))
    return piv, crack, beds


def gas_mat(name="Gas", dens=0.25, col=(0.60, 0.62, 0.66)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n_)
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*col, 1)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 6
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "MULTIPLY"
    mth.inputs[1].default_value = dens
    nt.links.new(nz.outputs["Fac"], mth.inputs[0])
    nt.links.new(mth.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    m["dens"] = dens
    return m


def gas_fade(m, keys):
    """keys = [(frame, multiplier)] on the gas density."""
    node = next(n_ for n_ in m.node_tree.nodes if n_.type == "MATH")
    for f, v in keys:
        node.inputs[1].default_value = m["dens"] * v
        node.inputs[1].keyframe_insert("default_value", frame=max(1, int(f)))


def co_letters(base, f0, n=5, rise=1.1, seed=3):
    """Little 'CO' tags drifting up from the coals."""
    font = bpy.data.fonts.load(str(pathlib.Path(__file__).resolve().parents[3] / "assets" / "fonts" / "ArchivoBlack-Regular.ttf"))
    m = mat("COTag", (0.82, 0.86, 0.92), 0.5, emit=1.4)
    random.seed(seed)
    out = []
    for k in range(n):
        x, y = base[0] + random.uniform(-0.22, 0.22), base[1] + random.uniform(-0.1, 0.1)
        o = digit("CO", x, y, base[2], 0.075, m, font)
        fk = f0 + k * 7
        pop_in(o, fk, 8)
        move(o, [(fk, (x, y, base[2])), (N + 2, (x + random.uniform(-0.15, 0.15), y, base[2] + rise * (1 - k * 0.08)))])
        out.append(o)
    return out


def st_co_case(cam, tgt):
    piv, crack, beds = night_room()
    ang, coal, glow = angithi((0.10, -0.62, 0))
    five, morn = said("पाँच"), said("सुबह")
    for f, s in ((1, 1.0), (morn - 6, 1.0), (morn + 10, 0.08)):      # by morning the coals are cold
        coal.inputs["Emission Strength"].default_value = 1.6 * s
        coal.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    cm = crack.active_material.node_tree.nodes["Principled BSDF"]
    for f, e in ((1, 3.0), (morn - 4, 3.0), (morn + 12, 26.0)):      # day light at the crack
        cm.inputs["Emission Strength"].default_value = e
        cm.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    for k, q in enumerate(beds):                                     # slow breathing under the quilts, until morning
        for f in range(1, N + 3, 8):
            q.scale.z = 1.0 + (0.035 * math.sin(f * 0.11 + k) if f < morn else 0.0)
            q.keyframe_insert("scale", frame=f)
    cuts(cam, tgt, [(1, view((0.10, -0.62, 0.36), 0.52, 6, 0.30, 0.0), view((0.10, -0.62, 0.34), 0.42, 3, 0.30, 0.0), 2.8),
                    (five - 3, view((-0.05, 0.6, 0.65), 2.3, 4, 0.35), view((0.0, 0.6, 0.65), 2.1, 2, 0.35), 8),
                    (said("बंद") - 2, view((0.95, 1.3, 1.05), 1.5, -6, 0.1), view((0.95, 1.3, 1.05), 1.35, -4, 0.1), 5.6),
                    (morn - 2, view((-0.05, 0.6, 0.55), 2.2, 2, 0.4), view((-0.05, 0.6, 0.55), 2.15, 1, 0.4), 8)])


def st_co_gas(cam, tgt):
    night_room()
    angithi((0.10, -0.62, 0))
    sm = box("Smoke", (0.40, 0.40, 1.4), (0.10, -0.62, 1.05), gas_mat("Smoke", 1.6, (0.55, 0.56, 0.58)), None, 0)
    co = said("कार्बन")
    clear = said("रंग")
    gas_fade(sm.active_material, [(1, 0.25), (co - 20, 1.0), (clear - 4, 1.0), (clear + 14, 0.0)])
    co_letters((0.10, -0.65, 0.50), co - 4, 6, 1.0)
    cuts(cam, tgt, [(1, view((0.10, -0.62, 0.42), 0.55, -8, 0.25, 0.0), view((0.10, -0.62, 0.52), 0.62, -4, 0.2, 0.0), 2.8),
                    (co - 6, view((0.10, -0.62, 0.85), 1.2, 3, 0.1), view((0.10, -0.62, 0.95), 1.25, 0, 0.1), 5.6)])


def st_co_sleep(cam, tgt):
    _, _, beds = night_room()
    angithi((0.10, -0.62, 0))
    haze = box("Haze", (3.4, 2.8, 1.0), (0, 0.1, 0.5), gas_mat("Haze", 0.09, (0.58, 0.60, 0.64)), None, 0)
    for f, h in ((1, 0.25), (N + 2, 1.0)):                           # faint: CO has no colour; never hide the sleepers
        haze.scale.z, haze.location.z = h, h / 2
        haze.keyframe_insert("scale", frame=f)
        haze.keyframe_insert("location", frame=f)
    for k, q in enumerate(beds):
        for f in range(1, N + 3, 8):
            q.scale.z = 1.0 + 0.035 * math.sin(f * 0.11 + k)
            q.keyframe_insert("scale", frame=f)
    sy = said("लक्षण")
    cuts(cam, tgt, [(1, view((0.0, 0.5, 0.75), 2.4, 10, 0.4), view((0.0, 0.5, 0.75), 2.2, 6, 0.4), 8),
                    (said("सोते") - 3, view((0.0, 0.05, 0.40), 1.35, -14, 0.18), view((0.02, 0.0, 0.38), 1.2, -10, 0.18), 5),
                    (sy - 3, view((-0.05, 0.30, 0.45), 2.3, 4, 0.55), view((-0.05, 0.30, 0.45), 2.1, 2, 0.55), 8)])


def st_co_signs(cam, tgt):
    night_room()
    angithi((-0.55, -0.20, 0))
    box("Haze", (3.4, 2.8, 1.6), (0, 0.1, 0.8), gas_mat("Haze", 0.16, (0.58, 0.60, 0.64)), None, 0)
    a = toon("beta", T.BETA, (0.15, 0.10, 0), -0.10)
    breathe(a, N)
    blink(a, N, first=10)
    mood(a, [(1, "worry")])
    ear, pt, pal = at_ear(a, "R")
    arm(a, "R", [(1, ear), (N + 2, ear)], point=[(1, pt)], palm=[(1, pal)])
    grip(a, "R", [(1, "relax")])
    nod(a, [(1, 6, -4, 4), (said("चक्कर"), -6, 6, 10), (said("उल्टी"), 8, -6, 2), (N, 6, -4, 8)])
    for k, (tex, w) in enumerate((("ache", "सिर"), ("dizzy", "चक्कर"), ("sick", "उल्टी"))):
        bd = board("Sign" + tex, tex, 0.24, 0.24, (-0.17 + 0.32 * k, -0.25, 1.74), parent=None, emit=0.5)
        pop_in(bd, said(w) - 2, 8)
    fa = face_at(a, 4)
    cuts(cam, tgt, [(1, view((0.15, -0.1, 1.40), 1.45, 2, 0.05), view((0.15, -0.1, 1.40), 1.35, 0, 0.05), 5.6)])


def st_co_rule(cam, tgt):
    out = said("सोने")
    if True:
        night_room(door_open=False)
        a1, _, _ = angithi((0.10, -0.62, 0))
        no = board("No", "nox", 0.30, 0.30, (0.10, -0.80, 0.80), emit=0.6)
        pop_in(no, said("कभी") - 3, 8)
        gone_at(no, out - 2)
        gone_at(a1, out - 2)
    # outside: the brazier on the step beyond the open door, the room behind it safe
    step = empty("Step", None, (1.04, ROOM_Y + 0.9, 0))
    box("Verandah", (2.4, 1.6, 0.1), (1.04, ROOM_Y + 0.95, -0.02), mat("Cement", (0.30, 0.28, 0.26), 0.9), None, 0)
    a2, _, _ = angithi((1.04, ROOM_Y + 0.85, 0.03), 0.8, "AngOut")
    yes = board("Yes", "yes", 0.36, 0.36, (1.04, ROOM_Y + 0.62, 0.95), emit=0.6)
    pop_in(yes, said("बाहर") - 3, 8)
    for o in (a2, yes):
        for g, h in ((1, True), (out - 3, True), (out - 2, False)):
            for q in [o] + list(o.children_recursive):
                q.hide_render = h
                q.keyframe_insert("hide_render", frame=g)
    piv = bpy.data.objects["DoorPiv"]
    move(piv, [(1, (0, 0, 0)), (out - 3, (0, 0, 0)), (out - 2, (0, 0, -1.75))], "rotation_euler")
    light("Night", (1.04, ROOM_Y + 2.6, 2.0), (1.04, ROOM_Y + 0.8, 0.2), 60, 1.0, (0.55, 0.68, 1.0))
    cuts(cam, tgt, [(1, view((0.10, -0.62, 0.55), 1.05, 4, 0.2), view((0.10, -0.62, 0.55), 0.95, 2, 0.2), 4),
                    (out - 2, view((1.04, ROOM_Y + 0.6, 0.75), 1.7, 0, 0.12), view((1.04, ROOM_Y + 0.6, 0.72), 1.55, 0, 0.12), 8)])


def st_co_help(cam, tgt):
    piv, crack, _ = night_room(morning=True)
    move(piv, [(1, (0, 0, 0)), (10, (0, 0, -0.2)), (22, (0, 0, -1.75))], "rotation_euler")
    light("Air", (1.04, ROOM_Y + 2.2, 1.6), (0.6, 0.6, 1.0), 170, 1.4, (0.70, 0.82, 1.0))
    light("Face", (0.2, -2.2, 1.8), (0.95, 0.95, 1.3), 40, 0.8, (0.95, 0.90, 0.85))
    a = toon("beta", T.BETA, (0.62, -0.55, 0), 0.15)
    breathe(a, N, amp=0.010, period=50)
    blink(a, N, first=20)
    mood(a, [(1, "worry"), (said("फ़ोन") + 6, "firm"), (said("घरवालों") - 4, "calm")])
    ph = said("एक", 1)
    hold_phone(a, "L", "call112")
    ear, pt, pal = at_ear(a, "L")
    show = (0.10, -0.32, 1.05)
    arm(a, "L", [(1, (0.26, -0.06, 0.62)), (ph - 12, (0.26, -0.10, 0.70)), (ph, show), (said("फ़ोन") + 4, show), (said("फ़ोन") + 16, ear), (N + 2, ear)],
        point=[(1, (0, 0, -1)), (ph, (0, 0.2, 1)), (said("फ़ोन") + 16, pt)], palm=[(1, (-1, 0, 0)), (ph, (0, -1, 0)), (said("फ़ोन") + 16, pal)])
    nod(a, [(1, 2, 0, 4), (ph, -6, 0, -2), (said("घरवालों"), 2, 3, -6), (N, 0, 2, -4)])
    gaze(a, [(1, 0.4, 0), (ph, 0.0, -0.4), (said("घरवालों"), 0, 0.05)])
    fa = face_at(a, ph + 4)
    cuts(cam, tgt, [(1, view((0.7, -0.3, 1.0), 2.2, -6, 0.2), view((0.75, -0.3, 1.0), 2.0, -3, 0.2), 8),
                    (ph - 3, view(fa, 0.78, -4), view(fa, 0.70, -2), 4),
                    (said("घरवालों") - 3, view((0.62, -0.55, 1.30), 1.4, 2, 0.08), view((0.62, -0.55, 1.30), 1.30, 0, 0.08), 5.6)])


# ------------------------------------------------------------------ best before vs use by (24 Dec 2026, make_story_bb.py)
# A home kitchen counter; the packs carry the English words printed on real Indian packs, the signs carry no words, so
# one render serves the English and the Hindi video. Facts: UK Food Standards Agency (GOV.UK). No brand, no logo.
KIT_Y = 0.65                                                         # the back wall
TOP = 0.90                                                           # the counter top


def cue(en, hi, nth=1, default=0.5):
    """The frame of this shot's English or Hindi cue word, whichever the voice holds."""
    d = pathlib.Path(args.spec).parent
    ws = json.loads((d / "words.json").read_text(encoding="utf-8"))
    a, b = json.loads((d / "scenes.json").read_text(encoding="utf-8"))[args.shot]
    for w in (en, hi):
        hit = [x for x in ws if a - 0.01 <= x["start"] < b and x["text"].strip("।,.?!").lower().startswith(w.lower())]
        if len(hit) >= nth:
            return max(1, int((hit[nth - 1]["start"] - a) * FPS) + 1)
    return int(N * default)


def kitchen_set(fridge=True):
    SC.render.film_transparent = False
    ambient((0.85, 0.82, 0.78), 0.12)
    box("FloorK", (6, 5, 0.1), (0, -0.6, -0.05), mat("KitFloor", (0.55, 0.50, 0.44), 0.6), None, 0)
    box("WallK", (6, 0.1, 3.2), (0, KIT_Y + 0.05, 1.6), mat("KitWall", (0.62, 0.50, 0.36), 0.85), None, 0)
    for k in range(6):                                               # tiled splash-back between counter and shelf
        picture("Tile%d" % k, "tiles", 0.62, 0.62, (-1.55 + 0.62 * k, KIT_Y - 0.001, TOP + 0.31))
    box("Top", (2.7, 0.66, 0.05), (-0.1, KIT_Y - 0.33, TOP - 0.025), mat("Granite", (0.06, 0.06, 0.07), 0.25), None, 0.01)
    box("Cab", (2.66, 0.60, TOP - 0.05), (-0.1, KIT_Y - 0.33, (TOP - 0.05) / 2), mat("CabTeal", (0.10, 0.30, 0.33), 0.55), None, 0.01)
    for k in range(5):
        box("Seam%d" % k, (0.006, 0.005, TOP - 0.12), (-1.33 + 0.53 * k + 0.265, KIT_Y - 0.632, (TOP - 0.05) / 2),
            mat("Seam", (0.04, 0.12, 0.13), 0.6), None, 0)
        box("Knob%d" % k, (0.10, 0.02, 0.018), (-1.33 + 0.53 * k + 0.16, KIT_Y - 0.64, TOP - 0.14), mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0), None, 0.006)
    box("Shelf", (1.1, 0.26, 0.03), (-0.75, KIT_Y - 0.13, 1.78), mat("ShelfWood", (0.40, 0.22, 0.10), 0.5), None, 0.006)
    for k, c in enumerate(((0.80, 0.55, 0.15), (0.55, 0.12, 0.05), (0.85, 0.80, 0.70), (0.20, 0.45, 0.15))):
        tube("Jar%d" % k, [(-1.15 + 0.26 * k, KIT_Y - 0.13, 1.80), (-1.15 + 0.26 * k, KIT_Y - 0.13, 1.98)], 0.06,
             mat("JarFill%d" % k, c, 0.35, coat=0.8), None)
    board("Cal", "cal_today", 0.17, 0.20, (0.02, KIT_Y - 0.02, TOP + 0.42), rim=(0.95, 0.94, 0.90), emit=0.08, thick=0.01)
    fd = None
    if fridge:
        white = mat("FridgeW", (0.86, 0.87, 0.88), 0.28, coat=0.5)
        box("Fridge", (0.72, 0.66, 1.27), (1.66, KIT_Y - 0.36, 0.635), white, None, 0.03)          # the fridge, below
        for x in (-0.34, 0.34):                                      # the freezer: an open shell, so the door shows inside
            box("FzSide", (0.04, 0.66, 0.60), (1.66 + x, KIT_Y - 0.36, 1.55), white, None, 0.01)
        box("FzTop", (0.72, 0.66, 0.04), (1.66, KIT_Y - 0.36, 1.83), white, None, 0.02)
        icy = mat("FreezerIn", (0.62, 0.76, 0.90), 0.5, emit=0.35)
        box("FzBack", (0.64, 0.03, 0.56), (1.66, KIT_Y - 0.05, 1.55), icy, None, 0)
        box("FzFloor", (0.64, 0.60, 0.02), (1.66, KIT_Y - 0.36, 1.28), icy, None, 0)
        box("FzShelf", (0.64, 0.50, 0.012), (1.66, KIT_Y - 0.33, 1.56), mat("FzWire", (0.85, 0.90, 0.95), 0.3, 0.6), None, 0)
        fd = empty("FzPiv", None, (1.30, KIT_Y - 0.70, 1.52))          # the freezer door, hinged on its left edge
        box("FzDoor", (0.70, 0.04, 0.50), (0.36, 0, 0), white, fd, 0.02)
        box("FzHandle", (0.03, 0.03, 0.30), (0.64, -0.04, 0), mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0), fd, 0.01)
        box("FdDoor", (0.70, 0.04, 1.20), (1.66, KIT_Y - 0.71, 0.66), white, None, 0.02)
        box("FdHandle", (0.03, 0.03, 0.40), (1.96, KIT_Y - 0.75, 1.0), mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0), None, 0.01)
    light("Key", (-1.4, -2.2, 2.6), (0, 0.3, TOP), 70, 1.6, (1.0, 0.92, 0.80))
    light("Fill", (1.6, -2.0, 1.8), (0, 0.3, TOP), 22, 1.4, (0.80, 0.88, 1.0))
    light("Under", (0, 0.40, 1.70), (0, 0.40, TOP), 14, 1.2, (1.0, 0.90, 0.75))        # the light under the shelf
    return fd


def bisc_pack(loc, name="Bisc"):
    r = empty(name, None, loc)
    box(name + "B", (0.22, 0.06, 0.15), (0, 0, 0.075), mat("BiscWrap", (0.80, 0.42, 0.12), 0.45, coat=0.6), r, 0.008)
    picture(name + "Art", "pk_bisc", 0.21, 0.137, (0, -0.0312, 0.075), parent=r)
    picture(name + "Lbl", "lbl_bb", 0.10, 0.043, (0.045, -0.0318, 0.030), parent=r, emit=0.05)
    return r


def paneer_pack(loc, name="Pan"):
    r = empty(name, None, loc)
    box(name + "B", (0.17, 0.05, 0.13), (0, 0, 0.065), mat("PanWrap", (0.92, 0.94, 0.97), 0.35, coat=0.6), r, 0.008)
    picture(name + "Art", "pk_paneer", 0.16, 0.12, (0, -0.0262, 0.068), parent=r)
    picture(name + "Lbl", "lbl_ub", 0.10, 0.043, (0.025, -0.0268, 0.026), parent=r, emit=0.05)
    return r


def biscuit(loc, parent=None, name="Bis"):
    r = empty(name, parent, loc)
    tube(name + "D", [(0, -0.004, 0), (0, 0.004, 0)], 0.036, mat("BiscDough", (0.78, 0.52, 0.24), 0.75), r, res=24)
    for k, (x, z) in enumerate(((-0.012, 0.012), (0.012, 0.012), (-0.012, -0.012), (0.012, -0.012))):
        ball(name + "H%d" % k, (0.004, 0.002, 0.004), (x, -0.005, z), mat("BiscHole", (0.55, 0.32, 0.12), 0.8), r, seg=8)
    return r


def germs(base, f0, f1, n=40, spread=(0.07, 0.05), seed=5):
    """Green dots that keep multiplying on a surface facing -y, from f0 to f1 (a picture of growth, not a count)."""
    random.seed(seed)
    m = mat("Germ", (0.10, 0.55, 0.12), 0.4, emit=0.3)
    for k in range(n):
        f = int(f0 + (f1 - f0) * math.log2(1 + k) / math.log2(n))   # doubling: each wave twice the last
        g = ball("Germ%d" % k, 0.007 + 0.004 * random.random(), (base[0] + random.uniform(-spread[0], spread[0]), base[1],
                 base[2] + random.uniform(-spread[1], spread[1])), m, None, seg=10)
        pop_in(g, max(2, f), 6)


def st_bb_hook(cam, tgt):
    kitchen_set()
    b, p = bisc_pack((-0.13, 0.28, TOP)), paneer_pack((0.11, 0.26, TOP))
    ok, bad = cue("fine", "खा"), cue("ill", "बीमार")
    yes = board("Yes", "yes", 0.09, 0.09, (-0.13, 0.22, TOP + 0.23), emit=0.6)
    no = board("No", "nox", 0.09, 0.09, (0.11, 0.20, TOP + 0.21), emit=0.6)
    pop_in(yes, ok, 8)
    pop_in(no, bad, 8)
    cuts(cam, tgt, [(1, view((-0.01, 0.30, TOP + 0.26), 0.85, 4, 0.18), view((-0.01, 0.30, TOP + 0.24), 0.72, 2, 0.18), 4)])


def st_bb_best(cam, tgt):
    kitchen_set()
    bisc_pack((-0.10, 0.28, TOP))
    q, safe = cue("quality", "क्वालिटी"), cue("safe", "सुरक्षित")
    bi = biscuit((-0.10, 0.27, TOP + 0.10))
    move(bi, [(1, (-0.10, 0.27, TOP + 0.08)), (q - 2, (-0.10, 0.27, TOP + 0.08)), (q + 14, (0.08, 0.16, TOP + 0.22))])
    move(bi, [(1, (0, 0, 0)), (q + 14, (0, 0, 0.35)), (N + 2, (0.10, 0, 0.55))], "rotation_euler")
    yes = board("Yes", "yes", 0.10, 0.10, (0.20, 0.14, TOP + 0.33), emit=0.6)
    pop_in(yes, safe, 8)
    cuts(cam, tgt, [(1, view((-0.055, 0.24, TOP + 0.03), 0.12, 0, 0.15), view((-0.055, 0.24, TOP + 0.03), 0.10, 0, 0.15), 4),
                    (q - 3, view((0.02, 0.22, TOP + 0.20), 0.42, 4, 0.15), view((0.04, 0.20, TOP + 0.22), 0.36, 2, 0.15), 4)])


def st_bb_check(cam, tgt):
    kitchen_set()
    r = empty("Bread", None, (-0.05, 0.28, TOP))
    box("Loaf", (0.30, 0.14, 0.12), (0, 0, 0.065), mat("Crust", (0.50, 0.26, 0.08), 0.7), r, 0.05)
    box("LoafTop", (0.29, 0.13, 0.03), (0, 0, 0.12), mat("CrustTop", (0.48, 0.25, 0.08), 0.6), r, 0.03)
    mould, sm = cue("mould", "फफूँद"), cue("smell", "सूँघो")
    random.seed(11)
    for k in range(16):                                              # mould spots spread over the crust
        s = ball("Mould%d" % k, (0.014 + 0.012 * random.random(), 0.006, 0.012 + 0.010 * random.random()),
                 (-0.05 + random.uniform(-0.12, 0.12), 0.28 - 0.071, TOP + 0.04 + random.uniform(0, 0.08)),
                 mat("Mould", (0.32, 0.42, 0.30), 0.9, fabric=0.6), None, seg=12)
        pop_in(s, max(2, mould - 14 + 2 * k), 6)
    se = board("Senses", "senses", 0.36, 0.17, (-0.05, 0.20, TOP + 0.36), emit=0.4)
    pop_in(se, sm - 2, 8)
    cuts(cam, tgt, [(1, view((-0.05, 0.25, TOP + 0.14), 0.62, -4, 0.25), view((-0.05, 0.25, TOP + 0.14), 0.55, -2, 0.25), 4),
                    (sm - 4, view((-0.05, 0.25, TOP + 0.24), 0.80, 3, 0.20), view((-0.05, 0.25, TOP + 0.24), 0.72, 1, 0.20), 4)])


def st_bb_use(cam, tgt):
    kitchen_set()
    paneer_pack((0.05, 0.28, TOP))
    s, ill = cue("safety", "सुरक्षा"), cue("ill", "बीमार")
    germs((0.05, 0.28 - 0.028, TOP + 0.075), s, ill + 10, 42)
    no = board("No", "nox", 0.10, 0.10, (0.05, 0.22, TOP + 0.24), emit=0.6)
    pop_in(no, ill, 8)
    cuts(cam, tgt, [(1, view((0.075, 0.25, TOP + 0.026), 0.12, 0, 0.15), view((0.075, 0.25, TOP + 0.026), 0.10, 0, 0.15), 4),
                    (s - 3, view((0.05, 0.25, TOP + 0.12), 0.34, -4, 0.2), view((0.05, 0.25, TOP + 0.12), 0.30, -2, 0.2), 4)])


def st_bb_freeze(cam, tgt):
    fd = kitchen_set()
    p = paneer_pack((1.12, 0.28, TOP))
    fz, out, day = cue("freeze", "फ्रीज़र"), cue("thaws", "निकालने"), cue("day", "दिन")
    inside = (1.60, KIT_Y - 0.40, 1.29)
    move(fd, [(1, (0, 0, 0)), (max(2, fz - 10), (0, 0, 0)), (fz + 2, (0, 0, -1.9)), (fz + 22, (0, 0, -1.9)), (fz + 32, (0, 0, 0)),
              (out - 10, (0, 0, 0)), (out, (0, 0, -1.9))], "rotation_euler")
    move(p, [(1, (1.12, 0.28, TOP)), (fz + 2, (1.12, 0.28, TOP)), (fz + 18, inside), (out, inside), (out + 14, (1.12, 0.20, TOP))])
    cold = board("Cold", "cold", 0.15, 0.15, (1.18, KIT_Y - 0.10, 1.62), emit=0.6)
    pop_in(cold, fz + 6, 8)
    gone_at(cold, out)
    d1 = board("Day1", "day1", 0.10, 0.10, (1.12, 0.16, TOP + 0.19), emit=0.6)   # under the headline, over the pack
    pop_in(d1, day - 2, 8)
    cuts(cam, tgt, [(1, view((1.32, 0.20, 1.35), 1.70, 22, 0.12), view((1.34, 0.20, 1.35), 1.55, 17, 0.12), 5.6),
                    (out + 16, view((1.12, 0.20, TOP + 0.18), 0.60, 4, 0.2), view((1.12, 0.20, TOP + 0.18), 0.52, 2, 0.2), 4)])


def st_bb_rule(cam, tgt):
    kitchen_set()
    bisc_pack((-0.13, 0.28, TOP))
    paneer_pack((0.11, 0.26, TOP))
    q, s, send = cue("quality", "क्वालिटी"), cue("safety", "सुरक्षा"), cue("send", "भेजो")
    se = board("Senses", "senses", 0.17, 0.08, (-0.13, 0.22, TOP + 0.22), emit=0.4)
    no = board("No", "nox", 0.08, 0.08, (0.11, 0.20, TOP + 0.21), emit=0.6)
    pop_in(se, q - 2, 8)
    pop_in(no, s - 2, 8)
    cuts(cam, tgt, [(1, view((-0.01, 0.30, TOP + 0.22), 0.82, 3, 0.18), view((-0.01, 0.30, TOP + 0.22), 0.74, 0, 0.18), 4),
                    (send - 3, view((0.1, 0.27, TOP + 0.45), 1.6, -4, 0.15), view((0.1, 0.27, TOP + 0.45), 1.45, -2, 0.15), 5.6)])


# ------------------------------------------------------------------ back seat, no belt (25 Dec 2026, make_story_sb.py)
# A cut-away family car seen from its left side (the near wall removed), driving +x on a road that slides past. Crash-test
# dummies, not people: they sit, fly and hit without anyone being shown hurt. Right-hand drive: the driver is on the near
# side (-y) and the back passenger sits right behind him, the case the 2013 study measured. Signs carry numbers only.
SB_FRONT, SB_REAR = 0.30, -0.62                                      # seat x (front row, back row)
SB_NEAR, SB_FAR = -0.36, 0.36                                        # seat y (driver side, passenger side)
SB_SEAT = 0.58                                                       # the seat cushion top


def sb_car(brake=None):
    """The cabin, the road and the light. brake = the frame the car stops (the road stops sliding)."""
    ambient((0.62, 0.74, 0.92), 0.55)
    paint = mat("SbPaint", (0.55, 0.035, 0.03), 0.28, coat=0.8)
    trim = mat("SbTrim", (0.05, 0.05, 0.055), 0.6)
    seatm = mat("SbSeat", (0.10, 0.11, 0.13), 0.85, fabric=0.6)
    glass = mat("SbGlass", (0.75, 0.85, 0.92), 0.05)
    glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.92
    car = empty("Car", None, (0, 0, 0))
    box("Floor", (2.7, 1.5, 0.06), (-0.10, 0, 0.36), trim, car, 0.02)
    box("FarWallLow", (2.7, 0.05, 0.42), (-0.10, 0.76, 0.58), paint, car, 0.02)
    for x, w in ((1.12, 0.10), (-0.17, 0.08), (-1.36, 0.14)):          # A, B and C pillars on the far side
        box("Pillar%.2f" % x, (w, 0.05, 0.78), (x, 0.76, 1.17), paint, car, 0.01)
    box("FarGlassF", (1.20, 0.012, 0.70), (0.47, 0.765, 1.16), glass, car, 0)
    box("FarGlassR", (1.10, 0.012, 0.70), (-0.77, 0.765, 1.16), glass, car, 0)
    box("Roof", (2.55, 0.80, 0.05), (-0.12, 0.38, 1.56), paint, car, 0.02)   # cut away over the near seats: faces stay clear
    box("Bonnet", (0.95, 1.52, 0.30), (1.62, 0, 0.62), paint, car, 0.03)
    box("Boot", (0.60, 1.52, 0.34), (-1.68, 0, 0.64), paint, car, 0.03)
    box("Dash", (0.30, 1.40, 0.22), (1.00, 0, 0.84), trim, car, 0.03)
    box("Windscreen", (0.02, 1.40, 0.80), (1.18, 0, 1.18), glass, car, 0, rot=(0, -0.55, 0))
    for x in (1.45, -1.25):
        for y in (-0.70, 0.70):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.30, depth=0.20, location=(x, y, 0.30), rotation=(math.pi / 2, 0, 0))
            T.link(bpy.context.object, car, mat("SbTyre", (0.02, 0.02, 0.02), 0.8))
    wheel = empty("Wheel", car, (0.84, SB_NEAR, 0.98))
    wheel.rotation_euler = (0, -1.05, 0)
    torus("WheelRim", 0.17, 0.018, (0, 0, 0), (0, 0, 0), trim, wheel)
    seats = {}
    for x in (SB_FRONT,):
        for y in (SB_NEAR, SB_FAR):
            seats[(x, y)] = sb_seat("Seat%.1f%.1f" % (x, y), (x, y), seatm, car)
    box("Bench", (0.52, 1.30, 0.14), (SB_REAR, 0, SB_SEAT - 0.07), seatm, car, 0.04)
    bb = box("BenchBack", (0.12, 1.30, 0.62), (SB_REAR - 0.30, 0, SB_SEAT + 0.30), seatm, car, 0.04, rot=(0, -0.18, 0))
    # the road, the kerb, the verge; the stripes slide -x until the car stops
    box("Road", (60, 7.0, 0.02), (0, 1.2, -0.01), mat("SbRoad", (0.09, 0.09, 0.10), 0.9), None, 0)
    box("Verge", (60, 20, 0.02), (0, 14.5, -0.02), mat("SbGrass", (0.10, 0.28, 0.07), 0.95), None, 0)
    stripes = empty("Stripes", None, (0, 0, 0))
    for k in range(-12, 13):
        box("Str%d" % k, (1.4, 0.12, 0.012), (k * 3.0, 2.2, 0.005), mat("SbWhite", (0.85, 0.85, 0.80), 0.6), stripes, 0)
    trees = empty("Trees", None, (0, 0, 0))
    rng = random.Random(4)
    for k in range(-10, 11):
        x = k * 4.2 + rng.uniform(-0.8, 0.8)
        box("Trunk%d" % k, (0.18, 0.18, 1.6), (x, 6.5, 0.8), mat("SbBark", (0.18, 0.10, 0.05), 0.9), trees, 0.02)
        ball("Crown%d" % k, rng.uniform(0.9, 1.3), (x, 6.5, 2.2), mat("SbLeaf", (0.09, 0.32, 0.07), 0.8), trees)
    stop = brake if brake else N + 400
    for o, speed in ((stripes, 0.46), (trees, 0.46)):                 # ~50 km/h at 30 fps, eased to a stop
        o.location.x = 0
        o.keyframe_insert("location", frame=1)
        o.location.x = -speed * (stop - 1)
        o.keyframe_insert("location", frame=stop)
        o.location.x -= speed * 5
        o.keyframe_insert("location", frame=stop + 9)
        for fc in curves(o.animation_data):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.keyframe_points[-1].interpolation = "LINEAR"
            fc.keyframe_points[1].interpolation = "SINE"
            fc.keyframe_points[1].easing = "EASE_OUT"
    light("Sun", (-2.0, -4.0, 5.0), (0, 0, 0.8), 900, 3.0, (1.0, 0.95, 0.86))
    light("Fill", (1.5, -3.2, 1.4), (-0.2, 0, 0.9), 160, 2.0, (0.80, 0.88, 1.0))
    light("Rim", (-0.4, 2.6, 2.0), (-0.2, 0, 0.9), 120, 1.5)
    return car, seats, bb


def sb_seat(name, xy, m, parent):
    r = empty(name, parent, (xy[0], xy[1], SB_SEAT))
    box(name + "C", (0.50, 0.50, 0.13), (0, 0, -0.06), m, r, 0.04)
    back = empty(name + "Piv", r, (-0.24, 0, 0.0))                   # the backrest hinge, so a hit can bend it
    box(name + "B", (0.12, 0.50, 0.66), (-0.04, 0, 0.36), m, back, 0.04, rot=(0, -0.16, 0))
    box(name + "H", (0.10, 0.28, 0.16), (-0.10, 0, 0.78), m, back, 0.04)
    return back


def dummy(name, xy, arms="lap", belt=False, parent=None):
    """A seated crash-test dummy. Returns its parts; pelvis at the seat, torso pivots at the hip (rotation y > 0 leans forward)."""
    y_ = mat("DumYel", (1.0, 0.48, 0.0), 0.4, coat=0.3)
    k_ = mat("DumBlk", (0.03, 0.03, 0.035), 0.5)
    g_ = mat("DumGrey", (0.55, 0.56, 0.58), 0.5)
    root = empty(name, parent, (xy[0] - 0.02, xy[1], SB_SEAT + 0.02))
    torso = empty(name + "T", root, (0, 0, 0.05))
    torso.rotation_euler.y = -0.14
    tube(name + "Body", [(0, 0, 0.02), (0, 0, 0.50)], 0.135, y_, torso)
    ball(name + "Chest", 0.15, (0, 0, 0.36), y_, torso)
    head = empty(name + "Hd", torso, (0, 0, 0.66))
    ball(name + "Head", 0.115, (0, 0, 0), y_, head)
    for s in (-1, 1):                                                 # the black-and-yellow target marks on the head
        bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.045, fill_type="NGON", location=(0, s * 0.112, 0.0),
                                          rotation=(math.pi / 2, 0, 0))
        T.link(bpy.context.object, head, k_)
    tube(name + "Neck", [(0, 0, 0.50), (0, 0, 0.60)], 0.05, g_, torso)
    for s in (-1, 1):
        sh = empty(name + "Sh%d" % s, torso, (0.02, s * 0.19, 0.44))
        if arms == "wheel":
            pts = [(0, 0, 0), (0.24, 0, -0.10), (0.46, 0, 0.02)]
        elif arms == "phone":
            pts = [(0, 0, 0), (0.10, 0, -0.26), (0.32, -s * 0.10, -0.12)]
        else:
            pts = [(0, 0, 0), (0.06, 0, -0.27), (0.30, 0, -0.34)]
        tube(name + "Arm%d" % s, pts, 0.045, y_, sh)
        ball(name + "Hand%d" % s, 0.05, pts[-1], k_, sh)
        tube(name + "Thigh%d" % s, [(0, s * 0.10, 0.0), (0.42, s * 0.10, 0.02)], 0.07, y_, root)
        tube(name + "Shin%d" % s, [(0.42, s * 0.10, 0.02), (0.46, s * 0.10, -0.40)], 0.055, y_, root)
        box(name + "Foot%d" % s, (0.20, 0.09, 0.06), (0.52, s * 0.10, -0.42), k_, root, 0.02)
    strap = None
    if belt:
        strap = tube(name + "Belt", [(0.17, -0.19 if xy[1] < 0 else 0.19, 0.46), (0.17, 0, 0.22), (0.15, 0.19 if xy[1] < 0 else -0.19, 0.04)],
                     0.022, mat("SbBelt", (0.04, 0.05, 0.08), 0.7), torso)
    return {"root": root, "torso": torso, "head": head, "belt": strap}


def sb_phone(d):
    """A phone in the back passenger's hands, screen up to his face."""
    p = empty(d["root"].name + "Ph", d["torso"], (0.33, 0.0, 0.34))
    box(p.name + "B", (0.15, 0.08, 0.012), (0, 0, 0), mat("PhoneBody", (0.02, 0.02, 0.025), 0.25, coat=0.6), p, 0.004)
    box(p.name + "S", (0.135, 0.068, 0.002), (0, 0, 0.007), mat("SbScreen", (0.25, 0.55, 1.0), 0.2, emit=2.0), p, 0)
    p.rotation_euler.y = -0.5
    return p


def sb_fly(d, f0, f_hit, x_hit=0.34, lean=1.05):
    """An unbelted body keeps going: slides forward from f0, its chest folds over and meets what is ahead at f_hit."""
    r, t = d["root"], d["torso"]
    x0 = r.location.x
    move(r, [(f0, (x0, r.location.y, r.location.z)), (f_hit, (x0 + x_hit, r.location.y, r.location.z + 0.05)),
             (f_hit + 6, (x0 + x_hit - 0.05, r.location.y, r.location.z + 0.03))])
    move(t, [(f0, (0, -0.14, 0)), (f_hit, (0, lean, 0)), (f_hit + 6, (0, lean - 0.15, 0))], "rotation_euler")


def sb_hold(d, f0, lean=0.42):
    """A belted body: the chest dips into the belt and comes back."""
    move(d["torso"], [(f0, (0, -0.14, 0)), (f0 + 7, (0, lean, 0)), (f0 + 18, (0, -0.05, 0))], "rotation_euler")


def sb_cast(belt_back=False):
    car, seats, bb = sb_car(sb_cast.brake)
    drv = dummy("Drv", (SB_FRONT, SB_NEAR), "wheel", True, car)
    co = dummy("Co", (SB_FRONT, SB_FAR), "lap", True, car)
    back = dummy("Bk", (SB_REAR, SB_NEAR), "phone", belt_back, car)
    return car, seats, drv, co, back


sb_cast.brake = None


def st_sb_hook(cam, tgt):
    sb_cast.brake = None
    car, seats, drv, co, bk = sb_cast()
    sb_phone(bk)
    cuts(cam, tgt, [(1, view((-0.15, -0.1, 0.98), 2.2, 38, 0.16), view((-0.12, -0.1, 0.98), 2.0, 34, 0.16), 8),
                    (cue("danger", "खतरा") - 3, view((SB_REAR + 0.10, SB_NEAR, 1.02), 1.25, 30, 0.12),
                     view((SB_REAR + 0.10, SB_NEAR, 1.02), 1.12, 26, 0.12), 4),
                    (cue("kill", "जान") - 3, view((-0.15, SB_NEAR, 1.00), 1.7, 8, 0.12), view((-0.15, SB_NEAR, 1.00), 1.55, 5, 0.12), 5.6)])


def st_sb_newton(cam, tgt):
    stop = cue("stops", "रुकती")
    sb_cast.brake = stop
    car, seats, drv, co, bk = sb_cast()
    sb_phone(bk)
    keep = cue("keeps", "उड़ता")
    sb_hold(drv, stop)
    sb_hold(co, stop)
    sb_fly(bk, stop + 2, N + 30, 0.18, 0.75)                       # slow motion: the hit lands in the next shot
    sp = board("Sp50", "sb_50", 0.16, 0.16, (SB_REAR + 0.05, SB_NEAR - 0.30, 1.36), emit=0.5)
    pop_in(sp, cue("fifty", "पचास") - 2, 8)
    move(sp, [(cue("fifty", "पचास"), (SB_REAR + 0.05, SB_NEAR - 0.30, 1.36)), (N + 2, (SB_REAR + 0.22, SB_NEAR - 0.30, 1.36))])
    cuts(cam, tgt, [(1, view((-0.15, -0.1, 0.98), 2.2, 36, 0.16), view((-0.15, -0.1, 0.98), 2.0, 33, 0.16), 8),
                    (keep - 6, view((SB_REAR + 0.25, SB_NEAR, 1.10), 1.25, 10, 0.1), view((SB_REAR + 0.35, SB_NEAR, 1.10), 1.10, 6, 0.1), 4)])


def st_sb_hit(cam, tgt):
    sb_cast.brake = 2
    car, seats, drv, co, bk = sb_cast()
    sb_phone(bk)
    hit = 14
    bk["root"].location.x += 0.10
    bk["torso"].rotation_euler.y = 0.45
    sb_fly(bk, 1, hit, 0.10, 0.80)
    piv = seats[(SB_FRONT, SB_NEAR)]
    move(piv, [(hit - 1, (0, 0, 0)), (hit + 3, (0, 0.50, 0)), (hit + 16, (0, 0.36, 0))], "rotation_euler")
    move(drv["torso"], [(hit - 1, (0, -0.14, 0)), (hit + 4, (0, 0.62, 0)), (hit + 20, (0, 0.45, 0))], "rotation_euler")
    flash = ball("Hit", 0.10, (SB_FRONT - 0.30, SB_NEAR, 1.10), mat("SbFlash", (1.0, 0.25, 0.1), 0.3, emit=6.0), None)
    for f, s in ((hit - 1, 0.001), (hit, 0.6), (hit + 4, 1.6), (hit + 9, 0.001)):
        flash.scale = (s,) * 3
        flash.keyframe_insert("scale", frame=f)
    x2 = board("X2", "sb_x2", 0.18, 0.18, (0.28, SB_NEAR - 0.40, 1.30), emit=0.5)
    pop_in(x2, cue("double", "दोगुने") - 2, 8)
    cuts(cam, tgt, [(1, view((-0.05, SB_NEAR, 1.02), 1.45, 12, 0.1), view((-0.02, SB_NEAR, 1.02), 1.35, 9, 0.1), 4),
                    (cue("study", "स्टडी") - 3, view((-0.10, -0.1, 1.0), 2.1, 36, 0.16), view((-0.10, -0.1, 1.0), 1.9, 33, 0.16), 8)])


def st_sb_self(cam, tgt):
    stop = cue("belt", "बेल्ट") + 6
    sb_cast.brake = stop
    car, seats, drv, co, bk = sb_cast(belt_back=True)
    pop_in(bk["belt"], max(2, stop - 14), 8)
    sb_hold(drv, stop)
    sb_hold(co, stop)
    sb_hold(bk, stop, 0.50)
    q = board("Q25", "sb_25", 0.18, 0.18, (0.24, SB_NEAR - 0.40, 1.30), emit=0.5)
    pop_in(q, cue("quarter", "पच्चीस") - 2, 8)
    cuts(cam, tgt, [(1, view((SB_REAR + 0.15, SB_NEAR, 1.05), 1.10, -8, 0.1), view((SB_REAR + 0.15, SB_NEAR, 1.05), 1.00, -5, 0.1), 4),
                    (stop - 4, view((-0.15, -0.1, 0.98), 2.1, 36, 0.16), view((-0.15, -0.1, 0.98), 1.95, 33, 0.16), 8)])


def st_sb_law(cam, tgt):
    sb_cast.brake = None
    car, seats, drv, co, bk = sb_cast()
    sb_phone(bk)
    fine = board("Fine", "sb_fine", 0.24, 0.18, (SB_FRONT + 0.02, SB_NEAR - 0.30, 1.46), emit=0.5)
    pop_in(fine, cue("penalty", "जुर्माना") - 2, 9)
    arrow = box("Arrow", (0.03, 0.03, 0.16), (SB_FRONT + 0.02, SB_NEAR - 0.30, 1.28), mat("SbArrow", (0.95, 0.55, 0.05), 0.4, emit=1.5), None, 0.01)
    pop_in(arrow, cue("driver", "ड्राइवर") - 2, 7)
    cuts(cam, tgt, [(1, view((-0.15, -0.1, 0.98), 2.2, 36, 0.16), view((-0.15, -0.1, 0.98), 2.0, 33, 0.16), 8),
                    (cue("penalty", "जुर्माना") - 4, view((SB_FRONT, SB_NEAR, 1.20), 1.15, 8, 0.1), view((SB_FRONT, SB_NEAR, 1.20), 1.05, 5, 0.1), 4)])


def st_sb_joke(cam, tgt):
    sb_cast.brake = None
    car, seats, drv, co, bk = sb_cast()
    sack_at, send = cue("sack", "बोरा"), cue("send", "भेजो")
    ph = sb_phone(bk)
    sack = empty("Sack", car, (SB_REAR - 0.02, SB_NEAR, SB_SEAT + 0.26))
    bag = mat("SbJute", (0.62, 0.46, 0.25), 0.95, fabric=0.8)
    ball("SackBody", 0.24, (0, 0, 0), bag, sack).scale = (0.95, 0.95, 1.25)
    ball("SackTop", 0.10, (0, 0, 0.33), bag, sack)
    picture("SackTag", "sb_sack", 0.20, 0.14, (0.02, -0.235, 0.02), parent=sack)
    sp = empty("SackPh", sack, (0.20, 0, 0.12))
    box("SackPhB", (0.15, 0.08, 0.012), (0, 0, 0), mat("PhoneBody", (0.02, 0.02, 0.025), 0.25, coat=0.6), sp, 0.004).rotation_euler.y = -0.5
    pop_in(sack, sack_at - 2, 9)
    gone_at(bk["root"], sack_at - 1)
    gone_at(sack, send - 3)
    belted = dummy("Bk2", (SB_REAR, SB_NEAR), "lap", True, car)       # back again, buckled, for the last wide shot
    for q in [belted["root"]] + list(belted["root"].children_recursive):
        for g, h in ((1, True), (send - 4, True), (send - 3, False)):
            q.hide_render = h
            q.keyframe_insert("hide_render", frame=g)
    cuts(cam, tgt, [(1, view((SB_REAR + 0.12, SB_NEAR, 1.05), 1.0, -6, 0.1), view((SB_REAR + 0.12, SB_NEAR, 1.05), 0.92, -3, 0.1), 4),
                    (send - 3, view((-0.15, -0.1, 0.98), 2.2, 36, 0.16), view((-0.15, -0.1, 0.98), 2.0, 33, 0.16), 8)])


# ------------------------------------------------------------------ kadhai oil (26 Dec 2026, make_story_oil.py)
# Maa and her son stand behind a stove island and face the camera (a cooking-show layout: faces and the kadhai share the
# frame). Signs carry numbers and pictures only; the Hindi and English cuts render apart so lips follow each language.
ISL_Y, ISL_TOP = -0.80, 0.72
KAD = Vector((-0.16, -0.78, 0.875))                                  # the kadhai's rim centre
OIL_Z = KAD.z - 0.03
FRESH, OLD = (0.30, 0.14, 0.012), (0.045, 0.018, 0.004)


def oil_set(people=True):
    """The kitchen, the island with the gas stove and the kadhai; returns (maa, son, oil material) (people None if not)."""
    import bmesh
    kitchen_set(fridge=False)
    light("KeyF", (-1.3, -2.6, 2.3), (0, -0.6, 1.0), 95, 1.8, (1.0, 0.90, 0.78))
    light("RimF", (0.9, 0.5, 2.1), (0, -0.45, 1.25), 45, 1.0, (0.78, 0.86, 1.0))
    box("Isl", (1.50, 0.55, ISL_TOP - 0.04), (0.05, ISL_Y, (ISL_TOP - 0.04) / 2), mat("IslCab", (0.72, 0.62, 0.48), 0.6), None, 0.01)
    box("IslTop", (1.56, 0.61, 0.04), (0.05, ISL_Y, ISL_TOP - 0.02), mat("Granite", (0.06, 0.06, 0.07), 0.25), None, 0.01)
    box("Stove", (0.62, 0.40, 0.05), (-0.12, ISL_Y, ISL_TOP + 0.025), mat("StoveTop", (0.02, 0.02, 0.025), 0.15, coat=1.0), None, 0.01)
    for k in range(2):
        box("Knob%d" % k, (0.035, 0.02, 0.035), (-0.30 + 0.14 * k, ISL_Y - 0.205, ISL_TOP + 0.025), mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0), None, 0.008)
    torus("Flame", 0.065, 0.009, (KAD.x, KAD.y, ISL_TOP + 0.06), (0, 0, 0), mat("Flame", (0.15, 0.35, 1.0), 0.5, emit=6.0), None)
    for k in range(4):                                               # the pan support
        a_ = k * math.pi / 2 + math.pi / 4
        box("Grate%d" % k, (0.09, 0.012, 0.02), (KAD.x + 0.09 * math.cos(a_), KAD.y + 0.09 * math.sin(a_), ISL_TOP + 0.06),
            mat("GrateM", (0.04, 0.04, 0.04), 0.6, 0.6), None, 0.003, rot=(0, 0, a_))
    me = bpy.data.meshes.new("Kad")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    kd = bpy.data.objects.new("Kad", me)
    bpy.context.scene.collection.objects.link(kd)
    kd.location, kd.scale = KAD, (0.19, 0.19, 0.085)
    sol = kd.modifiers.new("S", "SOLIDIFY")
    sol.thickness = 0.05
    kd.data.materials.append(mat("KadIron", (0.035, 0.032, 0.03), 0.42, 0.85))
    for s in (-1, 1):
        torus("KadH%d" % s, 0.032, 0.008, (KAD.x + s * 0.215, KAD.y, KAD.z + 0.004), (math.pi / 2, 0, 0), mat("KadIron", (0, 0, 0)), None)
    r = 0.19 * math.sqrt(1 - (0.03 / 0.085) ** 2)
    om = bpy.data.meshes.new("Oil")
    om.from_pydata([(0, 0, 0)] + [(r * math.cos(t), r * math.sin(t), 0) for t in (2 * math.pi * k / 48 for k in range(48))], [],
                   [(0, 1 + k, 1 + (k + 1) % 48) for k in range(48)])
    oil = bpy.data.objects.new("Oil", om)
    bpy.context.scene.collection.objects.link(oil)
    oil.location = (KAD.x, KAD.y, OIL_Z)
    m = bpy.data.materials.new("OilM")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*OLD, 1)
    b.inputs["Roughness"].default_value = 0.10
    b.inputs["Coat Weight"].default_value = 0.15
    b.inputs["Specular IOR Level"].default_value = 0.25
    oil.data.materials.append(m)
    plate = tube("Plate", [(0.36, ISL_Y - 0.02, ISL_TOP), (0.36, ISL_Y - 0.02, ISL_TOP + 0.012)], 0.12, mat("Steel", (0, 0, 0)), None, res=32)
    for k, (dx, dy, dz) in enumerate(((-0.04, 0.02, 0.02), (0.04, 0.03, 0.02), (0.0, -0.03, 0.02), (-0.01, 0.0, 0.05), (0.05, -0.02, 0.025))):
        pakoda("PlPk%d" % k, (0.36 + dx, ISL_Y - 0.02 + dy, ISL_TOP + dz))
    if not people:
        return None, None, m
    a = toon("sudha", T.SUDHA, (-0.22, -0.36, 0), 0.22)
    s_ = toon("beta", T.BETA, (0.40, -0.30, 0), -0.38)
    s_["root"].scale = (1.24,) * 3
    for c, sd in ((a, 5), (s_, 9)):
        breathe(c, N, period=64 + sd)
        blink(c, N, seed=sd)
    return a, s_, m


def oil_colour(m, keys):
    """keys = [(frame, rgb)] on the oil's colour."""
    b = m.node_tree.nodes["Principled BSDF"]
    for f, c in keys:
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Base Color"].keyframe_insert("default_value", frame=max(1, int(f)))


def pakoda(name, loc, parent=None, s=1.0):
    """A lumpy gram-flour fritter: five golden blobs with dark crisp edges."""
    r = empty(name, parent, loc)
    rnd = random.Random(sum(map(ord, name)))
    m = mat("Pakoda", (0.36, 0.14, 0.025), 0.55, coat=0.35)
    m2 = mat("PakodaDark", (0.15, 0.05, 0.01), 0.7, coat=0.2)
    for k in range(6):
        ball(name + "%d" % k, (0.021 * s * rnd.uniform(0.8, 1.25), 0.019 * s * rnd.uniform(0.8, 1.25), 0.015 * s),
             (rnd.uniform(-0.016, 0.016) * s, rnd.uniform(-0.016, 0.016) * s, rnd.uniform(0, 0.012) * s), m2 if k == 5 else m, r, seg=14)
    return r


def fry(n=6, seed=2):
    """Pakodas bobbing in the oil and bubbles popping round them."""
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n + rnd.uniform(-0.3, 0.3)
        rr = rnd.uniform(0.04, 0.12)
        x, y = KAD.x + rr * math.cos(t), KAD.y + rr * math.sin(t)
        p = pakoda("FryPk%d" % k, (x, y, OIL_Z - 0.006))
        move(p, [(f, (x + 0.004 * math.sin(f / 7 + k), y + 0.004 * math.cos(f / 9 + k), OIL_Z - 0.008 + 0.004 * math.sin(f / 5 + k)))
                 for f in range(1, N + 3, 5)])
        out.append(p)
    bm_ = mat("Bubble", (0.95, 0.85, 0.55), 0.05, coat=1.0)
    for k in range(int(N / 2.5)):
        t, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.02, 0.16)
        f = rnd.randint(1, max(2, N - 6))
        bb = ball("Bub%d" % k, rnd.uniform(0.004, 0.008), (KAD.x + rr * math.cos(t), KAD.y + rr * math.sin(t), OIL_Z + 0.002), bm_, None, seg=10)
        pop_in(bb, f, 4)
        gone_at(bb, f + rnd.randint(6, 12))
    return out


def smoke(f0, f1, col=(0.55, 0.60, 0.70), dens=0.9, name="OilSmoke"):
    """Smoke rising from the kadhai, fading in from f0 to f1."""
    g = gas_mat(name, dens, col)
    sm = box(name, (0.30, 0.30, 0.42), (KAD.x, KAD.y, KAD.z + 0.24), g, None, 0)
    gas_fade(g, [(1, 0.0), (f0, 0.0), (f1, 1.0), (N + 2, 1.0)])
    move(sm, [(1, (KAD.x, KAD.y, KAD.z + 0.22)), (N + 2, (KAD.x, KAD.y, KAD.z + 0.27))])
    return sm


def jhara(a, stir_to, f_end=None, side="R"):
    """Maa stirs with a slotted ladle; the hand circles over the kadhai."""
    j = empty("Jhara", None, (0, 0, 0))
    steel = mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0)
    tube("JhH", [(0, 0, 0), (0.24, 0, 0)], 0.006, steel, j, res=8)
    tube("JhS", [(0.24, 0, -0.003), (0.24, 0, 0.003)], 0.045, steel, j, res=24)
    P0 = Vector((KAD.x - 0.05, KAD.y + 0.17, KAD.z + 0.10))
    d = Vector((0.10, -0.40, -0.42))
    keys, place = [], []
    for f in range(1, (f_end or N) + 3, 6):
        P = P0 + Vector((0.025 * math.sin(f / 6), 0.02 * math.cos(f / 6), 0)) if f < stir_to else P0 + Vector((0, 0.03, 0.05))
        keys.append((f, at(a, P, (0.25, -0.85, -0.30), (0.95, 0.1, -0.2), "hold")))
    hands(a, side, keys)
    held(j, [(1, a, side, (1, face(P0, d, (0.95, 0.1, -0.2))))])
    return j


def molecule(name, base, s=1.0, seed=1):
    """A fat molecule: a three-carbon spine with three zigzag chains; returns the far half of each chain (it breaks off)."""
    rnd = random.Random(seed)
    root = empty(name, None, base)
    cm, om, hm = mat("MolC", (0.95, 0.62, 0.08), 0.3, coat=0.7), mat("MolO", (0.85, 0.10, 0.08), 0.3, coat=0.6), mat("MolSpine", (0.92, 0.88, 0.80), 0.4)
    halves = []
    for k in range(3):
        z = (k - 1) * 0.09 * s
        ball(name + "G%d" % k, 0.022 * s, (0, 0, z), hm, root, seg=16)
        ball(name + "O%d" % k, 0.017 * s, (0.04 * s, 0, z), om, root, seg=16)
        near = empty(name + "N%d" % k, root, (0.07 * s, 0, z))
        far = empty(name + "F%d" % k, root, (0.07 * s + 6 * 0.036 * s, 0, z))
        for i in range(12):
            par = near if i < 6 else far
            x = 0.036 * s * i - (0 if i < 6 else 6 * 0.036 * s)
            ball(name + "C%d_%d" % (k, i), 0.016 * s, (x, 0, 0.012 * s * (1 if i % 2 else -1)), cm, par, seg=12)
        halves.append(far)
        move(root, [(f, (base[0] + 0.006 * math.sin(f / 3 + seed), base[1], base[2] + 0.006 * math.cos(f / 4 + seed))) for f in range(1, N + 3, 4)])
    root.rotation_euler = (0, rnd.uniform(-0.3, 0.3), rnd.uniform(-0.25, 0.25))
    return root, halves


def st_oil_hook(cam, tgt):
    a, b, m = oil_set()
    fry()
    smoke(1, 2, col=(0.62, 0.64, 0.70), dens=0.35, name="HookSmoke")
    three, so = cue("three", "तीन"), cue("So", "हाँ")
    tag = board("Days", "oil_3d", 0.14, 0.10, (KAD.x + 0.30, KAD.y - 0.06, KAD.z + 0.16), emit=0.4)
    pop_in(tag, three, 8)
    jhara(a, N)
    mood(a, [(1, "calm"), (so, "proud")])
    mood(b, [(1, "worry"), (so + 10, "shock")])
    gaze(a, [(1, 0.1, -0.7), (6, 0.6, -0.1), (so, 0.6, 0.0), (so + 20, 0.1, -0.1)])
    nod(a, [(1, 22, 0, 6), (8, 8, 0, -18), (so, 4, 6, -22), (so + 16, 0, -4, -8), (N, 2, -4, -12)])
    gaze(b, [(1, -0.6, -0.5), (so, -0.7, -0.1)])
    nod(b, [(1, 14, 0, 22), (so, 6, 0, 26), (N, 4, -4, 20)])
    rest_l = ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")
    rest_r = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")
    pt = at(b, (0.16, -0.62, 1.02), (-0.85, -0.45, -0.25), (0, 0.2, -1), "one")
    hands(b, "R", [(1, rest_r), (4, pt), (so - 2, pt), (so + 12, rest_r)])
    hands(b, "L", [(1, rest_l)])
    hands(a, "L", [(1, rest_l), (so + 4, ((0.22, -0.30, 0.86), (-0.3, -0.8, 0.5), (-0.3, 0.2, -1), "open")), (N - 6, rest_l)])
    fb, fa = face_at(b, 12), face_at(a, so + 6)
    cuts(cam, tgt, [(1, view((KAD.x, KAD.y, KAD.z + 0.05), 0.34, -6, 0.9), view((KAD.x, KAD.y, KAD.z + 0.04), 0.28, -3, 0.9), 2.8),
                    (int(0.17 * FPS), view(fb, 0.62, 22, low=0.16), view(fb, 0.55, 18, low=0.16), 4),
                    (three - 4, view((KAD.x + 0.12, KAD.y, KAD.z + 0.10), 0.46, 6, 0.6), view((KAD.x + 0.12, KAD.y, KAD.z + 0.10), 0.40, 3, 0.6), 2.8),
                    (so - 2, view(fa, 0.70, -14, low=0.16), view(face_at(a, N), 0.62, -10, low=0.16), 4)])


def st_oil_inside(cam, tgt):
    SC.render.film_transparent = False
    ambient((0.30, 0.12, 0.02), 0.6)
    box("OilBack", (6, 0.05, 6), (0, 1.2, 0.4), mat("OilGlow", (0.55, 0.22, 0.02), 0.5, emit=0.55), None, 0)
    light("MolKey", (-1.2, -1.8, 1.6), (0, 0, 0.4), 120, 1.5, (1.0, 0.85, 0.6))
    light("MolRim", (1.0, 0.8, 1.4), (0, 0, 0.4), 60, 1.0, (1.0, 0.6, 0.3))
    brk, ald = cue("break", "टूटते"), cue("aldehydes", "ऐल्डिहाइड")
    mols = [molecule("M%d" % k, loc, 1.0, k + 1) for k, loc in enumerate(((-0.28, 0.10, 0.62), (0.02, -0.02, 0.38), (-0.22, 0.12, 0.16)))]
    om = mat("PolarRed", (0.85, 0.10, 0.08), 0.3, coat=0.6, emit=0.4)
    rnd = random.Random(4)
    frags = []
    for k, (root, halves) in enumerate(mols):
        for i, h in enumerate(halves):
            f = brk + 3 * (3 * k + i)
            x0 = h.location.copy()
            dx = Vector((rnd.uniform(0.10, 0.22), rnd.uniform(-0.12, 0.05), rnd.uniform(-0.08, 0.10)))
            move(h, [(1, x0), (f, x0), (f + 14, x0 + dx), (N + 2, x0 + dx * 1.25)])
            o = ball(h.name + "Ox", 0.017, (-0.02, 0, 0), om, h, seg=12)          # the broken end now carries oxygen: polar
            pop_in(o, f + 2, 6)
            frags.append(h)
            spark = ball(h.name + "Sp", 0.03, x0 + Vector((-0.02, 0, 0)), mat("Snap", (1.0, 0.9, 0.5), 0.3, emit=12), root, seg=10)
            pop_in(spark, f, 3)
            gone_at(spark, f + 5)
    pk = pakoda("BigPk", (0.48, -0.05, 0.95), s=5.0)
    pop_in(pk, max(2, ald - 20), 10)
    am = mat("Ald", (1.0, 0.45, 0.10), 0.3, coat=0.5, emit=0.8)
    for k in range(9):                                               # small aldehyde bits drift up into the fried food
        st = Vector((rnd.uniform(-0.1, 0.35), rnd.uniform(-0.08, 0.05), rnd.uniform(0.15, 0.55)))
        al = empty("Ald%d" % k, None, st)
        ball("AldC%d" % k, 0.014, (0, 0, 0), am, al, seg=10)
        ball("AldO%d" % k, 0.013, (0.022, 0, 0.01), om, al, seg=10)
        f = ald + 3 * k
        pop_in(al, f, 5)
        move(al, [(1, st), (f, st), (f + 22, Vector((0.46, -0.06, 0.92)) + Vector((rnd.uniform(-0.05, 0.05), 0, rnd.uniform(-0.05, 0.05))))])
        gone_at(al, f + 23)
    cuts(cam, tgt, [(1, view((-0.05, 0.05, 0.50), 0.90, -8, 0.05), view((0.0, 0.05, 0.48), 0.78, -4, 0.05), 2.8),
                    (ald - 8, view((0.22, 0.0, 0.70), 0.95, 6, 0.05), view((0.28, 0.0, 0.75), 0.82, 8, 0.05), 2.8)])


def st_oil_meter(cam, tgt):
    a, b, m = oil_set()
    fry(4, seed=5)
    tf, past, top, no = cue("twenty", "पच्चीस"), cue("pass", "ऊपर"), cue("top", "नया"), cue("allowed", "मना")
    g = board("Gauge", "oil_gauge", 0.40, 0.26, (KAD.x + 0.40, KAD.y - 0.10, KAD.z + 0.20), emit=0.35)
    piv = empty("GPiv", g, (0, -0.03, -0.26 * 0.25))
    box("Needle", (0.13, 0.006, 0.012), (0.065, 0, 0), mat("NeedleM", (0.08, 0.08, 0.10), 0.4), piv, 0.003)
    ball("NeedleHub", 0.014, (0, 0, 0), mat("NeedleM", (0, 0, 0)), piv, seg=12)
    ang = lambda frac: (0, -(1 - frac) * math.pi, 0)
    move(piv, [(1, ang(0.05)), (max(2, tf - 30), ang(0.10)), (tf, ang(0.25)), (past, ang(0.30)), (past + 12, ang(0.42))], "rotation_euler")
    x1 = board("NoG", "nox", 0.08, 0.08, (KAD.x + 0.55, KAD.y - 0.14, KAD.z + 0.32), emit=0.6)
    pop_in(x1, past + 10, 8)
    gone_at(x1, top - 2)
    bot = empty("Bottle", None, (0, 0, 0))
    tube("BotB", [(0, 0, 0), (0, 0, 0.20)], 0.040, mat("BottleP", (0.95, 0.80, 0.25), 0.15, coat=1.0), bot, res=24)
    tube("BotC", [(0, 0, 0.20), (0, 0, 0.24)], 0.016, mat("CapR", (0.80, 0.12, 0.08), 0.4), bot, res=16)
    picture("BotL", "oil_fresh", 0.06, 0.07, (0, -0.041, 0.10), parent=bot, emit=0.1)
    rest_l = ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")
    rest_r = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")
    B0 = Vector((-0.50, ISL_Y + 0.05, ISL_TOP))
    up = Vector((-0.14, -0.62, 1.02))
    hands(a, "R", [(1, rest_r), (top - 14, rest_r), (top - 6, at(a, B0 + Vector((0, 0, 0.10)), (0.9, -0.3, 0), (0, -1, 0.2), "take")),
                   (top, at(a, B0 + Vector((0, 0, 0.10)), (0.9, -0.3, 0), (0, -1, 0.2), "hold")), (top + 14, at(a, up, (0.9, -0.3, 0.1), (0, -1, 0.2), "hold"))])
    hands(a, "L", [(1, rest_l)])
    held(bot, [(1, "put", face(B0, (1, 0, 0), (0, 0, 1))), (top, a, "R", (top + 14, face(up + Vector((0.04, -0.02, -0.08)), (1, 0, 0), (0, -0.3, 1))))])
    x2 = board("NoB", "nox", 0.07, 0.07, (up.x + 0.02, up.y - 0.10, up.z + 0.24), emit=0.6)
    pop_in(x2, no, 8)
    mood(a, [(1, "worry"), (top - 8, "sly"), (no + 4, "sad")])
    mood(b, [(1, "firm"), (no - 4, "firm")])
    nod(b, [(1, 6, 0, 18)] + [(no + k * 4, 6, 0, 18 + (10 if k % 2 else -10)) for k in range(6)] + [(N, 6, 0, 18)])
    gaze(b, [(1, -0.4, -0.4), (top, -0.7, -0.1)])
    nod(a, [(1, 14, 0, 4), (top, 4, 4, -18), (no + 6, 10, -3, -12)])
    gaze(a, [(1, 0.2, -0.6), (top, 0.7, 0.0)])
    hands(b, "R", [(1, rest_r)])
    hands(b, "L", [(1, rest_l)])
    fa, fb = face_at(a, top + 10), face_at(b, no)
    cuts(cam, tgt, [(1, view(face_at(b, 8), 0.62, 20, low=0.16), view(face_at(b, 20), 0.56, 16, low=0.16), 4),
                    (max(2, tf - 34), view(g.location, 0.44, 0, 0.05), view(g.location, 0.38, 0, 0.05), 4),
                    (top - 10, view(fa, 0.80, -12, low=0.20), view(fa, 0.72, -8, low=0.20), 4),
                    (no - 2, view(fb, 0.62, 18, low=0.16), view(fb, 0.56, 14, low=0.16), 4)])


def st_oil_signs(cam, tgt):
    a, b, m = oil_set(people=False)
    fry(5, seed=8)
    sm, fo, dk, ch = cue("smoke", "धुआँ"), cue("foam", "झाग"), cue("dark", "काला"), cue("change", "बदलो")
    oil_colour(m, [(1, (0.14, 0.06, 0.010)), (dk - 6, (0.13, 0.055, 0.010)), (dk + 10, OLD), (ch, OLD), (ch + 14, FRESH)])
    s1 = smoke(sm - 4, sm + 12, dens=1.2, name="SignSmoke")
    rnd = random.Random(3)
    fm = mat("Foam", (0.93, 0.88, 0.72), 0.5, sss=0.3)
    foam = []
    for k in range(70):
        t, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.165)
        q = rnd.uniform(0.005, 0.011)
        f_ = ball("Foam%d" % k, (q, q, q * 0.45), (KAD.x + rr * math.cos(t), KAD.y + rr * math.sin(t), OIL_Z + 0.006), fm, None, seg=12)
        pop_in(f_, fo - 4 + k // 5, 6)
        foam.append(f_)
    for o in foam + [s1]:
        gone_at(o, ch + 6)
    ok = board("Ok", "yes", 0.08, 0.08, (KAD.x + 0.22, KAD.y - 0.12, KAD.z + 0.20), emit=0.6)
    pop_in(ok, ch + 8, 8)
    cuts(cam, tgt, [(1, view((KAD.x, KAD.y, KAD.z + 0.10), 0.52, -8, 0.7), view((KAD.x, KAD.y, KAD.z + 0.08), 0.44, -4, 0.7), 2.8),
                    (fo - 4, view((KAD.x, KAD.y, KAD.z + 0.02), 0.30, 4, 1.1), view((KAD.x, KAD.y, KAD.z + 0.02), 0.26, 2, 1.1), 2.8),
                    (ch - 2, view((KAD.x + 0.06, KAD.y, KAD.z + 0.10), 0.52, 6, 0.7), view((KAD.x + 0.06, KAD.y, KAD.z + 0.10), 0.46, 4, 0.7), 2.8)])


def st_oil_reuse(cam, tgt):
    a, b, m = oil_set()
    oil_colour(m, [(1, FRESH)])
    no, stn, sab, kp = cue("No", "नहीं"), cue("strain", "छान"), cue("sabzi", "सब्ज़ी"), cue("keep", "बार-बार")
    S = Vector((0.10, ISL_Y - 0.06, ISL_TOP))
    steel = mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0)
    bowl = tube("Katori", [S, S + Vector((0, 0, 0.06))], 0.07, steel, None, res=32)
    sv = empty("Sieve", None, S + Vector((0, 0, 0.085)))
    torus("SieveR", 0.075, 0.005, (0, 0, 0), (0, 0, 0), steel, sv)
    ball("SieveM", (0.072, 0.072, 0.035), (0, 0, -0.01), mat("Mesh", (0.55, 0.55, 0.58), 0.5, 0.8), sv, seg=24)
    tube("SieveH", [(0.075, 0, 0), (0.20, 0, 0.01)], 0.005, steel, sv, res=8)
    for o in (bowl, sv):
        pop_in(o, stn - 6, 8)
    stream = tube("Stream", [S + Vector((0, 0, 0.30)), S + Vector((0, 0, 0.09))], 0.006, mat("OilStream", (0.70, 0.45, 0.08), 0.05, coat=1.0), None, res=10)
    stream.scale = (1, 1, 0.001)
    move(stream, [(1, (1, 1, 0.001)), (stn, (1, 1, 0.001)), (stn + 6, (1, 1, 1)), (sab - 6, (1, 1, 1)), (sab, (1, 1, 0.001))], "scale")
    dal = empty("Dal", None, (0.30, ISL_Y - 0.12, ISL_TOP))
    tube("DalB", [(0, 0, 0), (0, 0, 0.05)], 0.065, mat("DalBowl", (0.75, 0.75, 0.78), 0.3, 0.9), dal, res=32)
    tube("DalF", [(0, 0, 0.045), (0, 0, 0.048)], 0.060, mat("DalY", (0.85, 0.62, 0.10), 0.5), dal, res=32)
    pop_in(dal, sab, 9)
    xk = board("NoK", "nox", 0.08, 0.08, (KAD.x, KAD.y - 0.14, KAD.z + 0.20), emit=0.6)
    pop_in(xk, kp, 8)
    mood(a, [(1, "worry"), (sab, "calm")])
    mood(b, [(1, "calm"), (stn, "happy")])
    gaze(a, [(1, 0.6, -0.1)])
    gaze(b, [(1, -0.6, -0.1), (stn, -0.3, -0.6), (kp, -0.6, -0.1)])
    nod(a, [(1, 6, 4, -20), (no + 10, 8, 0, -18), (N, 6, 3, -16)])
    nod(b, [(1, 6, 0, 20), (stn, 18, 0, 12), (kp, 6, 0, 20)])
    rest_l = ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")
    rest_r = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")
    for c in (a, b):
        hands(c, "R", [(1, rest_r)])
        hands(c, "L", [(1, rest_l)])
    fa, fb = face_at(a, 8), face_at(b, no + 4)
    cuts(cam, tgt, [(1, view(fa, 0.66, -14, low=0.16), view(fa, 0.60, -10, low=0.16), 4),
                    (no - 2, view(fb, 0.62, 16, low=0.16), view(fb, 0.56, 12, low=0.16), 4),
                    (stn - 4, view(S + Vector((0.08, 0, 0.10)), 0.48, 4, 0.5), view(S + Vector((0.10, 0, 0.10)), 0.42, 2, 0.5), 2.8),
                    (kp - 4, view((0.05, -0.45, 1.20), 1.50, 2, 0.10), view((0.05, -0.45, 1.20), 1.40, 0, 0.10), 5.6)])


def toy_truck(loc, rot_z=-math.pi / 2, s=0.22):
    """The Kenney truck (CC0) at toy size on the counter; its nose is -y at rot_z = 0."""
    f = ASSETS / "kenney-car-kit" / "x" / "Models" / "GLB format" / "truck.glb"
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(f))
    r = empty("Truck", None, loc)
    for o in bpy.data.objects:
        if o not in before and o.parent is None and o is not r:
            o.parent = r
    r.scale, r.rotation_euler.z = (s,) * 3, rot_z
    return r


def st_oil_drain(cam, tgt):
    a, b, m = oil_set(people=False)
    dr, bio = cue("drain", "नाली"), cue("biodiesel", "बायोडीज़ल")
    sink = Vector((0.80, 0.30, TOP))
    box("Sink", (0.46, 0.36, 0.02), (sink.x, sink.y, TOP - 0.002), mat("SinkSteel", (0.72, 0.73, 0.75), 0.2, 1.0), None, 0.02)
    tube("Drain", [sink + Vector((0, 0, 0.008)), sink + Vector((0, 0, 0.011))], 0.045, mat("DrainD", (0.02, 0.02, 0.02), 0.4, 0.6), None, res=24)
    for k in range(3):
        box("DrBar%d" % k, (0.08, 0.006, 0.004), (sink.x, sink.y - 0.025 + 0.025 * k, TOP + 0.013), mat("Steel", (0, 0, 0)), None, 0.001)
    for sx in (-0.23, 0.23):
        box("SinkRim%d" % (sx > 0), (0.02, 0.38, 0.03), (sink.x + sx, sink.y, TOP + 0.012), mat("SinkSteel", (0, 0, 0)), None, 0.005)
    tube("Tap", [(sink.x, sink.y + 0.24, TOP), (sink.x, sink.y + 0.24, TOP + 0.26), (sink.x, sink.y + 0.10, TOP + 0.26), (sink.x, sink.y + 0.10, TOP + 0.20)],
         0.012, mat("Steel", (0, 0, 0)), None, res=12)
    xs = board("NoD", "nox", 0.10, 0.10, (sink.x, sink.y - 0.10, TOP + 0.20), emit=0.6)
    pop_in(xs, dr + 4, 8)
    gone_at(xs, bio - 8)
    can = empty("Can", None, (0.05, ISL_Y - 0.05, ISL_TOP))
    box("CanB", (0.14, 0.09, 0.20), (0, 0, 0.10), mat("CanY", (0.95, 0.70, 0.10), 0.4, coat=0.4), can, 0.02)
    tube("CanS", [(0.04, 0, 0.20), (0.04, 0, 0.24)], 0.014, mat("CapR", (0.80, 0.12, 0.08), 0.4), can, res=12)
    pop_in(can, bio - 10, 8)
    tr = toy_truck((0.95, ISL_Y - 0.08, ISL_TOP), s=0.20)
    move(tr, [(1, (1.6, ISL_Y - 0.08, ISL_TOP)), (bio - 2, (1.6, ISL_Y - 0.08, ISL_TOP)), (bio + 16, (0.34, ISL_Y - 0.08, ISL_TOP)), (N + 2, (0.30, ISL_Y - 0.08, ISL_TOP))])
    sg = board("Bio", "oil_bio", 0.18, 0.15, (0.30, ISL_Y - 0.10, ISL_TOP + 0.28), emit=0.4)
    pop_in(sg, bio + 10, 8)
    cuts(cam, tgt, [(1, view(sink + Vector((0, 0, 0.10)), 0.62, 10, 0.6), view(sink + Vector((0, 0, 0.10)), 0.54, 6, 0.6), 2.8),
                    (bio - 10, view((0.25, ISL_Y - 0.08, ISL_TOP + 0.24), 0.78, 4, 0.25), view((0.22, ISL_Y - 0.08, ISL_TOP + 0.24), 0.70, 2, 0.25), 2.8)])


def st_oil_joke(cam, tgt):
    a, b, m = oil_set()
    oil_colour(m, [(1, FRESH)])
    tr = toy_truck((0.62, ISL_Y - 0.10, ISL_TOP), s=0.20)
    truck, yes, fine, last, send = cue("truck", "ट्रक"), cue("Yes", "हाँ"), cue("Fine", "ठीक"), cue("isn't", "नहीं"), cue("Send", "ये", nth=1)
    if send < last:                                                  # Hindi "ये" also opens Maa's line: take the son's one
        send = cue("Send", "वीडियो") - 4
    move(tr, [(1, (0.62, ISL_Y - 0.10, ISL_TOP)), (last, (0.62, ISL_Y - 0.10, ISL_TOP)), (last + 18, (1.5, ISL_Y - 0.10, ISL_TOP))])
    pk = pakoda("LastPk", (0.36, ISL_Y - 0.02, ISL_TOP + 0.05))
    rest_l = ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")
    rest_r = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")
    grab = max(fine - 8, yes + 6)
    P = Vector((0.36, ISL_Y - 0.02, ISL_TOP + 0.06))
    mouthf = last + 6
    hold_up = Vector((-0.10, -0.58, 1.18))
    hands(a, "L", [(1, rest_l), (grab - 10, rest_l), (grab - 3, at(a, P, (0.2, -0.6, -0.8), (0, 0.4, -1), "take")), (grab + 2, at(a, P, (0.2, -0.6, -0.8), (0, 0.4, -1), "hold")),
                   (grab + 16, at(a, hold_up, (0.2, -0.5, 0.8), (0.6, -0.6, 0), "hold")), (mouthf, at(a, hold_up, (0.2, -0.5, 0.8), (0.6, -0.6, 0), "hold"))])
    hands(a, "R", [(1, rest_r), (last - 6, rest_r), (last + 2, ((-0.16, -0.30, 0.95), (0.2, -0.9, 0.3), (0, -0.3, 1), "one")), (last + 22, rest_r)])
    held(pk, [(1, "put", face(P, (1, 0, 0), (0, 0, 1))), (grab + 2, a, "L", None)])
    hands(b, "R", [(1, rest_r)])
    hands(b, "L", [(1, rest_l)])
    mood(a, [(1, "shock"), (yes + 4, "happy"), (fine, "sly"), (last + 10, "proud")])
    mood(b, [(1, "calm"), (yes, "happy"), (last + 4, "happy")])
    gaze(a, [(1, 0.6, 0.0), (fine, 0.2, -0.1), (last, 0.0, 0.0)])
    gaze(b, [(1, -0.6, -0.1), (last + 4, -0.4, 0.2), (send, 0.0, 0.0)])
    nod(a, [(1, 4, 6, -20), (yes, 0, 0, -16), (fine, 6, -6, -4), (last + 4, -6, 8, 0), (N, -2, 4, 0)])
    nod(b, [(1, 4, 0, 20), (yes, 12, 0, 18), (yes + 8, 2, 0, 18), (last + 6, -14, 6, 14), (last + 16, -10, -6, 10), (send, 0, 0, 0)])
    fa, fb = face_at(a, fine + 6), face_at(b, send + 8)
    cuts(cam, tgt, [(1, view(face_at(a, 6), 0.70, -14, low=0.16), view(face_at(a, 16), 0.64, -10, low=0.16), 4),
                    (yes - 2, view((0.10, -0.40, 1.20), 1.40, 2, 0.10), view((0.10, -0.40, 1.20), 1.30, 0, 0.10), 5.6),
                    (fine - 2, view(fa + Vector((0.05, 0, -0.08)), 0.78, -10, low=0.20), view(fa + Vector((0.05, 0, -0.08)), 0.70, -6, low=0.20), 4),
                    (last + 12, view((0.20, -0.45, 1.15), 1.50, 6, 0.10), view((0.18, -0.45, 1.15), 1.42, 4, 0.10), 5.6),
                    (send, view(fb, 0.62, 10, low=0.16), view(face_at(b, N), 0.56, 6, low=0.16), 4)])


# ------------------------------------------------------------------ talking scenes, shared by the 27 Dec 2026 family films
REST_L = ((0.20, -0.22, 0.68), (-0.2, -0.8, -0.1), (-0.8, 0, -0.5), "relax")
REST_R = ((-0.20, -0.25, 0.70), (0.3, -0.8, 0.2), (0.4, 0.3, -1), "relax")


def turns():
    """[(frame, who)] each time the speaker changes in this shot."""
    d = pathlib.Path(args.spec).parent
    ws = json.loads((d / "words.json").read_text(encoding="utf-8"))
    a0, b0 = json.loads((d / "scenes.json").read_text(encoding="utf-8"))[args.shot]
    out = []
    for w in ws:
        if a0 - 0.01 <= w["start"] < b0 and (not out or out[-1][1] != w.get("who")):
            out.append((max(1, int((w["start"] - a0) * FPS) + 1), w.get("who")))
    return out


def chat(cam, tgt, a, b, inserts=(), moods=None, busy=(), long_s=4.5):
    """Maa (a) and her son (b) talk: listeners look at the speaker, the camera cuts to whoever speaks, a long line gets a
    wide two-shot halfway, and inserts = [(frame, view0, view1, f-stop, frames)] cut away to a prop for that many frames.
    busy = names whose hands the scene animates itself."""
    tn = turns() or [(1, b["name"])]
    for p, s in ((a, 1), (b, -1)):
        if p["name"] not in busy:
            hands(p, "L", [(1, REST_L)])
            hands(p, "R", [(1, REST_R)])
        mine = [f for f, w in tn if w == p["name"]]
        gaze(p, [(1, 0.6 * s, -0.05)] + [(f, 0.55 * s, 0.05 if k % 2 else -0.05) for k, f in enumerate(mine)])
        keys = [(1, 4, 0, -18 * s)]
        for k, (f, w) in enumerate(tn):
            keys += [(f, 8 if w == p["name"] else 3, (5 if k % 2 else -5) if w == p["name"] else 0, -20 * s),
                     (f + 10, 2, 0, -16 * s)]
        nod(p, sorted(keys + [(N, 3, 0, -16 * s)]))
        mood(p, (moods or {}).get(p["name"], [(1, "calm")]))
    who = {a["name"]: (a, -12), b["name"]: (b, 16)}
    segs = []
    for k, (f, w) in enumerate(tn):
        p, az = who.get(w, (b, 16))
        end = tn[k + 1][0] if k + 1 < len(tn) else N
        fc = face_at(p, f + 6)
        segs.append((f - 2 if k else 1, view(fc, 0.64, az, low=0.16), view(face_at(p, max(f + 8, end - 4)), 0.57, az * 0.7, low=0.16), 4))
        if (end - f) / FPS > long_s:
            mid = f + (end - f) // 2
            segs.append((mid, view((0.10, -0.40, 1.18), 1.30, 4 * (1 if k % 2 else -1), 0.10), view((0.10, -0.40, 1.18), 1.20, 0, 0.10), 5.6))
    for f0, v0, v1, stop, dur in inserts:
        back = max((s for s in segs if s[0] <= f0 + dur), key=lambda s: s[0], default=segs[0])
        segs = [s for s in segs if not (f0 <= s[0] < f0 + dur)] + [(f0, v0, v1, stop), (f0 + dur, *back[1:])]
    segs.sort(key=lambda s: s[0])
    cuts(cam, tgt, segs)


def family(props=None):
    """The kitchen with Maa and her son at the island, nothing on the stove; returns (maa, son)."""
    a, b, m = oil_set()
    for o in list(bpy.data.objects):                                 # no kadhai, no flame in these films
        if o.name.startswith(("Kad", "Oil", "Flame", "Grate")):
            bpy.data.objects.remove(o, do_unlink=True)
    return a, b


def ins(p, h, f0, dur, az=0.0, up=0.08):
    """An insert for chat(): a slow push on point p, h metres tall, from frame f0 for dur frames."""
    return (f0, view(p, h, az, up), view(p, h * 0.88, az * 0.6, up), 4, dur)


def row_boards(specs, y=-1.02, z=1.04, gap=0.24, s=0.17):
    """Signs in a row in front of the island, each popping on its frame: specs = [(tex, frame)]; returns their places."""
    x0 = -gap * (len(specs) - 1) / 2
    out = []
    for k, (tex, f) in enumerate(specs):
        o = board("Row%d" % k, tex, s, s, (x0 + gap * k, y, z), emit=0.5)
        pop_in(o, max(2, f), 8)
        out.append((Vector(o.location), f))
    return out


def follow(places, h=0.42, last=None):
    """Inserts for chat() that follow each sign as it pops; the last one holds to the end of the shot."""
    out = []
    for k, (p, f) in enumerate(places):
        f1 = places[k + 1][1] - 2 if k + 1 < len(places) else (last or N)
        out.append((f - 3, view(p, h, -3, 0.05), view(p, h * 0.92, 3, 0.05), 5.6, max(8, f1 - f + 3)))
    return out


def void(col, glow=0.5):
    SC.render.film_transparent = False
    ambient(tuple(c * 0.5 for c in col), 0.6)
    box("VoidBack", (8, 0.05, 8), (0, 1.4, 0.5), mat("VoidGlow", col, 0.5, emit=glow), None, 0)
    light("VKey", (-1.2, -1.8, 1.6), (0, 0, 0.5), 120, 1.5, (1.0, 0.92, 0.82))
    light("VRim", (1.0, 0.8, 1.4), (0, 0, 0.5), 60, 1.0, (0.8, 0.88, 1.0))


# ------------------------------------------------------------------ LPG ring code (27 Dec 2026, make_story_fam.py lpg)
CYL = Vector((0.98, -0.66, 0.0))


def cylinder(loc=CYL, s=1.0, name="Cyl"):
    r = empty(name, None, loc)
    r.scale = (s, s, s)
    red = mat("CylRed", (0.62, 0.04, 0.03), 0.32, coat=0.7)
    steel = mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0)
    tube(name + "B", [(0, 0, 0.06), (0, 0, 0.50)], 0.15, red, r, res=40)
    ball(name + "T", (0.15, 0.15, 0.08), (0, 0, 0.50), red, r, seg=32)
    ball(name + "Bt", (0.15, 0.15, 0.05), (0, 0, 0.06), red, r, seg=32)
    tube(name + "F", [(0, 0, 0.0), (0, 0, 0.05)], 0.135, red, r, res=40)
    tube(name + "N", [(0, 0, 0.55), (0, 0, 0.61)], 0.035, steel, r, res=16)
    tube(name + "V", [(0, 0, 0.59), (0, 0, 0.64)], 0.022, mat("Valve", (0.75, 0.6, 0.2), 0.3, 1.0), r, res=16)
    tube(name + "Col", [(0, 0, 0.60), (0, 0, 0.68)], 0.105, mat("CylBand", (0.60, 0.58, 0.55), 0.35, 0.7), r, res=40)
    picture(name + "Code", "lpg_ring", 0.12, 0.031, (0, -0.1065, 0.64), parent=r, emit=0.08)
    return r


CODE = CYL + Vector((0, -0.11, 0.64))


def st_lpg_hook(cam, tgt):
    a, b = family()
    cylinder()
    exp, gas = cue("expiry", "एक्सपायरी"), cue("Gas", "गैस")
    chat(cam, tgt, a, b, inserts=[ins(CODE, 0.16, 1, 24), ins(CODE, 0.22, exp - 2, 26, 8)],
         moods={"beta": [(1, "shock")], "sudha": [(1, "worry"), (gas + 6, "happy")]})


def st_lpg_code(cam, tgt):
    a, b = family()
    cylinder()
    ring, q, ex = cue("ring", "रिंग"), cue("quarter", "हिस्सा"), cue("exam", "इम्तिहान")
    qb = board("Quarters", "lpg_q", 0.30, 0.21, (0.62, -0.98, 1.08), emit=0.4)
    pop_in(qb, q - 6, 8)
    chat(cam, tgt, a, b, inserts=[ins(CODE, 0.16, ring, 40), ins(qb.location, 0.38, q - 4, 60)],
         moods={"beta": [(1, "firm"), (ex + 8, "happy")], "sudha": [(1, "worry"), (ex, "shock"), (ex + 20, "happy")]})


def st_lpg_test(cam, tgt):
    void((0.10, 0.16, 0.30), 0.45)
    c = cylinder(Vector((0, 0, 0)), s=1.6, name="Big")
    ten, five = cue("ten", "दस"), cue("five", "पाँच")
    tb = board("Years", "lpg_10", 0.34, 0.16, (0.0, -0.42, 1.24), emit=0.4)
    pop_in(tb, ten - 4, 8)
    ar = mat("Push", (0.30, 0.75, 1.0), 0.3, emit=2.0)
    pr = cue("pressure", "दबाव")
    for k in range(8):                                               # the pressure pushes out on the steel, in pulses
        a_ = k * math.pi / 4
        r = empty("Ar%d" % k, None, (0.30 * math.cos(a_), 0.30 * math.sin(a_) - 0.05, 0.25 + 0.28 * (k % 2)))
        r.rotation_euler = (0, math.pi / 2, a_)
        tube("ArS%d" % k, [(0, 0, 0), (0, 0, 0.16)], 0.022, ar, r, res=10)
        bpy.ops.mesh.primitive_cone_add(radius1=0.05, depth=0.09, location=(0, 0, 0.20))
        cn = bpy.context.object
        cn.parent = r
        cn.data.materials.append(ar)
        pop_in(r, pr + 2 * k, 6)
        o = r.location.copy()
        d = Vector((math.cos(a_), math.sin(a_), 0)) * 0.05
        move(r, [(f, o + d * (0.5 + 0.5 * math.sin(f / 4))) for f in range(1, N + 3, 3)])
    move(c, [(1, (0, 0, 0)), (N + 2, (0, 0, 0))])
    move(c, [(1, (0, 0, -0.4)), (N + 2, (0, 0, 0.5))], "rotation_euler")
    cuts(cam, tgt, [(1, view((0, 0, 0.95), 1.75, -6, 0.06), view((0, 0, 0.92), 1.60, 4, 0.06), 5.6),
                    (pr - 4, view((0.0, 0, 0.75), 1.45, 10, 0.06), view((0.0, 0, 0.75), 1.32, 14, 0.06), 5.6)])


def st_lpg_check(cam, tgt):
    a, b = family()
    cylinder()
    dl, snd = cue("delivery", "डिलीवरी"), cue("sound", "ठीक")
    ok = board("Ok", "yes", 0.09, 0.09, CODE + Vector((0.14, -0.04, 0.10)), emit=0.6)
    pop_in(ok, snd, 8)
    chat(cam, tgt, a, b, inserts=[ins(CODE + Vector((0.05, 0, 0.02)), 0.30, max(dl, snd - 24), 44, 6)],
         moods={"sudha": [(1, "worry")], "beta": [(1, "calm"), (dl, "firm")]})


def st_lpg_leak(cam, tgt):
    a, b = family()
    cylinder()
    rg, sw, ph, wn, nu = (cue("regulator", "रेगुलेटर"), cue("switches", "स्विच"), cue("phone", "फ़ोन"), cue("windows", "दरवाज़े"),
                          cue("one", "एक"))
    c = row_boards([("reg_off", rg), ("no_sw", sw), ("no_ph", ph), ("window", wn), ("s1906", nu)])
    chat(cam, tgt, a, b, inserts=follow(c),
         moods={"beta": [(1, "firm")], "sudha": [(1, "worry")]}, long_s=99)


def st_lpg_joke(cam, tgt):
    a, b = family()
    cylinder()
    fa, ha, bk = cue("father", "पापा"), cue("Ha", "हा"), cue("booking", "नंबर")
    chat(cam, tgt, a, b, moods={"sudha": [(1, "calm"), (fa - 6, "sly"), (bk, "proud")],
                                "beta": [(1, "calm"), (ha - 4, "happy")]})


# ------------------------------------------------------------------ LPG smell (29 Dec 2026, make_story_fam.py smell)
# The first film in the new house style: faceless mannequins (spec "people": "mannequin", look_test.py dresses the set),
# one narrator, no dialogue, so nobody's lips move and the pictures carry the story.
VALVE = CYL + Vector((0, 0, 0.64))


def stand(a, b, yaw=(0, 0), pitch=(4, 4), at=None):
    """Maa and her son stand and look (mannequins do not talk): yaw > 0 turns to their left (towards the cylinder);
    at = [(frame, (yaw_a, yaw_b), (pitch_a, pitch_b))] later turns."""
    for k, p in enumerate((a, b)):
        hands(p, "L", [(1, REST_L)])
        hands(p, "R", [(1, REST_R)])
        keys = [(1, pitch[k], 0, yaw[k])]
        for f, yw, pt in at or ():
            keys += [(max(2, f - 8), *keys[-1][1:]), (f + 6, pt[k], 0, yw[k])]
        nod(p, keys + [(N + 2, *keys[-1][1:])])


def glass_cyl(s=1.6):
    """The cylinder in see-through red glass, half full of liquid gas."""
    c = cylinder(Vector((0, 0, 0)), s=s, name="Big")
    b = bpy.data.materials["CylRed"].node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Base Color"].default_value = (0.95, 0.20, 0.14, 1)
    liq = mat("LpgLiquid", (0.92, 0.88, 0.70), 0.04)
    lb = liq.node_tree.nodes["Principled BSDF"]
    lb.inputs["Transmission Weight"].default_value = 0.75
    lb.inputs["IOR"].default_value = 1.33
    tube("Liquid", [(0, 0, 0.075), (0, 0, 0.36)], 0.140, liq, c, res=40)
    return c


def word3d(text, loc, size, rgb, emit=1.2, name=None):
    font = bpy.data.fonts.load(str(pathlib.Path(__file__).resolve().parents[3] / "assets" / "fonts" / "ArchivoBlack-Regular.ttf"),
                               check_existing=True)
    o = digit(text, loc[0], loc[1], loc[2], size, mat("W3" + (name or text), rgb, 0.4, emit=emit), font)
    o.name = name or "W3" + text
    return o


def st_sm_hook(cam, tgt):
    a, b = family()
    cylinder()
    stand(a, b, yaw=(28, 34), pitch=(14, 16))
    hz = gas_mat("Haze", 2.6, (0.86, 0.92, 0.82))
    box("Haze", (1.5, 1.2, 0.30), (0.72, -0.55, 0.15), hz, None, 0)
    gas_fade(hz, [(1, 0.45), (N, 1.0)])
    lk = gas_mat("Leak", 4.0, (0.88, 0.93, 0.84))
    ball("Leak", (0.24, 0.24, 0.18), VALVE + Vector((0.04, -0.06, 0.02)), lk, None, seg=24)
    isnt, ck = cue("isn't", "नहीं"), cue("Cooking", "रसोई")
    v = VALVE + Vector((0, 0, -0.10))
    cuts(cam, tgt, [(1, view(v + Vector((-0.12, 0, -0.10)), 0.80, 34, 0.06), view(v + Vector((-0.08, 0, -0.08)), 0.66, 26, 0.06), 4),
                    (isnt - 2, view(face_at(a, isnt + 10), 0.60, 30, low=0.18), view(face_at(a, isnt + 30), 0.52, 22, low=0.18), 4),
                    (ck - 2, view((0.40, -0.55, 0.90), 1.70, 10, 0.10), view((0.40, -0.55, 0.86), 1.45, 2, 0.10), 5.6)])


def st_sm_inside(cam, tgt):
    void((0.10, 0.16, 0.30), 0.45)
    c = glass_cyl()
    move(c, [(1, (0, 0, -0.35)), (N + 2, (0, 0, 0.35))], "rotation_euler")
    liq, faint = cue("liquid", "तरल"), cue("faint", "हल्की")
    cuts(cam, tgt, [(1, view((0, 0, 0.95), 1.80, -6, 0.06), view((0, 0, 0.90), 1.55, 4, 0.06), 5.6),
                    (liq - 2, view((0, 0, 0.42), 0.80, 12, 0.04), view((0, 0, 0.40), 0.70, 18, 0.04), 4),
                    (faint - 2, view((0, 0, 0.95), 1.70, -4, 0.06), view((0, 0, 0.95), 1.60, 0, 0.06), 5.6)])


def st_sm_add(cam, tgt):
    void((0.10, 0.16, 0.30), 0.45)
    glass_cyl()
    add, eth = cue("added", "मिलाई"), cue("ethyl", "एथिल")
    top = Vector((0, 0, 1.03))
    d = ball("Drop", (0.03, 0.03, 0.04), top + Vector((0, 0, 0.7)), mat("Merc", (0.90, 0.68, 0.12), 0.1, emit=0.8), None, seg=24)
    move(d, [(1, top + Vector((0, 0, 0.7))), (add, top + Vector((0, 0, 0.7))), (add + 12, top)])
    gone_at(d, add + 13)
    pm = gas_mat("Stink", 1.3, (0.82, 0.86, 0.32))
    puff = ball("Puff", (0.22, 0.22, 0.18), top + Vector((0, 0, 0.12)), pm, None, seg=24)
    move(puff, [(1, (0.01,) * 3), (add + 12, (0.01,) * 3), (add + 36, (1, 1, 1)), (N + 2, (1.9, 1.9, 1.5))], "scale")
    gas_fade(pm, [(1, 0), (add + 12, 0), (add + 26, 1), (N, 0.8)])
    f = word3d("C2H5SH", (0.0, -0.30, 1.42), 0.075, (1.0, 0.86, 0.30), name="Formula")
    pop_in(f, eth, 9)
    cuts(cam, tgt, [(1, view(top + Vector((0, 0, 0.2)), 0.90, -10, 0.10), view(top + Vector((0, 0, 0.1)), 0.75, -4, 0.10), 4),
                    (eth - 4, view((0.0, 0, 1.25), 1.10, 6, 0.08), view((0.0, 0, 1.22), 0.95, 10, 0.08), 5.6)])


def st_sm_fifth(cam, tgt):
    void((0.08, 0.12, 0.24), 0.40)
    h0, h1 = 0.15, 1.35
    lvl = h0 + 0.2 * (h1 - h0)
    gl = mat("MeterGlass", (0.95, 0.97, 1.0), 0.03)
    gl.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    tube("Meter", [(0, 0, h0 - 0.02), (0, 0, h1 + 0.04)], 0.09, gl, None, res=40)
    root = empty("FillRoot", None, (0, 0, h0))
    tube("Fill", [(0, 0, 0), (0, 0, 1)], 0.08, mat("FillGas", (0.45, 0.85, 1.0), 0.3, emit=1.4), root, res=32)
    fifth, fire, nose = cue("fifth", "पाँचवें"), cue("fire", "आग"), cue("nose", "नाक")
    move(root, [(1, (1, 1, 0.001)), (6, (1, 1, 0.001)), (fifth + 4, (1, 1, lvl - h0)), (N + 2, (1, 1, lvl - h0))], "scale")
    red = torus("FireRing", 0.13, 0.012, (0, 0, h1), (0, 0, 0), mat("FireRing", (1.0, 0.18, 0.08), 0.3, emit=4.0), None)
    pop_in(red, fire, 9)
    fw = word3d("FIRE", (0.26, 0, h1 - 0.04), 0.08, (1.0, 0.25, 0.12), 2.0)
    pop_in(fw, fire + 2, 9)
    grn = torus("SmellRing", 0.13, 0.012, (0, 0, lvl), (0, 0, 0), mat("SmellRing", (0.25, 1.0, 0.45), 0.3, emit=4.0), None)
    pop_in(grn, fifth + 4, 9)
    sw = word3d("1/5", (0.24, 0, lvl - 0.04), 0.09, (0.35, 1.0, 0.5), 2.0)
    pop_in(sw, fifth + 6, 9)
    mid = Vector((0, 0, (h0 + h1) / 2))
    cuts(cam, tgt, [(1, view(mid, 1.75, -8, 0.04), view(mid, 1.62, -2, 0.04), 5.6),
                    (nose - 3, view(Vector((0.13, 0, lvl + 0.06)), 0.80, 2, 0.03), view(Vector((0.13, 0, lvl + 0.06)), 0.72, 5, 0.03), 4)])


def st_sm_heavy(cam, tgt):
    a, b = family()
    cylinder()
    sinks = cue("sinks", "बैठकर")
    stand(a, b, yaw=(20, 26), pitch=(8, 8), at=[(sinks, (24, 30), (30, 32))])
    gm = gas_mat("FloorGas", 7.0, (0.80, 0.94, 0.88))
    g = box("FloorGas", (1, 1, 0.24), CYL + Vector((0, 0, 0.12)), gm, None, 0)
    move(g, [(1, (0.35, 0.35, 0.6)), (sinks, (1.4, 1.2, 0.8)), (N + 2, (3.6, 2.6, 1.0))], "scale")
    move(g, [(1, CYL + Vector((0, 0, 0.12))), (N + 2, Vector((0.55, -1.35, 0.12)))])
    gas_fade(gm, [(1, 0.6), (sinks, 1.0), (N, 1.0)])
    cuts(cam, tgt, [(1, view((0.55, -0.55, 0.85), 1.70, 12, 0.12), view((0.55, -0.55, 0.80), 1.50, 6, 0.12), 5.6),
                    (sinks - 3, view((0.80, -1.00, 0.35), 1.60, 36, 0.32), view((0.70, -1.05, 0.30), 1.40, 30, 0.32), 5.6)])


def st_sm_do(cam, tgt):
    a, b = family()
    cylinder()
    stand(a, b, yaw=(-12, 14), pitch=(4, 4))
    rg, sw, ph, wn, nu = (cue("regulator", "रेगुलेटर"), cue("switches", "स्विच"), cue("phones", "फ़ोन"), cue("windows", "दरवाज़े"),
                          cue("1906", "1906"))
    c = row_boards([("reg_off", rg), ("no_sw", sw), ("no_ph", ph), ("window", wn), ("s1906", nu)])
    segs = [(1, view((0.05, -0.70, 1.00), 1.40, -4, 0.10), view((0.05, -0.70, 1.00), 1.25, 2, 0.10), 5.6)]
    for k, (p, f) in enumerate(c):
        segs.append((f - 3, view(p, 0.42, -3, 0.05), view(p, 0.42 * 0.92, 3, 0.05), 5.6))
    cuts(cam, tgt, segs)


def st_sm_end(cam, tgt):
    a, b = family()
    cylinder()
    stand(a, b, yaw=(-14, 16), pitch=(2, 2), at=[(int(N * 0.55), (26, 32), (12, 14))])
    snd = cue("Send", "भेजिए")
    v = VALVE + Vector((0, 0, -0.10))
    cuts(cam, tgt, [(1, view((0.10, -0.40, 1.15), 1.35, -6, 0.10), view((0.10, -0.40, 1.15), 1.15, 2, 0.10), 5.6),
                    (snd - 2, view(v, 0.66, 40, 0.04), view(v, 0.46, 34, 0.04), 4)])   # ends where the hook begins: it loops


# ------------------------------------------------------------------ Fridge magnet (29 Dec 2026, make_story_fam.py fridge_mag)
# New format, kuro clips length: one hidden mechanism in ~35 s, a playful end (the door "hugs" shut).
HINGE = Vector((1.31, KIT_Y - 0.71, 0.0))


def fm_kitchen(son=True):
    """The kitchen with the fridge; the fridge door swings on a hinge at its left edge and carries a rubber seal."""
    kitchen_set(fridge=True)
    light("KeyF", (-0.4, -2.6, 2.3), (1.3, -0.2, 1.0), 95, 1.8, (1.0, 0.90, 0.78))
    piv = empty("FdPiv", None, HINGE)
    for n in ("FdDoor", "FdHandle"):
        o = bpy.data.objects[n]
        o.parent = piv
        o.location = o.location - HINGE
    rub = mat("Gasket", (0.70, 0.71, 0.72), 0.65)
    x0, x1, z0, z1, y = 0.03, 0.67, 0.08, 1.24, 0.03
    ring = [Vector((x0, y, z0)), Vector((x1, y, z0)), Vector((x1, y, z1)), Vector((x0, y, z1)), Vector((x0, y, z0))]
    tube("Seal", ring, 0.016, rub, piv, res=8)
    p = None
    if son:
        p = toon("beta", T.BETA, (0.95, -0.75, 0), 0.9)
        p["root"].scale = (1.24,) * 3
        hands(p, "L", [(1, REST_L)])
        hands(p, "R", [(1, REST_R)])
        nod(p, [(1, 6, 0, 20)])
    return piv, p


def swing(piv, keys):
    """keys = [(frame, degrees open)]; the door opens towards the camera."""
    move(piv, [(f, (0, 0, -math.radians(d))) for f, d in keys], "rotation_euler")


def heart(name, loc, s, m):
    r = empty(name, None, loc)
    for k in (-1, 1):
        ball(name + "L%d" % k, 0.5, (0.35 * k, 0, 0.18), m, r, seg=24)
    box(name + "V", (0.72, 0.5, 0.72), (0, 0, -0.18), m, r, 0.1, rot=(0, math.pi / 4, 0))
    r.rotation_euler = (math.pi / 2 - math.pi / 2, 0, 0)
    r.scale = (s,) * 3
    return r


SEAL = HINGE + Vector((0.67, 0.03, 0.80))


def st_fm_hook(cam, tgt):
    piv, p = fm_kitchen()
    swing(piv, [(1, 22), (int(N * 0.28), 0), (int(N * 0.50), 0), (int(N * 0.75), 30), (N + 2, 26)])   # swings shut on its seal
    edge = HINGE + Vector((0.70, -0.06, 0.80))
    cuts(cam, tgt, [(1, view(HINGE + Vector((0.30, -0.30, 0.80)), 1.45, 20, 0.10), view(HINGE + Vector((0.40, -0.20, 0.80)), 1.20, 14, 0.10), 5.6),
                    (int(N * 0.30), view(edge, 0.50, 18, 0.04), view(edge, 0.42, 12, 0.04), 4),
                    (int(N * 0.60), view(HINGE + Vector((0.35, -0.2, 0.75)), 1.50, 24, 0.10), view(HINGE + Vector((0.35, -0.2, 0.75)), 1.35, 18, 0.10), 5.6)])


def st_fm_seal(cam, tgt):
    void((0.10, 0.16, 0.30), 0.45)
    rub = mat("GasketGlass", (0.78, 0.80, 0.82), 0.35)
    rb = rub.node_tree.nodes["Principled BSDF"]
    rb.inputs["Transmission Weight"].default_value = 1.0
    rb.inputs["Roughness"].default_value = 0.12
    root = empty("GasRoot", None, (0, 0, 0.85))
    tube("Rubber", [(-0.75, 0, 0), (0.75, 0, 0)], 0.17, rub, root, res=40)
    mg = box("MagStrip", (1.5, 0.06, 0.16), (0, 0, 0), mat("Ferrite", (0.16, 0.14, 0.13), 0.55, 0.3), root, 0.01)
    mgc = cue("magnet", "मैग्नेट")
    pop_in(mg, mgc, 10)
    bend = cue("bends", "मुड़")
    move(root, [(1, (0, 0, -0.25)), (bend, (0, 0, 0.10)), (N + 2, (0, 0.25, 0.35))], "rotation_euler")
    cuts(cam, tgt, [(1, view((0, 0, 0.85), 1.30, -10, 0.10), view((0, 0, 0.85), 1.10, -4, 0.10), 5.6),
                    (mgc - 3, view((0.15, 0, 0.85), 0.95, 14, 0.06), view((0.15, 0, 0.85), 0.85, 20, 0.06), 4)])


def st_fm_stripes(cam, tgt):
    void((0.08, 0.12, 0.24), 0.40)
    box("Strip", (1.6, 0.05, 0.36), (0, 0.03, 0.85), mat("Ferrite", (0.16, 0.14, 0.13), 0.55, 0.3), None, 0.01)
    st, no = cue("stripes", "पट्टियाँ"), cue("north", "नॉर्थ")
    red, blu = mat("PoleN", (0.85, 0.06, 0.04), 0.4, emit=0.25), mat("PoleS", (0.03, 0.22, 0.85), 0.4, emit=0.25)
    for k in range(16):
        x = -0.75 + 0.1 * k
        o = box("Pole%d" % k, (0.085, 0.02, 0.34), (x, 0.0, 0.85), red if k % 2 == 0 else blu, None, 0.004)
        pop_in(o, st + 2 * k, 7)
        if k < 4:
            w = word3d("N" if k % 2 == 0 else "S", (x, -0.03, 0.74), 0.07, (1, 1, 1), 1.5, name="Pole%dW" % k)
            pop_in(w, no + 9 * k, 8)
    cuts(cam, tgt, [(1, view((0, 0, 0.85), 0.95, -8, 0.10), view((0, 0, 0.85), 0.85, -3, 0.10), 5.6),
                    (no - 3, view((-0.55, 0, 0.90), 0.62, 6, 0.06), view((-0.48, 0, 0.90), 0.56, 10, 0.06), 4)])


def st_fm_why(cam, tgt):
    void((0.22, 0.14, 0.10), 0.35)
    white = mat("OldFridge", (0.88, 0.86, 0.80), 0.3, coat=0.6)
    box("OldBody", (0.75, 0.62, 1.35), (0, 0.1, 0.675), white, None, 0.09)
    box("OldDoorLine", (0.75, 0.004, 0.006), (0, -0.212, 1.05), mat("Seam", (0.05, 0.05, 0.05), 0.6), None, 0)
    latch = empty("Latch", None, (0.24, -0.23, 0.80))
    chrome = mat("Chrome", (0.9, 0.9, 0.92), 0.1, 1.0)
    box("LatchBase", (0.10, 0.05, 0.16), (0, 0, 0), chrome, latch, 0.02)
    box("LatchLever", (0.05, 0.05, 0.34), (0, -0.04, 0.10), chrome, latch, 0.02, rot=(0.25, 0, 0))
    law = cue("law", "क़ानून")
    move(latch, [(1, (0.24, -0.23, 0.80)), (law, (0.24, -0.23, 0.80)), (law + 16, (0.9, -0.9, 1.6))])
    move(latch, [(1, (0, 0, 0)), (law, (0, 0, 0)), (law + 16, (1.5, 2.0, 1.0))], "rotation_euler")
    gone_at(latch, law + 17)
    y = word3d("1956", (0, -0.30, 1.30), 0.15, (1.0, 0.85, 0.35), 2.0, name="Year")
    pop_in(y, law + 4, 9)
    cuts(cam, tgt, [(1, view((0, 0, 0.95), 1.65, -6, 0.08), view((0, 0, 0.95), 1.50, 0, 0.08), 5.6),
                    (law - 4, view((0.1, 0, 1.15), 1.25, 6, 0.08), view((0.1, 0, 1.15), 1.10, 10, 0.08), 5.6)])


def st_fm_end(cam, tgt):
    piv, p = fm_kitchen()
    hug = cue("hug", "गले")
    swing(piv, [(1, 0), (int(N * 0.15), 0), (int(N * 0.35), 38), (int(hug - 14), 30), (hug - 2, 0), (N + 2, 0)])
    pink = mat("Heart", (1.0, 0.35, 0.55), 0.3, emit=2.5)
    for k, dz in enumerate((0.25, 0.55, 0.85)):
        h = heart("Heart%d" % k, SEAL + Vector((0.06, -0.10, dz - 0.80)), 0.05, pink)
        pop_in(h, hug + 2 + 5 * k, 9, size=0.05)
        move(h, [(hug + 2 + 5 * k, h.location.copy()), (N + 2, h.location + Vector((0.05, -0.05, 0.12)))])
    cuts(cam, tgt, [(1, view(HINGE + Vector((0.35, -0.2, 0.75)), 1.55, 22, 0.10), view(HINGE + Vector((0.35, -0.2, 0.75)), 1.40, 16, 0.10), 5.6),
                    (hug - 8, view(SEAL + Vector((0, 0, -0.25)), 0.75, 34, 0.04), view(SEAL + Vector((0, 0, -0.25)), 0.62, 28, 0.04), 4)])


# ------------------------------------------------------------------ UPI PIN (27 Dec 2026, make_story_fam.py upi)
PH = Vector((-0.16, ISL_Y + 0.12, ISL_TOP + 0.16))


def standing_phone(tex, loc=PH, name="UPh", s=1.5):
    p = phone(name, None, tex, s=s)
    p.location = loc
    p.rotation_euler = (math.radians(-12), 0, math.radians(8))
    box(name + "Stand", (0.06, 0.08, 0.02), (loc.x, loc.y + 0.03, ISL_TOP + 0.01), mat("StandM", (0.15, 0.15, 0.17), 0.5), None, 0.005)
    return p


def st_upi_hook(cam, tgt):
    a, b = family()
    standing_phone("upi_win")
    pin, stop = cue("PIN", "PIN"), cue("Stop", "रुको")
    chat(cam, tgt, a, b, inserts=[ins(PH, 0.30, 1, 26), ins(PH, 0.34, pin - 2, 22, -6)],
         moods={"sudha": [(1, "happy"), (stop + 4, "shock")], "beta": [(1, "worry"), (stop - 6, "shock")]})


def st_upi_key(cam, tgt):
    void((0.30, 0.12, 0.45), 0.5)
    comes, enter = cue("comes", "आते"), cue("Enter", "डाला")
    P = Vector((0, 0, 0.62))
    ph = {}
    for k, tex in enumerate(("upi_win", "upi_in", "upi_out")):
        p = phone("Big%d" % k, None, tex, s=3.6)
        p.location = P + Vector((0, -0.002 * k, 0))
        ph[tex] = p
    gone_at(ph["upi_win"], comes)
    pop_in(ph["upi_in"], comes, 6)
    gone_at(ph["upi_in"], enter)
    pop_in(ph["upi_out"], enter, 6)
    gold = mat("Coin", (0.95, 0.70, 0.15), 0.25, 1.0)
    rnd = random.Random(3)
    for k in range(14):                                              # the money leaves the account
        co = empty("Coin%d" % k, None, P)
        tube("CoinD%d" % k, [(0, -0.004, 0), (0, 0.004, 0)], 0.04, gold, co, res=24)
        f = enter + 6 + 3 * k
        pop_in(co, f, 4)
        end = P + Vector((rnd.uniform(0.7, 1.1), rnd.uniform(-0.3, 0.1), rnd.uniform(-0.4, 0.5)))
        move(co, [(1, P), (f, P), (f + 18, end)])
        move(co, [(1, (0, 0, 0)), (f + 18, (rnd.uniform(-3, 3), 0, rnd.uniform(-3, 3)))], "rotation_euler")
    cuts(cam, tgt, [(1, view(P + Vector((0, 0, 0.05)), 1.00, -6, 0.05), view(P + Vector((0, 0, 0.05)), 0.90, -2, 0.05), 5.6),
                    (enter - 4, view(P + Vector((0.12, 0, 0.05)), 1.40, 6, 0.05), view(P + Vector((0.18, 0, 0.05)), 1.30, 10, 0.05), 5.6)])


def st_upi_trick(cam, tgt):
    a, b = family()
    standing_phone("upi_qr")
    tr, np_ = cue("trick", "चाल"), cue("NPCI", "NPCI")
    no = board("NoQ", "nox", 0.07, 0.07, PH + Vector((0.12, -0.06, 0.14)), emit=0.6)
    pop_in(no, tr + 4, 8)
    chat(cam, tgt, a, b, inserts=[ins(PH, 0.36, tr - 2, 40, 6)],
         moods={"sudha": [(1, "worry")], "beta": [(1, "firm"), (np_, "calm")]})


def st_upi_1930(cam, tgt):
    a, b = family()
    standing_phone("upi_out")
    one = cue("one", "नौ")
    bd = board("Help", "s1930n", 0.20, 0.20, (0.40, -0.98, 1.06), emit=0.5)
    pop_in(bd, one - 6, 8)
    chat(cam, tgt, a, b, inserts=[ins(bd.location, 0.36, one - 4, 50)],
         moods={"sudha": [(1, "sad")], "beta": [(1, "firm")]})


def st_upi_joke(cam, tgt):
    a, b = family()
    standing_phone("upi_in")
    gr, no_ = cue("Great", "बढ़िया"), cue("pocket", "पॉकेट", nth=2)
    chat(cam, tgt, a, b, moods={"sudha": [(1, "calm"), (gr - 4, "sly"), (no_, "proud")],
                                "beta": [(1, "calm"), (no_ + 4, "shock"), (no_ + 30, "happy")]})


# ------------------------------------------------------------------ hot food in the fridge (27 Dec 2026, make_story_fam.py fridge)
POT = Vector((0.08, ISL_Y + 0.02, ISL_TOP))


def pot(loc=POT, steam=True, lid=False):
    r = empty("Pot", None, loc)
    steel = mat("PotSteel", (0.72, 0.72, 0.74), 0.22, 1.0)
    tube("PotB", [(0, 0, 0.005), (0, 0, 0.15)], 0.13, steel, r, res=40)
    torus("PotRim", 0.13, 0.008, (0, 0, 0.15), (0, 0, 0), steel, r)
    tube("PotDal", [(0, 0, 0.148), (0, 0, 0.153)], 0.122, mat("Dal", (0.55, 0.30, 0.02), 0.45, coat=0.15), r, res=40)
    if steam:
        g = gas_mat("Steam", 0.14, (0.95, 0.95, 0.97))
        s = box("SteamB", (0.15, 0.15, 0.30), (0, 0, 0.40), g, r, 0)
        gas_fade(g, [(1, 0.8), (N + 2, 0.8)])
        move(s, [(1, (0, 0, 0.32)), (N + 2, (0, 0, 0.38))])
    return r


def st_fr_hook(cam, tgt):
    a, b = family()
    pot()
    my = cue("myth", "ग़लतफ़हमी")
    chat(cam, tgt, a, b, inserts=[ins(POT + Vector((0, 0, 0.16)), 0.40, 1, 26, up=0.55)],
         moods={"sudha": [(1, "proud")], "beta": [(1, "calm"), (my - 8, "shock")]})


def st_fr_germs(cam, tgt):
    void((0.55, 0.34, 0.04), 0.5)
    four, party = cue("four", "चार"), cue("party", "पार्टी")
    box("DalWall", (1.6, 0.04, 1.2), (0, 0.06, 0.55), mat("DalBig", (0.80, 0.52, 0.06), 0.4, coat=0.3), None, 0)
    rnd = random.Random(9)
    gm = mat("GermBig", (0.12, 0.62, 0.16), 0.35, emit=0.35, coat=0.5)
    for k in range(60):                                              # bacteria doubling in the warm dal
        f = int(four + (party + 20 - four) * math.log2(1 + k) / math.log2(60))
        g = empty("Bug%d" % k, None, (rnd.uniform(-0.50, 0.50), 0.0, rnd.uniform(0.12, 0.70)))
        ball("BugB%d" % k, (0.035, 0.02, 0.022), (0, 0, 0), gm, g, seg=16, rot=(0, rnd.uniform(0, 3), 0))
        for j in range(4):
            ball("BugD%d_%d" % (k, j), 0.006, (0.03 * math.cos(j * 1.6), -0.012, 0.018 * math.sin(j * 1.6)), gm, g, seg=8)
        pop_in(g, max(2, f), 6)
        move(g, [(ff, Vector(g.location) + Vector((0.01 * math.sin(ff / 5 + k), 0, 0.01 * math.cos(ff / 6 + k)))) for ff in range(1, N + 3, 4)])
    z = board("Zone", "fr_zone", 0.50, 0.29, (0, -0.25, 0.86), emit=0.4)
    pop_in(z, four - 4, 8)
    cuts(cam, tgt, [(1, view((0, 0, 0.75), 1.30, -4, 0.05), view((0, 0, 0.72), 1.15, 2, 0.05), 5.6),
                    (party - 6, view((0.1, 0, 0.55), 0.70, 6, 0.05), view((0.1, 0, 0.55), 0.60, 8, 0.05), 5.6)])


def st_fr_rule(cam, tgt):
    a, b = family()
    pot()
    two, hot, ser = cue("leftovers", "दो"), cue("thirty", "बत्तीस"), cue("Two", "सीरियल")
    t2 = board("Two", "fr_2h", 0.22, 0.16, (-0.20, -1.0, 1.06), emit=0.5)
    t1 = board("One", "fr_1h", 0.22, 0.16, (0.20, -1.0, 1.06), emit=0.5)
    pop_in(t2, two - 4, 8)
    pop_in(t1, hot - 4, 8)
    chat(cam, tgt, a, b, inserts=follow([(Vector(t2.location), two), (Vector(t1.location), hot)], 0.40, hot + 40),
         moods={"beta": [(1, "firm")], "sudha": [(1, "calm"), (ser - 4, "shock")]}, long_s=99)


def st_fr_split(cam, tgt):
    a, b = family()
    pt = pot(steam=True)
    sp = cue("Split", "बाँट")
    gone_at(pt, sp + 4)
    for k in range(3):
        r = empty("Box%d" % k, None, (POT.x - 0.20 + 0.20 * k, POT.y, ISL_TOP + 0.05))
        box("BoxB%d" % k, (0.16, 0.12, 0.05), (0, 0, 0.025), mat("BoxClear", (0.85, 0.90, 0.95), 0.15, coat=1.0), r, 0.01)
        box("BoxD%d" % k, (0.14, 0.10, 0.006), (0, 0, 0.052), mat("Dal", (0.80, 0.52, 0.06)), r, 0.004)
        pop_in(r, sp + 4 + 4 * k, 8)
    ok = board("Cold", "fr_ok", 0.09, 0.09, (POT.x + 0.33, POT.y - 0.04, ISL_TOP + 0.10), emit=0.5)
    pop_in(ok, sp + 24, 8)
    chat(cam, tgt, a, b, inserts=[ins(POT + Vector((0.0, 0, 0.02)), 0.88, sp - 2, 46, up=0.45)],
         moods={"beta": [(1, "calm")], "sudha": [(1, "worry"), (sp + 40, "happy")]})


def st_fr_joke(cam, tgt):
    a, b = family()
    fa, ha = cue("father", "पापा"), cue("Ha", "हा")
    chat(cam, tgt, a, b, moods={"sudha": [(1, "worry"), (fa - 8, "sly")], "beta": [(1, "calm"), (ha - 4, "happy")]})


# ------------------------------------------------------------------ pressure cooker check (27 Dec 2026, make_story_fam.py cooker)
COOK = Vector((0.08, ISL_Y + 0.02, ISL_TOP))


def cooker(loc=COOK, s=1.0, name="Ck", brim=True):
    """A steel pressure cooker: body, lid, long handle, vent tube with its weight, safety plug and a dark gasket ring."""
    r = empty(name, None, loc)
    r.scale = (s, s, s)
    steel = mat("CkSteel", (0.74, 0.74, 0.76), 0.18, 1.0)
    black = mat("CkBlack", (0.03, 0.03, 0.035), 0.45)
    body = tube(name + "B", [(0, 0, 0.005), (0, 0, 0.15)], 0.115, steel, r, res=40)
    body.data.bevel_resolution = 16   # round at 3x size
    ball(name + "Lid", (0.112, 0.112, 0.030), (0, 0, 0.152), steel, r, seg=40)
    torus(name + "Gk", 0.114, 0.006, (0, 0, 0.150), (0, 0, 0), black, r)
    box(name + "H", (0.17, 0.034, 0.026), (0.20, 0, 0.165), black, r, 0.01)
    box(name + "H2", (0.08, 0.030, 0.022), (-0.15, 0, 0.150), black, r, 0.01)
    tube(name + "V", [(0, 0, 0.17), (0, 0, 0.20)], 0.007, steel, r, res=12)
    w = empty(name + "W", r, (0, 0, 0.205))
    tube(name + "WB", [(0, 0, 0), (0, 0, 0.030)], 0.017, black, w, res=20)
    ball(name + "WT", 0.012, (0, 0, 0.034), black, w, seg=16)
    tube(name + "Pl", [(0.05, -0.035, 0.170), (0.05, -0.035, 0.182)], 0.008, mat("CkPlug", (0.78, 0.66, 0.30), 0.3, 1.0), r, res=12)
    if brim:                                                         # dal bulging out under the lid edge
        dal = mat("Dal", (0.55, 0.30, 0.02), 0.45, coat=0.15)
        for k in range(7):
            a_ = k * 0.9 + 0.3
            ball(name + "Dr%d" % k, (0.020, 0.012, 0.016), (0.112 * math.cos(a_), 0.112 * math.sin(a_), 0.140), dal, r, seg=12)
    return r


def st_ck_hook(cam, tgt):
    a, b = family()
    cooker()
    st = cue("stop", "रुको")
    chat(cam, tgt, a, b, inserts=[ins(COOK + Vector((0, 0, 0.12)), 0.42, 1, 28, up=0.45),
                                  ins(COOK + Vector((0, 0, 0.17)), 0.30, st + 10, 36, 8, up=0.35)],
         moods={"sudha": [(1, "proud"), (st + 4, "shock")], "beta": [(1, "calm"), (st - 8, "shock")]})


def st_ck_parts(cam, tgt):
    void((0.62, 0.60, 0.56), 0.35)
    P = Vector((0, 0, 0.30))
    box("Plinth", (1.4, 1.0, 0.30), (0, 0.1, 0.15), mat("PlinthM", (0.80, 0.74, 0.66), 0.5), None, 0.02)
    cooker(P, 3.0, "Big", brim=False)
    wh, pl, gk = cue("whistle", "सीटी"), cue("plug", "प्लग"), cue("gasket", "गैसकेट")
    for k, (tex, f, at) in enumerate((("ck_whistle", wh, (-0.24, -0.20, 1.02)), ("ck_plug", pl, (0.31, -0.25, 0.92)),
                                       ("ck_gasket", gk, (-0.34, -0.36, 0.64)))):
        o = board("Part%d" % k, tex, 0.20, 0.20, at, emit=0.5)
        pop_in(o, max(2, f - 2), 8)
    steam = gas_mat("CkSteam", 0.0, (0.95, 0.95, 0.97))
    box("CkSteamB", (0.10, 0.10, 0.40), (0, 0, 1.30), steam, None, 0)
    gas_fade(steam, [(1, 0.0), (wh, 0.0), (wh + 10, 0.5), (pl, 0.3)])
    cuts(cam, tgt, [(1, view(Vector((0, 0, 0.75)), 1.55, -6, 0.15), view(Vector((0, 0, 0.75)), 1.42, 0, 0.15), 5.6),
                    (wh - 4, view(Vector((-0.12, -0.1, 0.98)), 0.98, -6, 0.08), view(Vector((-0.12, -0.1, 0.98)), 0.90, -2, 0.08), 5.6),
                    (pl - 4, view(Vector((0.20, -0.15, 0.88)), 0.98, 6, 0.10), view(Vector((0.20, -0.15, 0.88)), 0.90, 3, 0.10), 5.6),
                    (gk - 4, view(Vector((-0.20, -0.2, 0.70)), 1.00, -8, 0.10), view(Vector((-0.20, -0.2, 0.70)), 0.92, -4, 0.10), 5.6),
                    (gk + 50, view(Vector((0.0, -0.1, 0.82)), 2.10, 0, 0.10), view(Vector((0.0, -0.1, 0.82)), 2.00, 0, 0.10), 5.6)])


def st_ck_fill(cam, tgt):
    a, b = family()
    cooker(brim=False)
    two, rice, tw = cue("two", "दो"), cue("Rice", "चावल"), cue("twice", "पकाना")
    places = row_boards([("ck_23", two), ("ck_12", rice)], gap=0.26, s=0.19)
    chat(cam, tgt, a, b, inserts=follow(places, 0.44, tw - 6),
         moods={"beta": [(1, "firm")], "sudha": [(1, "calm"), (tw - 4, "shock")]}, long_s=99)


def st_ck_check(cam, tgt):
    a, b = family()
    cooker(brim=False)
    fo, gk = cue("force", "ज़बरदस्ती"), cue("Gasket", "गैसकेट")
    places = row_boards([("ck_force", fo), ("ck_year", gk)], gap=0.27, s=0.19)
    chat(cam, tgt, a, b, inserts=follow(places, 0.44),
         moods={"beta": [(1, "firm")], "sudha": [(1, "worry")]}, long_s=99)


def st_ck_joke(cam, tgt):
    a, b = family()
    cooker(brim=False)
    so, se = cue("someone", "कोई"), cue("Send", "भेजो")
    chat(cam, tgt, a, b, moods={"sudha": [(1, "calm"), (so - 8, "sly"), (so + 30, "proud")],
                                "beta": [(1, "calm"), (se - 20, "happy")]})


# ------------------------------------------------------------------ fake ISI helmet (27 Dec 2026, make_story_fam.py helmet)
HELM = Vector((-0.50, ISL_Y + 0.02, ISL_TOP))   # on the counter, not the glass hob


def helmet(loc=HELM, tex="hel_isi", name="Hel"):
    """A cheap open-face helmet sitting on the counter, its sticker facing the camera."""
    r = empty(name, None, loc)
    shell = mat("HelShell", (0.04, 0.24, 0.78), 0.28, coat=0.9)
    ball(name + "S", (0.12, 0.14, 0.14), (0, 0.0, 0.0), shell, r, seg=56)
    ball(name + "Pad", (0.108, 0.128, 0.128), (0, 0.0, 0.004), mat("HelPad", (0.04, 0.04, 0.05), 0.8), r, seg=32)
    ball(name + "Peak", (0.075, 0.035, 0.010), (0, -0.128, 0.095), mat("HelVis", (0.05, 0.06, 0.08), 0.15, coat=1.0), r, seg=32,
         rot=(math.radians(-30), 0, 0))
    torus(name + "Rim", 0.12, 0.008, (0, 0, 0.004), (0, 0, 0), mat("HelRim", (0.03, 0.03, 0.035), 0.5), r)
    picture(name + "Stk", tex, 0.075, 0.05, (0.0, -0.134, 0.05), rot=(math.radians(-21), 0, 0), parent=r, emit=0.05)
    return r


STK = HELM + Vector((0, -0.135, 0.05))


def st_hel_hook(cam, tgt):
    a, b = family()
    helmet()
    stk, ma = cue("ISI", "ISI"), cue("Maa", "माँ")
    chat(cam, tgt, a, b, inserts=[ins(STK + Vector((0, 0, 0.03)), 0.36, 1, 30, -8, 0.3), ins(STK, 0.20, max(34, stk - 6), 26, 0, 0.2)],
         moods={"sudha": [(1, "proud"), (ma + 20, "worry")], "beta": [(1, "calm"), (ma - 4, "sly")]})


def st_hel_law(cam, tgt):
    a, b = family()
    helmet()
    jn, th = cue("June", "जून"), cue("thousand", "रुपये")
    places = row_boards([("hel_2021", jn), ("hel_fine", th)], gap=0.30, s=0.22)
    chat(cam, tgt, a, b, inserts=follow(places, 0.46),
         moods={"beta": [(1, "firm")], "sudha": [(1, "calm"), (th + 6, "shock")]}, long_s=99)


def st_hel_cml(cam, tgt):
    void((0.22, 0.22, 0.30), 0.4)
    li, th = cue("licence", "लाइसेंस"), cue("this", "इस")
    good = board("Good", "hel_isi_ok", 0.48, 0.32, (-0.30, 0, 0.62), emit=0.5)
    bad = board("Bad", "hel_isi", 0.48, 0.32, (0.30, 0, 0.62), emit=0.5)
    pop_in(good, 2, 8)
    pop_in(bad, max(2, th - 6), 8)
    no = board("NoNum", "nox", 0.12, 0.12, (0.30, -0.04, 0.40), emit=0.6)
    pop_in(no, th + 20, 8)
    cuts(cam, tgt, [(1, view((-0.30, 0, 0.60), 0.95, -4, 0.05), view((-0.30, 0, 0.60), 0.85, 0, 0.05), 5.6),
                    (th - 8, view((0.30, 0, 0.58), 0.95, 4, 0.05), view((0.30, 0, 0.56), 0.85, 2, 0.05), 5.6),
                    (th + 40, view((0, 0, 0.58), 1.55, 0, 0.05), view((0, 0, 0.58), 1.45, 0, 0.05), 5.6)])


def st_hel_app(cam, tgt):
    a, b = family()
    standing_phone("hel_app")
    helmet(HELM + Vector((-0.05, 0.02, 0)))
    mt = cue("match", "मिलना")
    m = board("Match", "hel_match", 0.22, 0.16, (0.0, -1.0, 1.06), emit=0.5)
    pop_in(m, mt - 4, 8)
    chat(cam, tgt, a, b, inserts=[ins(PH, 0.34, 4, 40, -6), ins(Vector(m.location), 0.40, mt - 2, 40)],
         moods={"beta": [(1, "firm")], "sudha": [(1, "calm")]})


def st_hel_joke(cam, tgt):
    a, b = family()
    helmet()
    fr, se = cue("fridge", "फ्रिज"), cue("Send", "भेजो")
    chat(cam, tgt, a, b, moods={"sudha": [(1, "worry"), (fr - 20, "sly"), (fr, "proud")],
                                "beta": [(1, "calm"), (se - 24, "happy")]})


# ------------------------------------------------------------------ burn first aid (28 Dec 2026, make_story_fam.py burn)
TAWA = Vector((KAD.x, KAD.y, ISL_TOP + 0.075))
PASTE = Vector((-0.50, ISL_Y + 0.05, ISL_TOP))
SINK = Vector((0.80, 0.30, TOP))


def burn_set(people=True):
    """The kitchen with the gas lit under a tawa, a roti on it and a stack on the plate; returns (maa, son)."""
    a, b, m = oil_set(people)
    for o in list(bpy.data.objects):                                 # no kadhai, no oil, no pakodas in this film
        if o.name.startswith(("Kad", "Oil", "PlPk")):
            bpy.data.objects.remove(o, do_unlink=True)
    iron = mat("TawaIron", (0.03, 0.028, 0.026), 0.45, 0.8)
    tube("Tawa", [TAWA, TAWA + Vector((0, 0, 0.008))], 0.15, iron, None, res=48)
    box("TawaH", (0.16, 0.022, 0.012), (TAWA.x - 0.22, TAWA.y, TAWA.z + 0.006), mat("TawaWood", (0.25, 0.12, 0.05), 0.6), None, 0.004)
    roti = mat("Roti", (0.62, 0.42, 0.20), 0.7)
    spot = mat("RotiSpot", (0.30, 0.15, 0.05), 0.8)
    tube("RotiT", [TAWA + Vector((0, 0, 0.008)), TAWA + Vector((0, 0, 0.011))], 0.10, roti, None, res=40)
    rnd = random.Random(6)
    for k in range(7):                                               # brown spots on the roti
        t, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.01, 0.08)
        tube("RotiS%d" % k, [TAWA + Vector((rr * math.cos(t), rr * math.sin(t), 0.011)), TAWA + Vector((rr * math.cos(t), rr * math.sin(t), 0.0115))],
             rnd.uniform(0.008, 0.016), spot, None, res=12)
    for k in range(4):                                               # the stack on the plate
        tube("Stack%d" % k, [(0.36, ISL_Y - 0.02, ISL_TOP + 0.013 + 0.004 * k), (0.36, ISL_Y - 0.02, ISL_TOP + 0.016 + 0.004 * k)], 0.10, roti, None, res=40)
    return a, b


def paste_tube(loc=PASTE, name="Paste"):
    """A plain white toothpaste tube with a red cap and no brand, lying on the counter."""
    r = empty(name, None, loc + Vector((0, 0, 0.018)))
    tube(name + "B", [(0, 0, 0), (0.12, 0, 0)], 0.018, mat("PasteW", (0.92, 0.93, 0.95), 0.35, coat=0.6), r, res=24)
    box(name + "End", (0.012, 0.042, 0.006), (0.125, 0, 0), mat("PasteW", (0, 0, 0)), r, 0.002)
    tube(name + "Cap", [(-0.022, 0, 0), (0, 0, 0)], 0.011, mat("CapR", (0.80, 0.12, 0.08), 0.4), r, res=16)
    picture(name + "L", "bn_tube", 0.09, 0.026, (0.06, -0.0186, 0), parent=r, emit=0.05)
    return r


def sink_set():
    """The sink in the back counter with a tap that runs: returns the point where the stream meets a hand."""
    box("Sink", (0.46, 0.36, 0.02), (SINK.x, SINK.y, TOP - 0.002), mat("SinkSteel", (0.72, 0.73, 0.75), 0.2, 1.0), None, 0.02)
    tube("Drain", [SINK + Vector((0, 0, 0.008)), SINK + Vector((0, 0, 0.011))], 0.045, mat("DrainD", (0.02, 0.02, 0.02), 0.4, 0.6), None, res=24)
    for sx in (-0.23, 0.23):
        box("SinkRim%d" % (sx > 0), (0.02, 0.38, 0.03), (SINK.x + sx, SINK.y, TOP + 0.012), mat("SinkSteel", (0, 0, 0)), None, 0.005)
    steel = mat("Steel", (0.7, 0.7, 0.72), 0.25, 1.0)
    tube("Tap", [(SINK.x, SINK.y + 0.24, TOP), (SINK.x, SINK.y + 0.24, TOP + 0.30), (SINK.x, SINK.y - 0.06, TOP + 0.30),
                 (SINK.x, SINK.y - 0.06, TOP + 0.26)], 0.012, steel, None, res=12)
    water = bpy.data.materials.new("Water")
    water.use_nodes = True
    bs = water.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.80, 0.90, 1.0, 1)
    bs.inputs["Roughness"].default_value = 0.02
    bs.inputs["Transmission Weight"].default_value = 1.0
    bs.inputs["IOR"].default_value = 1.33
    out = Vector((SINK.x, SINK.y - 0.06, TOP + 0.26))
    st = tube("Stream", [out, Vector((SINK.x, SINK.y - 0.06, TOP + 0.145))], 0.007, water, None, res=12)
    tube("Runoff", [Vector((SINK.x + 0.01, SINK.y - 0.10, TOP + 0.10)), Vector((SINK.x + 0.01, SINK.y - 0.10, TOP + 0.01))], 0.004, water, None, res=10)
    rnd = random.Random(2)
    drops = mat("Drop", (0.85, 0.93, 1.0), 0.05, coat=1.0)
    for k in range(24):                                              # splashes off the hand
        d = ball("Spl%d" % k, rnd.uniform(0.003, 0.006), (out.x, out.y, out.z - 0.14), drops, None, seg=8)
        f0 = rnd.randint(1, max(2, N - 10))
        v = Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), rnd.uniform(0.0, 0.04)))
        p0 = Vector((out.x, out.y, out.z - 0.14))
        move(d, [(1, p0), (f0, p0), (f0 + 6, p0 + v), (f0 + 10, p0 + v + Vector((0, 0, -0.08)))])
        pop_in(d, f0, 2)
        gone_at(d, f0 + 10)
    return st, Vector((out.x, out.y, out.z - 0.13))


def st_burn_hook(cam, tgt):
    a, b = burn_set()
    tp = paste_tube()
    paste, no = cue("toothpaste", "टूथपेस्ट"), cue("no", "नहीं")
    touch = TAWA + Vector((-0.11, 0.13, 0.02))
    yank = Vector((-0.14, -0.52, 1.10))
    burnt = at(a, touch, (0.25, -0.85, -0.30), (0.2, 0.2, -1), "open")
    up = at(a, yank, (0.2, -0.4, 0.9), (0.3, -0.9, 0), "open")
    shake = at(a, yank + Vector((0.03, 0, -0.03)), (0.2, -0.4, 0.9), (0.3, -0.9, 0), "open")
    grab = at(a, PASTE + Vector((0.05, 0, 0.06)), (0.9, -0.3, 0), (0, -1, 0.2), "take")
    hold = at(a, PASTE + Vector((0.05, 0, 0.06)), (0.9, -0.3, 0), (0, -1, 0.2), "hold")
    lift = at(a, Vector((-0.20, -0.62, 1.02)), (0.9, -0.3, 0.1), (0, -1, 0.2), "hold")
    hands(a, "R", [(1, burnt), (5, up), (9, shake), (13, up), (17, shake), (21, up), (max(24, paste - 10), up),
                   (max(28, paste - 2), grab), (max(30, paste + 2), hold), (max(40, paste + 12), lift)])
    hands(a, "L", [(1, REST_L)])
    held(tp, [(1, "put", face(PASTE + Vector((0.05, 0, 0.018)), (1, 0, 0), (0, -1, 0))), (max(30, paste + 2), a, "R", None)])
    x = board("NoPaste", "nox", 0.08, 0.08, (-0.26, -0.70, 1.16), emit=0.6)
    pop_in(x, no + 2, 8)
    mood(a, [(1, "shock"), (paste - 4, "sly"), (no + 6, "worry")])
    mood(b, [(1, "shock"), (no, "firm")])
    gaze(a, [(1, 0.0, -0.6), (8, 0.0, 0.2), (paste - 6, -0.5, -0.6), (no + 4, 0.6, 0.0)])
    gaze(b, [(1, -0.6, -0.4), (no, -0.6, -0.05)])
    nod(a, [(1, 18, 0, 6), (6, -8, 6, 0), (12, -6, -6, 0), (paste - 6, 16, 8, 14), (no + 6, 4, 0, -20), (N, 4, 0, -18)])
    nod(b, [(1, 8, 0, 20), (no, 4, 6, 22), (no + 10, 2, -4, 20), (N, 3, 0, 18)])
    hands(b, "L", [(1, REST_L)])
    stop = ((-0.18, -0.42, 1.02), (0.0, 0.2, 1.0), (-0.3, -1, 0), "open")
    hands(b, "R", [(1, REST_R), (no - 4, stop), (N - 8, stop), (N, REST_R)])
    fa, fb = face_at(a, 8), face_at(b, no + 4)
    cuts(cam, tgt, [(1, view(TAWA + Vector((-0.08, 0.14, 0.14)), 0.52, -10, 0.55), view(TAWA + Vector((-0.08, 0.16, 0.18)), 0.58, -6, 0.55), 2.8),
                    (16, view(fa, 0.62, -14, low=0.18), view(fa, 0.56, -10, low=0.18), 4),
                    (max(20, paste - 8), view(PASTE + Vector((0.10, 0, 0.12)), 0.40, -6, 0.6), view(PASTE + Vector((0.08, 0, 0.20)), 0.44, -2, 0.6), 2.8),
                    (no - 3, view(fb, 0.62, 18, low=0.16), view(face_at(b, N), 0.56, 14, low=0.16), 4)])


def st_burn_tap(cam, tgt):
    kitchen_set(fridge=False)
    light("KeyS", (0.2, -0.9, 2.0), (SINK.x, SINK.y, TOP + 0.1), 80, 1.4, (1.0, 0.92, 0.80))
    light("RimS", (1.6, 0.9, 1.9), (SINK.x, SINK.y, TOP + 0.1), 40, 1.0, (0.78, 0.86, 1.0))
    st, wet = sink_set()
    a = toon("sudha", T.SUDHA, (SINK.x - 0.06, SINK.y - 0.46, 0), math.pi)
    breathe(a, N, period=69)
    blink(a, N, seed=5)
    tw, rt = cue("twenty", "बीस"), cue("rotis", "रोटियाँ")
    under = at(a, wet + Vector((0, 0.05, -0.012)), (0.0, 1.0, -0.15), (0, 0, -1), "open")
    hands(a, "R", [(1, under)])
    hands(a, "L", [(1, at(a, wet + Vector((0.04, -0.06, -0.05)), (0.3, 0.9, 0), (0, 0, 1), "relax"))])
    # no sign here: it sat at the frame edge, and the shot's label already says 20 MIN
    mood(a, [(1, "worry"), (rt - 6, "shock"), (rt + 30, "sad")])
    gaze(a, [(1, 0.0, -0.7), (rt - 4, -0.6, 0.0), (rt + 30, 0.0, -0.6)])
    nod(a, [(1, 22, 0, 0), (rt - 4, 6, 4, -40), (rt + 16, 4, -4, -38), (rt + 30, 20, 0, 0), (N, 22, 0, 0)])
    fa = face_at(a, rt + 4)
    cuts(cam, tgt, [(1, view(wet + Vector((0, 0, 0.02)), 0.30, 96, 0.4), view(wet + Vector((0, 0, 0.02)), 0.26, 100, 0.4), 2.8),
                    (max(8, tw - 6), view(Vector((SINK.x - 0.10, SINK.y, TOP + 0.24)), 0.62, 110, 0.15), view(Vector((SINK.x - 0.10, SINK.y, TOP + 0.24)), 0.56, 112, 0.15), 4),
                    (rt - 4, view(fa, 0.50, 120, low=0.16), view(fa, 0.46, 122, low=0.16), 4),
                    (rt + 34, view(wet + Vector((0, 0, 0.02)), 0.30, 100, 0.4), view(wet + Vector((0, 0, 0.02)), 0.26, 102, 0.4), 2.8)])


def st_burn_no(cam, tgt):
    void((0.42, 0.10, 0.06), 0.45)
    ic, oi, bu, pa, wa = cue("ice", "बर्फ़"), cue("oil", "तेल"), cue("butter", "मक्खन"), cue("toothpaste", "टूथपेस्ट"), cue("cool", "ठंडा")
    specs = (("bn_ice", ic), ("bn_oil", oi), ("bn_butter", bu), ("bn_paste", pa))
    places = []
    for k, (tex, f) in enumerate(specs):
        x = -0.48 + 0.32 * k
        o = board("No%d" % k, tex, 0.28, 0.28, (x, 0, 0.66), emit=0.5)
        pop_in(o, max(2, f - 2), 8)
        places.append((Vector((x, 0, 0.66)), f))
    ok = board("Ok", "bn_tap", 0.44, 0.33, (0, -0.20, 0.30), emit=0.5)
    pop_in(ok, max(2, wa - 4), 8)
    segs = [(1, view((-0.48, 0, 0.66), 0.60, -6, 0.05), view((-0.48, 0, 0.66), 0.54, -2, 0.05), 5.6)]
    for k, (p, f) in enumerate(places[1:], 1):
        segs.append((max(segs[-1][0] + 6, f - 4), view(p, 0.60, -4, 0.05), view(p, 0.54, 2, 0.05), 5.6))
    segs.append((max(segs[-1][0] + 6, wa - 6), view((0, -0.10, 0.52), 1.30, 0, 0.05), view((0, -0.10, 0.50), 1.20, 0, 0.05), 5.6))
    cuts(cam, tgt, segs)


def st_burn_ring(cam, tgt):
    a, b = burn_set()
    rg, cl, ho = cue("rings", "अँगूठी"), cue("clean", "साफ़"), cue("hospital", "अस्पताल")
    places = row_boards([("bn_ring", rg), ("bn_cloth", cl), ("bn_hosp", ho)], gap=0.28, s=0.22)
    chat(cam, tgt, a, b, inserts=follow(places, 0.46), moods={"beta": [(1, "firm")], "sudha": [(1, "worry"), (ho + 10, "calm")]}, long_s=99)


def st_burn_joke(cam, tgt):
    a, b = burn_set()
    ro, fi, se = cue("rotis", "रोटियाँ"), cue("fire", "फ़ायर"), cue("Send", "भेजो")
    chat(cam, tgt, a, b, inserts=[ins(TAWA + Vector((0, 0, 0.02)), 0.36, max(2, ro - 4), 24, -6, 0.8)],
         moods={"sudha": [(1, "worry"), (ro + 6, "shock"), (fi - 10, "sly"), (fi + 4, "proud")],
                "beta": [(1, "calm"), (ro - 6, "proud"), (fi + 10, "happy")]})
