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
    look_test.sky("belfast_open_field", 1.0)
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy, sd.angle, sd.color = 3.4, math.radians(2.5), (1.0, 0.88, 0.72)
    so = bpy.data.objects.new("Sun", sd)
    SC.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(-32))
    street()
    return g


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
        house(x + w / 2, 42 + rnd.uniform(-1, 1), w, 8, rnd.choice((6.5, 9.6, 12.7)))
        x += w + rnd.uniform(0.2, 1.0)
    for side in (-1, 1):                                             # the side rows, facing the road
        y = -30.0
        while y < 40:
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
def wheel(name, loc, R, parent, spokes=12):
    """A wooden wheel standing in the y-z plane (axle along x)."""
    r = empty(name, parent, loc)
    t = timber("WheelWood", 0.85)
    torus(name + "Rim", R - 0.07, 0.085, (0, 0, 0), (0, math.pi / 2, 0), t, r)
    torus(name + "Tyre", R - 0.005, 0.03, (0, 0, 0), (0, math.pi / 2, 0), iron(), r)
    tube(name + "Hub", [(-0.22, 0, 0), (0.22, 0, 0)], 0.17, t, r, res=12)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        box(name + "Sp", (0.07, 0.05, R - 0.2), (0, math.sin(a) * (R / 2), math.cos(a) * (R / 2)), t, r, 0.01, (-a, 0, 0))
    return r


def spire_ring(r, z, n=96, p=4.0):
    """A rounded square (superellipse) of half-width r at height z."""
    out = []
    for j in range(n):
        a = 2 * math.pi * j / n
        c, s = math.cos(a), math.sin(a)
        out.append(Vector((r * math.copysign(abs(c) ** (2 / p), c), r * math.copysign(abs(s) ** (2 / p), s), z)))
    return out


