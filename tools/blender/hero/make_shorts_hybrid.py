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
}

HI = {
    "NOT SOAKED": "पानी नहीं सोखा", "your nerves did it": "ये नसों का काम है",
    "FULL VESSELS": "भरी नलियाँ", "a plump fingertip pad": "भरी-भरी गद्दी",
    "VESSELS TIGHTEN": "नलियाँ सिकुड़ती हैं", "the skin folds": "त्वचा में सिलवटें",
    "NERVE CUT": "नस कटी", "no wrinkles": "सिलवट नहीं",
    "12% FASTER?": "12% तेज़?", "a bigger study: no": "बड़ी रिसर्च: नहीं",
}


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


for name, d in SHORTS.items():
    labels = {t for sh, _, _ in d["scenes"] for t in sh.get("label", [])}
    missing = labels - set(HI)
    assert not missing, (name, missing)
    srcs = sorted({s.strip() for sh, _, _ in d["scenes"] for s in (sh.get("source") or "").split(";") if s.strip()})
    w(H / name / "shots.json", {"shots": [sh for sh, _, _ in d["scenes"]], "hi_labels": {k: HI[k] for k in sorted(labels)}})
    for lang in ("", "_hi"):
        hi = lang == "_hi"
        w(H / f"{name}{lang}" / "script.json", {
            "title_options": [d["title_hi"] if hi else d["title"]],
            "share": {"myth": d["myth"], "truth": d["truth"], "line": d["line_hi"] if hi else d["line"]},
            "facts": d["facts"], "sources": "; ".join(srcs),
            "description": (d["line_hi"] if hi else d["line"]) + (" #shorts #hindi #science" if hi else " #shorts #science"),
            "tags": d["tags"] + (["hindi"] if hi else []),
            "scenes": [{"narration": h if hi else e} for _, e, h in d["scenes"]]})
    print(name, len(d["scenes"]), "scenes,", sum(len(e.split()) for _, e, _ in d["scenes"]), "EN words,",
          sum(len(h.split()) for _, _, h in d["scenes"]), "HI words")
