"""Four vertical Shorts cut from "The Secret Life Of Your Cells" (29 Nov 2026): body_ scenes, look v2, hook rules of
the 28 Nov council (myth broken in the first words, strongest frame first, 2-5 word labels, loop ending).

    python tools/blender/hero/make_shorts_body.py      # research/hero/<name>(+_hi)/script.json and <name>/shots.json
    then per Short: make_pair.py <name> init -> voices -> timings.py -> make_pair.py <name> both -> render_micro.sh
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "research" / "hero"
SENDER16 = "Sender, Fuchs & Milo 2016, PLoS Biol 14:e1002533"
SENDER21 = "Sender & Milo 2021, Nat Med 27:45"
EVANS = "Evans & Fung 1972, Microvasc Res 4:335"
KIENLE = "Kienle et al. 1996, Appl Opt 35:1151"
PURVES = "Purves et al., Neuroscience (2nd ed.)"
FIX = "Fix & Brueckner 2009, via PMC7199464"
LUGER = "Luger et al. 1997, Nature 389:251"
BIONUM = "Milo & Phillips, Cell Biology by the Numbers"
LENS = {"body_vessel": 22, "body_census": 22, "body_marrow": 24, "body_nerve": 22, "body_dna": 28, "body_nucleus": 26,
        "body_capillary": 24, "body_clot": 24}               # 9:16 is narrow: a shorter lens keeps the subject in


def S(kind, en, hi, **k):
    return dict(kind=kind, overlay="label" if "label" in k else "none", lens=LENS[kind], look="v2", **k), en, hi


SHORTS = {
    "redcells_most": dict(
        title="Most Of Your Cells Are Red Blood Cells 🩸", title_hi="आपकी ज़्यादातर कोशिकाएँ लाल रक्त कोशिकाएँ हैं 🩸",
        myth="Your body is mostly muscle, bone and brain cells.",
        truth="About 84% of your ~30 trillion human cells are red blood cells (Sender, Fuchs & Milo 2016, PLoS Biology).",
        line="About eighty four of every hundred cells in your body are red blood cells.",
        line_hi="आपके शरीर की हर सौ कोशिकाओं में से लगभग चौरासी, लाल रक्त कोशिकाएँ हैं।",
        tags=["red blood cells", "cell biology", "human body", "science", "shorts"],
        scenes=[
            S("body_vessel", "Most of your cells are red blood cells. Not muscle, not brain.",
              "आपकी ज़्यादातर कोशिकाएँ लाल रक्त कोशिकाएँ हैं। मांसपेशी नहीं, दिमाग़ नहीं।", speed=40,
              label=["MOST OF YOU", "is this"]),
            S("body_census", "Count your thirty trillion human cells. About eighty four of every hundred cells in your body are red blood cells.",
              "अपनी तीस लाख करोड़ इंसानी कोशिकाएँ गिनिए। आपके शरीर की हर सौ कोशिकाओं में से लगभग चौरासी, लाल रक्त कोशिकाएँ हैं।",
              label=["84 OF EVERY 100", "are red blood cells"], source=SENDER16),
            S("body_vessel", "Each one is a tiny bendy disc, about eight thousandths of a millimetre wide, with no nucleus inside.",
              "हर एक नन्ही लचीली तश्तरी है, लगभग आठ हज़ारवाँ millimetre चौड़ी, और उसके अंदर nucleus नहीं।",
              speed=18, count=120, label=["~7.8 MICROMETRES", "and no nucleus"], source=EVANS),
            S("body_census", "They're so small that they're only a slice of your weight. But by count, nothing comes close.",
              "वे इतनी छोटी हैं कि वज़न में उनका हिस्सा थोड़ा है। पर गिनती में कोई पास भी नहीं।"),
            S("body_marrow", "And you keep replacing them. Your body makes nearly four million new cells every second, mostly blood cells.",
              "और आप इन्हें लगातार बदलते रहते हैं। आपका शरीर हर सेकंड लगभग चालीस लाख नई कोशिकाएँ बनाता है, ज़्यादातर ख़ून की।",
              every=2, label=["~3.8 MILLION A SECOND", "mostly blood cells"], source=SENDER21),
            S("body_vessel", "So the thing you're made of most is tumbling through you right now.",
              "तो जिस चीज़ से आप सबसे ज़्यादा बने हैं, वह इस वक़्त आपके अंदर लुढ़कती हुई दौड़ रही है।", speed=44),
        ]),
    "veins_not_blue": dict(
        title="Your Veins Aren't Full Of Blue Blood 🩸", title_hi="आपकी नसों में नीला ख़ून नहीं है 🩸",
        myth="The blood in your veins is blue until it touches air.",
        truth="Blood is always red, darker when low in oxygen; veins look blue because of how skin scatters and absorbs light, the vein's depth, and colour perception (Kienle et al. 1996, Applied Optics).",
        line="Your veins look blue, but your blood is always red; it is a trick of skin and light.",
        line_hi="आपकी नसें नीली दिखती हैं, पर आपका ख़ून हमेशा लाल है; यह त्वचा और रोशनी का खेल है।",
        tags=["blood", "veins", "optics", "human body", "science", "shorts"],
        scenes=[
            S("body_vessel", "Your blood is never blue.", "आपका ख़ून कभी नीला नहीं होता।",
              speed=30, dark=True, label=["NEVER BLUE", "not even in veins"]),
            S("body_vessel", "Blood low in oxygen, heading back to your heart, is a darker red. But it is always red.",
              "कम ऑक्सीजन वाला ख़ून, जो दिल की ओर लौट रहा है, गहरा लाल होता है। पर रहता हमेशा लाल ही है।",
              speed=26, dark=True, look_back=True, label=["DARKER RED", "low in oxygen"]),
            S("body_vessel", "Packed with oxygen in an artery, the same cells just look brighter.",
              "धमनी में ऑक्सीजन से भरी, वही कोशिकाएँ बस ज़्यादा चमकीली दिखती हैं।", speed=40,
              label=["BRIGHT RED", "full of oxygen"]),
            S("body_vessel", "So why do veins look blue? A 1996 study measured how light travels through skin.",
              "तो नसें नीली क्यों दिखती हैं? 1996 की एक study ने मापा कि रोशनी त्वचा से कैसे गुज़रती है।",
              speed=24, dark=True, label=["1996 STUDY", "light through skin"], source=KIENLE),
            S("body_vessel", "Skin scatters and absorbs each colour differently, and how deep the vein sits changes what comes back.",
              "त्वचा हर रंग को अलग तरह से बिखेरती और सोखती है, और नस कितनी गहरी है, इससे बदलता है कि क्या वापस आता है।",
              speed=24, dark=True, look_back=True, label=["SKIN AND DEPTH", "change the colour"], source=KIENLE),
            S("body_vessel", "Then your eyes judge it against the skin around it, and it reads as blue.",
              "फिर आपकी आँखें उसे आसपास की त्वचा से तौलती हैं, और वह नीला लगता है।",
              speed=24, dark=True, label=["A TRICK OF LIGHT", "and of your eyes"]),
            S("body_vessel", "Your veins look blue, but your blood is always red; it is a trick of skin and light.",
              "आपकी नसें नीली दिखती हैं, पर आपका ख़ून हमेशा लाल है; यह त्वचा और रोशनी का खेल है।", speed=30, dark=True),
        ]),
    "pain_twice": dict(
        title="Why Pain Arrives Twice When You Stub Your Toe 🦶", title_hi="पैर टकराने पर दर्द दो बार क्यों आता है? 🦶",
        myth="Pain is one signal that arrives all at once.",
        truth="A stubbed toe sends a fast sharp pain on lightly myelinated A-delta fibres and a slower ache on bare C fibres (0.5-2 m/s) (Purves et al., Neuroscience).",
        line="When you stub your toe, pain arrives twice: a fast jab on quick fibres, then a slow ache on bare ones.",
        line_hi="पैर का अँगूठा टकराए तो दर्द दो बार आता है: तेज़ fibres पर तेज़ चुभन, फिर नंगे fibres पर धीमा दर्द।",
        tags=["pain", "nerves", "neuroscience", "human body", "science", "shorts"],
        scenes=[
            S("body_nerve", "One injury, two pain signals.", "एक चोट, दर्द के दो संदेश।", mode="race",
              label=["TWO PAINS", "one stubbed toe"]),
            S("body_nerve", "Stub your toe: a sharp jab first, then a slow, deep ache a moment later.",
              "पैर का अँगूठा टकराइए: पहले एक तेज़ चुभन, फिर एक पल बाद धीमा, गहरा दर्द।", mode="race",
              label=["JAB, THEN ACHE", "two separate signals"], source=PURVES),
            S("body_nerve", "The jab rides on faster fibres wrapped in myelin. The signal jumps from gap to gap.",
              "चुभन तेज़ fibres पर चलती है, जो myelin में लिपटे हैं। signal एक गैप से दूसरे तक छलाँग लगाता है।",
              mode="myelin", label=["MYELIN", "the signal jumps"], source=PURVES),
            S("body_nerve", "Those fibres carry the sharp signal at about five to thirty metres a second.",
              "ये fibres तेज़ चुभन का signal लगभग पाँच से तीस मीटर प्रति सेकंड ले जाते हैं।",
              mode="myelin", label=["~5 to 30 m/s", "the sharp-pain fibres"], source=PURVES),
            S("body_nerve", "The ache rides on thin, bare fibres. Their signal crawls at half a metre to two metres a second.",
              "धीमा दर्द पतले, नंगे fibres पर चलता है। उनका signal आधा मीटर से दो मीटर प्रति सेकंड रेंगता है।",
              mode="bare", label=["~0.5 to 2 m/s", "thin, bare fibres"], source=PURVES),
            S("body_nerve", "From your toe, that slow message can lag by a second or more.",
              "पैर के अँगूठे से, वह धीमा संदेश एक सेकंड या उससे ज़्यादा पीछे रह सकता है।", mode="race"),
            S("body_nerve", "When you stub your toe, pain arrives twice: a fast jab on quick fibres, then a slow ache on bare ones.",
              "पैर का अँगूठा टकराए तो दर्द दो बार आता है: तेज़ fibres पर तेज़ चुभन, फिर नंगे fibres पर धीमा दर्द।",
              mode="race"),
        ]),
    "dna_2m": dict(
        title="One Tiny Nucleus Holds 2 Metres Of DNA 🧬", title_hi="एक नन्हे nucleus में 2 मीटर DNA 🧬",
        myth="DNA is tiny, so there is not much of it in a cell.",
        truth="The DNA in one typical nucleated human cell is about 2 m long, wound on histone spools (146 bp in 1.65 turns each; Luger et al. 1997, Nature) and folded into a nucleus a few micrometres across.",
        line="The DNA in one typical cell of yours is about two metres long, folded into a nucleus too small to see.",
        line_hi="आपकी एक आम कोशिका का DNA लगभग दो मीटर लंबा है, और ऐसे nucleus में मुड़ा है जो दिखता भी नहीं।",
        tags=["DNA", "chromosomes", "cell biology", "genetics", "science", "shorts"],
        scenes=[
            S("body_nucleus", "One tiny nucleus holds two metres of DNA.", "एक नन्हे nucleus में दो मीटर DNA है।", dive=False,
              label=["~2 METRES", "in one nucleus"], source=BIONUM),
            S("body_nucleus", "The DNA in one typical cell of yours is about two metres long, folded into a nucleus too small to see.",
              "आपकी एक आम कोशिका का DNA लगभग दो मीटर लंबा है, और ऐसे nucleus में मुड़ा है जो दिखता भी नहीं।",
              dive=True, label=["THE NUCLEUS", "a few micrometres"], source=BIONUM),
            S("body_dna", "So it's wound around the outside of spools. Each is eight histone proteins, two of each of four kinds.",
              "इसलिए वह चरखियों के बाहर लिपटा है। हर चरखी आठ histone proteins की है, चार तरह के, हर तरह के दो।",
              mode="spool", label=["HISTONES", "8 proteins per spool"], source=LUGER),
            S("body_dna", "Each spool takes about a hundred and forty six base pairs, wrapped one and two thirds times.",
              "हर चरखी लगभग एक सौ छियालीस base pairs लेती है, जो पौने दो बार लिपटे होते हैं।",
              mode="spool", label=["146 BASE PAIRS", "1.65 turns"], source=LUGER),
            S("body_dna", "Spool after spool, like beads on a string, and then folded again and again.",
              "चरखी के बाद चरखी, जैसे धागे में मोती, और फिर बार-बार मोड़ा हुआ।", mode="string"),
            S("body_nucleus", "Two metres, packed and still readable, in almost every cell that has a nucleus.",
              "दो मीटर, ठुँसा हुआ और फिर भी पढ़ने लायक, nucleus वाली लगभग हर कोशिका में।", dive=False),
        ]),
}

HI = {
    "MOST OF YOU": "आपका ज़्यादातर हिस्सा", "is this": "यह है",
    "84 OF EVERY 100": "हर 100 में 84", "are red blood cells": "लाल रक्त कोशिकाएँ हैं",
    "~7.8 MICROMETRES": "~7.8 micrometre", "and no nucleus": "और nucleus नहीं",
    "~3.8 MILLION A SECOND": "हर सेकंड ~38 लाख", "mostly blood cells": "ज़्यादातर ख़ून की",
    "NEVER BLUE": "कभी नीला नहीं", "not even in veins": "नसों में भी नहीं",
    "DARKER RED": "गहरा लाल", "low in oxygen": "कम ऑक्सीजन में",
    "BRIGHT RED": "चमकीला लाल", "full of oxygen": "ऑक्सीजन से भरा",
    "1996 STUDY": "1996 की study", "light through skin": "त्वचा से रोशनी",
    "SKIN AND DEPTH": "त्वचा और गहराई", "change the colour": "रंग बदलते हैं",
    "A TRICK OF LIGHT": "रोशनी का खेल", "and of your eyes": "और आपकी आँखों का",
    "TWO PAINS": "दो दर्द", "one stubbed toe": "एक टकराया अँगूठा",
    "JAB, THEN ACHE": "चुभन, फिर दर्द", "two separate signals": "दो अलग signals",
    "MYELIN": "MYELIN", "the signal jumps": "signal छलाँग लगाता है",
    "UP TO ~120 m/s": "~120 m/s तक", "the fastest fibres": "सबसे तेज़ fibres",
    "~0.5 to 2 m/s": "~0.5 से 2 m/s", "thin, bare fibres": "पतले, नंगे fibres",
    "~2 METRES": "~2 मीटर", "in one nucleus": "एक nucleus में",
    "~5 to 30 m/s": "~5 से 30 m/s", "the sharp-pain fibres": "तेज़ चुभन वाले fibres",
    "THE NUCLEUS": "NUCLEUS", "a few micrometres": "कुछ micrometre",
    "HISTONES": "HISTONES", "8 proteins per spool": "हर चरखी में 8 proteins",
    "146 BASE PAIRS": "146 base pairs", "1.65 turns": "1.65 लपेट",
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
