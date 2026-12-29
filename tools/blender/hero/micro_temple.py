"""Temple Shorts for Aastha Ka Vigyan (29 Dec 2026), kinds st_tp_*: make_temple.py writes the script and the sources.

Loaded by micro_story.build(), so every story helper (cuts, view, cue, toon, hands, word3d ...) is here too.
House rules for this channel: the deities are never shown (no figures, no faces, no mannequins of them); people are
faceless mannequins at work; the chariots, logs and tools carry the story. Sizes follow the Government of Odisha
Reference Annual 2014 (Nandighosha 13.5 m high on a 34'6" = 10.5 m square base).
"""
import math
import random

from mathutils import Vector


def install(g):
    mine = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith("__") and k not in mine})


# ------------------------------------------------------------------ materials and ground
def sand():
    """The Bada Danda: a wide earth road (Poly Haven brown_mud_dry) between rows of town houses, low sun, open sky."""
    import look_test
    SC.render.film_transparent = False
    g = box("Road", (140, 140, 0.2), (0, 30, -0.1), look_test.pbr("road", "brown_mud_dry", 0.35), None, 0)
    ambient((0.42, 0.66, 1.0), 1.1)                                  # a soft cartoon sky (no photo backdrop)
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy, sd.angle, sd.color = 3.4, math.radians(2.5), (1.0, 0.88, 0.72)
    so = bpy.data.objects.new("Sun", sd)
    SC.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(-32))
    street()
    fluff()
    return g


def fluff(seed=21):
    """Cute dressing: puffy clouds high behind the street, round palm trees between the houses."""
    rnd = random.Random(seed)
    cl = mat("Cloud", (1, 1, 1), 0.9, emit=0.6)
    for k in range(7):
        c = Vector((rnd.uniform(-60, 60), rnd.uniform(95, 115), rnd.uniform(26, 42)))
        for q in range(5):
            ball("Cloud", (rnd.uniform(4, 7),) * 2 + (rnd.uniform(2.5, 4),), c + Vector((q * 4.5 - 9, 0, rnd.uniform(-1, 1.5))), cl, None, seg=20)
    trunk, leaf = mat("Trunk", (0.30, 0.18, 0.08), 0.8), mat("Leaf", (0.06, 0.45, 0.10), 0.6)
    for x, y in ((-28, 58), (-14, 60), (6, 61), (22, 59), (-29, 30), (29, 44), (-29, 8), (29, 20)):
        tube("Palm", [(x, y, 0), (x + 0.6, y, 5.5), (x + 1.2, y, 9)], 0.35, trunk, None)
        for q in range(7):
            a = 2 * math.pi * q / 7
            ball("Frond", (2.4, 0.55, 0.18), (x + 1.2 + math.cos(a) * 1.8, y + math.sin(a) * 1.8, 8.8), leaf, None, seg=16,
                 rot=(0, math.radians(22), a))


HOUSE = ((0.62, 0.48, 0.30), (0.55, 0.30, 0.18), (0.36, 0.48, 0.52), (0.70, 0.52, 0.22), (0.52, 0.40, 0.46), (0.66, 0.62, 0.52))


