"""Temple Shorts for Aastha Ka Vigyan (29 Dec 2026): Hindi, 1-2 min, the history and craft behind Indian temple traditions.

    python tools/blender/hero/make_temple.py rath        # -> research/hero/<name>_hi/{script,spec}.json
    STUDIO_CHANNEL=aastha .venv/Scripts/python.exe tools/story_voice.py <name>_hi

Owner, 29 Dec 2026: "in india the gods and religious way will work far better like jagannath secrets ... same 1 to 2 min
shorts"; picked a NEW Hindi channel, "Aastha Ka Vigyan". Rules: respectful and faith-friendly; every fact from a published
source; a viral "miracle" is never stated as fact; no mocking, no politics; the deities are never shown. Facts checked
29 Dec 2026:

Rath (rath_nails)
- The three chariots are built anew annually excluding the Kalasa (Govt of Odisha, Odisha Reference Annual 2014, Car Festival).
- 1072 logs (Phasi, Dhaura, Mai, Simili) come from the Daspalla and Ranapur forests; nearly 125 temple carpenters (with helpers) work 58 days and chisel out 2,188 pieces; work begins on Akshaya Tritiya (ORA 2014).
- Nandighosha (Jagannath): 16 wheels, 13.5 m, red and yellow cloth; Taladhwaja (Balabhadra): 14 wheels, 13.2 m, red and bluish green; Darpadalana (Subhadra): 12 wheels, 12.9 m, red and black (ORA 2014 tables).
- Iron nails, brackets and clamps are prepared by the native smiths near the Dolavedi, taking more than a month (ORA 2014), so "no nails" is not said.
Not said: wheel diameter (no official figure found), "no modern tools", what happens to the wood afterwards, any crowd count.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOPIC = sys.argv[1] if len(sys.argv) > 1 else "rath"
N_ = "nar"
ORA = ("Government of Odisha, Odisha Reference Annual 2014, 'Car Festival' (magazines.odisha.gov.in/orissaannualreference/2014, "
       "pp. 73-75; same text in ORA 2011)")

F = {}
F["rath"] = dict(
    name="rath_nails",
    line="पुरी के रथों में कीलें लगती हैं, पर असली कमाल ये है कि हर साल हाथों से ये तीनों फिर नए बनते हैं।",
    title="Puri Ke Rath Mein Keelein Nahi Lagti? Sarkari Record Kuch Aur Kehta Hai 🙏",
    myth="The Rath Yatra chariots of Puri are built without a single nail.",
    truth="The Government of Odisha's reference annual lists iron nails, brackets and clamps made by local smiths near the "
          "Dolavedi; the wonder is that all three chariots are built anew every year (only the kalasa is kept), from 1,072 "
          "logs, by about 125 carpenters in 58 days.",
    stake="The Rath Yatra chariots everyone has seen, and the story everyone repeats about them",
    case="Rath Yatra, Puri",
    steps=["तीनों रथ हर साल नए (सिर्फ़ कलश पुराना)", "1,072 लट्ठे, दसपल्ला और रणपुर के जंगलों से",
           "125 कारीगर, 58 दिन, 2,188 टुकड़े", "16, 14 और 12 पहिए", "लोहे की कीलें, ब्रैकेट, क्लैम्प: स्थानीय लोहार"],
    sources=ORA + "; Shree Jagannath Temple Administration, shreejagannatha.in. Read 29 Dec 2026.",
    tags=["jagannath", "rath yatra", "puri", "जगन्नाथ", "रथ यात्रा", "पुरी", "temple", "hindi", "shorts"],
    hashtag="#jagannath #rathyatra #puri",
    scenes=[
        ("st_tp_rt_hook", "पुरी के रथों में कील नहीं लगती? सरकारी रिकॉर्ड कुछ और कहता है। और ये तीनों रथ हर साल फिर से नए बनते हैं, सिर्फ़ कलश पुराना रहता है।",
         ["NEW EVERY YEAR", "only the kalasa stays"]),
        ("st_tp_rt_logs", "काम अक्षय तृतीया से शुरू होता है। फासी, धौरा, माई और सिमिली की लकड़ी के 1072 लट्ठे, "
                          "दसपल्ला और रणपुर के जंगलों से आते हैं।", ["1,072 LOGS", "Daspalla, Ranapur"]),
        ("st_tp_rt_carve", "क़रीब 125 कारीगर, 58 दिन तक, इनसे लकड़ी के 2188 टुकड़े तराशते हैं।",
         ["2,188 PIECES", "125 carpenters, 58 days"]),
        ("st_tp_rt_three", "जगन्नाथ जी का नंदीघोष: 16 पहिए, क़रीब 44 फ़ुट ऊँचा। बलभद्र जी का तालध्वज: 14 पहिए। "
                           "देवी सुभद्रा का दर्पदलन: 12 पहिए।", ["16 · 14 · 12", "wheels"]),
        ("st_tp_rt_nails", "कहते हैं, इन रथों में एक भी कील नहीं लगती। पर ओडिशा सरकार का रिकॉर्ड कहता है: लोहे की कीलें, "
                           "ब्रैकेट और क्लैम्प, वहीं के लोहार एक महीने से ज़्यादा में बनाते हैं।",
         ["NO NAILS?", "iron nails, the record says"]),
        ("st_tp_rt_end", "यानी, LINE", ["BUILT AGAIN", "every year, by hand"]),
    ])

HI = {"NEW EVERY YEAR": "हर साल नए", "only the kalasa stays": "सिर्फ़ कलश पुराना", "1,072 LOGS": "1,072 लट्ठे",
      "Daspalla, Ranapur": "दसपल्ला, रणपुर", "2,188 PIECES": "2,188 टुकड़े", "125 carpenters, 58 days": "125 कारीगर, 58 दिन",
      "16 · 14 · 12": "16 · 14 · 12", "wheels": "पहिए", "NO NAILS?": "कील नहीं?", "iron nails, the record says": "रिकॉर्ड: लोहे की कीलें",
      "BUILT AGAIN": "फिर से नए", "every year, by hand": "हर साल, हाथों से"}


def main():
    t = F[TOPIC]
    D = ROOT / "research" / "hero" / (t["name"] + "_hi")
    D.mkdir(parents=True, exist_ok=True)
    scenes = [(k, x.replace("LINE", t["line"]), lab) for k, x, lab in t["scenes"]]
    script = {
        "made": "2026-12-29",
        "channel": "aastha",
        "title_options": [t["title"]],
        "flow": True,
        "rate_add": 6,
        "length_test": {"cap_s": 100, "why": "owner 29 Dec 2026: temple Shorts, 1 to 2 min, in the new format"},
        "share": {"myth": t["myth"], "truth": t["truth"], "line": t["line"]},
        "reach": {"stake": t["stake"], "case": t["case"], "case_at_s": 0.0, "title": t["title"], "steps": t["steps"],
                  "known_gap": "no news case: a tradition everyone has seen, told from the official record"},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": t["sources"],
        "description": (t["line"] + "\n\n" + "\n".join("• " + s for s in t["steps"]) + "\n\nSources: " + t["sources"]
                        + "\n\n#shorts #hindi " + t["hashtag"]),
        "tags": t["tags"],
        "scenes": [{"narration": x, "lines": [{"who": N_, "text": x}]} for _, x, _ in scenes]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, lab) in enumerate(scenes):
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 32, "seconds": 0, "source": ORA}
        if i < len(old) and old[i]["kind"] == kind:
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots, "people": "mannequin",
            "sky": ["belfast_open_field", 1.0], "hi_labels": HI,
            "credits": "3D: built in Blender; ground texture and sky light from Poly Haven (CC0). The deities are not depicted."}
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(D.name, len(scenes), "scenes,", sum(len(x.split()) for _, x, _ in scenes), "words")


if __name__ == "__main__":
    main()
