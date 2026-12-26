"""Three family kitchen films (27 Dec 2026): Maa and her son, one useful rule each, a laughing end, Hindi and English.

    python tools/blender/hero/make_story_fam.py lpg|upi|fridge en|hi   # -> research/hero/<name>[_hi]/{script,spec}.json

Owner, 26 Dec 2026: "Finish at least 3 to 4 video generations for each channels", and 1-2 min Shorts with a laughing
cliffhanger. Same cast and kitchen as oil_kadhai, so the sets are already proven. Facts checked 26 Dec 2026:

LPG (lpg_code)
- Every LPG cylinder carries its test date, embossed or painted, with tare weight and serial number (IOCL Citizen Charter on LPG, iocl.com, 2026).
- The ring code (for example B-27) gives the quarter and year the cylinder is due for its statutory test: A Jan-Mar, B Apr-Jun, C Jul-Sep, D Oct-Dec (oil company consumer guidance, e.g. TotalEnergies India 2020; said as "due for testing", never as an official quote).
- Cylinders are re-tested 10 years after manufacture, then every five years (Ministry of Petroleum and Natural Gas, PIB, citing the Gas Cylinders Rules 2016).
- At delivery, check the cylinder is sound and fit for use; if anything looks defective, contact the distributor (IOCL charter).
- On a leak: switch off the regulator, no electrical switches, mobile phones or flame, open doors and windows, call the 24x7 toll-free leak line 1906 (IOCL charter, section 5).
UPI (upi_pin)
- "UPI pin is to be entered only for payments and not for receipts" (NPCI fraud awareness; BHIM-UPI guidelines: only sending money requires the PIN).
- Person-to-person "collect" requests are not permitted on UPI (NPCI UPI consolidated circular, clause 2.16, 2026).
- Report cyber financial fraud on the national helpline 1930 or cybercrime.gov.in (I4C, Ministry of Home Affairs).
Fridge (fridge_hot)
- "Hot food won't harm your refrigerator, so it's okay to place hot food inside" (US FDA, Tips to Chill Food).
- Refrigerate leftovers within two hours; one hour if the air is above 32 C (90 F) (US FDA, Are You Storing Food Safely?, 2023).
- Bacteria grow fastest between about 4 and 60 C, the danger zone (US FDA; FSSAI uses above 5 to below 60 C).
- Divide large amounts into shallow containers so they cool quickly (US FDA; FSSAI catering guidance 2018).
Not said: any injury count, any brand or app name, any claim that an expired test date means the cylinder will burst.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOPIC = sys.argv[1] if len(sys.argv) > 1 else "lpg"
LANG = sys.argv[2] if len(sys.argv) > 2 else "en"

IOCL = "IOCL Citizen Charter on LPG (iocl.com)"
MOPNG = "MoPNG via PIB, Gas Cylinders Rules 2016"
NPCI = "NPCI fraud awareness and UPI circular (npci.org.in)"
I4C = "I4C, Ministry of Home Affairs (cybercrime.gov.in)"
FDA = "US FDA, Tips to Chill Food / Storing Food Safely"

F = {}
F["lpg"] = dict(
    name="lpg_code",
    line_hi="रिंग पर लिखा कोड गैस की एक्सपायरी नहीं, सिलेंडर की जाँच की तारीख़ है।",
    line_en="The code on the ring is not the gas's expiry date, it's when the cylinder is due for testing.",
    title_hi="Cylinder Pe Likha B-27 Kya Hai? Ye Expiry Nahi Hai 😨",
    title_en="What Does B-27 On Your Gas Cylinder Mean? It's Not Expiry 😨",
    myth="The letter and number on the LPG cylinder ring are the gas's expiry date.",
    truth="The code is the quarter and year the cylinder is due for its statutory pressure test; cylinders are re-tested "
          "10 years after manufacture, then every 5 years (Gas Cylinders Rules 2016), and a leak means regulator off, "
          "no switches, windows open, call 1906 (IOCL).",
    stake="The cylinder in your own kitchen: most people have never read its ring",
    case="a home kitchen, the son kneels by the red cylinder and reads the code on its ring",
    steps_hi=["रिंग का कोड पढ़ो", "तारीख़ निकल गई: डिस्ट्रीब्यूटर को बताओ", "बदबू: रेगुलेटर बंद, खिड़की खोलो", "बाहर से 1906"],
    steps_en=["Read the ring code", "Date passed: tell the distributor", "Smell gas: regulator off, windows open", "Call 1906 from outside"],
    sources="IOCL Citizen Charter on LPG (test date marked on every cylinder; leak steps; 1906), iocl.com 2026; Ministry of "
            "Petroleum and Natural Gas via PIB (re-test 10 years after manufacture, then every 5 years, Gas Cylinders Rules "
            "2016); quarter letters as given in oil company consumer guidance. Read 26 Dec 2026.",
    tags_hi=["LPG", "gas cylinder", "सिलेंडर", "गैस", "safety", "hindi", "shorts"],
    tags_en=["LPG", "gas cylinder", "cylinder expiry", "kitchen safety", "shorts", "science"],
    hashtag="#lpg #gascylinder",
    scenes=[
        ("st_lpg_hook",
         [("beta", "माँ! अपने गैस सिलेंडर पर तो एक्सपायरी डेट लिखी है!"),
          ("sudha", "गैस भी ख़राब होती है? तो आज जल्दी-जल्दी सारा खाना बना लेती हूँ!")],
         [("beta", "Maa! Our gas cylinder has an expiry date written on it!"),
          ("sudha", "Gas goes off too? Then I'd better cook everything today, quickly!")],
         ["B-27", "expiry?"], {"source": IOCL}),
        ("st_lpg_code",
         [("beta", "रुको माँ। ऊपर के रिंग पर देखो, B-27. LINE"),
          ("beta", "B मतलब साल का दूसरा हिस्सा, अप्रैल से जून। और सत्ताईस मतलब दो हज़ार सत्ताईस।"),
          ("sudha", "मतलब सिलेंडर का भी इम्तिहान होता है?"),
          ("beta", "हाँ माँ!")],
         [("beta", "Wait, Maa. Look at the ring on top. B-27. LINE"),
          ("beta", "B means the second quarter, April to June. And twenty-seven means twenty twenty-seven."),
          ("sudha", "So the cylinder has an exam too?"),
          ("beta", "Yes, Maa!")],
         ["B = APR-JUN", "27 = 2027"], {"source": IOCL}),
        ("st_lpg_test",
         [("beta", "नया सिलेंडर दस साल बाद पहली बार जाँचा जाता है, फिर हर पाँच साल में। दबाव डालकर देखते हैं कि "
                   "स्टील अब भी मज़बूत है।")],
         [("beta", "A new cylinder gets its first test after ten years, then every five years. They put it under "
                   "pressure to check the steel is still strong.")],
         ["10 YEARS", "then every 5"], {"source": MOPNG}),
        ("st_lpg_check",
         [("sudha", "और अगर तारीख़ निकल चुकी हो?"),
          ("beta", "तो डिलीवरी के वक़्त ही दिखाओ, और डिस्ट्रीब्यूटर को बताओ। सिलेंडर लेने से पहले देखो कि वो ठीक है।")],
         [("sudha", "And if the date has already passed?"),
          ("beta", "Then show it at delivery, and tell the distributor. Check the cylinder is sound before you take it.")],
         ["DATE PASSED?", "tell the distributor"], {"source": IOCL}),
        ("st_lpg_leak",
         [("beta", "और कभी गैस की बदबू आए, तो रेगुलेटर बंद करो। कोई स्विच नहीं, कोई फ़ोन नहीं। दरवाज़े खिड़कियाँ "
                   "खोलो। फिर बाहर जाकर, एक नौ शून्य छह पर फ़ोन करो।")],
         [("beta", "And if you ever smell gas, turn the regulator off. No switches, no phone. Open the doors and "
                   "windows. Then go outside and call one nine zero six.")],
         ["SMELL GAS?", "regulator off"], {"source": IOCL}),
        ("st_lpg_joke",
         [("sudha", "सिलेंडर की हर पाँच साल में जाँच होती है... और तेरे पापा दस साल से डॉक्टर के पास नहीं गए!"),
          ("beta", "हा हा! माँ!"),
          ("sudha", "रुक, अभी उनका भी नंबर लगाती हूँ!"),
          ("beta", "ये वीडियो उसे भेजो, जिसने कभी सिलेंडर का रिंग नहीं पढ़ा।")],
         [("sudha", "The cylinder gets checked every five years... and your father hasn't seen a doctor in ten!"),
          ("beta", "Ha ha! Maa!"),
          ("sudha", "Wait, I'm booking his test right now!"),
          ("beta", "Send this to someone who has never read the ring on their cylinder.")],
         ["READ THE RING", "1906 for leaks"], {"source": IOCL}),
    ])

F["upi"] = dict(
    name="upi_pin",
    line_hi="UPI PIN सिर्फ़ पैसे भेजने के लिए है, पैसे लेने के लिए कभी नहीं।",
    line_en="Your UPI PIN is only for paying money, never for receiving it.",
    title_hi="Paise Lene Ke Liye PIN? Ruko! Ye UPI Ka Sabse Bada Dhokha Hai 😨",
    title_en="Enter PIN To RECEIVE Money? Stop! Your PIN Only Sends It 😨",
    myth="To receive money on UPI you sometimes have to enter your PIN.",
    truth="NPCI: the UPI PIN is entered only for payments, never for receipts; a request or QR code that asks for your PIN "
          "to 'receive' takes money out. Report fraud on 1930 or cybercrime.gov.in.",
    stake="Any phone in your family: the next 'you have won' message",
    case="a home kitchen, Maa about to type her PIN to 'receive' 5,000 rupees",
    steps_hi=["पैसे आने पर PIN नहीं", "PIN = पैसे जाएँगे", "इनाम वाला QR: रुक जाओ", "धोखा हुआ: 1930"],
    steps_en=["No PIN to receive", "PIN = money leaves", "Reward QR or request: stop", "Fooled? Call 1930"],
    sources="NPCI fraud awareness ('UPI pin is to be entered only for payments and not for receipts') and BHIM-UPI guidelines, "
            "npci.org.in; NPCI UPI consolidated circular clause 2.16 (P2P collect not permitted), 2026; I4C, Ministry of Home "
            "Affairs: helpline 1930 and cybercrime.gov.in. Read 26 Dec 2026.",
    tags_hi=["UPI", "UPI PIN", "fraud", "धोखा", "1930", "hindi", "shorts"],
    tags_en=["UPI", "UPI PIN", "UPI fraud", "scam", "1930", "shorts"],
    hashtag="#upi #fraud",
    scenes=[
        ("st_upi_hook",
         [("sudha", "बेटा! कोई मुझे पाँच हज़ार रुपये भेज रहा है! बस पैसे लेने के लिए PIN डालना है!"),
          ("beta", "रुको माँ! मत डालना!")],
         [("sudha", "Beta! Someone is sending me five thousand rupees! I just have to enter my PIN to receive it!"),
          ("beta", "Stop, Maa! Don't!")],
         ["Rs 5,000 FREE?", "just enter PIN"], {"source": NPCI}),
        ("st_upi_key",
         [("beta", "LINE पैसे आते हैं, तो आपको कुछ नहीं करना होता। PIN डाला, मतलब पैसा आपके खाते से बाहर जाएगा।")],
         [("beta", "LINE When money comes in, you don't have to do anything. Enter the PIN, and the money goes out of "
                   "your account.")],
         ["PIN = PAY", "never to receive"], {"source": NPCI}),
        ("st_upi_trick",
         [("sudha", "पर इसमें तो लिखा है, पैसे पाने के लिए!"),
          ("beta", "यही तो चाल है। इनाम के नाम पर भेजा गया पेमेंट रिक्वेस्ट, या QR कोड। और NPCI ख़ुद कहता है, "
                   "PIN सिर्फ़ पेमेंट के लिए है।")],
         [("sudha", "But it says right here, to get money!"),
          ("beta", "That's the trick. A payment request or a QR code, dressed up as a prize. And NPCI itself says, "
                   "the PIN is only for payments.")],
         ["THE TRICK", "a prize that takes"], {"source": NPCI}),
        ("st_upi_1930",
         [("sudha", "और अगर किसी ने पहले ही PIN डाल दिया हो?"),
          ("beta", "तो तुरंत एक नौ तीन शून्य पर फ़ोन करो, या cybercrime.gov.in पर शिकायत करो।")],
         [("sudha", "And if someone has already entered the PIN?"),
          ("beta", "Then call one nine three zero at once, or report it on cybercrime dot gov dot in.")],
         ["FOOLED?", "call 1930"], {"source": I4C}),
        ("st_upi_joke",
         [("sudha", "मतलब तुझे पॉकेट मनी भेजूँ, तो तुझे मेरा PIN नहीं चाहिए?"),
          ("beta", "नहीं माँ।"),
          ("sudha", "बढ़िया! तो PIN भी नहीं मिलेगा... और पॉकेट मनी भी नहीं!"),
          ("beta", "माँ! ये वीडियो उसे भेजो, जिसे अभी 'आपने इनाम जीता' वाला मैसेज आया है।")],
         [("sudha", "So when I send you pocket money, you don't need my PIN?"),
          ("beta", "No, Maa."),
          ("sudha", "Great! Then no PIN for you... and no pocket money either!"),
          ("beta", "Maa! Send this to someone who just got a 'you have won' message.")],
         ["PIN = PAY", "1930 if fooled"], {"source": NPCI}),
    ])

F["fridge"] = dict(
    name="fridge_hot",
    line_hi="गरम खाने से फ्रिज ख़राब नहीं होता, बचा खाना दो घंटे के अंदर फ्रिज में रखो।",
    line_en="Hot food won't hurt your fridge. Get leftovers in within two hours.",
    title_hi="Garam Khana Fridge Mein? Mummy Ka Rule Galat Nikla 😨",
    title_en="Hot Food In The Fridge? The Rule Your Family Got Wrong 😨",
    myth="Hot food must cool completely on the counter first, or it spoils the fridge.",
    truth="US FDA: hot food won't harm your refrigerator; leftovers go in within two hours (one hour above 32 C), in shallow "
          "containers, because bacteria multiply fastest between about 4 and 60 C.",
    stake="Tonight's dal: the pot left out to cool all night",
    case="a home kitchen at night, Maa covering a big hot pot of dal to leave on the counter till morning",
    steps_hi=["दो घंटे के अंदर फ्रिज में", "गर्मी में: एक घंटा", "बड़ा बर्तन: छोटे डिब्बों में बाँटो", "चार से साठ डिग्री: ख़तरा"],
    steps_en=["In the fridge within 2 hours", "Hot day: 1 hour", "Big pot: split into shallow boxes", "4 to 60 C: danger zone"],
    sources="US FDA, Tips to Chill Food ('Hot food won't harm your refrigerator'; shallow containers; 4-60 C) and Are You "
            "Storing Food Safely? (2023: within 2 hours, 1 hour above 32 C), fda.gov; FSSAI catering guidance 2018 (shallow "
            "containers) and meat and poultry note 2021 (5-60 C). Read 26 Dec 2026.",
    tags_hi=["fridge", "food safety", "फ्रिज", "बचा खाना", "hindi", "shorts"],
    tags_en=["fridge", "hot food", "leftovers", "food safety", "shorts", "science"],
    hashtag="#fridge #foodsafety",
    scenes=[
        ("st_fr_hook",
         [("sudha", "ये दाल रात भर बाहर रहने दो। गरम खाना फ्रिज में रखो, तो फ्रिज ख़राब हो जाता है।"),
          ("beta", "माँ, यही तो सबसे बड़ी ग़लतफ़हमी है!")],
         [("sudha", "Leave this dal out all night. Put hot food in the fridge, and the fridge gets ruined."),
          ("beta", "Maa, that's the biggest myth of all!")],
         ["OUT ALL NIGHT?", "to save the fridge"], {"source": FDA}),
        ("st_fr_germs",
         [("beta", "चार से साठ डिग्री के बीच, बैक्टीरिया बहुत तेज़ी से बढ़ते हैं। रात भर बाहर रखी गुनगुनी दाल, "
                   "उनके लिए पूरी रात की पार्टी है।")],
         [("beta", "Between four and sixty degrees, bacteria multiply really fast. Warm dal left out all night is an "
                   "all-night party for them.")],
         ["4-60°C", "the danger zone"], {"source": FDA}),
        ("st_fr_rule",
         [("beta", "LINE अगर बाहर बत्तीस डिग्री से ज़्यादा गर्मी है, तो एक घंटे के अंदर।"),
          ("sudha", "दो घंटे? इतने में तो मेरा पूरा सीरियल ख़त्म हो जाता है!")],
         [("beta", "LINE And if it's hotter than thirty-two degrees, within one hour."),
          ("sudha", "Two hours? That's one whole episode of my serial!")],
         ["2 HOURS", "1 hour if hot"], {"source": FDA}),
        ("st_fr_split",
         [("beta", "बड़ा बर्तन बीच में देर से ठंडा होता है। दाल को छोटे, चपटे डिब्बों में बाँट दो, जल्दी ठंडी होगी।"),
          ("sudha", "अच्छा, अच्छा, समझ गई।")],
         [("beta", "A big pot cools slowly in the middle. Split the dal into small, shallow boxes, and it cools fast."),
          ("sudha", "Okay, okay, I get it.")],
         ["SPLIT IT", "shallow boxes cool fast"], {"source": FDA}),
        ("st_fr_joke",
         [("sudha", "मतलब फ्रिज कभी ख़राब नहीं था?"),
          ("beta", "नहीं माँ।"),
          ("sudha", "तो असली दिक्कत तेरे पापा हैं, जो रात में दस बार फ्रिज खोलकर देखते हैं!"),
          ("beta", "हा हा! ये वीडियो उस घर भेजो, जहाँ दाल रात भर बाहर सोती है।")],
         [("sudha", "So the fridge was never the problem?"),
          ("beta", "No, Maa."),
          ("sudha", "Then the real problem is your father, opening it ten times a night to check!"),
          ("beta", "Ha ha! Send this to the home where the dal sleeps outside all night.")],
         ["2 HOURS", "hot food is fine"], {"source": FDA}),
    ])

HI = {"B-27": "B-27", "expiry?": "एक्सपायरी?", "B = APR-JUN": "B = अप्रैल-जून", "27 = 2027": "27 = 2027",
      "10 YEARS": "10 साल", "then every 5": "फिर हर 5 साल", "DATE PASSED?": "तारीख़ निकल गई?",
      "tell the distributor": "डिस्ट्रीब्यूटर को बताओ", "SMELL GAS?": "गैस की बदबू?", "regulator off": "रेगुलेटर बंद",
      "READ THE RING": "रिंग पढ़ो", "1906 for leaks": "लीक पर 1906",
      "Rs 5,000 FREE?": "5,000 रुपये मुफ़्त?", "just enter PIN": "बस PIN डालो", "PIN = PAY": "PIN = पैसे जाएँगे",
      "never to receive": "लेने के लिए कभी नहीं", "THE TRICK": "यही चाल है", "a prize that takes": "इनाम जो पैसे ले जाए",
      "FOOLED?": "धोखा हुआ?", "call 1930": "1930 पर फ़ोन", "1930 if fooled": "धोखा हो तो 1930",
      "OUT ALL NIGHT?": "रात भर बाहर?", "to save the fridge": "फ्रिज बचाने को", "4-60°C": "4-60°C",
      "the danger zone": "ख़तरे की रेंज", "2 HOURS": "2 घंटे", "1 hour if hot": "गर्मी में 1 घंटा",
      "SPLIT IT": "बाँट दो", "shallow boxes cool fast": "चपटे डिब्बे जल्दी ठंडे", "hot food is fine": "गरम खाना ठीक"}


def main():
    t = F[TOPIC]
    hi = LANG == "hi"
    D = ROOT / "research" / "hero" / (t["name"] + ("_hi" if hi else ""))
    D.mkdir(parents=True, exist_ok=True)
    line = t["line_hi" if hi else "line_en"]
    title = t["title_hi" if hi else "title_en"]
    scenes = [(k, [(w, x.replace("LINE", t["line_hi"])) for w, x in h], [(w, x.replace("LINE", t["line_en"])) for w, x in e], lab, ex)
              for k, h, e, lab, ex in t["scenes"]]
    steps = t["steps_hi" if hi else "steps_en"]
    script = {
        "made": "2026-12-27",
        "title_options": [title],
        "flow": True,
        **({"rate_add": 6} if hi else {"rate_add": 3}),
        "length_test": {"cap_s": 100, "why": "owner 26 Dec 2026: bigger 1-2 min Shorts with a laughing end, like the playlist's "
                        "family kitchen Shorts (Lumenet 45 s, 3D Wala Guru 79-88 s at 3-17M views)"},
        "share": {"myth": t["myth"], "truth": t["truth"], "line": line},
        "reach": {"stake": t["stake"], "case": t["case"], "case_at_s": 0.0, "title": title, "steps": steps,
                  "known_gap": "no news case: the moment is any home, by design for a 'what you can do' topic"},
        "facts": [ln.strip("- ") for ln in __doc__.splitlines() if ln.startswith("- ")],
        "sources": t["sources"],
        "description": (line + "\n\n" + "\n".join("• " + s for s in steps) + "\n\nSources: " + t["sources"] + "\n\n#shorts "
                        + ("#hindi " if hi else "#science ") + t["hashtag"]),
        "tags": t["tags_hi" if hi else "tags_en"],
        "scenes": [{"narration": " ".join(x for _, x in (h if hi else e)),
                    "lines": [{"who": w, "text": x} for w, x in (h if hi else e)]} for _, h, e, _, _ in scenes]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, _, lab, extra) in enumerate(scenes):
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 64, "seconds": 0, **extra}
        if i < len(old) and old[i]["kind"] == kind:
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots}
    if hi:
        spec["hi_labels"] = HI
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(D.name, len(scenes), "scenes,", sum(len(x.split()) for _, h, e, _, _ in scenes for _, x in (h if hi else e)), "words")


if __name__ == "__main__":
    main()
