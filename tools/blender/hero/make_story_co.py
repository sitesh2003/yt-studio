"""Angithi in a closed room (24 Dec 2026): one storyteller, Hindi first, one render for Hindi and English.

    python tools/blender/hero/make_story_co.py hi|en   # writes research/hero/co_angithi[_hi]/{script,spec}.json

Owner, 24 Dec 2026: "make proper videos and put in channels bank"; reach rules (research/benchmark/2026-12-23_playlist.md):
the viewer's own home, a dated real case inside 10 s, a question title, end on what to do.

Facts, read 24 Dec 2026:
- CDC, "Carbon Monoxide Poisoning Basics" (updated 26 Oct 2026, cdc.gov/carbon-monoxide/about): CO has no colour and no smell;
  burning charcoal gives off CO, never burn charcoal indoors; symptoms headache, dizziness, weakness, upset stomach, vomiting,
  chest pain, confusion; people who are asleep can die before they have symptoms.
- PTI via The Week, 23 Dec 2025: Kurukshetra, Haryana, five men found dead in a closed room with a coal brazier burning;
  police SUSPECT fumes from the brazier (post-mortem pending at the time). Said as a suspicion, never as proven.
- 112 is India's single emergency number (ERSS). CDC: move to fresh air at once and call emergency help.
Not said: any "a little window gap makes it safe" (CDC says never indoors), any number we did not read.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LANG = sys.argv[1] if len(sys.argv) > 1 else "hi"
D = ROOT / "research" / "hero" / ("co_angithi_hi" if LANG == "hi" else "co_angithi")
CDC = "CDC, Carbon Monoxide Poisoning Basics, 2026"
CASE = "PTI, 23 Dec 2025: police suspect brazier fumes"

LINE_HI = "बंद कमरे में अंगीठी, कभी नहीं। सोने से पहले बुझाकर बाहर।"
LINE_EN = "Never a coal fire in a closed room. Put it out and take it outside before you sleep."

# kind, Hindi narration, English narration, label (English key), extra
SCENES = [
    ("st_co_case",
     "दिसंबर 2025, कुरुक्षेत्र। ठंड से बचने के लिए, पाँच लोग बंद कमरे में अंगीठी जलाकर सोए। सुबह, कोई नहीं उठा।",
     "December 2025, India. Five people slept in a closed room with a coal fire to keep warm. In the morning, none of them woke up.",
     ["23 DEC 2025", "5 dead, room shut"], {"source": CASE, "note_hi": "पुलिस को अंगीठी के धुएँ का शक", "note_en": "police suspect the fumes"}),
    ("st_co_gas",
     "पुलिस को शक है, अंगीठी का धुआँ। जलते कोयले से एक गैस बनती है, कार्बन मोनोऑक्साइड। न रंग, न गंध।",
     "Police suspect the fumes. Burning coal makes a gas called carbon monoxide. It has no colour and no smell.",
     ["CARBON MONOXIDE", "no colour, no smell"], {"source": CDC}),
    ("st_co_sleep",
     "बंद कमरे में ये भरती जाती है। और सोते हुए इंसान को पता ही नहीं चलता। लक्षण आने से पहले ही जान जा सकती है।",
     "In a closed room it keeps building up. And a sleeping person never notices. They can die before they feel anything.",
     ["ASLEEP", "no warning"], {"source": CDC}),
    ("st_co_signs",
     "जागते हुए पहले सिर दर्द, चक्कर और उल्टी जैसा लगता है।",
     "Awake, it starts as a headache, dizziness and feeling sick.",
     ["WARNING SIGNS", "headache, dizzy, sick"], {"source": CDC}),
    ("st_co_rule",
     "इसलिए याद रखो। बंद कमरे में अंगीठी, कभी नहीं। सोने से पहले, बुझाकर बाहर।",
     "So remember. Never a coal fire in a closed room. Put it out and take it outside before you sleep.",
     ["NEVER INDOORS", "put it out, take it outside"], {"source": CDC}),
    ("st_co_help",
     "किसी को चक्कर आए, तो तुरंत खुली हवा में ले जाओ, और एक सौ बारह पर फ़ोन करो। ये बात अपने घरवालों को ज़रूर भेजो।",
     "If someone feels dizzy, get them into fresh air at once and call emergency help. Send this to your family.",
     ["FRESH AIR", "call 112" if LANG == "hi" else "call emergency help"], {"source": CDC}),
]

HI = {"23 DEC 2025": "23 दिसंबर 2025", "5 dead, room shut": "बंद कमरा, 5 की मौत", "CARBON MONOXIDE": "कार्बन मोनोऑक्साइड",
      "no colour, no smell": "न रंग, न गंध", "ASLEEP": "नींद में", "no warning": "कोई चेतावनी नहीं",
      "WARNING SIGNS": "पहले संकेत", "headache, dizzy, sick": "सिर दर्द, चक्कर, उल्टी", "NEVER INDOORS": "अंदर कभी नहीं",
      "put it out, take it outside": "बुझाओ, बाहर रखो", "FRESH AIR": "खुली हवा", "call 112": "112 पर फ़ोन"}


def main():
    D.mkdir(parents=True, exist_ok=True)
    hi = LANG == "hi"
    line = LINE_HI if hi else LINE_EN
    title = "Band Kamre Mein Angithi Jalakar Sote Ho? 😨" if hi else "Do You Sleep Near a Coal Fire? 😨"
    script = {
        "made": "2026-12-24",
        "title_options": [title],
        "share": {"myth": "A coal fire or angithi in the bedroom is fine on a cold night; you would smell it or wake up if it were dangerous.",
                  "truth": "Burning coal makes carbon monoxide, which has no colour or smell; CDC says people who are asleep can die "
                           "before they have symptoms, and never to burn charcoal indoors.",
                  "line": line},
        "reach": {"stake": "Your own family on a cold night: a coal fire in a shut bedroom can kill silently",
                  "case": CASE + " (Kurukshetra, Haryana), said in the first sentence with its date",
                  "case_at_s": 0.0, "title": title, "steps": []},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": "CDC, Carbon Monoxide Poisoning Basics (updated 26 Oct 2026): cdc.gov/carbon-monoxide/about; "
                   "PTI via The Week, 23 Dec 2025: Five die due to suspected asphyxia caused by burning coal brazier in Haryana",
        "description": (line + "\n\n• जलते कोयले से कार्बन मोनोऑक्साइड बनती है: न रंग, न गंध।\n"
                        "• सोते हुए इंसान को लक्षण आने से पहले ही खतरा हो सकता है (CDC)।\n"
                        "• चक्कर, सिर दर्द, उल्टी: तुरंत खुली हवा, और 112।\n\n"
                        "Sources: CDC, Carbon Monoxide Poisoning Basics, 2026; PTI, 23 Dec 2025 (Kurukshetra; police suspect brazier fumes)"
                        "\n\n#shorts #hindi #safety #winter") if hi else
                       (line + "\n\n• Burning coal or charcoal makes carbon monoxide: no colour, no smell.\n"
                        "• CDC: people who are asleep can die before they have symptoms. Never burn charcoal indoors.\n"
                        "• Dizzy, headache, feeling sick: fresh air at once and call emergency help (112 in India).\n\n"
                        "Sources: CDC, Carbon Monoxide Poisoning Basics, 2026; PTI, 23 Dec 2025 (Kurukshetra, India; police suspect brazier fumes)"
                        "\n\n#shorts #safety #winter #science"),
        "tags": (["angithi", "carbon monoxide", "winter safety", "अंगीठी", "सर्दी", "hindi", "shorts"] if hi else
                 ["carbon monoxide", "coal fire", "winter safety", "charcoal", "shorts", "science"]),
        "scenes": [{"narration": h if hi else e, "lines": [{"who": "nar", "text": h if hi else e}]} for _, h, e, _, _ in SCENES]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, _, lab, extra) in enumerate(SCENES):
        ex = {k: v for k, v in extra.items() if not k.startswith("note_")}
        if extra.get("note_hi"):
            ex["note"] = extra["note_hi" if hi else "note_en"]
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 32, "seconds": 0, **ex}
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
