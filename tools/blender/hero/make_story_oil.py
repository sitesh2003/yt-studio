"""Kadhai oil (26 Dec 2026): Maa and her son in the kitchen, one family story with a laughing end, Hindi and English.

    python tools/blender/hero/make_story_oil.py en|hi   # writes research/hero/oil_kadhai[_hi]/{script,spec}.json

Owner, 26 Dec 2026: "can we keep 1 to 2 mins short and can we keep a laughing cliff hanger at the end for fun" (after the
Lumenet kadhi Short: a mother and son argue in a 3D kitchen, real lab numbers, a family joke to close). The two cuts are
rendered separately so each cast's lips follow its own language.

Facts, read 26 Dec 2026:
- FSSAI fixed a limit of 25 per cent Total Polar Compounds (TPC) beyond which vegetable oil shall not be used (FSS Licensing and Registration First Amendment Regulations 2017; FSSAI press notes, fssai.gov.in).
- Oil that has developed TPC over 25 per cent shall not be topped up with fresh oil (FSSAI guidance note on used cooking oil, as reported on fssai.gov.in).
- Using the same oil repeatedly for frying forms total polar compounds and makes the oil unfit to eat beyond certain limits (FSSAI guidance note on used cooking oil, Nov 2018, FnBnews copy on fssai.gov.in).
- Households: filter the oil after frying once and use it later for curry; use it within a day or two (same guidance note).
- Discard used oil when blue-grey smoke appears, a tough foam forms, it turns dark or murky, or its consistency changes (same guidance note).
- Small food businesses: do not use the same oil more than three times (same guidance note).
- Never pour used oil into drains; sell it to authorised collectors who turn it into biodiesel (same guidance note; FSSAI RUCO).
- Toxic aldehydes in fried food rise as the frying oil is reused more times (review, Frontiers in Nutrition 2021, doi 10.3389/fnut.2021.711640).
Not said: any disease named as caused by home reuse, a household number of reuses as law, anything about a brand.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
D = ROOT / "research" / "hero" / ("oil_kadhai_hi" if LANG == "hi" else "oil_kadhai")
FSSAI = "FSSAI, used cooking oil guidance and TPC limit (fssai.gov.in)"
FRONT = "Frontiers in Nutrition, 2021 (review on frying oil aldehydes)"

LINE_HI = "पोलर कंपाउंड पच्चीस प्रतिशत से ऊपर, तो वो तेल खाने में इस्तेमाल नहीं हो सकता।"
LINE_EN = "Once polar compounds pass twenty-five percent, that oil must not be used for food."

# kind, Hindi lines, English lines, label (English key), extra
SCENES = [
    ("st_oil_hook",
     [("beta", "माँ! ये वही तेल है ना, जो तीन दिन से कड़ाही में पड़ा है?"),
      ("sudha", "हाँ तो? पुराने तेल में पकौड़े और कुरकुरे बनते हैं।")],
     [("beta", "Maa! Isn't that the same oil that's been sitting in the kadhai for three days?"),
      ("sudha", "So? Old oil makes crispier pakodas.")],
     ["3-DAY-OLD OIL", "fourth fry"], {"source": FSSAI}),
    ("st_oil_inside",
     [("beta", "हर बार गरम करने पर, तेल के अणु टूटते हैं। उनसे बनते हैं पोलर कंपाउंड। और हर बार दोबारा तलने पर, "
               "खाने में ज़हरीले ऐल्डिहाइड भी बढ़ते जाते हैं।")],
     [("beta", "Every time you heat it, the oil molecules break apart. They turn into polar compounds. "
               "And every time you fry in it again, toxic aldehydes in the food go up too.")],
     ["EVERY REHEAT", "molecules break"], {"source": FRONT}),
    ("st_oil_meter",
     [("beta", "इसीलिए FSSAI का नियम है। " + LINE_HI),
      ("sudha", "तो थोड़ा नया तेल मिला दूँ?"),
      ("beta", "वो भी मना है, माँ।")],
     [("beta", "That's why FSSAI has a rule. " + LINE_EN),
      ("sudha", "So I'll just top it up with fresh oil?"),
      ("beta", "That's not allowed either, Maa.")],
     ["25% LIMIT", "then it's out"], {"source": FSSAI}),
    ("st_oil_signs",
     [("beta", "घर पर कैसे पहचानें? नीला-धूसर धुआँ, गाढ़ा झाग, या तेल काला और गंदला। ये दिखे, तो तेल बदलो।")],
     [("beta", "How do you tell at home? Blue-grey smoke, thick foam, or oil gone dark and murky. See that, change the oil.")],
     ["CHANGE IT IF", "smoke, foam, dark"], {"source": FSSAI}),
    ("st_oil_reuse",
     [("sudha", "तो बचा हुआ तेल फेंक दूँ?"),
      ("beta", "नहीं माँ। एक बार तलने के बाद छान लो, और एक-दो दिन में सब्ज़ी या दाल में ख़त्म करो। बस उसमें बार-बार मत तलो।")],
     [("sudha", "So I throw the leftover oil away?"),
      ("beta", "No, Maa. After one fry, strain it, and finish it in sabzi or dal within a day or two. Just don't keep frying in it.")],
     ["FRY ONCE", "strain, use in 1-2 days"], {"source": FSSAI}),
    ("st_oil_drain",
     [("beta", "और नाली में कभी मत डालना। इकट्ठा किए पुराने तेल से बायोडीज़ल बनता है।")],
     [("beta", "And never pour it down the drain. Collected old oil gets turned into biodiesel.")],
     ["NOT THE DRAIN", "it becomes biodiesel"], {"source": FSSAI}),
    ("st_oil_joke",
     [("sudha", "मतलब मेरे पकौड़ों के तेल से ट्रक चलेगा?"),
      ("beta", "हाँ माँ!"),
      ("sudha", "ठीक है। पर ये आख़िरी पकौड़ा, ट्रक को नहीं मिलेगा!"),
      ("beta", "ये वीडियो उस घर में भेजो, जहाँ कड़ाही का तेल कभी ख़त्म नहीं होता।")],
     [("sudha", "So my pakoda oil is going to run a truck?"),
      ("beta", "Yes, Maa!"),
      ("sudha", "Fine. But this last pakoda? The truck isn't getting it!"),
      ("beta", "Send this to the home where the kadhai oil never runs out.")],
     ["FRY ONCE", "25% = OUT"], {"source": FSSAI}),
]

HI = {"3-DAY-OLD OIL": "3 दिन पुराना तेल", "fourth fry": "चौथी बार तलना", "EVERY REHEAT": "हर बार गरम करने पर",
      "molecules break": "अणु टूटते हैं", "25% LIMIT": "25% की सीमा", "then it's out": "फिर तेल बाहर",
      "CHANGE IT IF": "तेल बदलो अगर", "smoke, foam, dark": "धुआँ, झाग, काला रंग", "FRY ONCE": "एक बार तलो",
      "strain, use in 1-2 days": "छानो, 1-2 दिन में खत्म", "NOT THE DRAIN": "नाली में नहीं",
      "it becomes biodiesel": "बनता है बायोडीज़ल", "25% = OUT": "25% = बाहर"}


def main():
    D.mkdir(parents=True, exist_ok=True)
    hi = LANG == "hi"
    line = LINE_HI if hi else LINE_EN
    title = ("Kadhai Ka Tel Baar Baar? Ye 25% Wala Rule Jaan Lo 😨" if hi else
             "Still Frying In The Same Oil? Your Kadhai Has A 25% Limit 😨")
    sources = ("FSSAI: limit of 25% Total Polar Compounds in used vegetable oil (FSS Licensing and Registration First Amendment "
               "Regulations 2017) and guidance note on handling and disposal of used cooking oil (Nov 2018), fssai.gov.in; "
               "review on aldehydes in repeatedly used frying oil, Frontiers in Nutrition 2021, doi:10.3389/fnut.2021.711640. "
               "Read 26 Dec 2026.")
    steps_hi = ["एक बार तलो, फिर छानो", "1-2 दिन में सब्ज़ी या दाल में", "धुआँ, झाग, काला: बदलो", "नाली में कभी नहीं"]
    steps_en = ["Fry once, then strain", "Use it in sabzi or dal in 1-2 days", "Smoke, foam, dark: change it", "Never down the drain"]
    script = {
        "made": "2026-12-26",
        "title_options": [title],
        "flow": True,
        "length_test": {"cap_s": 95, "why": "owner 26 Dec 2026: 1-2 min Shorts with a laughing end; the playlist's family "
                        "kitchen Shorts (Lumenet 45 s, 3D Wala Guru 79-88 s at 3-17M views) need the time for a real argument"},
        "share": {"myth": "Frying again and again in the same oil is fine, and old oil even makes crispier pakodas.",
                  "truth": "Every reheat breaks the oil into polar compounds; FSSAI bars oil above 25% polar compounds, and "
                           "toxic aldehydes in fried food rise with each reuse (Frontiers in Nutrition 2021).",
                  "line": line},
        "reach": {"stake": "Your own kadhai tonight: the oil your family's pakodas fry in may already be past the limit",
                  "case": "a home kitchen, dark three-day-old oil smoking in the kadhai, Maa frying the fourth batch",
                  "case_at_s": 0.0, "title": title, "steps": steps_hi if hi else steps_en,
                  "known_gap": "no news case: the moment is any home kitchen, by design for a 'what you can do' topic"},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": sources,
        "description": (line + "\n\n• हर बार गरम करने पर तेल टूटकर पोलर कंपाउंड बनाता है।\n"
                        "• FSSAI: पोलर कंपाउंड 25% से ऊपर, तो तेल इस्तेमाल नहीं; ऊपर से नया तेल मिलाना भी मना।\n"
                        "• घर पर: एक बार तलने के बाद छानो, 1-2 दिन में सब्ज़ी या दाल में खत्म करो।\n"
                        "• नीला-धूसर धुआँ, गाढ़ा झाग, काला या गंदला तेल: बदल दो।\n"
                        "• नाली में मत डालो; इकट्ठा किया तेल बायोडीज़ल बनता है।\n\n"
                        "Sources: " + sources + "\n\n#shorts #hindi #kitchen #cookingoil") if hi else
                       (line + "\n\n• Every reheat breaks oil down into polar compounds.\n"
                        "• FSSAI: above 25% polar compounds the oil must not be used, and it must not be topped up with fresh oil.\n"
                        "• At home: after one fry, strain it and use it in sabzi or dal within a day or two.\n"
                        "• Blue-grey smoke, thick foam, dark or murky oil: change it.\n"
                        "• Never pour it down the drain; collected used oil becomes biodiesel.\n\n"
                        "Sources: " + sources + "\n\n#shorts #kitchen #cookingoil #science"),
        "tags": (["cooking oil", "reused oil", "तेल", "कड़ाही", "FSSAI", "hindi", "shorts"] if hi else
                 ["cooking oil", "reused oil", "frying oil", "FSSAI", "kitchen", "shorts", "science"]),
        "scenes": [{"narration": " ".join(t for _, t in (h if hi else e)),
                    "lines": [{"who": w, "text": t} for w, t in (h if hi else e)]} for _, h, e, _, _ in SCENES]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, _, lab, extra) in enumerate(SCENES):
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 64, "seconds": 0, **extra}
        if i < len(old) and old[i]["kind"] == kind:
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots}
    if hi:
        spec["hi_labels"] = HI
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(D.name, len(SCENES), "scenes,", sum(len(t.split()) for _, h, e, _, _ in SCENES for _, t in (h if hi else e)), "words")


if __name__ == "__main__":
    main()
