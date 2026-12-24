"""The first story Short (17 Dec 2026), Hindi only: Sudha aunty, the OTP call and the five days.

    python tools/blender/hero/make_story_fraud.py     # writes research/hero/fraud_five_days_hi/{script,spec}.json

Owner, 16 Dec 2026: people want to know what they can DO; he saved "FD Ki Seedhi" (75 s family story, one real rule).
This is also the one test of a longer Short: average watched 35 s or more = make more, about 15 s = stay short.

Facts, read 17 Dec 2026 in the final text (RBI/2026-27/167, 24 Jun 2026, Commercial Banks, in force 01 Jan 2027):
- 4(20C)(i), 76N: sharing an OTP or PIN counts as customer negligence; that is the case para 76T compensates.
- 76T(1): gross loss up to Rs 50,000; 85 per cent of the NET loss or Rs 25,000, whichever is less; once in a lifetime.
- 76T(1)(b): reported to the portal or 1930 AND to the bank within five calendar days of its occurrence.
- 76T(1)(a), 76T(4): only when the bank is satisfied the complaint is bona fide.
- 76U: for frauds occurring up to one year from 01 Jan 2027.
- Rs 20,000 lost, nothing recovered: 85% = Rs 17,000.
- I4C (i4c.mha.gov.in): 1930 is the national helpline; quick reporting helps stop the money moving on.
Not said, because the text does not say it: that a payment you approved yourself under a false story is covered.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
D = ROOT / "research" / "hero" / "fraud_five_days_hi"
RBI = "RBI/2026-27/167, para 76T"
LINE = "ठगी हो जाए, तो पाँच दिन के अंदर एक नौ तीन शून्य और बैंक, दोनों को बताइए।"

SCENES = [
    ("st_hook", [("sudha", "ठग मेरे खाते से बीस हज़ार रुपये ले गए। पर सत्रह हज़ार वापस आ गए। कैसे?")],
     ["₹20,000 GONE", "₹17,000 BACK"], {"note": "काल्पनिक कहानी, असली नियम"}),
    ("st_thug", [("thug", "बिजली विभाग से बोल रहा हूँ। आज रात आपकी बिजली कट जाएगी। बचना है, तो ओटीपी बताइए।")],
     ["FAKE CALL", "tell me the OTP"], {}),
    ("st_otp", [("sudha", "घबराकर मैंने ओटीपी बता दिया। और पल भर में, बीस हज़ार साफ़।")],
     ["OTP GIVEN", "−₹20,000"], {}),
    ("st_advice", [("beta", "माँ, अब कुछ नहीं हो सकता।"), ("padosi", "चुप रहिए, लोग हँसेंगे।")],
     None, {}),
    ("st_decide", [("sudha", "पर मैं चुप नहीं रही। मैंने उसी शाम दो काम किए।")],
     ["TWO STEPS", "the same evening"], {}),
    ("st_1930", [("sudha", "पहला काम। एक नौ तीन शून्य पर फ़ोन। ये साइबर ठगी की सरकारी हेल्पलाइन है।")],
     ["STEP 1", "call 1930"], {"source": "I4C, Ministry of Home Affairs"}),
    ("st_bank", [("sudha", "दूसरा काम। अपने बैंक में शिकायत।"), ("officer", "ये लीजिए शिकायत का नंबर। इसे संभालकर रखिए।")],
     ["STEP 2", "tell your bank"], {}),
    ("st_rule", [("sudha", "यही दो काम मेरे काम आए। क्योंकि एक जनवरी से रिज़र्व बैंक का नया नियम लागू है।")],
     ["NEW RULE", "from 1 January 2027"], {"source": "RBI/2026-27/167"}),
    ("st_five", [("sudha", "नुकसान पचास हज़ार तक का हो, और पाँच दिन के अंदर दोनों जगह बताया हो, तो बैंक पचासी प्रतिशत लौटाता है।")],
     ["WITHIN 5 DAYS", "85% comes back"], {"source": RBI}),
    ("st_check", [("officer", "पर याद रहे, ज़्यादा से ज़्यादा पच्चीस हज़ार, और ज़िंदगी में सिर्फ़ एक बार। बैंक पहले जाँचेगा कि शिकायत सच्ची है।")],
     ["UP TO ₹25,000", "only once in a lifetime"], {"source": RBI}),
    ("st_math", [("officer", "आपके बीस हज़ार का पचासी प्रतिशत, यानी सत्रह हज़ार। ये लीजिए।"), ("sudha", "धन्यवाद!")],
     ["85% OF ₹20,000", "= ₹17,000"], {"source": RBI}),
    ("st_end", [("sudha", "तो ओटीपी किसी को मत बताइए। और " + LINE)],
     ["5 DAYS", "1930 + your bank"], {}),
]

HI = {"₹20,000 GONE": "₹20,000 गए", "₹17,000 BACK": "₹17,000 वापस", "FAKE CALL": "नकली फ़ोन", "tell me the OTP": "“OTP बताइए”",
      "OTP GIVEN": "OTP बता दिया", "−₹20,000": "−₹20,000", "TWO STEPS": "दो काम", "the same evening": "उसी शाम",
      "STEP 1": "पहला काम", "call 1930": "1930 पर फ़ोन", "STEP 2": "दूसरा काम", "tell your bank": "बैंक में शिकायत",
      "NEW RULE": "नया नियम", "from 1 January 2027": "1 जनवरी 2027 से", "WITHIN 5 DAYS": "5 दिन के अंदर",
      "85% comes back": "85% वापस", "UP TO ₹25,000": "₹25,000 तक", "only once in a lifetime": "ज़िंदगी में एक बार",
      "85% OF ₹20,000": "₹20,000 का 85%", "= ₹17,000": "= ₹17,000", "5 DAYS": "5 दिन", "1930 + your bank": "1930 + आपका बैंक"}


def main():
    D.mkdir(parents=True, exist_ok=True)
    script = {
        "title_options": ["₹20,000 ठग ले गए, ₹17,000 वापस आए 📞"],
        "share": {"myth": "Once you have told a fraudster your OTP, the money is gone and it is your own fault, so stay quiet.",
                  "truth": "From 01 Jan 2027 RBI makes banks pay 85% of the net loss (up to Rs 25,000, once in a lifetime) when a small fraud "
                           "of up to Rs 50,000 is reported to 1930 and to the bank within five calendar days and the bank finds it genuine.",
                  "line": LINE},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": "RBI (Commercial Banks, Responsible Business Conduct) Third Amendment Directions, 2026: RBI/2026-27/167; "
                   "I4C, Ministry of Home Affairs: 1930 helpline",
        "length_test": {"cap_s": 82, "why": "owner, 16 Dec 2026: one test of a longer story Short; 35 s+ watched = make more"},
        "description": LINE + "\n\nकहानी काल्पनिक है, नियम असली हैं।\n"
                       "• नियम 1 जनवरी 2027 से एक साल तक हुई ठगी पर लागू है।\n"
                       "• नुकसान ₹50,000 तक: शुद्ध नुकसान का 85% या ₹25,000, जो कम हो। ज़िंदगी में एक बार।\n"
                       "• ठगी के 5 दिन के अंदर 1930 (या cybercrime.gov.in) और बैंक, दोनों को बताना ज़रूरी है।\n"
                       "• बैंक पहले जाँचता है कि शिकायत सच्ची है। यहाँ commercial banks का नियम बताया गया है; "
                       "दूसरे बैंकों के लिए अपने बैंक से पूछिए।\n\n"
                       "Source: RBI/2026-27/167, 24 Jun 2026 (para 76N, 76T, 76U); I4C, गृह मंत्रालय\n\n#shorts #hindi #1930 #cyberfraud",
        "tags": ["1930", "cyber fraud", "OTP fraud", "RBI rule 2027", "साइबर ठगी", "बैंक", "hindi story", "shorts", "hindi"],
        "scenes": [{"narration": " ".join(t for _, t in n), "lines": [{"who": w, "text": t} for w, t in n]} for _, n, _, _ in SCENES]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, lab, extra) in enumerate(SCENES):
        s = {"kind": kind, "overlay": "label" if lab else "none", "look": "cycles", "samples": 32, "seconds": 0, **extra}
        if lab:
            s["label"] = lab
        if i < len(old) and old[i]["kind"] == kind:                  # keep the timings already fitted to the voice
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots, "hi_labels": HI}
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(len(SCENES), "scenes,", sum(len(t.split()) for _, n, _, _ in SCENES for _, t in n), "words")


if __name__ == "__main__":
    main()
