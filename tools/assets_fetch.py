"""Fetch CC0 assets from Poly Haven into yt-studio-assets/polyhaven/<kind>/<id>/ (12 Dec 2026).

Why: the benchmark Shorts (Professor Of How, the chemo dive) build real rooms from asset kits; ours were code
primitives in a void. Poly Haven is CC0 (no credit needed, free for any use). Models come as .blend with their
textures beside them, HDRIs as .hdr, textures as a .blend material.

    python tools/assets_fetch.py               # the starter kit below, 2k
    python tools/assets_fetch.py yellow_onion  # one asset (kind looked up)
Skips files already on disk, so it is safe to run again.
"""
import json
import pathlib
import sys
import urllib.request

OUT = pathlib.Path(__file__).resolve().parents[2] / "yt-studio-assets" / "polyhaven"
API = "https://api.polyhaven.com"
UA = {"User-Agent": "yt-studio-asset-fetch/1.0"}
RES = "2k"

KIT = {
    # kitchen: onion tears, steel spoon vs wood
    "models": ["yellow_onion", "wooden_cutting_board", "wooden_spoon", "fish_knife", "electric_stove", "metal_jug",
               "wooden_bowl_01", "pot_enamel_01", "tea_set_01", "vintage_electric_kettle", "lemon", "food_ginger_01",
               "wicker_basket_01", "WoodenTable_01", "dining_table", "WoodenChair_01", "Shelf_01",
               # garden: first-rain smell
               "potted_plant_01", "potted_plant_02", "planter_pot_clay", "grass_medium_01", "grass_bermuda_01",
               "stone_01", "rock_moss_set_01", "dandelion_01", "celandine_01", "shrub_01"],
    "hdris": ["white_home_studio", "studio_small_03", "lythwood_room", "old_room", "cloudy_netted_nursery",
              "belfast_open_field"],
    "textures": ["brown_mud_dry", "brown_mud_02", "clay_plaster", "concrete_floor", "blue_floor_tiles_01"],
}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def save(url, path):
    if path.exists() and path.stat().st_size > 0:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    data = get(url)
    path.write_bytes(data)
    return len(data)


def fetch(kind, aid):
    files = json.loads(get(f"{API}/files/{aid}"))
    d = OUT / kind / aid
    n = 0
    if kind == "hdris":
        f = files["hdri"][RES]["hdr"]
        n += save(f["url"], d / f"{aid}_{RES}.hdr")
    else:
        blend = files["blend"][RES]["blend"]
        n += save(blend["url"], d / pathlib.Path(blend["url"]).name)
        for rel, inc in blend.get("include", {}).items():     # textures, at the relative path the .blend expects
            rel_p = pathlib.PurePosixPath(rel)
            if rel_p.is_absolute() or ".." in rel_p.parts:
                raise ValueError(f"unsafe path in {aid}: {rel}")
            n += save(inc["url"], d / rel_p)
    return n


def main():
    names = sys.argv[1:]
    jobs = [(k, a) for k, ids in KIT.items() for a in ids]
    if names:
        cat = {k: json.loads(get(f"{API}/assets?t={k}")) for k in KIT}
        jobs = [(next(k for k in cat if a in cat[k]), a) for a in names]
    total = 0
    for kind, aid in jobs:
        try:
            b = fetch(kind, aid)
            total += b
            print(f"ok   {kind:8} {aid}  {b / 1e6:.1f} MB")
        except Exception as e:                                   # one missing asset must not stop the kit
            print(f"FAIL {kind:8} {aid}  {e}")
    print(f"DONE {total / 1e6:.0f} MB new -> {OUT}")


if __name__ == "__main__":
    main()