def street(seed=11):
    """Two- and three-storey houses: a row far behind the chariots and rows down both sides of the road."""
    rnd = random.Random(seed)
    win, rail = mat("Win", (0.05, 0.045, 0.04), 0.6), mat("Rail", (0.30, 0.22, 0.14), 0.6)

    def house(x, y, w, d, h, rot=0.0):
        r = empty("House", None, (x, y, 0))
        r.rotation_euler.z = rot
        c = HOUSE[rnd.randrange(len(HOUSE))]
        box("HouseB", (w, d, h), (0, 0, h / 2), mat("Plaster%d" % HOUSE.index(c), c, 0.9), r, 0.03)
        box("HouseTop", (w + 0.25, d + 0.25, 0.25), (0, 0, h + 0.12), mat("Parapet", (0.85, 0.83, 0.78), 0.85), r, 0.02)
        for fl in range(int(h // 3.1)):
            z = 1.8 + fl * 3.1
            for k in range(max(1, int(w // 2.2))):
                xx = -w / 2 + (k + 0.5) * w / max(1, int(w // 2.2))
                box("HWin", (0.9, 0.08, 1.2), (xx, -d / 2 - 0.02, z), win, r, 0.01)
            if fl and rnd.random() < 0.5:
                box("Balc", (w * 0.7, 0.9, 0.10), (0, -d / 2 - 0.45, z - 0.8), rail, r, 0.01)
                box("BalcR", (w * 0.7, 0.05, 0.9), (0, -d / 2 - 0.88, z - 0.35), rail, r, 0.01)
    x = -70.0
    while x < 70:                                                    # the far row, across the end of the road
        w = rnd.uniform(5, 9)
        house(x + w / 2, 64 + rnd.uniform(-1, 1), w, 8, rnd.choice((6.5, 9.6, 12.7)))
        x += w + rnd.uniform(0.2, 1.0)
    for side in (-1, 1):                                             # the side rows, facing the road
        y = -30.0
        while y < 60:
            w = rnd.uniform(5, 9)
            house(side * 34, y + w / 2, w, 8, rnd.choice((6.5, 9.6)), side * math.pi / 2)
            y += w + rnd.uniform(0.2, 1.0)


def cloth(name, rgb):
    """Festival cloth: a fine weave bump and a soft sheen, so the panels read as fabric, not paint."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, rgb, 0.82, fabric=0.8)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = 60.0, 2.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = 0.25, 0.01
    nt.links.new(wv.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m


def timber(name="Timber", dark=1.0):
    return wood(name, tuple(c * dark for c in (0.36, 0.20, 0.09)), tuple(c * dark for c in (0.46, 0.28, 0.13)), plank=False)


def iron():
    return mat("Iron", (0.06, 0.06, 0.065), 0.45, 0.85)


# ------------------------------------------------------------------ the chariot
def wheel(name, loc, R, parent, spokes=12, hubc=None):
    """A chunky wooden wheel standing in the y-z plane (axle along x), with a painted hub."""
    r = empty(name, parent, loc)
    t = timber("WheelWood", 0.85)
    torus(name + "Rim", R - 0.10, 0.13, (0, 0, 0), (0, math.pi / 2, 0), t, r)
    torus(name + "Tyre", R - 0.005, 0.04, (0, 0, 0), (0, math.pi / 2, 0), iron(), r)
    tube(name + "Hub", [(-0.26, 0, 0), (0.26, 0, 0)], 0.24, hubc or t, r, res=12)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        box(name + "Sp", (0.10, 0.08, R - 0.25), (0, math.sin(a) * (R / 2), math.cos(a) * (R / 2)), t, r, 0.03, (-a, 0, 0))
    return r


def spire_ring(r, z, n=96, p=4.0):
    """A rounded square (superellipse) of half-width r at height z."""
    out = []
    for j in range(n):
        a = 2 * math.pi * j / n
        c, s = math.cos(a), math.sin(a)
        out.append(Vector((r * math.copysign(abs(c) ** (2 / p), c), r * math.copysign(abs(s) ** (2 / p), s), z)))
    return out


def chariot(name, loc, wheels=16, height=13.5, cols=((0.80, 0.03, 0.02), (0.95, 0.62, 0.02)), stripes=12, horse=(0.92, 0.90, 0.86)):
    """One Rath Yatra chariot, cute: chunky and rounded, after the photos (29 Dec 2026). Square deck on big wheels,
    wooden steps in front, painted tiers, a frilled valance, the tall bullet-shaped canopy (mostly
    the first colour with panels of the second and cream motifs down the front), the kalasa, a spike, a wheel, a flag.
    The doorway stays curtained: the deities are not shown. Front faces -y."""
    root = empty(name, None, loc)
    B, R = 10.0, 1.25
    deck = 2.0 * R + 0.05
    t, td = timber(), timber("TimberDark", 0.7)
    ca, cb = cloth(name + "ClA", cols[0]), cloth(name + "ClB", cols[1])
    cream = mat("Cream", (0.95, 0.88, 0.70), 0.6)
    green = mat("Green", (0.0, 0.28, 0.05), 0.5)
    gold = mat("Kalasa", (0.90, 0.58, 0.10), 0.25, 1.0)
    box(name + "Beam", (B * 0.80, B * 0.92, 0.6), (0, 0, deck - 0.55), td, root, 0.12)
    box(name + "Deck", (B * 0.86, B, 0.55), (0, 0, deck), t, root, 0.18)
    for sx, sy, w, d in ((0, -B / 2, B * 0.86, 0.22), (0, B / 2, B * 0.86, 0.22), (-B * 0.43, 0, 0.22, B), (B * 0.43, 0, 0.22, B)):
        box(name + "Rail", (w, d, 0.30), (sx, sy, deck + 0.42), green, root, 0.08)   # a painted railing round the wooden deck
    for k in range(-5, 6):                                           # little railing posts with gold knobs
        for sx, sy in ((k * 0.42, -B * 0.5), (k * 0.42, B * 0.5)):
            ball(name + "Knob", 0.09, (sx * (B * 0.86 / 4.2), sy, deck + 0.62), gold, root, seg=12)
    k = wheels // 2                                                  # per side: outer and inner rows, staggered
    outer = (k + 1) // 2
    for side in (-1, 1):
        for row, cnt, dx in ((0, outer, 0.0), (1, k // 2, 0.95)):
            for j in range(cnt):
                y = -B * 0.41 + (j + 0.5 + (0.5 if row else 0)) * B * 0.82 / outer
                wheel(f"{name}W{side}{row}{j}", (side * (B * 0.43 + 0.3 - dx), y, R), R, root)
    top = deck + 0.5
    # painted tiers: pillars, a green and a yellow band, the curtained doorway
    for j in range(16):
        p = spire_ring(3.3, 0, 16, 6.0)[j]
        box(name + "Pil", (0.34, 0.34, 2.2), (p.x, p.y, top + 1.1), cb if j % 2 else green, root, 0.08)
    box(name + "T1", (7.6, 7.6, 0.40), (0, 0, top + 2.35), green, root, 0.15)
    box(name + "T2", (7.9, 7.9, 0.22), (0, 0, top + 2.66), cb, root, 0.08)
    box(name + "Curtain", (2.0, 0.14, 2.0), (0, -3.36, top + 1.0), ca, root, 0.08)
    box(name + "Lintel", (2.4, 0.16, 0.20), (0, -3.46, top + 2.05), gold, root, 0.06)
    # the frilled valance: a ring of rounded flaps in alternating colours
    z0 = top + 2.8
    for j in range(40):
        p = spire_ring(3.75, 0, 40, 3.2)[j]
        a = math.atan2(p.y, p.x)
        box(name + "Frill", (0.62, 0.12, 0.85), (p.x, p.y, z0 - 0.2), ca if j % 2 else cb, root, 0.05, (0, 0, a + math.pi / 2))
    # the bullet canopy
    Hc, Rb = height - 1.6 - z0, 3.55
    prof = lambda u: Rb * max(0.0, 1 - u ** 2.6) ** 0.62 + 0.05
    rows = [spire_ring(prof(q / 36), z0 + Hc * q / 36, 120, 3.0) for q in range(37)]
    sp = grid(name + "Canopy", rows, ca, root, closed=True)
    sp.data.materials.append(cb)
    for pl in sp.data.polygons:
        a = (math.atan2(pl.center.y, pl.center.x) + math.pi) / (2 * math.pi) * stripes
        pl.material_index = 1 if (a % 1.0) < 0.28 else 0             # wide red panels, narrow panels of the second colour
        pl.use_smooth = True
    sub = sp.modifiers.new("s", "SUBSURF")
    sub.levels = sub.render_levels = 1
    # cream motifs down the front: big round flowers with a coloured heart
    for u, s in ((0.12, 0.62), (0.40, 0.55), (0.66, 0.42)):
        r = prof(u) * 1.0
        z = z0 + Hc * u
        dz = (prof(u + 0.02) - prof(u - 0.02)) / (Hc * 0.04)
        tilt = math.atan(-dz)
        fl = empty(name + "Motif", root, (0, -r - 0.04, z))
        fl.rotation_euler = (math.pi / 2 - tilt, 0, 0)
        ball(name + "MotifA", (s, s, 0.05), (0, 0, 0), cream, fl, seg=32)
        for q in range(8):
            aa = 2 * math.pi * q / 8
            ball(name + "Petal", (s * 0.28, s * 0.28, 0.06), (math.cos(aa) * s * 0.95, math.sin(aa) * s * 0.95, 0.0), cream, fl, seg=16)
        ball(name + "MotifB", (s * 0.42, s * 0.42, 0.07), (0, 0, 0.02), cb, fl, seg=24)
    # the top: kalasa, spike, wheel, flag
    zt = z0 + Hc
    ball(name + "Kal", (0.55, 0.55, 0.50), (0, 0, zt + 0.25), gold, root, seg=32)
    ball(name + "Kal2", (0.32, 0.32, 0.30), (0, 0, zt + 0.85), gold, root, seg=24)
    tube(name + "Spike", [(0, 0, zt + 1.0), (0, 0, zt + 2.0)], 0.10, gold, root)
    torus(name + "Chakra", 0.38, 0.06, (0, 0, zt + 2.0), (math.pi / 2, 0, 0), gold, root)
    tube(name + "Pole", [(0, 0, zt + 2.0), (0, 0, zt + 3.0)], 0.045, td, root)
    fl = box(name + "Flag", (0.03, 1.2, 0.62), (0, 0.62, zt + 2.7), cb, root, 0.02)
    move(fl, [(1, (0, 0, -0.06)), (N // 2, (0, 0, 0.14)), (N + 2, (0, 0, -0.06))], "rotation_euler")
    # front: wooden steps down to the road
    for q in range(6):                                               # solid steps, each a block down to the road
        zt_ = deck + 0.25 - q * 0.45
        box(name + "Step", (2.6, 0.52, zt_), (0, -B / 2 - 0.28 - q * 0.50, zt_ / 2), t, root, 0.05)
    # 29 Dec 2026: no horses. Their colours disagree between sources (the government festival page gives dark horses to
    # Jagannatha and white to Balabhadra; news reports give the reverse), and the owner's rule is "no wrong detailing".
    return root


THREE = (("Nandighosha", 16, 13.5, ((0.62, 0.004, 0.002), (0.95, 0.52, 0.0))),      # Jagannath: red and yellow
         ("Taladhwaja", 14, 13.2, ((0.62, 0.004, 0.002), (0.0, 0.26, 0.10))),       # Balabhadra: red and bluish green
         ("Darpadalana", 12, 12.9, ((0.62, 0.004, 0.002), (0.012, 0.012, 0.015))))     # Subhadra: red and black
GAP = 14.0


PLACE = {"Taladhwaja": (-5.0, 0.0), "Darpadalana": (2.0, 17.0), "Nandighosha": (9.0, 34.0)}
MID = Vector((2.0, 17.0, 6.0))


def three():
    """The three chariots one behind another down the road, in procession order: Balabhadra's Taladhwaja leads, then
    Subhadra's Darpadalana, then Jagannath's Nandighosha (each a little to the right, so a tall frame sees all three)."""
    out = {}
    for nm, (x, y) in PLACE.items():
        _, w, h, c = next(q for q in THREE if q[0] == nm)
        out[nm] = chariot(nm, (x, y, 0), w, h, c)
    return out


# ------------------------------------------------------------------ logs, tools, carpenters
def bark():
    m = bpy.data.materials.get("Bark")
    if m:
        return m
    m = mat("Bark", (0.20, 0.13, 0.07), 0.85)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 14.0, 8.0
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.6
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m


def log(name, a, b, r):
    """A log from a to b: bark round it, pale cut wood at both ends."""
    a, b = Vector(a), Vector(b)
    tube(name, [a, b], r, bark(), None, res=4)
    end = mat("LogEnd", (0.78, 0.58, 0.34), 0.7)
    d = (b - a).normalized()
    for p, s in ((a, -1), (b, 1)):
        o = ball(name + "End", (r * 0.97, r * 0.97, 0.012), p + d * s * 0.004, end, None, seg=32)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def log_pile(c=(0, 0, 0), rows=4, L=4.2, r=0.26, seed=3):
    rnd = random.Random(seed)
    c = Vector(c)
    for q in range(rows):
        n = rows + 1 - q
        for j in range(n):
            x = (j - (n - 1) / 2) * 2.05 * r
            z = r + q * 1.75 * r
            jit = Vector((rnd.uniform(-0.03, 0.03), 0, 0))
            log("Log%d%d" % (q, j), c + Vector((x, -L / 2 + rnd.uniform(-0.2, 0.2), z)) + jit,
                c + Vector((x, L / 2 + rnd.uniform(-0.2, 0.2), z)) + jit, r * rnd.uniform(0.85, 1.05))


def mallet(parent):
    r = empty("Mallet", parent)
    t = timber("MalletWood", 0.6)
    tube("MalHandle", [(0, 0, -0.02), (0, 0, 0.22)], 0.014, t, r, res=6)
    box("MalHead", (0.11, 0.065, 0.065), (0, 0, 0.24), t, r, 0.01)
    return r


def chisel(parent):
    r = empty("Chisel", parent)
    tube("ChHandle", [(0, 0, -0.02), (0, 0, 0.11)], 0.014, timber("ChWood", 0.5), r, res=6)
    box("ChBlade", (0.024, 0.006, 0.13), (0, 0, 0.17), mat("Steel", (0.6, 0.6, 0.62), 0.25, 1.0), r, 0.002)
    return r


def chips(c, f0, n=26, seed=5):
    """Wood chips that fly from the cut, one small burst at each strike frame in f0."""
    rnd = random.Random(seed)
    m = mat("Chip", (0.80, 0.62, 0.38), 0.6)
    for k in range(n):
        f = f0[k % len(f0)]
        o = box("Chip", (0.025, 0.012, 0.004), c, m, None, 0)
        v = Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.5, -0.1), rnd.uniform(0.25, 0.6)))
        keys = [(1, Vector(c) + Vector((0, 0, -3)))]
        keys += [(f, Vector(c)), (f + 8, Vector(c) + v * 0.6), (f + 16, Vector(c) + v + Vector((0, 0, -0.9)))]
        move(o, keys)
        move(o, [(f, (0, 0, 0)), (f + 16, (rnd.uniform(3, 9), rnd.uniform(3, 9), 0))], "rotation_euler")
        for fc in curves(o.animation_data):
            for kp in fc.keyframe_points[:2]:
                kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ shots
def st_tp_rt_hook(cam, tgt):
    """Frame 1 = the strongest frame: Nandighosha from low on the road, towering against the sky."""
    sand()
    ch = three()
    new = cue("new", "नए")
    n = ch["Nandighosha"].location
    cuts(cam, tgt, [(1, view(n + Vector((0, 0, 7.6)), 19.5, 34, -0.04, 0.0), view(n + Vector((0, 0, 7.8)), 18.0, 27, -0.03, 0.0), 11),
                    (new - 2, view(MID, 36, -30, 0.40, 0.0), view(MID, 33, -26, 0.40, 0.0), 11)])


def st_tp_rt_logs(cam, tgt):
    sand()
    log_pile((0, 2.0, 0), 4)
    log_pile((-2.9, 3.4, 0), 3, 3.6, 0.24, 7)
    log_pile((3.0, 3.8, 0), 3, 3.8, 0.25, 9)
    num = cue("1072", "1072", default=0.6)
    w = word3d("1,072", (0, 0.3, 1.95), 0.50, (1.0, 0.82, 0.30), 1.6, "N1072")
    pop_in(w, num, 10)
    cuts(cam, tgt, [(1, view((0, 2.0, 0.55), 1.4, 28, 0.05), view((0, 2.0, 0.6), 1.2, 36, 0.05), 4),
                    (int(N * 0.35), view((0, 2.0, 1.4), 5.0, -10, 0.14), view((0, 2.0, 1.45), 4.6, -4, 0.14), 8)])


def st_tp_rt_carve(cam, tgt):
    sand()
    t = timber()
    for x in (-0.9, 0.9):                                            # two trestles and the log on them
        for y in (-0.18, 0.18):
            box("Trestle", (0.06, 0.06, 0.52), (x, y, 0.25), t, None, 0.01, (math.radians(12 if y > 0 else -12), 0, 0))
        box("TrTop", (0.12, 0.5, 0.07), (x, 0, 0.50), t, None, 0.01)
    log("Work", (-1.6, 0, 0.72), (1.6, 0, 0.72), 0.20)
    rnd = random.Random(4)
    for k in range(9):                                               # the carved pieces, piling up
        pk = box("Plank", (1.3, 0.22, 0.06), (1.9 + rnd.uniform(-0.05, 0.05), 0.5 + rnd.uniform(-0.06, 0.06), 0.03 + 0.062 * k), t, None, 0.008,
                 (0, 0, rnd.uniform(-0.12, 0.12)))
        pop_in(pk, 6 + int(k * (N - 30) / 9), 8)                     # the carved pieces pile up through the shot
    a = toon("beta", None, (-0.45, 0.42, 0), math.radians(15))
    b = toon("padosi", None, (0.85, 0.50, 0), math.radians(-25))
    for p in (a, b):
        hands(p, "L", [(1, REST_L)])
        nod(p, [(1, 26, 0, 0), (N + 2, 26, 0, 0)])
    cut = Vector((-0.30, -0.12, 0.88))
    hands(a, "R", [(1, REST_R)])
    hands(b, "R", [(1, REST_R)])
    m = mallet(None)                                                 # the tools rest on the log by the fresh notch
    m.location, m.rotation_euler = (0.25, -0.05, 0.93), (0, math.pi / 2, 0.3)
    c = chisel(None)
    c.location, c.rotation_euler = (-0.05, -0.08, 0.93), (0, math.pi / 2, -0.2)
    box("Notch", (0.16, 0.06, 0.05), cut + Vector((0, 0.02, 0.02)), mat("LogEnd", (0.78, 0.58, 0.34), 0.7), None, 0.01)
    strikes = list(range(8, N - 10, 16))
    chips(cut, strikes)
    nn = cue("2188", "2188", default=0.65)
    w = word3d("2,188", (0.55, 0.9, 2.15), 0.34, (1.0, 0.82, 0.30), 1.6, "N2188")
    pop_in(w, nn, 10)
    cuts(cam, tgt, [(1, view(cut + Vector((0.15, 0.1, 0.05)), 0.9, -14, 0.85), view(cut + Vector((0.15, 0.1, 0.05)), 0.8, -8, 0.85), 4),
                    (int(N * 0.42), view((0.55, 0.35, 0.85), 4.4, 4, 0.62), view((0.55, 0.35, 0.90), 4.1, 0, 0.62), 5.6)])


def st_tp_rt_three(cam, tgt):
    sand()
    ch = three()
    f16, f14, f12 = cue("16", "16"), cue("14", "14"), cue("12", "12")
    for nm, num, f, az in (("Nandighosha", "16", f16, 31), ("Taladhwaja", "14", f14, -9), ("Darpadalana", "12", f12, 23)):
        p = ch[nm].location
        a = math.radians(az)                                         # float the number towards that shot's camera
        w = word3d(num, (p.x + math.sin(a) * 9, p.y - math.cos(a) * 9, 5.2), 1.4, (1.0, 0.86, 0.30), 1.8, "W" + num)
        w.rotation_euler.z = a
        pop_in(w, f or int(N * 0.5), 10)
    nl, tl, dl = (ch[k].location for k in ("Nandighosha", "Taladhwaja", "Darpadalana"))
    cuts(cam, tgt, [(1, view(nl + Vector((0, -3, 6.8)), 19, 34, 0.04, 0.0), view(nl + Vector((0, -3, 6.8)), 18, 28, 0.04, 0.0), 11),
                    ((f14 or int(N * 0.5)) - 3, view(tl + Vector((0, -3, 6.6)), 18.5, -12, 0.04, 0.0), view(tl + Vector((0, -3, 6.6)), 17.5, -6, 0.04, 0.0), 11),
                    ((f12 or int(N * 0.75)) - 3, view(dl + Vector((0, -3, 6.4)), 18, 26, 0.04, 0.0), view(dl + Vector((0, -3, 6.4)), 17, 20, 0.04, 0.0), 11)])


def st_tp_rt_nails(cam, tgt):
    """The 'no nails' story against the record: iron straps and nail heads on a wheel and the deck beam."""
    sand()
    ch = chariot("Nandighosha", (0, 0, 0), *THREE[0][1:])
    hub = Vector((-(10.0 * 0.43 + 0.3), -10.0 * 0.41 + 0.5 * 10.0 * 0.82 / 4, 1.25))
    ir = iron()
    say, rec = cue("कहते", "कहते"), cue("लोहे", "लोहे") or int(N * 0.55)
    straps = []
    for k in range(4):                                               # iron straps round the hub and on the rim joints
        a = 2 * math.pi * k / 4 + 0.4
        o = box("Strap", (0.05, 0.10, 0.34), hub + Vector((-0.27, math.sin(a) * 0.62, math.cos(a) * 0.62)), ir, None, 0.006, (-a, 0, 0))
        straps.append(o)
    for k in range(10):
        a = 2 * math.pi * k / 10
        straps.append(ball("Nail", (0.022, 0.022, 0.010), hub + Vector((-0.275, math.sin(a) * 0.17, math.cos(a) * 0.17)), ir, None, seg=12))
        straps[-1].rotation_euler = (0, math.pi / 2, 0)
    for k in range(12):                                              # a row of nail heads along the deck beam
        straps.append(ball("BNail", (0.025, 0.025, 0.012), Vector((-4.2 - 0.02, -3.6 + 0.65 * k, 1.85)), ir, None, seg=12))
        straps[-1].rotation_euler = (0, math.pi / 2, 0)
    gl = light("Glint", hub + Vector((-2.2, -2.0, 0.8)), hub, 0.0, 0.4, (1.0, 0.95, 0.85))
    gl.data.energy = 0
    gl.data.keyframe_insert("energy", frame=max(1, rec - 4))
    gl.data.energy = 900
    gl.data.keyframe_insert("energy", frame=rec + 6)
    cuts(cam, tgt, [(1, view(hub, 2.6, -64, 0.05), view(hub, 2.3, -58, 0.05), 5.6),
                    (rec - 3, view(hub + Vector((0, 0.0, 0.05)), 1.0, -74, 0.04), view(hub + Vector((0, 0.1, 0.05)), 0.85, -70, 0.04), 4)])


def st_tp_rt_end(cam, tgt):
    """Wide on the three, pulling back to the hook's opening framing so the last frame loops into the first."""
    sand()
    ch = three()
    n = ch["Nandighosha"].location
    hook0 = view(n + Vector((0, 0, 7.6)), 19.5, 34, -0.04, 0.0)
    cuts(cam, tgt, [(1, view(MID, 33, -26, 0.40, 0.0), view(MID, 37, -30, 0.40, 0.0), 11),
                    (int(N * 0.70), view(n + Vector((0, -5.5, 7.2)), 17, -8, -0.08, 0.0), hook0, 8)])