def chariot(name, loc, wheels=16, height=13.5, cols=((0.70, 0.04, 0.03), (0.95, 0.68, 0.05)), stripes=36):
    """One Rath Yatra chariot at real size: square base 10.5 m, wheels on the two sides, a pillared deck, then the tall
    cloth-wrapped spire in its two colours, a kalasa and a flag. Front faces -y."""
    root = empty(name, None, loc)
    B, R = 10.5, 1.05
    deck = 2.0 * R + 0.15
    t, td = timber(), timber("TimberDark", 0.7)
    ca, cb = cloth(name + "ClA", cols[0]), cloth(name + "ClB", cols[1])
    box(name + "Deck", (B * 0.86, B, 0.50), (0, 0, deck), t, root, 0.04)
    box(name + "Rail", (B * 0.88, B * 1.02, 0.22), (0, 0, deck + 0.34), ca, root, 0.02)
    box(name + "Beam", (B * 0.80, B * 0.94, 0.55), (0, 0, deck - 0.5), td, root, 0.03)
    k = wheels // 2                                                  # per side: an outer row and an inner row, staggered
    outer, inner = (k + 1) // 2, k // 2
    for side in (-1, 1):
        for row, cnt, dx in ((0, outer, 0.0), (1, inner, 0.85)):
            span = B * 0.82
            for j in range(cnt):
                y = -span / 2 + (j + 0.5 + (0.5 if row else 0)) * span / outer
                wheel(f"{name}W{side}{row}{j}", (side * (B * 0.43 + 0.25 - dx), y, R), R, root)
    # the pavilion: 18 pillars on the deck under a two-tier roof
    top = deck + 0.45
    for j in range(18):
        p = spire_ring(3.4, 0, 18, 6.0)[j]
        box(name + "Pil", (0.26, 0.26, 2.3), (p.x, p.y, top + 1.15), t, root, 0.02)
    gold = mat("Kalasa", (0.85, 0.55, 0.12), 0.25, 1.0)
    box(name + "Tier1", (7.8, 7.8, 0.34), (0, 0, top + 2.4), ca, root, 0.05)
    box(name + "Tier1b", (8.2, 8.2, 0.14), (0, 0, top + 2.62), gold, root, 0.03)
    # the curtained doorway (closed: the deities are not shown)
    box(name + "Curtain", (1.9, 0.10, 2.1), (0, -3.42, top + 1.05), ca, root, 0.02)
    box(name + "DoorF", (2.3, 0.12, 0.18), (0, -3.48, top + 2.15), gold, root, 0.02)
    # the spire: a tall curved rekha shape in vertical panels of the two colours, gold bands at two heights
    z0, z1 = top + 2.7, height - 0.6
    rows = []
    for q in range(33):
        u = q / 32
        r = 2.7 * (1 - u) ** 1.25 * (1 + 0.30 * math.sin(math.pi * u)) + 0.16
        rows.append(spire_ring(r, z0 + u * (z1 - z0), p=3.2))
    sp = grid(name + "Spire", rows, ca, root, closed=True)
    sp.data.materials.append(cb)
    for pl in sp.data.polygons:
        a = math.atan2(pl.center.y, pl.center.x)
        pl.material_index = int((a + math.pi) / (2 * math.pi) * stripes) % 2
        pl.use_smooth = True
    for u in (0.30, 0.62):
        r = 2.7 * (1 - u) ** 1.25 * (1 + 0.30 * math.sin(math.pi * u)) + 0.19
        tube(name + "Band", spire_ring(r, z0 + u * (z1 - z0), 64, 3.2) + [spire_ring(r, z0 + u * (z1 - z0), 64, 3.2)[0]], 0.07, gold, root)
    ball(name + "Kal", (0.42, 0.42, 0.52), (0, 0, z1 + 0.35), gold, root, seg=32)
    ball(name + "Kal2", (0.22, 0.22, 0.30), (0, 0, z1 + 0.95), gold, root, seg=24)
    tube(name + "Pole", [(0, 0, z1 + 0.9), (0, 0, height + 1.4)], 0.04, td, root)
    fl = box(name + "Flag", (0.02, 1.3, 0.65), (0, 0.68, height + 1.0), cb, root, 0.0)
    move(fl, [(1, (0, 0, -0.05)), (N // 2, (0, 0, 0.12)), (N + 2, (0, 0, -0.05))], "rotation_euler")
    return root


THREE = (("Nandighosha", 16, 13.5, ((0.42, 0.008, 0.006), (0.80, 0.36, 0.004))),      # Jagannath: red and yellow
         ("Taladhwaja", 14, 13.2, ((0.42, 0.008, 0.006), (0.010, 0.20, 0.13))),       # Balabhadra: red and bluish green
         ("Darpadalana", 12, 12.9, ((0.42, 0.008, 0.006), (0.015, 0.015, 0.018))))    # Subhadra: red and black
GAP = 14.0


def three():
    """The three chariots in a row on the road: Taladhwaja (left), Darpadalana (middle), Nandighosha (right)? The real
    order in procession is Taladhwaja, Darpadalana, Nandighosha; here they stand side by side, left to right in that order."""
    out = {}
    for k, nm in enumerate(("Taladhwaja", "Darpadalana", "Nandighosha")):
        _, w, h, c = next(x for x in THREE if x[0] == nm)
        out[nm] = chariot(nm, ((k - 1) * GAP, 0, 0), w, h, c)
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
    tube("MalHandle", [(0, 0, -0.02), (0, 0, 0.30)], 0.016, t, r, res=6)
    box("MalHead", (0.16, 0.09, 0.09), (0, 0, 0.32), t, r, 0.01)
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
    cuts(cam, tgt, [(1, view(n + Vector((0, -5.5, 7.8)), 18.5, -16, -0.04, 0.0), view(n + Vector((0, -5.5, 8.0)), 17.0, -9, -0.03, 0.0), 11),
                    (new - 2, view((0, -5, 6.5), 30, 4, 0.05, 0.0), view((0, -5, 6.5), 27, 0, 0.05, 0.0), 11)])


def st_tp_rt_logs(cam, tgt):
    sand()
    log_pile((0, 2.0, 0), 4)
    log_pile((-2.9, 3.4, 0), 3, 3.6, 0.24, 7)
    log_pile((3.0, 3.8, 0), 3, 3.8, 0.25, 9)
    num = cue("1072", "1072", default=0.6)
    w = word3d("1,072", (0, 0.3, 2.35), 0.55, (1.0, 0.82, 0.30), 1.6, "N1072")
    pop_in(w, num, 10)
    cuts(cam, tgt, [(1, view((0, 2.0, 0.55), 1.4, 28, 0.05), view((0, 2.0, 0.6), 1.2, 36, 0.05), 4),
                    (int(N * 0.35), view((0, 2.4, 1.3), 4.6, -10, 0.12), view((0, 2.4, 1.4), 4.2, -4, 0.12), 8)])


def st_tp_rt_carve(cam, tgt):
    sand()
    t = timber()
    for x in (-0.9, 0.9):                                            # two trestles and the log on them
        for y in (-0.18, 0.18):
            box("Trestle", (0.06, 0.06, 0.78), (x, y, 0.38), t, None, 0.01, (math.radians(12 if y > 0 else -12), 0, 0))
        box("TrTop", (0.12, 0.5, 0.07), (x, 0, 0.76), t, None, 0.01)
    log("Work", (-1.6, 0, 0.98), (1.6, 0, 0.98), 0.20)
    rnd = random.Random(4)
    for k in range(9):                                               # the carved pieces, piling up
        box("Plank", (1.3, 0.22, 0.06), (2.4 + rnd.uniform(-0.05, 0.05), 0.8 + rnd.uniform(-0.06, 0.06), 0.03 + 0.062 * k), t, None, 0.008,
            (0, 0, rnd.uniform(-0.12, 0.12)))
    a = toon("beta", None, (-0.55, 0.52, 0), math.radians(25))
    b = toon("padosi", None, (0.75, 0.55, 0), math.radians(-30))
    for p in (a, b):
        hands(p, "L", [(1, REST_L)])
        nod(p, [(1, 26, 0, 0), (N + 2, 26, 0, 0)])
    cut = Vector((-0.30, 0.02, 1.19))
    hold = at(a, cut + Vector((0.0, 0.03, 0.10)), (0.15, 0.0, -1.0), (1, 0, 0))
    hands(a, "L", [(1, hold)])
    grip(a, "L", [(1, "hold")])
    c = chisel(a["arms"]["L"]["w"])
    c.location, c.rotation_euler = (0.024, -0.004, 0.10), (math.pi, 0, 0)
    up = at(a, cut + Vector((-0.05, 0.05, 0.42)), (0.4, 0, 1), (0, -1, 0))
    dn = at(a, cut + Vector((-0.02, 0.05, 0.24)), (0.6, 0, 0.3), (0, -1, 0))
    keys, strikes = [(1, up)], []
    for f in range(10, N - 6, 16):
        keys += [(f, up), (f + 6, dn)]
        strikes.append(f + 6)
    hands(a, "R", keys)
    grip(a, "R", [(1, "hold")])
    m = mallet(a["arms"]["R"]["w"])
    m.location, m.rotation_euler = (-0.024, -0.004, 0.07), (0, math.pi / 2, 0)
    hands(b, "R", [(1, REST_R)])
    chips(cut, strikes)
    nn = cue("2188", "2188", default=0.65)
    w = word3d("2,188", (0.2, 0.6, 2.25), 0.30, (1.0, 0.82, 0.30), 1.6, "N2188")
    pop_in(w, nn, 10)
    cuts(cam, tgt, [(1, view(cut + Vector((0, 0, 0.1)), 0.75, -20, 0.10), view(cut + Vector((0, 0, 0.1)), 0.65, -12, 0.10), 4),
                    (int(N * 0.42), view((0.1, 0.4, 1.15), 2.6, 12, 0.08), view((0.1, 0.4, 1.25), 2.4, 6, 0.08), 5.6)])


def st_tp_rt_three(cam, tgt):
    sand()
    ch = three()
    f16, f14, f12 = cue("16", "16"), cue("14", "14"), cue("12", "12")
    for nm, num, f in (("Nandighosha", "16", f16), ("Taladhwaja", "14", f14), ("Darpadalana", "12", f12)):
        p = ch[nm].location
        w = word3d(num, (p.x, -6.4, 3.3), 1.5, (1.0, 0.86, 0.30), 1.8, "W" + num)
        pop_in(w, f or int(N * 0.5), 10)
    nl, tl, dl = (ch[k].location for k in ("Nandighosha", "Taladhwaja", "Darpadalana"))
    cuts(cam, tgt, [(1, view(nl + Vector((0, -5, 6.8)), 17, -8, 0.04, 0.0), view(nl + Vector((0, -5, 6.8)), 16, -3, 0.04, 0.0), 11),
                    ((f14 or int(N * 0.5)) - 3, view(tl + Vector((0, -5, 6.6)), 16.5, 6, 0.04, 0.0), view(tl + Vector((0, -5, 6.6)), 15.5, 2, 0.04, 0.0), 11),
                    ((f12 or int(N * 0.75)) - 3, view(dl + Vector((0, -5, 6.4)), 16, -4, 0.04, 0.0), view(dl + Vector((0, -5, 6.4)), 15, 0, 0.04, 0.0), 11)])


def st_tp_rt_nails(cam, tgt):
    """The 'no nails' story against the record: iron straps and nail heads on a wheel and the deck beam."""
    sand()
    ch = chariot("Nandighosha", (0, 0, 0), *THREE[0][1:])
    hub = Vector((-(10.5 * 0.43 + 0.25), -10.5 * 0.82 / 2 + 0.5 * 10.5 * 0.82 / 4, 1.05))
    ir = iron()
    say, rec = cue("कहते", "कहते"), cue("लोहे", "लोहे") or int(N * 0.55)
    straps = []
    for k in range(4):                                               # iron straps round the hub and on the rim joints
        a = 2 * math.pi * k / 4 + 0.4
        o = box("Strap", (0.05, 0.10, 0.34), hub + Vector((-0.23, math.sin(a) * 0.62, math.cos(a) * 0.62)), ir, None, 0.006, (-a, 0, 0))
        straps.append(o)
    for k in range(10):
        a = 2 * math.pi * k / 10
        straps.append(ball("Nail", (0.022, 0.022, 0.010), hub + Vector((-0.235, math.sin(a) * 0.17, math.cos(a) * 0.17)), ir, None, seg=12))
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
    hook0 = view(n + Vector((0, -5.5, 7.8)), 18.5, -16, -0.04, 0.0)
    cuts(cam, tgt, [(1, view((0, -5, 6.5), 31, 0, 0.06, 0.0), view((0, -5, 6.5), 34, -3, 0.06, 0.0), 11),
                    (int(N * 0.70), view(n + Vector((0, -5.5, 7.2)), 17, -8, -0.08, 0.0), hook0, 8)])
