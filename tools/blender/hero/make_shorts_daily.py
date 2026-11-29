"""Three everyday-physics Shorts for 17-19 Dec (council 29 Nov 2026): straw, old window glass, steel vs wooden spoon.
One render each, two voices (make_pair). Look v2, micro_daily.py.

30 Nov 2026 growth council (ChatGPT + Gemini on our own numbers, research/council/2026-11-30.md): open on the
CONSEQUENCE already moving, claim in the first words, 6 scenes, under 28 s in BOTH languages (Hindi ran 38-40 s at
42% watched), close on one quotable line with the number in it; Hindi told like to a friend, not translated.

Facts: LibreTexts 'Extra-Long Straws' and OpenStax Chemistry 2e 8.1: the atmosphere pushes the drink; 1 atm holds
a 10.3 m water column (101,325 Pa / (1000 kg/m^3 x 9.81) = 10.3 m; ~10.3 tonnes-force per square metre).
Zanotto 1998, Am J Phys 66:392: room-temperature flow of cathedral glass would take far longer than the age of
the universe (13.8 billion years); DoITPoMS (University of Cambridge) 'the myth of flowing glass': uneven panes come
from making them (crown glass spun into discs), and not all old panes are thicker at the bottom.
OpenStax College Physics 2e Table 14.3: stainless steel 14 W/m K, wood 0.08-0.16 -> roughly 100x.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "research" / "hero"
LIBRE = "LibreTexts Chemistry: Extra-Long Straws"
OSCHEM = "OpenStax Chemistry 2e, 8.1"
ZAN = "Zanotto 1998, Am J Phys 66:392"
DOIT = "DoITPoMS, University of Cambridge"
OSK = "OpenStax College Physics 2e, Table 14.3"


def S(kind, en, hi, **k):
    return dict(kind=kind, overlay="label" if "label" in k else "none", lens=k.pop("lens", 30), look="v2", **k), en, hi


SHORTS = {
    "straw_push": dict(
        title="You Don't Suck Drinks Up A Straw 🥤", title_hi="स्ट्रॉ से आप पानी खींचते नहीं हैं 🥤",
        myth="You suck the drink up the straw.",
        truth="You lower the pressure inside the straw; the atmosphere pushing on the drink's surface drives it up, which is why even a perfect vacuum can lift water only about 10.3 m (LibreTexts; OpenStax Chemistry 2e).",
        line="You don't pull the drink. Ten tonnes of air push it.",
        line_hi="पानी आप नहीं खींचते। दस टन हवा उसे धकेलती है।",
        tags=["air pressure", "physics", "straw", "atmosphere", "science", "shorts"],
        scenes=[
            S("dy_straw", "You don't suck a drink up a straw. The air pushes it.",
              "स्ट्रॉ से आप पानी नहीं खींचते। हवा उसे धकेलती है।", mode="sip", rise=8.5,
              label=["YOU DON'T SUCK", "the air pushes"]),
            S("dy_straw", "Air presses on your drink all the time, about ten tonnes on every square metre.",
              "आपके गिलास पर हवा हर वक़्त दबाती है, हर वर्ग मीटर पर करीब दस टन।", mode="sip", rise=0.01,
              label=["AIR PRESSURE", "~10 tonnes per m²"], source=OSCHEM),
            S("dy_straw", "Sipping just lowers the pressure inside the straw.",
              "घूँट लेने से बस स्ट्रॉ के अंदर दबाव कम होता है।",
              mode="sip", rise=3.0, label=["LOWER PRESSURE", "inside the straw"]),
            S("dy_straw", "The outside air pushes harder, and drives the drink up.",
              "बाहर की हवा ज़्यादा ज़ोर से धकेलती है, और पानी ऊपर चढ़ जाता है।",
              mode="sip", rise=8.5, label=["THE PUSH", "from the outside air"], source=LIBRE),
            S("dy_straw", "So there's a limit. Even with a perfect vacuum, water stops at about ten metres. Three storeys.",
              "इसीलिए सीमा है। पूरे vacuum में भी पानी करीब दस मीटर पर रुक जाता है। तीन मंज़िल।",
              mode="tall", lens=24, label=["~10.3 m", "the ceiling for water"], source=LIBRE),
            S("dy_straw", "You don't pull the drink. Ten tonnes of air push it.",
              "पानी आप नहीं खींचते। दस टन हवा उसे धकेलती है।", mode="sip", rise=8.5),
        ]),
    "glass_flow": dict(
        title="Old Window Glass Isn't Slowly Flowing 🪟", title_hi="पुराने शीशे धीरे-धीरे बह नहीं रहे 🪟",
        myth="Old windows are thicker at the bottom because glass is a liquid that slowly flows down.",
        truth="Glass is an amorphous solid; at room temperature noticeable flow would take far longer than the age of the universe (Zanotto 1998, Am J Phys). Uneven panes come from how the glass was made, and not all are thicker at the bottom.",
        line="Glass isn't flowing. A visible sag would outlast the universe's 13.8 billion years.",
        line_hi="शीशा बहता नहीं। इतना झुकने में ब्रह्मांड के 13.8 अरब साल भी कम पड़ेंगे।",
        tags=["glass", "materials science", "myth", "physics", "science", "shorts"],
        scenes=[
            S("dy_glass", "Old window glass isn't slowly flowing. It was made uneven.",
              "पुराना शीशा धीरे-धीरे बह नहीं रहा। वो बना ही टेढ़ा था।", mode="crown",
              label=["NOT FLOWING", "old glass is solid"]),
            S("dy_glass", "The myth says glass is a liquid that sinks over centuries, so old panes get thick at the bottom.",
              "कहते हैं शीशा सदियों में नीचे खिसकता है, इसलिए पुराने शीशे नीचे से मोटे हैं।",
              mode="window", label=["THE MYTH", "glass slowly runs down"]),
            S("dy_glass", "Glass is an amorphous solid: atoms jumbled like a liquid's, but locked in place.",
              "शीशा एक amorphous ठोस है: atoms द्रव जैसे बिखरे, पर अपनी जगह जमे।",
              mode="atoms", label=["AMORPHOUS SOLID", "jumbled, but locked"], source=ZAN),
            S("dy_glass", "At room temperature, a visible sag would take longer than the age of the universe.",
              "कमरे के तापमान पर दिखने लायक झुकाव में ब्रह्मांड की उम्र से भी ज़्यादा समय लगेगा।",
              mode="atoms", label=["LONGER THAN", "the age of the universe"], source=ZAN),
            S("dy_glass", "Old panes were spun by hand from a molten blob, so they came out uneven. Some are thicker at the top.",
              "पुराने शीशे हाथ से घुमाकर बनते थे, इसलिए टेढ़े निकले। कुछ ऊपर से मोटे हैं।",
              mode="crown", label=["SPUN BY HAND", "uneven from the start"], source=DOIT),
            S("dy_glass", "Glass isn't flowing. A visible sag would outlast the universe's 13.8 billion years.",
              "शीशा बहता नहीं। इतना झुकने में ब्रह्मांड के 13.8 अरब साल भी कम पड़ेंगे।", mode="window"),
        ]),
    "spoon_cold": dict(
        title="A Steel Spoon Isn't Colder Than A Wooden One 🥄", title_hi="स्टील का चम्मच लकड़ी से ठंडा नहीं होता 🥄",
        myth="Steel is colder than wood when both sit in the same room.",
        truth="Both sit at room temperature; steel conducts heat roughly 100 times better than wood (OpenStax College Physics Table 14.3: stainless steel 14, wood 0.08-0.16 W/m K), so it draws heat from your finger faster and feels cold.",
        line="Same temperature. Steel just moves your heat a hundred times faster.",
        line_hi="तापमान एक ही है। स्टील बस आपकी गर्मी सौ गुना तेज़ी से ले जाता है।",
        tags=["heat", "thermal conductivity", "physics", "everyday science", "shorts"],
        scenes=[
            S("dy_spoon", "A steel spoon isn't colder than a wooden one. It steals your heat faster.",
              "स्टील का चम्मच लकड़ी वाले से ठंडा नहीं होता। वो बस आपकी गर्मी जल्दी चुराता है।", mode="heat",
              label=["SAME TEMPERATURE", "both at room temperature"]),
            S("dy_spoon", "On the same table, both sit at room temperature.",
              "एक ही मेज़ पर दोनों कमरे के तापमान पर रहते हैं।", mode="touch"),
            S("dy_spoon", "What you feel is heat leaving your skin, not the spoon's temperature.",
              "आप तापमान नहीं, अपनी त्वचा से जाती गर्मी महसूस करते हैं।",
              mode="heat", label=["YOU FEEL HEAT FLOW", "not temperature"]),
            S("dy_spoon", "Steel carries heat about a hundred times better than wood, so it drains your fingertip fast.",
              "स्टील लकड़ी से करीब सौ गुना बेहतर गर्मी ले जाता है, इसलिए उँगली जल्दी ठंडी लगती है।",
              mode="heat", label=["~100x BETTER", "steel vs wood"], source=OSK),
            S("dy_spoon", "That's why a metal bench in the sun feels hotter than a wooden one.",
              "इसीलिए धूप में लोहे की बेंच लकड़ी वाली से ज़्यादा गर्म लगती है।", mode="touch",
              label=["SAME REASON", "the hot metal bench"]),
            S("dy_spoon", "Same temperature. Steel just moves your heat a hundred times faster.",
              "तापमान एक ही है। स्टील बस आपकी गर्मी सौ गुना तेज़ी से ले जाता है।", mode="heat"),
        ]),
}

HI = {
    "YOU DON'T SUCK": "आप खींचते नहीं", "the air pushes": "हवा धकेलती है",
    "AIR PRESSURE": "हवा का दबाव", "~10 tonnes per m²": "हर m² पर ~10 टन",
    "LOWER PRESSURE": "कम दबाव", "inside the straw": "स्ट्रॉ के अंदर",
    "THE PUSH": "धक्का", "from the outside air": "बाहर की हवा से",
    "~10.3 m": "~10.3 m", "the ceiling for water": "पानी की ऊपरी सीमा",
    "NOT FLOWING": "बह नहीं रहा", "old glass is solid": "पुराना शीशा ठोस है",
    "THE MYTH": "भ्रम", "glass slowly runs down": "शीशा धीरे नीचे बहता है",
    "AMORPHOUS SOLID": "AMORPHOUS ठोस", "jumbled, but locked": "बिखरा, पर जमा हुआ",
    "LONGER THAN": "इससे भी लंबा", "the age of the universe": "ब्रह्मांड की उम्र",
    "SPUN BY HAND": "हाथ से घुमाया", "uneven from the start": "शुरू से असमान",
    "SAME TEMPERATURE": "एक ही तापमान", "both at room temperature": "दोनों कमरे के तापमान पर",
    "YOU FEEL HEAT FLOW": "आप गर्मी का बहाव महसूस करते हैं", "not temperature": "तापमान नहीं",
    "~100x BETTER": "~100 गुना बेहतर", "steel vs wood": "स्टील बनाम लकड़ी",
    "SAME REASON": "वही वजह", "the hot metal bench": "गर्म लोहे की बेंच",
}


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


for name, d in SHORTS.items():
    labels = {t for sh, _, _ in d["scenes"] for t in sh.get("label", [])}
    missing = labels - set(HI)
    assert not missing, (name, missing)
    srcs = sorted({sh["source"] for sh, _, _ in d["scenes"] if sh.get("source")})
    w(H / name / "shots.json", {"shots": [sh for sh, _, _ in d["scenes"]], "hi_labels": {k: HI[k] for k in sorted(labels)}})
    for lang in ("", "_hi"):
        hi = bool(lang)
        w(H / f"{name}{lang}" / "script.json", {
            "title_options": [d["title_hi"] if hi else d["title"]],
            "share": {"myth": d["myth"], "truth": d["truth"], "line": d["line_hi"] if hi else d["line"]},
            "facts": [d["truth"]], "sources": "; ".join(srcs),
            "description": (d["line_hi"] if hi else d["line"]) + (" #shorts #hindi #science" if hi else " #shorts #science"),
            "tags": d["tags"] + (["hindi"] if hi else []),
            "scenes": [{"narration": h if hi else e} for _, e, h in d["scenes"]]})
    print(name, len(d["scenes"]), "scenes,", sum(len(e.split()) for _, e, _ in d["scenes"]), "EN words,",
          sum(len(h.split()) for _, _, h in d["scenes"]), "HI words")
