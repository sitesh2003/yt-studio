"""Back seat, no belt (25 Dec 2026): the first Short in the explainer style the owner asked for ("do it like them":
a thing everyone sees, several hidden parts, a light joke at the end; 60-75 s, one render per language).

    python tools/blender/hero/make_story_sb.py en|hi   # writes research/hero/sb_rear[_hi]/{script,spec}.json

Facts, each read at its source on 25 Dec 2026:
- Motor Vehicles Act 1988, s. 194B(1) (India Code, indiacode.gov.in): whoever drives without a safety belt or carries
  passengers not wearing seat belts is liable for a penalty of one thousand rupees (inserted by Act 32 of 2019).
- Bose D et al., Accident Analysis & Prevention 2013;53:100-4 (PubMed 23411155): in severe frontal crashes (US fatal-crash
  data 2001-2009), the odds of a belted driver being killed were 137% higher when the passenger behind was unbelted.
- WHO Global Status Report on Road Safety 2015 (summary): rear seat-belts reduce fatal and serious injuries by about 25%
  for rear-seat occupants. WHO fact sheet (2026): a seat-belt reduces the risk of death by up to 50%.
- A body keeps moving at the car's speed when the car stops (Newton's first law, NCERT Class 9 Science, ch. 9).
Not said: the Japanese "five times" figure (Lancet 2002) because a later re-analysis disputes its size; any crash force in
kilograms; any state-specific fine.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
D = ROOT / "research" / "hero" / ("sb_rear_hi" if LANG == "hi" else "sb_rear")
SRC_LAW = "Motor Vehicles Act 1988, s. 194B (India Code)"
SRC_BOSE = "Bose et al., Accident Analysis & Prevention, 2013"
SRC_WHO = "WHO, Global Status Report on Road Safety, 2015"
SRC_NEWTON = "NCERT Class 9 Science, Force and Laws of Motion"

LINE_EN = "No belt in the back more than doubles the driver's odds of dying in a bad crash."
LINE_HI = "पीछे बेल्ट नहीं, तो बड़े हादसे में ड्राइवर के मरने का खतरा दोगुने से ज़्यादा।"

# kind, Hindi narration, English narration, label (English key), extra
SCENES = [
    ("st_sb_hook",
     "आगे बैठे दोनों ने बेल्ट लगाई है। पर खतरा पीछे बैठा है। पीछे वाला, आगे वाले की जान ले सकता है।",
     "Both people in front are buckled up. The danger is sitting behind them. The passenger in the back can kill the driver.",
     ["BACK SEAT", "the hidden danger"], {"source": SRC_BOSE}),
    ("st_sb_newton",
     "गाड़ी अचानक रुकती है, पर शरीर नहीं रुकता। पचास की स्पीड पर गाड़ी रुकी, तो पीछे वाला भी पचास की स्पीड से आगे उड़ता है।",
     "When a car stops suddenly, your body doesn't. Stop at fifty and the person in the back keeps going at fifty.",
     ["THE CAR STOPS", "the body keeps going"], {"source": SRC_NEWTON}),
    ("st_sb_hit",
     "और सीधा ड्राइवर की सीट पर टकराता है। अमेरिका के बड़े हादसों की एक स्टडी में, पीछे वाले ने बेल्ट नहीं लगाई थी, तो बेल्ट लगाए ड्राइवर के मरने का खतरा दोगुने से भी ज़्यादा था।",
     "Straight into the driver's seat. A study of severe crashes in the US found it: "
     "no belt in the back more than doubles the driver's odds of dying in a bad crash.",
     ["DRIVER'S RISK", "more than double"], {"source": SRC_BOSE}),
    ("st_sb_self",
     "और पीछे वाले का अपना क्या? बेल्ट लगाने से उसकी मौत या गंभीर चोट का खतरा करीब पच्चीस प्रतिशत कम होता है।",
     "And the back-seat passenger? A belt cuts their own risk of death or serious injury by about a quarter.",
     ["REAR BELT", "about 25% safer"], {"source": SRC_WHO}),
    ("st_sb_law",
     "और कानून? धारा 194B। बिना बेल्ट वाले यात्री को ले जाने पर एक हज़ार रुपये का जुर्माना। और जुर्माना ड्राइवर पर।",
     "And the law? Section 194B. Carrying a passenger without a belt means a thousand-rupee penalty. For the driver.",
     ["SECTION 194B", "Rs 1,000, driver pays"], {"source": SRC_LAW}),
    ("st_sb_joke",
     "तो पीछे बिना बेल्ट बैठे हो, तो आप सवारी नहीं हो। आप साठ किलो का चावल का बोरा हो, जिसके हाथ में फ़ोन है। "
     "ये उस दोस्त को भेजो जो हमेशा पीछे बैठता है।",
     "So if you ride in the back without a belt, you're not a passenger. You're a sixty-kilo sack of rice holding a phone. "
     "Send this to the friend who always sits in the back.",
     ["BUCKLE UP", "front and back"], {"source": SRC_BOSE}),
]

HI = {"BACK SEAT": "पीछे की सीट", "the hidden danger": "छिपा हुआ खतरा", "THE CAR STOPS": "गाड़ी रुकती है",
      "the body keeps going": "शरीर नहीं रुकता", "DRIVER'S RISK": "ड्राइवर का खतरा", "more than double": "दोगुने से ज़्यादा",
      "REAR BELT": "पीछे की बेल्ट", "about 25% safer": "करीब 25% ज़्यादा सुरक्षित", "SECTION 194B": "धारा 194B",
      "Rs 1,000, driver pays": "₹1,000, ड्राइवर भरेगा", "BUCKLE UP": "बेल्ट लगाओ", "front and back": "आगे भी, पीछे भी"}


def main():
    D.mkdir(parents=True, exist_ok=True)
    hi = LANG == "hi"
    line = LINE_HI if hi else LINE_EN
    title = ("Peeche Belt Nahi Lagate? Driver Ki Jaan Ko Khatra 😨" if hi else
             "Your Back-Seat Passenger Can Kill You 😨")
    sources = ("Motor Vehicles Act 1988, s. 194B (India Code, indiacode.gov.in); Bose D et al., Accident Analysis & Prevention "
               "2013;53:100-104 (PubMed 23411155); WHO Global Status Report on Road Safety 2015; WHO fact sheet, Road traffic "
               "injuries (2026); NCERT Class 9 Science, Force and Laws of Motion. All read 25 Dec 2026.")
    script = {
        "made": "2026-12-25",
        "title_options": [title],
        "flow": True,
        "length_test": {"cap_s": 75, "why": "owner 25 Dec 2026 'do it like them': the 1-2 min explainers in our benchmark "
                        "playlist (Saurabh Factz 113 s, 488K views on 2.5K subscribers); several hidden parts need the time"},
        "share": {"myth": "The back seat is safe enough without a belt, and only the person in the back could get hurt.",
                  "truth": "An unbelted rear passenger flies forward in a crash; in severe frontal crashes the belted driver's odds "
                           "of dying were 137% higher with an unbelted passenger behind (Bose et al. 2013), and the driver pays "
                           "the Rs 1,000 penalty under s. 194B.",
                  "line": line},
        "reach": {"stake": "Your family's car: the person you love most in the back can be the one who kills the driver",
                  "case": "a family car on an Indian road, both front seats belted, the back passenger scrolling a phone, unbelted",
                  "case_at_s": 0.0, "title": title, "steps": ["Buckle up in the back", "Driver: check the back before moving"],
                  "known_gap": "no news case: the moment is any ordinary drive, by design for a 'what you can do' topic"},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": sources,
        "description": (line + "\n\n• गाड़ी रुकती है, शरीर नहीं: पीछे वाला उसी स्पीड से आगे उड़ता है।\n"
                        "• बड़े हादसों की स्टडी: पीछे वाले ने बेल्ट नहीं लगाई, तो बेल्ट लगाए ड्राइवर के मरने का खतरा 137% ज़्यादा।\n"
                        "• पीछे की बेल्ट: मौत या गंभीर चोट का खतरा करीब 25% कम (WHO)।\n"
                        "• धारा 194B: बिना बेल्ट वाले यात्री पर ₹1,000 का जुर्माना, ड्राइवर पर।\n\n"
                        "Sources: " + sources + "\n\n#shorts #hindi #roadsafety #seatbelt") if hi else
                       (line + "\n\n• A car stops, a body doesn't: the back passenger keeps going at the car's speed.\n"
                        "• Severe-crash study: with an unbelted passenger behind, the belted driver's odds of dying were 137% higher.\n"
                        "• Rear belt: about 25% lower risk of death or serious injury for the passenger (WHO).\n"
                        "• India, s. 194B: Rs 1,000 penalty for carrying a passenger without a belt, paid by the driver.\n\n"
                        "Sources: " + sources + "\n\n#shorts #roadsafety #seatbelt #science"),
        "tags": (["seat belt", "rear seat belt", "सीट बेल्ट", "road safety", "194B", "hindi", "shorts"] if hi else
                 ["seat belt", "rear seat belt", "back seat", "road safety", "car crash physics", "shorts", "science"]),
        "scenes": [{"narration": h if hi else e, "lines": [{"who": "nar", "text": h if hi else e}]} for _, h, e, _, _ in SCENES]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, _, lab, extra) in enumerate(SCENES):
        # 25 Dec 2026 owner: "use the best blender" - 64 samples now that the GPU denoiser makes a frame ~4 s
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 64, "seconds": 0, **extra}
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
