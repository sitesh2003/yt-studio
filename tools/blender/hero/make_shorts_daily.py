"""Three everyday-physics Shorts for 16-18 Dec (council 29 Nov 2026): straw, old window glass, steel vs wooden spoon.
One render each, two voices (make_pair). Look v2, micro_daily.py.

Facts: LibreTexts 'Extra-Long Straws' and OpenStax Chemistry 2e 8.1: the atmosphere pushes the drink; 1 atm holds
a 10.3 m water column (101,325 Pa / (1000 kg/m^3 x 9.81) = 10.3 m; ~10.3 tonnes-force per square metre).
Zanotto 1998, Am J Phys 66:392: room-temperature flow of cathedral glass would take far longer than the age of
the universe; DoITPoMS (University of Cambridge) 'the myth of flowing glass': uneven panes come from making them
(crown glass spun into discs), and not all old panes are thicker at the bottom.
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
        line="You lower the pressure in the straw, and the air around your drink pushes it up.",
        line_hi="आप स्ट्रॉ के अंदर दबाव घटाते हैं, और आपके गिलास के ऊपर की हवा पानी को ऊपर धकेलती है।",
        tags=["air pressure", "physics", "straw", "atmosphere", "science", "shorts"],
        scenes=[
            S("dy_straw", "You don't suck a drink up a straw.", "स्ट्रॉ से आप पानी ऊपर खींचते नहीं हैं।", mode="sip", rise=8.5,
              label=["YOU DON'T SUCK", "the air pushes"]),
            S("dy_straw", "Air is pressing down on your drink all the time, about ten tonnes' worth on every square metre.",
              "हवा हर समय आपके गिलास पर दबाव डाल रही है, हर वर्ग मीटर पर लगभग दस टन जितना।", mode="sip", rise=0.01,
              label=["AIR PRESSURE", "~10 tonnes per m²"], source=OSCHEM),
            S("dy_straw", "When you sip, you lower the pressure inside the straw. You take away some air. You don't pull the liquid.",
              "जब आप घूँट लेते हैं, तो स्ट्रॉ के अंदर दबाव घटा देते हैं। आप थोड़ी हवा हटाते हैं, पानी को खींचते नहीं।",
              mode="sip", rise=3.0, label=["LOWER PRESSURE", "inside the straw"]),
            S("dy_straw", "Now the air outside pushes harder than the air inside, and that push drives the drink up.",
              "अब बाहर की हवा अंदर की हवा से ज़्यादा ज़ोर से धकेलती है, और वही धक्का पानी को ऊपर चढ़ाता है।",
              mode="sip", rise=8.5, label=["THE PUSH", "from the outside air"], source=LIBRE),
            S("dy_straw", "That's why there is a limit. Even with a perfect vacuum, air can push water up only about ten metres.",
              "इसीलिए एक सीमा है। पूरा vacuum हो तब भी, हवा पानी को लगभग दस मीटर तक ही ऊपर धकेल सकती है।",
              mode="tall", lens=24, label=["~10.3 m", "the ceiling for water"], source=LIBRE),
            S("dy_straw", "About as tall as a three storey building, and not a centimetre more.",
              "लगभग तीन मंज़िला इमारत जितना, और एक centimetre भी ज़्यादा नहीं।", mode="tall", lens=24,
              label=["3 STOREYS", "then it stops"]),
            S("dy_straw", "You lower the pressure in the straw, and the air around your drink pushes it up.",
              "आप स्ट्रॉ के अंदर दबाव घटाते हैं, और आपके गिलास के ऊपर की हवा पानी को ऊपर धकेलती है।", mode="sip", rise=8.5),
        ]),
    "glass_flow": dict(
        title="Old Window Glass Isn't Slowly Flowing 🪟", title_hi="पुराने शीशे धीरे-धीरे बह नहीं रहे 🪟",
        myth="Old windows are thicker at the bottom because glass is a liquid that slowly flows down.",
        truth="Glass is an amorphous solid; at room temperature noticeable flow would take far longer than the age of the universe (Zanotto 1998, Am J Phys). Uneven panes come from how the glass was made, and not all are thicker at the bottom.",
        line="Old windows are uneven because of how the glass was made, not because glass flows.",
        line_hi="पुराने शीशे इसलिए असमान हैं क्योंकि उन्हें वैसे बनाया गया था, इसलिए नहीं कि शीशा बहता है।",
        tags=["glass", "materials science", "myth", "physics", "science", "shorts"],
        scenes=[
            S("dy_glass", "Old window glass is not slowly flowing.", "पुराना शीशा धीरे-धीरे बह नहीं रहा।", mode="window",
              label=["NOT FLOWING", "old glass is solid"]),
            S("dy_glass", "The story goes that old panes are thicker at the bottom because glass is a liquid that runs down over centuries.",
              "कहानी यह है कि पुराने शीशे नीचे से मोटे होते हैं, क्योंकि शीशा एक द्रव है जो सदियों में नीचे बहता है।",
              mode="window", label=["THE MYTH", "glass slowly runs down"]),
            S("dy_glass", "Glass is an amorphous solid. Its atoms are jumbled like a liquid's, but locked in place.",
              "शीशा एक amorphous ठोस है। उसके atoms द्रव की तरह बिखरे हैं, पर अपनी जगह जमे हुए।",
              mode="atoms", label=["AMORPHOUS SOLID", "jumbled, but locked"], source=ZAN),
            S("dy_glass", "A 1998 study worked out how long cathedral glass would take to sag noticeably at room temperature. Far longer than the age of the universe.",
              "1998 की एक study ने हिसाब लगाया कि कमरे के तापमान पर गिरजाघर का शीशा कितने समय में दिखने लायक लटकेगा। ब्रह्मांड की उम्र से भी कहीं ज़्यादा।",
              mode="atoms", label=["LONGER THAN", "the age of the universe"], source=ZAN),
            S("dy_glass", "The uneven panes come from how glass was made, spun by hand from a molten blob into a disc.",
              "असमान शीशे बनाने के तरीक़े से आते हैं, पिघले गोले को हाथ से घुमाकर एक तश्तरी बनाई जाती थी।",
              mode="crown", label=["SPUN BY HAND", "uneven from the start"], source=DOIT),
            S("dy_glass", "Glaziers often set the thick edge at the bottom. But not always: some old panes are thicker at the top.",
              "शीशा लगाने वाले अक्सर मोटा किनारा नीचे रखते थे। पर हमेशा नहीं: कुछ पुराने शीशे ऊपर से मोटे हैं।",
              mode="window", label=["THICK EDGE", "not always at the bottom"], source=DOIT),
            S("dy_glass", "Old windows are uneven because of how the glass was made, not because glass flows.",
              "पुराने शीशे इसलिए असमान हैं क्योंकि उन्हें वैसे बनाया गया था, इसलिए नहीं कि शीशा बहता है।", mode="window"),
        ]),
    "spoon_cold": dict(
        title="A Steel Spoon Isn't Colder Than A Wooden One 🥄", title_hi="स्टील का चम्मच लकड़ी से ठंडा नहीं होता 🥄",
        myth="Steel is colder than wood when both sit in the same room.",
        truth="Both sit at room temperature; steel conducts heat roughly 100 times better than wood (OpenStax College Physics Table 14.3: stainless steel 14, wood 0.08-0.16 W/m K), so it draws heat from your finger faster and feels cold.",
        line="Steel isn't colder than wood; it just carries heat away from your finger much faster.",
        line_hi="स्टील लकड़ी से ठंडा नहीं है; वह बस आपकी उँगली से गर्मी बहुत तेज़ी से ले जाता है।",
        tags=["heat", "thermal conductivity", "physics", "everyday science", "shorts"],
        scenes=[
            S("dy_spoon", "A steel spoon isn't colder than a wooden one.", "स्टील का चम्मच लकड़ी वाले से ठंडा नहीं होता।", mode="touch",
              label=["SAME TEMPERATURE", "both at room temperature"]),
            S("dy_spoon", "Leave them on the same table, and both settle to the same temperature as the room.",
              "दोनों को एक ही मेज़ पर छोड़ दीजिए, तो दोनों कमरे के तापमान पर आ जाते हैं।", mode="touch"),
            S("dy_spoon", "But touch them, and the steel feels cold. What you feel is how fast heat leaves your skin.",
              "पर छूइए, तो स्टील ठंडा लगता है। आप असल में यह महसूस करते हैं कि गर्मी आपकी त्वचा से कितनी तेज़ी से जा रही है।",
              mode="heat", label=["YOU FEEL HEAT FLOW", "not temperature"]),
            S("dy_spoon", "Steel conducts heat about a hundred times better than wood, so it pulls heat out of your fingertip fast.",
              "स्टील लकड़ी से लगभग सौ गुना बेहतर गर्मी ले जाता है, इसलिए वह आपकी उँगली से गर्मी तेज़ी से खींच लेता है।",
              mode="heat", label=["~100x BETTER", "steel vs wood"], source=OSK),
            S("dy_spoon", "Wood barely carries heat away, so the spot under your finger warms up and feels comfortable.",
              "लकड़ी मुश्किल से गर्मी ले जाती है, इसलिए उँगली के नीचे की जगह गर्म हो जाती है और आरामदायक लगती है।",
              mode="heat", label=["WOOD", "heat stays near your skin"]),
            S("dy_spoon", "It's the same reason a metal bench in the sun feels hotter than a wooden one.",
              "इसी वजह से धूप में लोहे की बेंच लकड़ी की बेंच से ज़्यादा गर्म लगती है।", mode="touch",
              label=["SAME REASON", "the hot metal bench"]),
            S("dy_spoon", "Steel isn't colder than wood; it just carries heat away from your finger much faster.",
              "स्टील लकड़ी से ठंडा नहीं है; वह बस आपकी उँगली से गर्मी बहुत तेज़ी से ले जाता है।", mode="heat"),
        ]),
}

HI = {
    "YOU DON'T SUCK": "आप खींचते नहीं", "the air pushes": "हवा धकेलती है",
    "AIR PRESSURE": "हवा का दबाव", "~10 tonnes per m²": "हर m² पर ~10 टन",
    "LOWER PRESSURE": "कम दबाव", "inside the straw": "स्ट्रॉ के अंदर",
    "THE PUSH": "धक्का", "from the outside air": "बाहर की हवा से",
    "~10.3 m": "~10.3 m", "the ceiling for water": "पानी की ऊपरी सीमा",
    "3 STOREYS": "3 मंज़िल", "then it stops": "फिर रुक जाता है",
    "NOT FLOWING": "बह नहीं रहा", "old glass is solid": "पुराना शीशा ठोस है",
    "THE MYTH": "भ्रम", "glass slowly runs down": "शीशा धीरे नीचे बहता है",
    "AMORPHOUS SOLID": "AMORPHOUS ठोस", "jumbled, but locked": "बिखरा, पर जमा हुआ",
    "LONGER THAN": "इससे भी लंबा", "the age of the universe": "ब्रह्मांड की उम्र",
    "SPUN BY HAND": "हाथ से घुमाया", "uneven from the start": "शुरू से असमान",
    "THICK EDGE": "मोटा किनारा", "not always at the bottom": "हमेशा नीचे नहीं",
    "SAME TEMPERATURE": "एक ही तापमान", "both at room temperature": "दोनों कमरे के तापमान पर",
    "YOU FEEL HEAT FLOW": "आप गर्मी का बहाव महसूस करते हैं", "not temperature": "तापमान नहीं",
    "~100x BETTER": "~100 गुना बेहतर", "steel vs wood": "स्टील बनाम लकड़ी",
    "WOOD": "लकड़ी", "heat stays near your skin": "गर्मी त्वचा के पास रहती है",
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
    print(name, len(d["scenes"]), "scenes,", sum(len(e.split()) for _, e, _ in d["scenes"]), "EN words")
