"""Three family kitchen films (27 Dec 2026): Maa and her son, one useful rule each, a laughing end, Hindi and English.

    python tools/blender/hero/make_story_fam.py lpg|upi|fridge|cooker|helmet|burn|smell en|hi   # -> research/hero/<name>[_hi]/{script,spec}.json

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
Cooker (cooker_check), facts checked 27 Dec 2026
- Domestic pressure cookers must carry the ISI mark to IS 2347 (Domestic Pressure Cooker Quality Control Order 2020, S.O. 294(E), in force 01 Feb 2021 after S.O. 2019(E); BIS Scheme-I list).
- The weight (whistle) sits on the vent tube and holds the pressure near 1 kgf/cm2; a metallic safety plug melts and the gasket can push out through a lid window if the vent is blocked (Prestige manual; Hawkins basic product information).
- Never fill more than two-thirds; rice and food that swells, no more than half (Hawkins safeguards; Prestige manual).
- Check the vent tube is clear just before closing; never force the lid open: hard handles mean pressure inside (Hawkins safeguards).
- Replace the safety plug and gasket after a year of daily use (Prestige manual).
Helmet (helmet_isi), facts checked 27 Dec 2026
- Two-wheeler helmets must meet IS 4151:2015 and carry the ISI mark from 01 Jun 2021 (Helmet for Riders of Two Wheeler Motor Vehicles QCO 2020, MoRTH S.O. 4252(E)).
- Riding without the prescribed helmet: Rs 1,000 fine and licence disqualified for three months (Motor Vehicles Act s.194D, Amendment Act 2019, Gazette).
- A genuine ISI mark carries a licence number CM/L followed by digits; the BIS Care app's Verify Licence Details shows whose licence it is (BIS, BIS Care app guide; BIS Genuine vs Spurious Marks sheet).
- A copied number can still show valid, so the maker named in the app must match the helmet in your hand (our reading of the BIS guide; said as advice, not a BIS quote).
Burn (burn_water), facts checked 28 Dec 2026
- Cool a thermal burn promptly with cool running water; approximately 20 minutes is commonly advised for smaller burns (WHO fact sheet Burns, Oct 2026).
- Hold the burn under cool running water for 20 minutes, as soon as possible, within 3 hours (NHS, Burns and scalds, reviewed Mar 2026).
- Do not apply ice, oils, butter, toothpaste, traditional pastes or other household substances to a burn (WHO fact sheet Burns).
- Remove rings, watches and other tight items early; cover the burn with a clean, non-adherent dressing or cloth (WHO fact sheet Burns; NHS).
- Go to hospital if a burn is very large or deep, on the face, or caused by electricity or a chemical (NHS, Burns and scalds).
Not said: any injury count, any seizure count, any brand or app name, any claim that an expired test date means the cylinder will burst.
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
CK = "Hawkins safeguards; Prestige manual; BIS QCO 2020"
HEL = "MoRTH helmet QCO 2020; MV Act s.194D; BIS Care app"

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

F["cooker"] = dict(
    name="cooker_check",
    line_hi="कुकर दो-तिहाई से ज़्यादा मत भरो, और ढक्कन लगाने से पहले उसकी नली देख लो।",
    line_en="Never fill a cooker more than two-thirds, and look through its vent before you close it.",
    title_hi="Cooker Muh Tak Bhar Diya? Ye 2 Second Ki Jaanch Zaroori Hai 😨",
    title_en="Filling Your Pressure Cooker To The Top? Stop! Do This 2-Second Check 😨",
    myth="A pressure cooker is safe however full you fill it, because the whistle lets the steam out.",
    truth="Cooker makers say never fill more than two-thirds (half for rice and food that swells), check the vent is clear "
          "before closing, never force the lid, and replace the gasket and safety plug after a year of daily use; overfilled "
          "food can block the vent the whistle needs (Hawkins, Prestige).",
    stake="The cooker on your stove tonight: filled to the brim with dal",
    case="a home kitchen, Maa filling the cooker to the very top with dal and rice",
    steps_hi=["दो-तिहाई से ज़्यादा नहीं", "चावल, फूलने वाला खाना: आधा", "बंद करने से पहले नली देखो", "ढक्कन ज़बरदस्ती मत खोलो"],
    steps_en=["Never above two-thirds", "Rice, food that swells: half", "Look through the vent before closing", "Never force the lid open"],
    sources="Hawkins cooker safeguards and basic product information (hawkinscookers.com); Prestige pressure cooker "
            "instruction manual (fill levels, gasket release, safety plug, replace after a year of daily use); BIS Domestic "
            "Pressure Cooker Quality Control Order 2020 (ISI mark to IS 2347, from 01 Feb 2021). Read 27 Dec 2026.",
    tags_hi=["pressure cooker", "कुकर", "kitchen safety", "रसोई", "hindi", "shorts"],
    tags_en=["pressure cooker", "cooker safety", "kitchen safety", "shorts", "science"],
    hashtag="#pressurecooker #kitchensafety",
    scenes=[
        ("st_ck_hook",
         [("sudha", "दाल और चावल एक साथ, कुकर मुँह तक भर दिया। एक बार में सब बन जाएगा!"),
          ("beta", "माँ, रुको! इतना भरा कुकर अपनी ही सीटी का रास्ता बंद कर सकता है।")],
         [("sudha", "Dal and rice together, cooker filled to the top. Everything cooks in one go!"),
          ("beta", "Maa, stop! A cooker this full can block the very path its whistle needs.")],
         ["FULL TO THE TOP?", "stop"], {"source": CK}),
        ("st_ck_parts",
         [("beta", "कुकर में तीन पहरेदार हैं। सीटी, जो भाप छोड़ती है। धातु का सेफ्टी प्लग, जो ज़्यादा गर्मी में पिघल जाता है। "
                   "और रबर की गैसकेट, जो रास्ता बंद होने पर बाहर निकलकर भाप छोड़ देती है।")],
         [("beta", "Your cooker has three guards. The whistle, which lets steam out. A metal safety plug, which melts if it "
                   "gets too hot. And the rubber gasket, which pushes out to let steam escape if the vent gets blocked.")],
         ["3 GUARDS", "whistle, plug, gasket"], {"source": CK}),
        ("st_ck_fill",
         [("beta", "LINE चावल और फूलने वाला खाना, आधे से ज़्यादा नहीं।"),
          ("sudha", "आधा? फिर तो दो बार पकाना पड़ेगा!")],
         [("beta", "LINE Rice and food that swells, no more than half."),
          ("sudha", "Half? Then I'll have to cook twice!")],
         ["2/3 MAX", "rice: half"], {"source": CK}),
        ("st_ck_check",
         [("beta", "और ढक्कन ज़बरदस्ती कभी मत खोलो। हैंडल सख़्त है, मतलब अंदर अभी भी दबाव है। "
                   "गैसकेट और सेफ्टी प्लग, रोज़ इस्तेमाल हो तो साल भर में बदल दो।")],
         [("beta", "And never force the lid open. If the handles are stiff, there's still pressure inside. Gasket and safety "
                   "plug, change them after a year of daily use.")],
         ["NEVER FORCE IT", "stiff = pressure"], {"source": CK}),
        ("st_ck_joke",
         [("sudha", "मतलब सीटी शिकायत नहीं करती, अपना काम करती है?"),
          ("beta", "हाँ माँ।"),
          ("sudha", "चलो, इस घर में कोई तो है जो सीटी बजाकर काम करता है!"),
          ("beta", "हा हा! ये वीडियो उसे भेजो, जो कुकर मुँह तक भरता है।")],
         [("sudha", "So the whistle isn't complaining, it's working?"),
          ("beta", "Yes, Maa."),
          ("sudha", "Good, at least someone in this house whistles AND works!"),
          ("beta", "Ha ha! Send this to the one who fills the cooker to the top.")],
         ["2/3 MAX", "check the vent"], {"source": CK}),
    ])

F["helmet"] = dict(
    name="helmet_isi",
    line_hi="ISI का स्टिकर नहीं, उसके नीचे का CM/L नंबर देखो, और BIS Care ऐप में जाँचो।",
    line_en="Don't trust the ISI sticker, check the CM/L number under it in the BIS Care app.",
    title_hi="300 Ka Helmet, ISI Sticker Ke Saath? Ye Number Check Karo 😨",
    title_en="Your Helmet Has An ISI Sticker? It Can Still Be Fake. Check This Number 😨",
    myth="If a helmet has an ISI sticker, it is a certified safe helmet.",
    truth="Since 01 Jun 2021 every two-wheeler helmet must meet IS 4151 with the ISI mark (MoRTH order); a genuine mark carries "
          "a CM/L licence number you can check in BIS's free BIS Care app, and riding without a proper helmet costs Rs 1,000 "
          "and three months off your licence (MV Act s.194D).",
    stake="The helmet by your door: bought from the roadside for the sticker",
    case="a home kitchen, Maa proudly showing a cheap roadside helmet with an ISI sticker",
    steps_hi=["ISI के नीचे CM/L नंबर ढूँढो", "BIS Care ऐप: Verify Licence Details", "ऐप का नाम = हेलमेट का ब्रांड?", "नंबर नहीं: मत ख़रीदो"],
    steps_en=["Find the CM/L number under ISI", "BIS Care app: Verify Licence Details", "App name = helmet brand?", "No number: don't buy"],
    sources="Helmet for Riders of Two Wheeler Motor Vehicles (Quality Control) Order 2020, MoRTH S.O. 4252(E) (IS 4151:2015, "
            "ISI mark from 01 Jun 2021, bis.gov.in); Motor Vehicles (Amendment) Act 2019, s.194D (Rs 1,000, three months' "
            "disqualification, egazette.gov.in); BIS Care app guide and BIS Genuine vs Spurious Marks sheet (bis.gov.in). "
            "Read 27 Dec 2026.",
    tags_hi=["helmet", "ISI", "हेलमेट", "BIS", "road safety", "hindi", "shorts"],
    tags_en=["helmet", "ISI mark", "fake helmet", "BIS Care", "road safety", "shorts"],
    hashtag="#helmet #roadsafety",
    scenes=[
        ("st_hel_hook",
         [("sudha", "देख, तीन सौ का हेलमेट, और ऊपर ISI भी लिखा है!"),
          ("beta", "माँ, ऐसा स्टिकर तो एक रुपये में मिल जाता है।")],
         [("sudha", "Look, a three hundred rupee helmet, and it even says ISI!"),
          ("beta", "Maa, a sticker like that costs one rupee.")],
         ["ISI = SAFE?", "not always"], {"source": HEL}),
        ("st_hel_law",
         [("beta", "जून दो हज़ार इक्कीस से, हर दोपहिया हेलमेट को BIS के मानक पर खरा उतरना ज़रूरी है। "
                   "और सही हेलमेट न पहनो, तो एक हज़ार रुपये जुर्माना, और तीन महीने लाइसेंस गया।")],
         [("beta", "Since June twenty twenty-one, every two-wheeler helmet must meet the BIS standard. And ride without a "
                   "proper helmet, it's a thousand rupee fine and three months without your licence.")],
         ["SINCE JUNE 2021", "BIS standard, by law"], {"source": HEL}),
        ("st_hel_cml",
         [("beta", "LINE असली ISI निशान के साथ हमेशा एक लाइसेंस नंबर होता है, CM/L और फिर अंक।"),
          ("sudha", "और इस पर? यहाँ तो सिर्फ़ ISI है, नंबर ही नहीं!")],
         [("beta", "LINE A real ISI mark always comes with a licence number, CM/L and then digits."),
          ("sudha", "And this one? It only says ISI, there's no number at all!")],
         ["FIND CM/L", "the licence number"], {"source": HEL}),
        ("st_hel_app",
         [("beta", "नंबर हो, तो BIS Care ऐप खोलो, Verify Licence Details में डालो। ऐप में जो कंपनी का नाम आए, "
                   "वो हेलमेट के ब्रांड से मिलना चाहिए। नंबर कॉपी भी हो सकता है।")],
         [("beta", "If there's a number, open the BIS Care app and type it in Verify Licence Details. The company name the app "
                   "shows must match the brand on your helmet. Numbers can be copied too.")],
         ["CHECK IT", "BIS Care app"], {"source": HEL}),
        ("st_hel_joke",
         [("sudha", "मतलब ये स्टिकर सिर्फ़ स्टिकर को बचाता है?"),
          ("beta", "हाँ माँ!"),
          ("sudha", "ठीक है, हेलमेट नया लाएँगे, और ये स्टिकर मैं फ्रिज पर लगा दूँगी!"),
          ("beta", "हा हा! ये वीडियो उसे भेजो, जिसने अभी सस्ता हेलमेट ख़रीदा है।")],
         [("sudha", "So this sticker only protects... the sticker?"),
          ("beta", "Yes, Maa!"),
          ("sudha", "Fine, we buy a real helmet, and this sticker goes on my fridge!"),
          ("beta", "Ha ha! Send this to someone who just bought a cheap helmet.")],
         ["CHECK CM/L", "not the sticker"], {"source": HEL}),
    ])

BURN = "WHO fact sheet Burns (2026); NHS Burns and scalds"
F["burn"] = dict(
    name="burn_water",
    line_hi="जलने पर पहला इलाज: बीस मिनट तक बहता ठंडा पानी, टूथपेस्ट नहीं।",
    line_en="First aid for a burn is cool running water for twenty minutes, not toothpaste.",
    title_hi="Jale Par Toothpaste? Ruko! Ye 20 Minute Wala Ilaaj Karo 😨",
    title_en="Toothpaste On A Burn? Stop! Do This For 20 Minutes Instead 😨",
    myth="Toothpaste, ice or butter on a burn cools it and helps it heal.",
    truth="WHO says cool a burn promptly under cool running water, about 20 minutes for smaller burns, and never put ice, oil, "
          "butter, toothpaste or home pastes on it; the NHS says 20 minutes, within 3 hours, and hospital for large, deep, "
          "face, electrical or chemical burns.",
    stake="Your own kitchen tonight: the hot tawa, and the toothpaste tube the family reaches for first",
    case="a home kitchen, Maa burns her hand on a hot tawa and grabs toothpaste",
    steps_hi=["बहता ठंडा पानी, 20 मिनट", "बर्फ़, तेल, मक्खन, टूथपेस्ट: नहीं", "अँगूठी-चूड़ी जल्दी उतारो", "साफ़ कपड़े से हल्का ढको",
              "बड़ा, गहरा, चेहरा, करंट, केमिकल: अस्पताल"],
    steps_en=["Cool running water, 20 minutes", "No ice, oil, butter or toothpaste", "Rings and bangles off early",
              "Cover loosely with a clean cloth", "Big, deep, face, electric or chemical: hospital"],
    sources="WHO fact sheet, Burns (who.int, updated Oct 2026); NHS, Burns and scalds (nhs.uk, reviewed Mar 2026). Read 28 Dec 2026.",
    tags_hi=["burn first aid", "जलना", "toothpaste", "first aid", "kitchen safety", "hindi", "shorts"],
    tags_en=["burn first aid", "toothpaste on burn", "first aid", "kitchen safety", "burns", "shorts"],
    hashtag="#firstaid #burns",
    scenes=[
        ("st_burn_hook",
         [("sudha", "आह! तवा! रुक, रुक, टूथपेस्ट लगा लेती हूँ, ठंडा लगता है।"),
          ("beta", "नहीं माँ! टूथपेस्ट कोई इलाज नहीं है। हाथ अभी नल के नीचे करो।")],
         [("sudha", "Aah! The tawa! Wait, wait, toothpaste. It feels so cool."),
          ("beta", "Maa, no! Toothpaste is not first aid. Hand under the tap, right now.")],
         ["TOOTHPASTE?", "on a burn"], {"source": BURN}),
        ("st_burn_tap",
         [("beta", "LINE WHO और NHS, दोनों यही कहते हैं।"),
          ("sudha", "बीस मिनट? मेरी रोटियाँ जल जाएँगी!"),
          ("beta", "जलने दो माँ, आपका हाथ ज़्यादा ज़रूरी है।")],
         [("beta", "LINE That's what WHO and the NHS both say."),
          ("sudha", "Twenty minutes? My rotis will burn!"),
          ("beta", "Let them burn, Maa. Your hand matters more.")],
         ["20 MIN", "cool running water"], {"source": BURN}),
        ("st_burn_no",
         [("beta", "और जले पर बर्फ़ नहीं, तेल नहीं, मक्खन नहीं, टूथपेस्ट नहीं, कोई घरेलू लेप नहीं। बस ठंडा पानी।")],
         [("beta", "And on a burn: no ice, no oil, no butter, no toothpaste, no home paste. Just cool water.")],
         ["NEVER", "ice, oil, butter, paste"], {"source": BURN}),
        ("st_burn_ring",
         [("beta", "अँगूठी और चूड़ियाँ जल्दी उतार दो, फिर साफ़ कपड़े से हल्का ढक दो। जला बड़ा हो, गहरा हो, चेहरे पर हो, "
                   "या करंट या केमिकल से हो, तो सीधे अस्पताल।")],
         [("beta", "Take off rings and bangles early, then cover it loosely with a clean cloth. If it's big, deep, on the face, "
                   "or from electricity or chemicals, go straight to hospital.")],
         ["RINGS OFF", "clean cloth over it"], {"source": BURN}),
        ("st_burn_joke",
         [("sudha", "मतलब बीस मिनट मैं बस यहीं खड़ी रहूँ?"),
          ("beta", "हाँ माँ! आज रोटियाँ मैं बनाऊँगा।"),
          ("sudha", "तू? फिर फ़ायर ब्रिगेड का नंबर भी तैयार रख!"),
          ("beta", "हा हा! ये वीडियो उस घर में भेजो, जहाँ जले पर सबसे पहले टूथपेस्ट लगता है। बीस मिनट ठंडा पानी, बस।")],
         [("sudha", "So I just stand here for twenty minutes?"),
          ("beta", "Yes, Maa! Today I'll make the rotis."),
          ("sudha", "You? Then keep the fire brigade's number ready too!"),
          ("beta", "Ha ha! Send this to the home where toothpaste is the first aid kit. Twenty minutes of cool water, that's it.")],
         ["COOL WATER", "not toothpaste"], {"source": BURN}),
    ])

# 29 Dec 2026, owner: every new film in the That British Guy / Influx Picture style. Faceless mannequins in a dressed
# kitchen, ONE narrator talking to "you", a secret revealed. Facts checked 29 Dec 2026:
# - "LPG has only a very faint smell ... necessary to add some odourant"; "Ethyl Mercaptan is normally used as stenching
#   agent"; amount "sufficient to allow detection in atmosphere 1/5 of lower limit of flammability ... as per IS : 4576";
#   LPG vapour is "1.5 to 2.0 times heavier than air" and settles at ground level; colourless (Numaligarh Refinery Ltd,
#   LPG Specifications, nrl.co.in).
# - "LPG is odourless but Ethyl Mercaptan is added as odorant as per IS 4576 standard"; vapour density 1.8 (air = 1)
#   (GAIL, LPG Transmission, gailonline.com).
# - Leak: regulator off, no switches, phones or flame, open doors and windows, call 1906 (IOCL Citizen Charter, checked 26 Dec).
SMELL = "NRL LPG Specifications; GAIL LPG; IOCL charter"
N_ = "nar"
F["smell"] = dict(
    name="smell_added", people="mannequin",
    line_hi="गैस की बदबू ख़तरा नहीं, चेतावनी है: LPG में वो जानबूझकर मिलाई जाती है।",
    line_en="The smell of a gas leak isn't the gas. It's a warning added on purpose.",
    title_hi="Gas Mein Asal Mein Koi Smell Nahi Hoti. Phir Ye Badbu Kahan Se Aati Hai? 😨",
    title_en="Cooking Gas Has Almost No Smell. So What Are You Smelling? 😨",
    myth="The strong smell of a gas leak is the smell of the cooking gas itself.",
    truth="LPG has only a very faint smell and no colour; ethyl mercaptan is added as a stenching agent so a leak can be "
          "smelled at one fifth of the lower flammable limit (IS 4576, per Numaligarh Refinery and GAIL). The vapour is "
          "1.5-2 times heavier than air, so it settles low.",
    stake="Your kitchen tonight: the cylinder by the stove, and the smell you were told to trust",
    case="any home kitchen with an LPG cylinder",
    steps_hi=["गैस में ख़ुद लगभग कोई गंध नहीं", "बदबू जानबूझकर मिलाई जाती है (एथिल मरकैप्टन)", "आग के स्तर के 1/5 पर ही बदबू आए",
              "गैस हवा से भारी, फ़र्श पर फैलती है", "बदबू आए: रेगुलेटर बंद, स्विच-फ़ोन-आग नहीं, खिड़कियाँ खोलें, 1906"],
    steps_en=["LPG itself has almost no smell", "A smell is added on purpose (ethyl mercaptan)", "You smell it at 1/5 of the level that burns",
              "It's heavier than air and spreads on the floor", "Smell gas: regulator off, no switches, phones or flame, open up, call 1906"],
    sources="Numaligarh Refinery Ltd, LPG Specifications (nrl.co.in); GAIL, LPG Transmission (gailonline.com); IOCL Citizen Charter "
            "on LPG (iocl.com). Read 29 Dec 2026.",
    tags_hi=["LPG", "gas leak", "गैस की बदबू", "kitchen safety", "science", "hindi", "shorts"],
    tags_en=["LPG", "gas leak smell", "ethyl mercaptan", "kitchen safety", "science facts", "shorts"],
    hashtag="#lpg #gasleak",
    scenes=[
        ("st_sm_hook",
         [(N_, "गैस लीक की वो तेज़ बदबू? वो गैस की है ही नहीं। रसोई गैस में ख़ुद लगभग कोई गंध होती ही नहीं।")],
         [(N_, "That smell of a gas leak? It isn't the gas. Cooking gas has almost no smell at all.")],
         ["NO SMELL?", "the gas itself"], {"source": SMELL}),
        ("st_sm_inside",
         [(N_, "इस लाल सिलेंडर में ब्यूटेन और प्रोपेन है, दबाकर तरल बनाया हुआ। अपने आप में इसकी गंध बहुत हल्की है, और रंग कोई नहीं।")],
         [(N_, "Inside this red cylinder is butane and propane, squeezed into a liquid. On its own, it has only a very faint smell, and no colour.")],
         ["BUTANE + PROPANE", "faint smell, no colour"], {"source": SMELL}),
        ("st_sm_add",
         [(N_, "इसलिए इसमें जानबूझकर बदबू मिलाई जाती है: एथिल मरकैप्टन नाम का केमिकल, भारतीय मानक IS 4576 के हिसाब से।")],
         [(N_, "So a smell is added on purpose: a chemical called ethyl mercaptan, under the Indian Standard IS 4576.")],
         ["SMELL ADDED", "ethyl mercaptan"], {"source": SMELL}),
        ("st_sm_fifth",
         [(N_, "और कितनी मिलानी है, इसका भी नियम है। इतनी, कि गैस आग पकड़ने वाले स्तर के सिर्फ़ पाँचवें हिस्से तक पहुँचे, "
                "और बदबू आ जाए। आपकी नाक को पहले ही ख़बर मिल जाती है।")],
         [(N_, "And there's a rule for how much. Enough that you smell a leak when the gas is only one fifth of the way to the "
               "level where it can catch fire. Your nose gets a head start.")],
         ["1/5", "of the level that burns"], {"source": SMELL}),
        ("st_sm_heavy",
         [(N_, "ये गैस हवा से डेढ़ से दो गुना भारी भी है। इसलिए लीक ऊपर नहीं उड़ती, नीचे बैठकर फ़र्श पर फैलती है।")],
         [(N_, "The gas is also one and a half to two times heavier than air. So a leak doesn't float up. It sinks, and spreads across the floor.")],
         ["HEAVIER THAN AIR", "it sinks to the floor"], {"source": SMELL}),
        ("st_sm_do",
         [(N_, "तो बदबू आए तो: रेगुलेटर बंद। स्विच, फ़ोन या आग, कुछ नहीं। दरवाज़े-खिड़कियाँ खोलिए, और लीक हेल्पलाइन 1906 पर फ़ोन कीजिए।")],
         [(N_, "So if you smell it: regulator off. Don't touch switches, phones or flames. Open the doors and windows, and call the leak line, 1906.")],
         ["SMELL GAS?", "regulator off, call 1906"], {"source": SMELL}),
        ("st_sm_end",
         [(N_, "मतलब, गैस की बदबू ख़तरा नहीं, चेतावनी है: LPG में वो जानबूझकर मिलाई जाती है। ये वीडियो उसे भेजिए, जो सोचता है गैस की तो गंध ही ऐसी होती है।")],
         [(N_, "So the smell of a gas leak isn't the gas. It's a warning added on purpose. Send this to the person who thinks gas just smells like that.")],
         ["THE SMELL", "is your warning"], {"source": SMELL}),
    ])

# 29 Dec 2026, owner: new format, and the kuro clips Kuru Toga Short (36 s, 15.4M in 4 days): ONE hidden mechanism in
# ~35 s with a playful end. Facts checked 29 Dec 2026:
# - Door-gasket magnets of "barium ferrite" bonded in rubber for "flexibility", "exerting door closing forces"
#   (Westinghouse patent US 3,132,386, 1964).
# - Flexible magnets are "magnetized in a multi-polar arrangement: N-S-N-S" (Dexter Magnetic); fridge magnets are "made
#   with alternating lines of North and South poles" (University of Iowa physics demo). Spacing varies by maker: said as
#   "a few millimetres". Not said: "all the field on one side".
# - US law since 1956 (15 U.S.C. 1211): a refrigerator needs "a device, enabling the door thereof to be opened from the
#   inside"; CPSC: "a mechanism, such as a magnet, permitting a child to push open the door", after children were trapped.
FM = "US patent 3,132,386; Dexter Magnetic; Univ. of Iowa; 15 U.S.C. 1211; US CPSC"
F["fridge_mag"] = dict(
    name="fridge_magnet", people="mannequin", rate_en=8,   # short sentences = many breaths: 154 wpm at 0
    line_hi="फ्रिज का दरवाज़ा लॉक नहीं है, उसे धारीदार मैग्नेट पकड़ता है, जिसे बच्चा भी धक्का देकर खोल दे।",
    line_en="Your fridge door isn't locked. It's held by a striped magnet a child can push open.",
    title_hi="Fridge Ke Darwaze Mein Kundi Hi Nahi Hai. Phir Band Kaise Rehta Hai? 🤯",
    title_en="Your Fridge Door Has No Latch. So What Holds It Shut? 🤯",
    myth="A fridge door stays shut because of a catch or a lock in the door.",
    truth="The rubber door seal holds a flexible magnet (ferrite in rubber) magnetised in alternating north-south stripes; "
          "since a 1956 US law, fridge doors must open from inside, and the CPSC names a magnet that a child can push open.",
    stake="The fridge in your kitchen, and the child who hides in a box when playing",
    case="any home fridge",
    steps_hi=["दरवाज़े की रबर सील में मैग्नेट है", "नॉर्थ-साउथ की पतली पट्टियाँ", "1956 का अमेरिकी क़ानून: अंदर से खुले",
              "मैग्नेट: बच्चा भी धक्का देकर खोल दे"],
    steps_en=["A magnet hides in the rubber door seal", "It's magnetised in thin north-south stripes",
              "A 1956 US law: the door must open from inside", "A magnet lets even a child push it open"],
    sources="Westinghouse patent US 3,132,386 (1964); Dexter Magnetic, flexible magnet sheets; University of Iowa physics "
            "demonstration 5G10.11; 15 U.S.C. 1211 (Refrigerator Safety Act, 1956); US CPSC release, 1984. Read 29 Dec 2026.",
    tags_hi=["fridge", "magnet", "फ्रिज", "how it works", "science", "hindi", "shorts"],
    tags_en=["fridge magnet", "how it works", "fridge door", "magnets", "science facts", "shorts"],
    hashtag="#howitworks #magnets",
    scenes=[
        ("st_fm_hook",
         [(N_, "आपके फ्रिज के दरवाज़े में कोई कुंडी नहीं है। तो उसे बंद कौन रखता है?")],
         [(N_, "Your fridge door has no latch. So what's holding it shut?")],
         ["NO LATCH?", "so what holds it"], {"source": FM}),
        ("st_fm_seal",
         [(N_, "रबर की सील को पलटिए, अंदर एक मैग्नेट छुपा है। रबर में मिला मैग्नेट का पाउडर, जो मुड़ भी जाता है।")],
         [(N_, "Peel back the rubber seal, and there's a magnet inside. Magnet powder mixed into rubber, so it bends.")],
         ["A MAGNET", "inside the rubber"], {"source": FM}),
        ("st_fm_stripes",
         [(N_, "और ये एक मैग्नेट नहीं है। इसमें पतली पट्टियाँ हैं: नॉर्थ, साउथ, नॉर्थ, साउथ, कुछ मिलीमीटर की दूरी पर।")],
         [(N_, "And it isn't one magnet. It's magnetised in thin stripes: north, south, north, south, a few millimetres apart.")],
         ["N S N S", "thin stripes"], {"source": FM}),
        ("st_fm_why",
         [(N_, "कुंडी क्यों नहीं? पुराने फ्रिज बाहर से बंद होते थे, और अंदर छुपे बच्चे फँस जाते थे। 1956 में अमेरिका के क़ानून ने कहा: "
                "दरवाज़ा अंदर से खुलना चाहिए।")],
         [(N_, "Why no latch? Old fridges locked from outside, and children hiding inside got trapped. A 1956 US law said the "
               "door must open from inside.")],
         ["1956 LAW", "open from inside"], {"source": FM}),
        ("st_fm_end",
         [(N_, "मतलब फ्रिज का दरवाज़ा लॉक नहीं है, उसे धारीदार मैग्नेट पकड़ता है, जिसे बच्चा भी धक्का देकर खोल दे। बस, कसकर गले लगाया हुआ है।")],
         [(N_, "So your fridge door isn't locked. It's held by a striped magnet a child can push open. Basically, a very tight hug.")],
         ["A TIGHT HUG", "a child can push it open"], {"source": FM}),
    ])

HI = {"NO LATCH?": "कुंडी नहीं?", "so what holds it": "तो पकड़ता कौन है", "A MAGNET": "एक मैग्नेट",
      "inside the rubber": "रबर के अंदर", "N S N S": "N S N S", "thin stripes": "पतली पट्टियाँ", "1956 LAW": "1956 का क़ानून",
      "open from inside": "अंदर से खुले", "A TIGHT HUG": "कसकर गले लगाया", "a child can push it open": "बच्चा भी खोल दे",
      "NO SMELL?": "गंध नहीं?", "the gas itself": "गैस में ख़ुद", "BUTANE + PROPANE": "ब्यूटेन + प्रोपेन",
      "faint smell, no colour": "हल्की गंध, रंग नहीं", "SMELL ADDED": "बदबू मिलाई", "ethyl mercaptan": "एथिल मरकैप्टन",
      "1/5": "1/5", "of the level that burns": "आग वाले स्तर का", "HEAVIER THAN AIR": "हवा से भारी",
      "it sinks to the floor": "फ़र्श पर बैठती है", "SMELL GAS?": "बदबू आई?", "regulator off, call 1906": "रेगुलेटर बंद, 1906",
      "THE SMELL": "ये बदबू", "is your warning": "आपकी चेतावनी है",
      "B-27": "B-27", "expiry?": "एक्सपायरी?", "B = APR-JUN": "B = अप्रैल-जून", "27 = 2027": "27 = 2027",
      "10 YEARS": "10 साल", "then every 5": "फिर हर 5 साल", "DATE PASSED?": "तारीख़ निकल गई?",
      "tell the distributor": "डिस्ट्रीब्यूटर को बताओ", "SMELL GAS?": "गैस की बदबू?", "regulator off": "रेगुलेटर बंद",
      "READ THE RING": "रिंग पढ़ो", "1906 for leaks": "लीक पर 1906",
      "Rs 5,000 FREE?": "5,000 रुपये मुफ़्त?", "just enter PIN": "बस PIN डालो", "PIN = PAY": "PIN = पैसे जाएँगे",
      "never to receive": "लेने के लिए कभी नहीं", "THE TRICK": "यही चाल है", "a prize that takes": "इनाम जो पैसे ले जाए",
      "FOOLED?": "धोखा हुआ?", "call 1930": "1930 पर फ़ोन", "1930 if fooled": "धोखा हो तो 1930",
      "OUT ALL NIGHT?": "रात भर बाहर?", "to save the fridge": "फ्रिज बचाने को", "4-60°C": "4-60°C",
      "the danger zone": "ख़तरे की रेंज", "2 HOURS": "2 घंटे", "1 hour if hot": "गर्मी में 1 घंटा",
      "FULL TO THE TOP?": "मुँह तक भरा?", "stop": "रुको", "3 GUARDS": "3 पहरेदार", "whistle, plug, gasket": "सीटी, प्लग, गैसकेट", "2/3 MAX": "2/3 से ज़्यादा नहीं", "rice: half": "चावल: आधा", "NEVER FORCE IT": "ज़बरदस्ती नहीं", "stiff = pressure": "सख़्त = दबाव", "check the vent": "नली देखो", "ISI = SAFE?": "ISI = सुरक्षित?", "not always": "हमेशा नहीं", "SINCE JUNE 2021": "जून 2021 से", "BIS standard, by law": "BIS मानक, क़ानूनन", "FIND CM/L": "CM/L ढूँढो", "the licence number": "लाइसेंस नंबर", "CHECK IT": "जाँचो", "BIS Care app": "BIS Care ऐप", "CHECK CM/L": "CM/L जाँचो", "not the sticker": "स्टिकर नहीं", "SPLIT IT": "बाँट दो", "shallow boxes cool fast": "चपटे डिब्बे जल्दी ठंडे", "hot food is fine": "गरम खाना ठीक", "TOOTHPASTE?": "टूथपेस्ट?", "on a burn": "जले पर", "20 MIN": "20 मिनट", "cool running water": "बहता ठंडा पानी", "NEVER": "कभी नहीं", "ice, oil, butter, paste": "बर्फ़, तेल, मक्खन, पेस्ट", "RINGS OFF": "अँगूठी उतारो", "clean cloth over it": "साफ़ कपड़ा ऊपर", "COOL WATER": "ठंडा पानी", "not toothpaste": "टूथपेस्ट नहीं"}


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
        "made": {"burn": "2026-12-28", "smell": "2026-12-29", "fridge_mag": "2026-12-29"}.get(TOPIC, "2026-12-27"),
        "title_options": [title],
        "flow": True,
        **({"rate_add": 6} if hi else {"rate_add": t.get("rate_en", 0) if t.get("people") else 3}),   # the Oliver narrator is paced in CAST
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
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "cycles", "samples": 32, "seconds": 0, **extra}
        if i < len(old) and old[i]["kind"] == kind:
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots}
    if t.get("people"):
        spec["people"] = t["people"]                                 # 29 Dec 2026: faceless mannequins, dressed set (look_test.py)
    if hi:
        spec["hi_labels"] = HI
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(D.name, len(scenes), "scenes,", sum(len(x.split()) for _, h, e, _, _ in scenes for _, x in (h if hi else e)), "words")


if __name__ == "__main__":
    main()
