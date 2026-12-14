"""Hybrid Shorts (owner, 09 Dec 2026: "raise the blender to top notch for science part + veo for AI photorealistic";
"all new videos design it like this properly"). Veo for the real-world shots (source "veo", labelled synthetic on
upload), Blender + Cycles (micro_skin.py, look "cycles") for the science.

finger_prune - why fingers wrinkle in water. Facts checked at the source on 09 Dec 2026:
- O'Riain 1973, BMJ 3:615: fingers whose nerve is cut do not wrinkle in warm water (the wrinkle test of nerve function);
  a 1977 study (PMID 907018) found no wrinkling in 24 patients with recent complete peripheral nerve injuries.
- Wilder-Smith & Chow 2003, Microvasc Res 66:68: water and a numbing cream gave near-identical wrinkling and drop in
  digit blood flow (25 volunteers) - wrinkling is driven by vessels tightening (vasoconstriction).
- Kareklas, Nettle & Smulders 2013, Biol Lett 9:20120999: wrinkled fingers moved wet marbles faster (about 12%,
  Newcastle University press release), no difference for dry ones.
- Haseleu et al. 2014, PLoS One 9:e84949: 40 people, wrinkling did not improve handling of wet objects.
Hindi first line is a direct question (growth check 09 Dec: the best-holding Hindi openings ask the viewer).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "research" / "hero"
OR73 = "O'Riain 1973, BMJ 3:615"
WS03 = "Wilder-Smith & Chow 2003, Microvasc Res 66:68"
KA13 = "Kareklas et al. 2013, Biol Lett 9:20120999"
HA14 = "Haseleu et al. 2014, PLoS One 9:e84949"
# strider_skin (12 Dec 2026, checked at the source): Feng et al. 2007 abstract: one leg's supporting force reaches
# 152 dynes, about 15 times the total body weight; oriented needle-shaped microsetae with nanogrooves.
# Gao & Jiang 2004 abstract: oriented microsetae with fine nanogrooves (no number). Hu, Chan & Bush 2003 abstract:
# momentum goes into hemispherical vortices shed by the driving legs, not mainly capillary waves; ~1 cm, 10 dynes.
FE07 = "Feng et al. 2007, Langmuir 23:4892"
GJ04 = "Gao & Jiang 2004, Nature 432:36"
HU03 = "Hu, Chan & Bush 2003, Nature 424:663"
JB15 = "Joung & Buie 2015, Nat Commun 6:6083"
GL65 = "Gerber & Lechevalier 1965, Appl Microbiol 13:935"
NIST = "NIST Chemistry WebBook, water saturation table"
UMN = "Univ. of Minnesota Atlas of Human Cardiac Anatomy: cardiac output 4-6 L/min"
BN_RBC = "BioNumbers 108239 & 100795; Thiagarajan et al. 2021, Front Physiol"
KLEI = "Klei et al. 2017, Front Immunol 8:73"
BRAY = "Bray 2001, Cell Movements, via BioNumbers 101803"


def S(kind, en, hi, **k):
    sh = dict(kind=kind, overlay="label" if "label" in k else "none", lens=k.pop("lens", 60), **k)
    if kind == "veo":
        sh["footage"] = "veo"
    else:
        sh["look"] = "cycles"
    return sh, en, hi


SHORTS = {
    "finger_prune": dict(
        title="Wrinkly Fingers Aren't Waterlogged. Your Nerves Did It 🖐️",
        title_hi="नहाने के बाद उंगलियाँ क्यों सिकुड़ती हैं? 🖐️",
        myth="Fingers wrinkle in the bath because the skin soaks up water.",
        truth="Wrinkling is driven by nerves: blood vessels in the fingertip tighten and the pad loses volume (Wilder-Smith & Chow 2003, Microvasc Res); fingers whose nerve is cut do not wrinkle (O'Riain 1973, BMJ). Whether it helps grip is disputed: one study found wet marbles moved about 12% faster (Kareklas et al. 2013), a larger one found no difference (Haseleu et al. 2014).",
        facts=["O'Riain 1973, BMJ 3:615: denervated fingers do not wrinkle in warm water; used as a test of nerve function.",
               "Wilder-Smith & Chow 2003, Microvasc Res 66:68: water immersion and EMLA cream gave near-identical wrinkling and reduced digit blood flow in 25 volunteers.",
               "Kareklas, Nettle & Smulders 2013, Biol Lett 9:20120999: wrinkled fingers moved wet marbles faster (about 12%); no effect for dry ones.",
               "Haseleu et al. 2014, PLoS One 9:e84949: 40 participants; wrinkling did not improve handling of wet objects."],
        line="No nerve, no wrinkles. Twelve percent faster, or no help at all? Still argued.",
        line_hi="नस नहीं, तो सिलवट नहीं। पकड़ पर बहस आज भी जारी है।",
        tags=["wrinkly fingers", "pruney fingers", "nervous system", "human body", "biology", "science", "shorts"],
        scenes=[
            S("veo", "Wrinkly bath fingers aren't waterlogged. Your nerves did that.",
              "क्या उंगलियाँ पानी सोखकर सिकुड़ती हैं? नहीं, ये नसों का काम है।",
              clip="veo/finger_prune/veo_dip_wrinkle.mp4", clip_in=2.6,
              label=["NOT SOAKED", "your nerves did it"]),
            S("sk_block", "Tiny blood vessels keep your fingertip pads plump.",
              "उंगलियों के सिरे में छोटी खून की नलियाँ गद्दी भरी रखती हैं।",
              mode="relax", label=["FULL VESSELS", "a plump fingertip pad"]),
            S("sk_block", "In warm water, nerves tell them to tighten. The pad shrinks, and the skin folds.",
              "गर्म पानी में नसें इन्हें सिकोड़ देती हैं। गद्दी पिचकती है, त्वचा में सिलवटें पड़ती हैं।",
              mode="squeeze", label=["VESSELS TIGHTEN", "the skin folds"], source=WS03),
            S("sk_block", "Cut the nerve to a finger, and it stays smooth. Doctors use this as a nerve test.",
              "जिस उंगली की नस कट जाए, वो चिकनी रहती है। डॉक्टर इससे नस जाँचते हैं।",
              mode="compare", label=["NERVE CUT", "no wrinkles"], source=OR73),
            S("veo", "Better grip? One study: wet marbles moved twelve percent faster. A bigger study: no difference.",
              "पकड़ बेहतर? एक रिसर्च: गीले कंचे बारह प्रतिशत तेज़। बड़ी रिसर्च: कोई फ़र्क नहीं।",
              clip="veo/finger_prune/veo_marbles.mp4", clip_in=0.0,
              label=["12% FASTER?", "a bigger study: no"], source=KA13 + "; " + HA14),
            S("sk_block", "No nerve, no wrinkles. Twelve percent faster, or no help at all? Still argued.",
              "नस नहीं, तो सिलवट नहीं। पकड़ पर बहस आज भी जारी है।", mode="final"),
        ]),
    "strider_skin": dict(
        title="This Bug Isn't Floating. It's Standing On Water's Skin 💧",
        title_hi="ये कीड़ा पानी पर कैसे खड़ा रहता है? 💧",
        title_wiw="How Does A Water Strider Stand On Water? (Surface Tension) 💧",
        myth="Water striders float because they are so light.",
        truth="They stand on the water's surface: each foot presses a dent and surface tension pushes back. Thousands of grooved hairs trap air so the legs stay dry (Gao & Jiang 2004, Nature); one leg can support about 15 times the body weight (Feng et al. 2007, Langmuir). They row by shedding hemispherical vortices under the surface (Hu, Chan & Bush 2003, Nature).",
        facts=["Feng, Gao, Wu, Jiang & Zheng 2007, Langmuir 23:4892: the maximal supporting force of a single leg reaches 152 dynes, about 15 times the total body weight; legs carry oriented needle-shaped microsetae with nanogrooves.",
               "Gao & Jiang 2004, Nature 432:36: the legs' oriented microsetae with fine nanogrooves make them strongly water-repellent.",
               "Hu, Chan & Bush 2003, Nature 424:663: the strider (about 1 cm, 10 dynes) transfers momentum to the water mainly through hemispherical vortices shed by its driving legs, not capillary waves."],
        line="Not floating. One leg, fifteen times its weight, on water's skin.",
        line_hi="तैरता नहीं। एक पैर, पंद्रह गुना वज़न, पानी की खाल पर।",
        tags=["water strider", "surface tension", "insects", "physics", "biology", "science", "shorts"],
        scenes=[
            S("veo", "It isn't floating. It's standing on water's stretched skin.",
              "क्या ये कीड़ा तैर रहा है? नहीं, ये पानी की तनी हुई खाल पर खड़ा है।",
              clip="veo/strider_wiw/veo_strider.mp4", clip_in=0.0, clip_speed=0.78,   # the clip warps after 3.8 s
              label=["NOT FLOATING", "standing on water's skin"]),
            S("ws_pond", "Each foot presses a dent. The surface pulls back up, like a trampoline.",
              "हर पैर पानी में गड्ढा दबाता है। सतह ट्रैम्पोलिन की तरह वापस खींचती है।",
              mode="dimple", label=["A DENT, NOT A HOLE", "the surface pulls back"]),
            S("ws_leg", "Thousands of tiny grooved hairs trap air, so the water can't wet its legs.",
              "हज़ारों नन्हे खाँचेदार बाल हवा पकड़ते हैं, इसलिए पानी पैर भिगो नहीं पाता।",
              mode="hairs", label=["TRAPPED AIR", "the legs stay dry"], source=GJ04),
            S("ws_load", "One leg can hold about fifteen times the bug's weight.",
              "एक पैर कीड़े के वज़न का करीब पंद्रह गुना थाम सकता है।",
              mode="load", label=["15× ITS WEIGHT", "on one leg"], source=FE07),
            S("ws_pond", "To move, it rows, spinning little whirlpools under the surface.",
              "चलने के लिए ये चप्पू चलाता है, सतह के नीचे छोटे भँवर बनाकर।",
              mode="row", label=["HIDDEN WHIRLPOOLS", "they push it forward"], source=HU03),
            S("ws_pond", "Not floating. One leg, fifteen times its weight, on water's skin.",
              "तैरता नहीं। एक पैर, पंद्रह गुना वज़न, पानी की खाल पर।", mode="final"),
        ]),
    "petrichor": dict(
        title="Rain Has No Smell. Dry Soil Does 🌧️",
        title_hi="पहली बारिश की सोंधी खुशबू कहाँ से आती है? 🌧️",
        myth="The smell of rain comes from the rain itself.",
        truth="A drop landing on dry, porous soil traps air; bubbles rise through the drop and burst, flinging out hundreds of tiny droplets within microseconds (Joung & Buie 2015, Nat Commun; MIT, 2015). They can carry soil compounds into the air. The earthy note is geosmin, made by soil bacteria (Gerber & Lechevalier 1965, Appl Microbiol). Bear & Thomas named the smell petrichor (1964, Nature).",
        facts=["Joung & Buie 2015, Nat Commun 6:6083 (doi:10.1038/ncomms7083): raindrops on porous soil release aerosols; MIT News 14 Jan 2015: hundreds of aerosol droplets in a few microseconds, which may explain the smell of rain.",
               "Joung, Ge & Buie 2017, Nat Commun 8:14668: a single raindrop can transfer 0.01% of bacteria on the soil surface.",
               "Gerber & Lechevalier 1965, Appl Microbiol 13:935 (doi:10.1128/am.13.6.935-938.1965): geosmin, an earthy-smelling substance isolated from actinomycetes (soil bacteria).",
               "Bear & Thomas 1964, Nature 201:993: named petrichor."],
        line="Rain has no smell. One drop on dry soil throws out hundreds of tiny droplets that carry it.",
        line_hi="बारिश की कोई खुशबू नहीं। सूखी मिट्टी पर एक बूँद सैकड़ों नन्ही बूँदें उछालती है, खुशबू उन्हीं में है।",
        tags=["petrichor", "smell of rain", "geosmin", "monsoon", "rain", "science", "shorts"],
        scenes=[
            S("veo", "One raindrop on dry soil throws out hundreds of tiny droplets.",
              "सूखी मिट्टी पर एक बूँद, सैकड़ों नन्ही बूँदें उछालती है।",
              clip="veo/petrichor/veo_raindrop.mp4", clip_in=3.2,
              label=["HUNDREDS OF DROPLETS", "from one raindrop"]),
            S("pe_drop", "It traps air in the gaps of the soil, and bubbles rise through the drop.",
              "वो मिट्टी के छेदों में हवा फँसा लेती है, और बुलबुले बूँद में ऊपर उठते हैं।",
              mode="bubbles", label=["TRAPPED AIR", "bubbles rise"], source=JB15),
            S("pe_drop", "They burst within microseconds, flinging a fine mist into the air.",
              "सेकंड के लाखवें हिस्से में वो फूटते हैं, और हवा में बारीक धुंध उड़ जाती है।",
              mode="jets", label=["A FINE MIST", "in microseconds"], source=JB15),
            S("pe_mol", "That mist carries geosmin, the earthy smell made by soil bacteria.",
              "ये धुंध जियोस्मिन लाती है, मिट्टी के बैक्टीरिया की बनाई सोंधी खुशबू।",
              mode="geosmin", label=["GEOSMIN", "made by soil bacteria"], source=GL65),
            S("pe_garden", "Rain has no smell. One drop on dry soil throws out hundreds of tiny droplets that carry it.",
              "बारिश की कोई खुशबू नहीं। सूखी मिट्टी पर एक बूँद सैकड़ों नन्ही बूँदें उछालती है, खुशबू उन्हीं में है।",
              mode="sniff"),
        ]),
    "pressure_cooker": dict(
        title="Your Pressure Cooker Boils Water At 120 °C, Not 100 🍲",
        title_hi="प्रेशर कुकर में पानी 100 नहीं, 120 डिग्री पर उबलता है 🍲",
        title_wiw="Why Does Water Boil Hotter In A Pressure Cooker? (Physics) 🍲",
        myth="Water always boils at 100 °C, so a pressure cooker just traps steam.",
        truth="The boiling point rises with pressure. A cooker's weight holds about one atmosphere of extra steam pressure (about 2 bar absolute), where water boils at about 120 °C (NIST steam data: 2.0 bar = 120.2 °C; HyperPhysics: about 15 psi above atmospheric, about 121 °C).",
        facts=["NIST Chemistry WebBook, saturation properties of water: 1.0 bar absolute boils at 99.6 °C; 2.0 bar absolute at 120.21 °C.",
               "HyperPhysics, Pressure Cooker: typical venting at about 15 psi above atmospheric raises the boiling point to about 121 °C."],
        line="A pressure cooker adds about one atmosphere, so water boils at about 120 degrees, not 100.",
        line_hi="प्रेशर कुकर करीब एक वायुमंडल का दबाव जोड़ता है, इसलिए पानी 100 नहीं, करीब 120 डिग्री पर उबलता है।",
        tags=["pressure cooker", "boiling point", "steam", "kitchen science", "physics", "science", "shorts"],
        scenes=[
            S("veo", "Inside your pressure cooker, water boils at about 120 degrees.",
              "प्रेशर कुकर के अंदर पानी करीब 120 डिग्री पर उबलता है।",
              clip="veo/pressure_cooker/veo_cooker.mp4", clip_in=0.8,
              label=["120 °C, NOT 100", "inside the cooker"]),
            S("pk_cut", "In an open pot, steam escapes, and the water gets stuck at 100.",
              "खुले बर्तन में भाप निकल जाती है, और पानी 100 पर अटक जाता है।",
              mode="open", label=["OPEN POT", "stuck at 100 °C"], source=NIST),
            S("pk_cut", "Lock the lid, and the trapped steam adds about one more atmosphere of pressure.",
              "ढक्कन बंद करो, तो फँसी भाप करीब एक वायुमंडल का दबाव और जोड़ देती है।",
              mode="sealed", label=["+1 ATMOSPHERE", "steam trapped"], source=NIST),
            S("pk_mol", "That pressure pushes down on the water, so it needs more heat to boil.",
              "ये दबाव पानी को नीचे की ओर धकेलता है, इसलिए उबलने में ज़्यादा गर्मी लगती है।",
              mode="push", label=["PRESSED DOWN", "harder to boil"]),
            S("pk_kitchen", "A pressure cooker adds about one atmosphere, so water boils at about 120 degrees, not 100.",
              "एक वायुमंडल और। पानी 100 नहीं, करीब 120 डिग्री पर उबलता है।",
              mode="whistle"),
        ]),
    "rbc_trip": dict(
        title="One Red Blood Cell Travels 480 km In Its Life 🩸",
        title_hi="एक लाल रक्त कोशिका अपने जीवन में 480 किलोमीटर चलती है 🩸",
        myth="Blood just sits in your veins; a red cell barely goes anywhere.",
        truth="A red cell circulates for about 120 days and covers roughly 300 miles, about 480 km (Bray 2001, Cell Movements, via BioNumbers 101803), more than eleven marathons. At rest the heart pumps roughly the whole blood volume every minute or so (cardiac output 4 to 6 L/min). The cell is about 7.7 µm wide (BioNumbers 108239) yet squeezes through capillaries as narrow as about 3 µm (BioNumbers 100795; Thiagarajan et al. 2021). Worn-out cells are removed by macrophages, mainly in the spleen and also the liver (Klei et al. 2017, Front Immunol).",
        facts=["Bray 2001, Cell Movements (Garland), p.86, via BioNumbers 101803: a red blood cell travels about 300 miles (~480 km) during its ~120-day life.",
               "BioNumbers 108239 (Gregory, Cell Size Database): human red cell diameter 7.7 µm. BioNumbers 100795 (Rosen 1967): capillary inner diameter as small as 3 µm.",
               "Thiagarajan, Parker & Prchal 2021, Front Physiol (doi:10.3389/fphys.2021.655393): red cells deform without rupturing through capillaries ~2-4 µm wide.",
               "Klei et al. 2017, Front Immunol 8:73 (doi:10.3389/fimmu.2017.00073): after 120 days senescent red cells are removed by splenic and liver macrophages; the spleen is the primary filter.",
               "University of Minnesota Atlas of Human Cardiac Anatomy: resting cardiac output 4 to 6 L/min."],
        line="One red blood cell travels about 480 kilometres in its 120-day life.",
        line_hi="एक लाल रक्त कोशिका अपने 120 दिन के जीवन में करीब 480 किलोमीटर चलती है।",
        tags=["red blood cell", "blood", "circulation", "human body", "biology", "science", "shorts"],
        scenes=[
            S("veo", "Every red cell in this drop will travel about 480 kilometres.",
              "इस बूँद की हर लाल कोशिका करीब 480 किलोमीटर चलेगी।",
              clip="veo/rbc_trip/veo_blood.mp4", clip_in=0.5,
              label=["480 KM", "one red cell's life"]),
            S("rb_vessel", "At rest, your heart pumps your whole blood round about once a minute.",
              "आराम में भी दिल पूरा खून करीब हर मिनट घुमा देता है।",
              mode="flow", label=["ONCE A MINUTE", "round the whole body"], source=UMN),
            S("rb_vessel", "Each cell is about eight micrometres wide, yet folds through capillaries only three wide.",
              "कोशिका करीब 8 माइक्रोमीटर चौड़ी है, फिर भी 3 चौड़ी नली से मुड़कर निकलती है।",
              mode="squeeze", label=["FOLDS TO FIT", "8 µm cell, 3 µm tube"], source=BN_RBC),
            S("rb_loop", "Lap after lap for about 120 days, until the spleen retires it.",
              "120 दिन चक्कर पर चक्कर, फिर तिल्ली इसे हटा देती है।",
              mode="laps", label=["120 DAYS", "then the spleen retires it"], source=KLEI),
            S("rb_loop", "One red blood cell travels about 480 kilometres in its 120-day life.",
              "एक लाल रक्त कोशिका अपने 120 दिन के जीवन में करीब 480 किलोमीटर चलती है।",
              mode="final", label=["480 KM", "more than 11 marathons"], source=BRAY),
        ]),
}

HI = {
    "NOT SOAKED": "पानी नहीं सोखा", "your nerves did it": "ये नसों का काम है",
    "FULL VESSELS": "भरी नलियाँ", "a plump fingertip pad": "भरी-भरी गद्दी",
    "VESSELS TIGHTEN": "नलियाँ सिकुड़ती हैं", "the skin folds": "त्वचा में सिलवटें",
    "NERVE CUT": "नस कटी", "no wrinkles": "सिलवट नहीं",
    "12% FASTER?": "12% तेज़?", "a bigger study: no": "बड़ी रिसर्च: नहीं",
    "NOT FLOATING": "तैर नहीं रहा", "standing on water's skin": "पानी की खाल पर खड़ा",
    "A DENT, NOT A HOLE": "गड्ढा, छेद नहीं", "the surface pulls back": "सतह वापस खींचती है",
    "TRAPPED AIR": "फँसी हुई हवा", "the legs stay dry": "पैर सूखे रहते हैं",
    "15× ITS WEIGHT": "वज़न का 15 गुना", "on one leg": "एक पैर पर",
    "HIDDEN WHIRLPOOLS": "छिपे भँवर", "they push it forward": "ये आगे धकेलते हैं",
    "HUNDREDS OF DROPLETS": "सैकड़ों नन्ही बूँदें", "from one raindrop": "एक बूँद से",
    "TRAPPED AIR": "फँसी हुई हवा", "bubbles rise": "बुलबुले उठते हैं",
    "A FINE MIST": "बारीक धुंध", "in microseconds": "पल के लाखवें हिस्से में",
    "GEOSMIN": "जियोस्मिन", "made by soil bacteria": "मिट्टी के बैक्टीरिया से",
    "120 °C, NOT 100": "100 नहीं, 120 °C", "inside the cooker": "कुकर के अंदर",
    "OPEN POT": "खुला बर्तन", "stuck at 100 °C": "100 °C पर अटका",
    "+1 ATMOSPHERE": "+1 वायुमंडल", "steam trapped": "भाप फँसी",
    "PRESSED DOWN": "नीचे दबा", "harder to boil": "उबलना मुश्किल",
    "480 KM": "480 किलोमीटर", "one red cell's life": "एक लाल कोशिका का जीवन",
    "ONCE A MINUTE": "हर मिनट एक बार", "round the whole body": "पूरे शरीर का चक्कर",
    "FOLDS TO FIT": "मुड़कर निकलती है", "8 µm cell, 3 µm tube": "8 µm कोशिका, 3 µm नली",
    "120 DAYS": "120 दिन", "then the spleen retires it": "फिर तिल्ली हटा देती है",
    "more than 11 marathons": "11 मैराथन से ज़्यादा",
}


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


import sys
ONLY = sys.argv[1:]
for name, d in SHORTS.items():
    if ONLY and name not in ONLY:
        continue
    labels = {t for sh, _, _ in d["scenes"] for t in sh.get("label", [])}
    missing = labels - set(HI)
    assert not missing, (name, missing)
    srcs = sorted({s.strip() for sh, _, _ in d["scenes"] for s in (sh.get("source") or "").split(";") if s.strip()})
    w(H / name / "shots.json", {"shots": [sh for sh, _, _ in d["scenes"]], "hi_labels": {k: HI[k] for k in sorted(labels)}})
    for lang in ("", "_hi") + (("_wiw",) if d.get("title_wiw") else ()):
        hi = lang == "_hi"
        wiw = lang == "_wiw"
        w(H / f"{name}{lang}" / "script.json", {
            "title_options": [d["title_hi"] if hi else d["title_wiw"] if wiw else d["title"]],
            "share": {"myth": d["myth"], "truth": d["truth"], "line": d["line_hi"] if hi else d["line"]},
            "facts": d["facts"], "sources": "; ".join(srcs),
            "description": (d["line_hi"] if hi else d["line"]) + (" #shorts #hindi #science" if hi else " #shorts #physics #science" if wiw else " #shorts #science"),
            "tags": d["tags"] + (["hindi"] if hi else []),
            "scenes": [{"narration": h if hi else e} for _, e, h in d["scenes"]]})
    print(name, len(d["scenes"]), "scenes,", sum(len(e.split()) for _, e, _ in d["scenes"]), "EN words,",
          sum(len(h.split()) for _, _, h in d["scenes"]), "HI words")
