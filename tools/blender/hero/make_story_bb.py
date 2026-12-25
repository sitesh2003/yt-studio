"""Best before vs use by (24 Dec 2026): one storyteller, one render for Hindi and English (the packs carry the English words
printed on real Indian packs; the signs have no words).

    python tools/blender/hero/make_story_bb.py en|hi   # writes research/hero/bb_dates[_hi]/{script,spec}.json

Owner, 24 Dec 2026: "make proper videos and put in channels bank"; 16 Dec: "what you can do" topics told as a story.

Facts, read 24 Dec 2026 on GOV.UK, "Understanding food labelling: Best before and use-by dates"
(gov.uk/understanding-food-labelling/best-before-and-use-by-dates, the UK Food Standards Agency guidance):
- Use-by dates relate to the safety of food, best before dates relate to quality.
- Eating food after the use-by date could make you ill. Use-by goes on foods that go off quickly (meat products, ready salads).
- After the best before date the food is usually safe to eat but may not be of the same quality; use sight, taste or smell
  to decide (visible mould on bread, stale biscuits, soured dairy).
- Food frozen on or before the use-by date can be eaten later; once defrosted, use it within 24 hours.
Not said: anything about Indian law (the FSSAI 2020 labelling text could not be read on 24 Dec; check it before claiming it),
"it smells fine so it is safe" (the page does not say how use-by food smells), any number we did not read.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
D = ROOT / "research" / "hero" / ("bb_dates_hi" if LANG == "hi" else "bb_dates")
FSA = "UK Food Standards Agency (GOV.UK), Best before and use-by dates"   # 25 Dec: the longer line ran off the frame in English

LINE_EN = "Best before is about quality. Use by is about safety."
LINE_HI = "Best Before मतलब क्वालिटी। Use By मतलब सुरक्षा।"

# kind, Hindi narration, English narration, label (English key), extra
SCENES = [
    ("st_bb_hook",
     "दोनों पैकेट की तारीख निकल चुकी है। एक खा सकते हो। दूसरा बीमार कर सकता है।",
     "Both packs are past their date. One is fine to eat. The other could make you ill.",
     ["TWO DATES", "only one is about safety"], {"source": FSA}),
    ("st_bb_best",
     "बिस्किट पर लिखा है Best Before। ये क्वालिटी की तारीख है। इसके बाद खाना अक्सर सुरक्षित होता है, बस उतना कुरकुरा नहीं।",
     "The biscuits say best before. That date is about quality. After it, food is usually safe, just not as crisp.",
     ["BEST BEFORE", "quality, not safety"], {"source": FSA}),
    ("st_bb_check",
     "तो जाँच लो। ब्रेड पर फफूँद देखो, सूँघो, थोड़ा चखो।",
     "So check it. Look for mould on bread, smell it, taste a little.",
     ["CHECK IT", "look, smell, taste"], {"source": FSA}),
    ("st_bb_use",
     "पनीर पर लिखा है Use By। ये सुरक्षा की तारीख है। इसके बाद खाया, तो बीमार पड़ सकते हो।",
     "The paneer says use by. That date is about safety. Eat it after that date and it could make you ill.",
     ["USE BY", "safety date"], {"source": FSA}),
    ("st_bb_freeze",
     "तारीख से पहले फ्रीज़र में रख दो, तो चल जाएगा। निकालने के बाद, एक दिन में खा लो।",
     "Freeze it before that date and it keeps. Once it thaws, eat it within a day.",
     ["FREEZE IT IN TIME", "then eat within 24 h"], {"source": FSA}),
    ("st_bb_rule",
     "Best Before मतलब क्वालिटी। Use By मतलब सुरक्षा। ये बात घर का सामान लाने वाले को भेजो।",
     "Best before is about quality. Use by is about safety. Send this to whoever shops for your home.",
     ["BEST BEFORE: CHECK", "USE BY: NEVER AFTER"], {"source": FSA}),
]

HI = {"TWO DATES": "दो तारीखें", "only one is about safety": "सुरक्षा की बस एक", "BEST BEFORE": "Best Before",
      "quality, not safety": "क्वालिटी, सुरक्षा नहीं", "CHECK IT": "जाँच लो", "look, smell, taste": "देखो, सूँघो, चखो",
      "USE BY": "Use By", "safety date": "सुरक्षा की तारीख", "FREEZE IT IN TIME": "समय पर फ्रीज़ करो",
      "then eat within 24 h": "फिर 24 घंटे में खाओ", "BEST BEFORE: CHECK": "Best Before: जाँचो", "USE BY: NEVER AFTER": "Use By: बाद में कभी नहीं"}


def main():
    D.mkdir(parents=True, exist_ok=True)
    hi = LANG == "hi"
    line = LINE_HI if hi else LINE_EN
    title = "Expiry Nikal Gayi? Ek Tareekh Bimaar Kar Sakti Hai 😨" if hi else "Best Before vs Use By: One Can Make You Ill 😨"
    script = {
        "made": "2026-12-24",
        "title_options": [title],
        "share": {"myth": "Any date on a food pack means the food turns unsafe that day, so both kinds of date mean the same.",
                  "truth": "Use-by dates are about safety and eating food after them could make you ill; best before dates are about "
                           "quality and the food is usually safe after them (UK Food Standards Agency).",
                  "line": line},
        "reach": {"stake": "Your own kitchen today: one pack past its date is fine, the other could make your family ill",
                  "case": "both packs on the viewer's own counter, already past their dates, with today's calendar (24 DEC) on the wall",
                  "case_at_s": 0.0, "title": title, "steps": [],
                  "known_gap": "no news case: the dated moment is the viewer's own kitchen today, by design for a 'what you can do' topic"},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": "GOV.UK / UK Food Standards Agency, Understanding food labelling: Best before and use-by dates "
                   "(gov.uk/understanding-food-labelling/best-before-and-use-by-dates), read 24 Dec 2026",
        "description": (line + "\n\n• Best Before: क्वालिटी की तारीख। इसके बाद खाना अक्सर सुरक्षित, बस स्वाद कम। देखो, सूँघो, चखो।\n"
                        "• Use By: सुरक्षा की तारीख। इसके बाद खाया तो बीमार पड़ सकते हो।\n"
                        "• Use By से पहले फ्रीज़ किया? निकालने के बाद 24 घंटे में खाओ।\n"
                        "पैकेट पर लिखे रखने के निर्देश भी मानो।\n\n"
                        "Source: UK Food Standards Agency (GOV.UK), Best before and use-by dates\n\n#shorts #hindi #food #kitchen") if hi else
                       (line + "\n\n• Best before: a quality date. After it food is usually safe, just not as good. Look, smell, taste.\n"
                        "• Use by: a safety date. Eating food after it could make you ill.\n"
                        "• Frozen on or before the use-by date? Once defrosted, use it within 24 hours.\n"
                        "Always follow the storage instructions on the pack.\n\n"
                        "Source: UK Food Standards Agency (GOV.UK), Best before and use-by dates\n\n#shorts #food #kitchen #science"),
        "tags": (["best before", "use by", "expiry date", "एक्सपायरी", "खाना", "hindi", "shorts"] if hi else
                 ["best before", "use by", "expiry date", "food safety", "kitchen", "shorts", "science"]),
        "scenes": [{"narration": h if hi else e, "lines": [{"who": "nar", "text": h if hi else e}]} for _, h, e, _, _ in SCENES]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, _, lab, extra) in enumerate(SCENES):
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 32, "seconds": 0, **extra}
        if i < len(old) and old[i]["kind"] == kind:
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots}
    if hi:
        spec["hi_labels"] = HI
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(D.name, len(SCENES), "scenes,", sum(len((h if hi else e).split()) for _, h, e, _, _ in SCENES), "words")


if __name__ == "__main__":
    main()
