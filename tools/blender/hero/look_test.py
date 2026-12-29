"""Realistic-look trials (29 Dec 2026, owner: match the Influx Picture / That British Guy look).

Run any finished shot with LOOK_TEST=<mode> set; nothing changes when it is not set.
    list       print every mesh and its materials, then stop (to see what a scene is made of)
    mannequin  faceless porcelain-white people (no eyes, brows, lashes, teeth), Poly Haven sky light,
               soft filmic contrast, more Cycles samples and denoise
"""
import pathlib
import sys

import bpy

ASSETS = pathlib.Path(__file__).resolve().parents[4] / "yt-studio-assets" / "polyhaven"
FACE_BITS = ("Lash", "Brow", "Eye", "Iris", "Pupil", "Cornea", "Teeth", "Tooth", "Tongue", "Gum", "Dent", "Moust", "Beard", "Spark", "Bindi")
FILL = ("FilmWhite", "Iris")


def mannequin_mat():
    m = bpy.data.materials.get("Mannequin")
    if m:
        return m
    m = bpy.data.materials.new("Mannequin")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.80, 0.78, 0.75, 1)
    b.inputs["Roughness"].default_value = 0.42
    for k, v in (("Subsurface Weight", 0.12), ("Coat Weight", 0.15), ("Coat Roughness", 0.3)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.6, 0.5, 0.45)
    return m


def sky(name="lythwood_room", strength=0.9):
    d = ASSETS / "hdris" / name
    f = next(iter(sorted(d.glob("*.hdr")) + sorted(d.glob("*.exr"))), None)
    if not f:
        print("look_test: no HDRI in", d)
        return
    w = bpy.context.scene.world or bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(f), check_existing=True)
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    for l in list(bg.inputs["Color"].links):
        nt.links.remove(l)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength


def apply(mode, g):
    sc = bpy.context.scene
    if mode == "list":
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            if o.type == "MESH":
                print("OBJ", o.name, "|", ",".join(s.material.name for s in o.material_slots if s.material), "| hide", o.hide_render)
        sys.exit(0)
    if mode == "mannequin":
        mm = mannequin_mat()
        for o in bpy.data.objects:
            if o.type != "MESH":
                continue
            mats = [s.material.name for s in o.material_slots if s.material]
            if any(k in o.name for k in FILL) or any(k in n for n in mats for k in FILL):
                for s in o.material_slots:                           # eyeballs stay, in the skin's white: closed, smooth sockets
                    s.material = mm
            elif any(k in o.name for k in FACE_BITS) or any(k in n for n in mats for k in FACE_BITS):
                o.hide_render = True
            elif o.name.endswith("Skin") or any("Skin" in n for n in mats):
                for s in o.material_slots:
                    s.material = mm
                sk = o.data.shape_keys                               # a mannequin does not talk: mouth and lids held at rest
                if sk:
                    if sk.animation_data:
                        sk.animation_data_clear()
                    for kb in sk.key_blocks[1:]:
                        shut = kb.name.startswith("blink")           # lids closed: a smooth brow-to-cheek face, no blank eyeballs
                        kb.value = 1.0 if shut else 0.0
                        kb.mute = not shut
                    print("look_test: keys", [kb.name for kb in sk.key_blocks][:12])
        sky()
        sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in type(sc.view_settings).bl_rna.properties["view_transform"].enum_items] else "Filmic"
        try:
            sc.view_settings.look = "AgX - Medium High Contrast"
        except TypeError:
            pass
        if sc.render.engine == "CYCLES":
            sc.cycles.samples = max(sc.cycles.samples, 96)
            sc.cycles.use_denoising = True
