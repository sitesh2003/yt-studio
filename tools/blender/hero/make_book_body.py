"""Book: "The Secret Life Of Your Cells" (29 Nov 2026). Main + Hindi share one render (look v2, micro_body.py).

Facts checked 29 Nov 2026 against the sources named on the shots (notes: research/hero/book_body/facts_checked.md).
    python tools/blender/hero/make_book_body.py write     # book_body(+_hi)/script.json + spec.json
    voice both, timings.py both, then:
    python tools/blender/hero/make_book_body.py seconds   # render/event seconds (one render, two voices)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "research" / "hero"

SENDER16 = "Sender, Fuchs & Milo 2016, PLoS Biol 14:e1002533"
SENDER21 = "Sender & Milo 2021, Nat Med 27:45"
EVANS = "Evans & Fung 1972, Microvasc Res 4:335"
GUYTON = "Guyton & Hall, Textbook of Medical Physiology"
SPLEEN = "Mebius & Kraal 2005, Nat Rev Immunol 5:606"
BUTLER = "Butler et al. 2010, PLoS One 5:e11921"
PURVES = "Purves et al., Neuroscience (2nd ed.)"
FIX = "Fix & Brueckner 2009, via PMC7199464"
LUGER = "Luger et al. 1997, Nature 389:251"
BIONUM = "Milo & Phillips, Cell Biology by the Numbers"
WATT = "Watt et al. 2010, PNAS 107:16823"
KIENLE = "Kienle et al. 1996, Appl Opt 35:1151"
MACHLUS = "Machlus & Italiano 2013, J Cell Biol 201:785"
MOREAU = "Moreau et al. 2023, PNAS 120:e2300095120"


def S(kind, en, hi, **k):
    return dict(kind=kind, overlay="label" if "label" in k else "none", **k), en, hi


def C(n, title):
    return {"chapter": [f"CHAPTER {n}", title]}


SC = [
    # ---- cold open
    S("body_vessel", "Right now, millions of tiny red discs are tumbling through you, and you are making new ones faster than you can count.",
      "इस वक़्त आपके अंदर लाखों नन्ही लाल तश्तरियाँ लुढ़कती हुई दौड़ रही हैं, और आप उन्हें गिनती से भी तेज़ बना रहे हैं।",
      label=["INSIDE YOU, RIGHT NOW", "an artery, ~0.05 mm wide"], speed=46),
    S("body_census", "Every second you make about four million new cells, and most of your cells are red blood cells.",
      "हर सेकंड आप लगभग चालीस लाख नई कोशिकाएँ बनाते हैं, और आपकी ज़्यादातर कोशिकाएँ लाल रक्त कोशिकाएँ हैं।",
      label=["~4 MILLION A SECOND", "new cells, every second"], source=SENDER21),
    S("body_nucleus", "This is the secret life of your cells, in ten questions. Each one leads to the next.",
      "यह है आपकी कोशिकाओं की गुप्त ज़िंदगी, दस सवालों में। हर सवाल अगले तक ले जाता है।", dive=True),
    # ---- 1 census
    S("body_census", "Chapter one. What are you actually made of?", "अध्याय एक। आप असल में किस चीज़ से बने हैं?",
      **C(1, "What Are You Actually Made Of?")),
    S("body_census", "Count every human cell in an adult body, and you get about thirty trillion.",
      "एक वयस्क शरीर की हर इंसानी कोशिका गिनिए, तो लगभग तीस लाख करोड़ बनती हैं।",
      label=["~30 TRILLION", "human cells in an adult"], source=SENDER16),
    S("body_census", "If you counted one cell every second, without stopping, you would need nearly a million years.",
      "अगर आप बिना रुके हर सेकंड एक कोशिका गिनें, तो आपको लगभग दस लाख साल लगेंगे।",
      label=["~1 MILLION YEARS", "counting one a second"]),
    S("body_census", "Muscle, bone, brain and skin feel like most of you. By count, they are not.",
      "मांसपेशी, हड्डी, दिमाग़ और त्वचा लगते हैं कि यही आप हैं। पर गिनती में ऐसा नहीं है।"),
    S("body_census", "About eighty four of every hundred of your cells are red blood cells.",
      "आपकी हर सौ कोशिकाओं में से लगभग चौरासी, लाल रक्त कोशिकाएँ हैं।",
      label=["84 OF EVERY 100", "are red blood cells"], source=SENDER16),
    S("body_census", "They are tiny, so they are only a small part of your weight. But in numbers, they win easily.",
      "वे बहुत छोटी हैं, इसलिए वज़न में उनका हिस्सा कम है। पर गिनती में वे आसानी से जीत जाती हैं।"),
    S("body_vessel", "Each one is a flexible disc, about eight thousandths of a millimetre across, thinner in the middle than at the rim.",
      "हर एक लचीली तश्तरी है, लगभग आठ हज़ारवाँ millimetre चौड़ी, और किनारे से ज़्यादा बीच में पतली।",
      label=["~7.8 MICROMETRES", "thin middle, thick rim"], source=EVANS, speed=20, count=120),
    S("body_vessel", "And a grown red cell has no nucleus at all. It gave it up to make room for haemoglobin, the protein that carries oxygen.",
      "और बड़ी हो चुकी लाल कोशिका में nucleus होता ही नहीं। उसने haemoglobin के लिए जगह बनाने को उसे छोड़ दिया, वही protein जो ऑक्सीजन ढोता है।",
      label=["NO NUCLEUS", "room for haemoglobin"], speed=26, look_back=True),
    S("body_vessel", "Let's follow one of them, from here to the end of its life.",
      "चलिए इनमें से एक के पीछे चलते हैं, यहाँ से उसकी ज़िंदगी के आख़िर तक।", speed=34, hero=True,
      label=["OUR RED CELL", "follow it"]),
    S("body_vessel", "So where is our cell going, and how fast?", "तो हमारी कोशिका जा कहाँ रही है, और कितनी तेज़?",
      speed=40, hero=True),
    # ---- 2 the lap
    S("body_vessel", "Chapter two. How fast does your blood go round?", "अध्याय दो। आपका ख़ून कितनी तेज़ी से चक्कर लगाता है?",
      speed=40, **C(2, "How Fast Does Your Blood Go Round?")),
    S("body_vessel", "At rest, your heart pumps about five litres of blood every minute.",
      "आराम के समय, आपका दिल हर मिनट लगभग पाँच लीटर ख़ून पंप करता है।",
      label=["~5 LITRES A MINUTE", "your heart, at rest"], source=GUYTON, speed=50),
    S("body_vessel", "That is roughly all the blood you have. So in about a minute, the whole lot goes round once.",
      "यह लगभग उतना ही है जितना ख़ून आपके पास है। तो लगभग एक मिनट में, पूरा ख़ून एक चक्कर लगा लेता है।",
      label=["ABOUT 1 MINUTE", "for one lap of the body"], source=GUYTON, speed=60, white=True, hero=True),
    S("body_vessel", "From your heart to your toes and back, and through your lungs, again and again, all day.",
      "दिल से पैरों की उँगलियों तक और वापस, और फेफड़ों से होकर, बार-बार, पूरे दिन।", speed=55, look_back=True),
    S("body_vessel", "On the way back to the heart, it travels in your veins, carrying far less oxygen.",
      "दिल की ओर लौटते हुए, यह आपकी नसों में चलता है, और इसमें ऑक्सीजन बहुत कम होती है।", speed=30, dark=True),
    S("body_vessel", "Which brings up an old myth: that the blood in your veins is blue.",
      "जिससे एक पुराना भ्रम याद आता है: कि आपकी नसों का ख़ून नीला होता है।", speed=30, dark=True,
      label=["BLUE BLOOD?", "an old myth"]),
    S("body_vessel", "It is not. Blood low in oxygen is a darker red, but it is always red.",
      "ऐसा नहीं है। कम ऑक्सीजन वाला ख़ून गहरा लाल होता है, पर रहता हमेशा लाल ही है।", speed=30, dark=True,
      label=["ALWAYS RED", "darker when low in oxygen"], source=KIENLE),
    S("body_vessel", "Veins look blue because of how your skin scatters and absorbs light, how deep the vein sits, and how your eyes judge its colour against the skin around it.",
      "नसें नीली इसलिए दिखती हैं क्योंकि आपकी त्वचा रोशनी को कैसे बिखेरती और सोखती है, नस कितनी गहराई में है, और आपकी आँखें उसके रंग को आसपास की त्वचा के मुक़ाबले कैसे आँकती हैं।",
      speed=24, dark=True, label=["WHY VEINS LOOK BLUE", "skin, depth, your eyes"], source=KIENLE),
    S("body_vessel", "It is a trick of light, not a blue liquid. Every drop of your blood is red, all the way round.",
      "यह रोशनी का खेल है, कोई नीला द्रव नहीं। आपके ख़ून की हर बूँद पूरे रास्ते लाल है।", speed=40),
    S("body_vessel", "In the big arteries it rushes. But it has to reach every cell, so the pipes keep splitting, narrower and narrower.",
      "बड़ी धमनियों में यह तेज़ दौड़ता है। पर इसे हर कोशिका तक पहुँचना है, तो नलियाँ बँटती जाती हैं, पतली और पतली।",
      speed=34),
    S("body_capillary", "Until the narrowest ones are thinner than the red cell itself.",
      "जब तक सबसे पतली नलियाँ, ख़ुद लाल कोशिका से भी पतली न हो जाएँ।"),
    # ---- 3 capillary
    S("body_capillary", "Chapter three. How does a cell wider than the pipe get through?",
      "अध्याय तीन। नली से चौड़ी कोशिका उसमें से निकलती कैसे है?", **C(3, "How Does A Cell Wider Than The Pipe Get Through?")),
    S("body_capillary", "These are capillaries. Many are just five to ten thousandths of a millimetre wide.",
      "ये हैं capillaries। कई सिर्फ़ पाँच से दस हज़ारवाँ millimetre चौड़ी होती हैं।",
      label=["CAPILLARIES", "~5 to 10 micrometres"], source=GUYTON, look_y=10, hero=True),
    S("body_capillary", "A red cell is about eight. So it cannot just roll through.",
      "लाल कोशिका लगभग आठ की है। तो वह बस लुढ़ककर नहीं निकल सकती।", label=["CELL ~7.8 MICROMETRES", "wider than many capillaries"]),
    S("body_capillary", "Watch our cell at the entrance. It deforms and stretches into a cup shape, like an umbrella in the wind, and slips through in single file.",
      "मुहाने पर हमारी कोशिका को देखिए। वह हवा में छाते की तरह खिंचकर कटोरी जैसी बन जाती है, और एक कतार में फिसलकर निकल जाती है।",
      label=["IT DEFORMS", "a cup, single file"], look_y=-34, speed=10, hero=True),
    S("body_capillary", "Squeezed against the thin wall, it hands its oxygen to the cells right next to it.",
      "पतली दीवार से सटकर, वह अपनी ऑक्सीजन ठीक बगल की कोशिकाओं को दे देती है।", look_y=20),
    S("body_capillary", "Then it springs back into a disc, ready for the next lap.",
      "फिर वह उछलकर वापस तश्तरी बन जाती है, अगले चक्कर के लिए तैयार।", look_y=60),
    S("body_capillary", "That bending is its whole job. A red cell that cannot bend is in trouble.",
      "यह मुड़ना ही उसका असली काम है। जो लाल कोशिका मुड़ न सके, वह मुसीबत में है।",
      label=["FLEXIBLE", "or it gets stuck"]),
    S("body_spleen", "And your body checks for exactly that.", "और आपका शरीर ठीक इसी की जाँच करता है।"),
    # ---- 4 spleen
    S("body_spleen", "Chapter four. Where do old red cells go?", "अध्याय चार। पुरानी लाल कोशिकाएँ कहाँ जाती हैं?",
      **C(4, "Where Do Old Red Cells Go?")),
    S("body_spleen", "A red cell lasts about a hundred and twenty days. With no nucleus, it cannot repair itself.",
      "एक लाल कोशिका लगभग एक सौ बीस दिन चलती है। nucleus न होने से, वह अपनी मरम्मत नहीं कर सकती।",
      label=["~120 DAYS", "then it is worn out"], source=SPLEEN),
    S("body_spleen", "In your spleen, blood must squeeze between the cells of a vessel wall, through slits under a thousandth of a millimetre.",
      "आपकी तिल्ली में, ख़ून को एक नली की दीवार की कोशिकाओं के बीच से, एक हज़ारवें millimetre से भी पतली दरारों से निचुड़ना पड़ता है।",
      label=["THE SPLEEN", "slits under 1 micrometre"], source=MOREAU, hero=True),
    S("body_spleen", "Young cells turn edge on and squeeze through, pinched into a dumbbell. Our cell makes it, this time.",
      "जवान कोशिकाएँ किनारे से मुड़कर, बीच से दबकर, निचुड़ते हुए निकल जाती हैं। हमारी कोशिका इस बार निकल जाती है।",
      old=False, hero=True),
    S("body_spleen", "An old, stiff cell gets stuck. And something comes for it.",
      "एक पुरानी, सख़्त कोशिका अटक जाती है। और कोई उसे लेने आता है।", label=["STUCK", "an old, stiff cell"]),
    S("body_spleen", "A macrophage, a clean up cell, swallows it whole and breaks it down.",
      "एक macrophage, यानी सफ़ाई करने वाली कोशिका, उसे पूरा निगलकर तोड़ देती है।",
      label=["MACROPHAGE", "the clean-up cell"], source=SPLEEN),
    S("body_spleen", "Your liver's clean up cells catch some too. One day, about four months in, that will be our cell.",
      "आपके लिवर की सफ़ाई वाली कोशिकाएँ भी कुछ को पकड़ती हैं। एक दिन, लगभग चार महीने बाद, वह हमारी कोशिका होगी।"),
    S("body_spleen", "Even the iron inside is saved and sent back to make new red cells.",
      "उसके अंदर का लोहा तक बचाकर नई लाल कोशिकाएँ बनाने के लिए वापस भेज दिया जाता है।", label=["IRON", "recycled"]),
    S("body_marrow", "Which means you have to keep making them. A lot of them.", "मतलब आपको इन्हें लगातार बनाते रहना है। बहुत सारी।"),
    # ---- 5 marrow
    S("body_marrow", "Chapter five. How many new cells do you make every second?",
      "अध्याय पाँच। आप हर सेकंड कितनी नई कोशिकाएँ बनाते हैं?", **C(5, "How Many New Cells Do You Make Every Second?")),
    S("body_marrow", "Scientists added it all up in twenty twenty one. You replace about three hundred and thirty billion cells a day.",
      "वैज्ञानिकों ने 2021 में यह सब जोड़ा। आप हर दिन लगभग तैंतीस हज़ार करोड़ कोशिकाएँ बदल देते हैं।",
      label=["~330 BILLION", "cells replaced a day"], source=SENDER21),
    S("body_marrow", "That is close to four million every second.", "यानी हर सेकंड लगभग चालीस लाख।",
      label=["~3.8 MILLION", "every second"], source=SENDER21, every=2),
    S("body_marrow", "In the few seconds it takes to say this sentence, you make roughly ten million.",
      "इस वाक्य को बोलने में लगे कुछ सेकंड में, आप लगभग एक करोड़ बना लेते हैं।", every=2),
    S("body_marrow", "Almost nine in ten of them are blood cells, made deep inside your bones, in the marrow.",
      "उनमें से लगभग दस में नौ, ख़ून की कोशिकाएँ हैं, जो आपकी हड्डियों के अंदर, मज्जा में बनती हैं।",
      label=["~9 IN 10", "are blood cells"], source=SENDER21),
    S("body_marrow", "Red cells lead the count, along with white cells called neutrophils, which live only days.",
      "गिनती में सबसे आगे लाल कोशिकाएँ हैं, और साथ में neutrophils नाम की सफ़ेद कोशिकाएँ, जो कुछ ही दिन जीती हैं।",
      source=SENDER21),
    S("body_census", "The cells you can see in the mirror change far more slowly. The ones in your blood are the restless ones.",
      "जो कोशिकाएँ आप आईने में देखते हैं, वे बहुत धीरे बदलती हैं। बेचैन तो ख़ून वाली हैं।"),
    S("body_vessel", "So every minute, fresh red cells carry oxygen out. But where does it actually end up?",
      "तो हर मिनट, ताज़ी लाल कोशिकाएँ ऑक्सीजन बाहर ले जाती हैं। पर वह आख़िर पहुँचती कहाँ है?", speed=44),
    # ---- 6 oxygen
    S("atp_mito", "Chapter six. Where does the oxygen go?", "अध्याय छह। ऑक्सीजन जाती कहाँ है?", cold=True, lens=20,
      **C(6, "Where Does The Oxygen Go?")),
    S("atp_mito", "Into the mitochondria, the folded power stations inside almost every cell.",
      "माइटोकॉन्ड्रिया में, जो लगभग हर कोशिका के अंदर तह किए हुए बिजलीघर हैं।",
      label=["MITOCHONDRIA", "folded power stations"], cold=True, lens=20),
    S("atp_chain", "There, at the very end of a chain of proteins, oxygen catches the used electrons and becomes water.",
      "वहाँ, proteins की एक कतार के आख़िरी छोर पर, ऑक्सीजन इस्तेमाल हो चुके electrons को पकड़कर पानी बन जाती है।",
      label=["OXYGEN + ELECTRONS", "becomes water"]),
    S("atp_synthase", "That keeps the chain pumping, and the pumped protons spin a tiny turbine that makes ATP, your cells' energy.",
      "इससे कतार पंप करती रहती है, और पंप हुए प्रोटॉन एक नन्हा turbine घुमाते हैं जो ATP बनाता है, आपकी कोशिकाओं की ऊर्जा।",
      mode="protons", slow=0.6, label=["~100 TURNS A SECOND", "shown slowed down"], source=WATT),
    S("atp_synthase", "That turbine has its own film on this channel. For now, remember the order: breath, blood, cell, turbine.",
      "उस turbine पर इस channel पर पूरी film है। अभी बस क्रम याद रखिए: साँस, ख़ून, कोशिका, turbine।",
      mode="orbit", slow=0.4),
    S("body_vessel", "But blood carries more than oxygen. It also carries hunters.", "पर ख़ून सिर्फ़ ऑक्सीजन नहीं ढोता। वह शिकारी भी ढोता है।",
      speed=30, white=True),
    # ---- 7 chase
    S("body_chase", "Chapter seven. How do white cells hunt?", "अध्याय सात। सफ़ेद कोशिकाएँ शिकार कैसे करती हैं?",
      **C(7, "How Do White Cells Hunt?")),
    S("body_chase", "The most common white cell is the neutrophil. When bacteria get in, it leaves the blood and crawls toward them.",
      "सबसे आम सफ़ेद कोशिका है neutrophil। जब बैक्टीरिया घुसते हैं, वह ख़ून छोड़कर उनकी ओर रेंगती है।",
      label=["NEUTROPHIL", "the commonest white cell"]),
    S("body_chase", "It follows the chemical trail the bacteria leave, turning when they turn.",
      "वह बैक्टीरिया के छोड़े रासायनिक निशान के पीछे चलती है, जहाँ वे मुड़ें, वहीं मुड़ती है।",
      label=["FOLLOWING THE TRAIL", "chemicals from bacteria"]),
    S("body_chase", "In the lab it covers about seventeen thousandths of a millimetre a minute. That's roughly two red cells' width.",
      "lab में वह हर मिनट लगभग सत्रह हज़ारवाँ millimetre चलती है। यानी लगभग दो लाल कोशिकाओं जितनी चौड़ाई।",
      label=["~17 MICROMETRES A MINUTE", "here sped up"], source=BUTLER),
    S("body_chase", "Slow for us. But at its own size, it is a steady, patient chase.",
      "हमारे लिए धीमा। पर उसके अपने आकार में, यह एक लगातार, धैर्य वाला पीछा है।"),
    S("body_chase", "When it catches up, it wraps around the bacterium and swallows it.",
      "पकड़ में आते ही, वह बैक्टीरिया को लपेटकर निगल जाती है।", engulf=True, label=["SWALLOWED", "and destroyed inside"]),
    S("body_chase", "A single drop of blood carries tens of thousands of them, ready to leave and hunt.",
      "ख़ून की एक बूँद में इनकी हज़ारों-हज़ार की टोली होती है, निकलकर शिकार के लिए तैयार।"),
    S("body_chase", "But bacteria usually get in through a cut. And a cut has to be closed first.",
      "पर बैक्टीरिया अक्सर किसी कट से घुसते हैं। और कट को पहले बंद करना होता है।", engulf=True),
    # ---- 8 platelets
    S("body_clot", "Chapter eight. How do platelets plug a cut?", "अध्याय आठ। platelets एक कट को कैसे बंद करते हैं?",
      stage="stick", **C(8, "How Do Platelets Plug A Cut?")),
    S("body_clot", "Platelets are not even whole cells. They are tiny fragments, shed by giant cells in your bone marrow.",
      "platelets पूरी कोशिकाएँ भी नहीं हैं। वे नन्हे टुकड़े हैं, जिन्हें आपकी हड्डी की मज्जा की विशाल कोशिकाएँ झाड़ती हैं।",
      stage="stick", label=["PLATELETS", "fragments of giant cells"], source=MACHLUS),
    S("body_clot", "Each one drifts in your blood for about ten days, smooth and flat, waiting.",
      "हर एक लगभग दस दिन आपके ख़ून में तैरता है, चिकना और चपटा, इंतज़ार करता हुआ।",
      stage="stick", label=["ABOUT 10 DAYS", "smooth, flat, waiting"], source=GUYTON),
    S("body_clot", "Until a vessel tears. Under the wall lies collagen, and the moment platelets touch it, they stick.",
      "जब तक कोई नली फटती नहीं। दीवार के नीचे collagen है, और जैसे ही platelets उसे छूते हैं, चिपक जाते हैं।",
      stage="stick", label=["COLLAGEN EXPOSED", "the signal to stick"]),
    S("body_clot", "They change shape, throwing out spikes, and call in more platelets, which pile on.",
      "वे अपना आकार बदलते हैं, काँटे निकालते हैं, और और platelets बुलाते हैं, जो ऊपर ढेर होते जाते हैं।",
      stage="plug", label=["SPIKY AND STICKY", "more and more pile on"]),
    S("body_clot", "Within minutes, a soft plug fills the gap.", "कुछ ही मिनटों में, एक नरम डाट दरार भर देती है।",
      stage="plug", label=["THE PLUG", "within minutes"], source=GUYTON),
    S("body_clot", "Then threads of a protein called fibrin weave across it, catching red cells like fish in a net.",
      "फिर fibrin नाम के protein के धागे उस पर बुने जाते हैं, और लाल कोशिकाओं को जाल में मछलियों की तरह फँसा लेते हैं।",
      stage="mesh", label=["FIBRIN", "a net that traps red cells"], source=GUYTON),
    S("body_clot", "That red, tangled mesh is a clot, the start of a scab. Now the hunters can clean up what got in.",
      "वही लाल, उलझा जाल है थक्का, पपड़ी की शुरुआत। अब शिकारी अंदर घुसे बैक्टीरिया की सफ़ाई कर सकते हैं।",
      stage="mesh"),
    S("body_nerve", "And while all this goes on, your nerves make sure you know about it.",
      "और जब यह सब चल रहा होता है, आपकी nerves पक्का करती हैं कि आपको इसका पता चले।", mode="race"),
    # ---- 8 nerves
    S("body_nerve", "Chapter nine. Why does pain arrive twice?", "अध्याय नौ। दर्द दो बार क्यों पहुँचता है?",
      mode="race", **C(9, "Why Does Pain Arrive Twice?")),
    S("body_nerve", "Stub your toe, and first comes a sharp jab. A moment later comes a slow, deep ache.",
      "पैर का अँगूठा कहीं टकराए, तो पहले एक तेज़ चुभन आती है। एक पल बाद आता है धीमा, गहरा दर्द।",
      mode="race", label=["FIRST: SHARP", "then: a slow ache"], source=PURVES),
    S("body_nerve", "They travel on different wires. Your nerve fibres do not all run at the same speed.",
      "वे अलग-अलग तारों पर चलते हैं। आपके सारे nerve fibres एक ही रफ़्तार से नहीं चलते।", mode="race"),
    S("body_nerve", "Some are wrapped in myelin, a fatty sleeve with small gaps. The signal jumps from gap to gap.",
      "कुछ myelin में लिपटे होते हैं, एक चर्बी वाली आस्तीन जिसमें छोटे-छोटे गैप होते हैं। signal एक गैप से दूसरे तक छलाँग लगाता है।",
      mode="myelin", label=["MYELIN", "the signal jumps gaps"], source=PURVES),
    S("body_nerve", "The sharp pain rides on thinly wrapped fibres, at about five to thirty metres a second.",
      "तेज़ चुभन हल्के लिपटे fibres पर चलती है, लगभग पाँच से तीस मीटर प्रति सेकंड।",
      mode="myelin", label=["~5 to 30 m/s", "the sharp-pain fibres"], source=PURVES),
    S("body_nerve", "Others are bare and thin. Their signal crawls along at about half a metre to two metres a second.",
      "दूसरे नंगे और पतले होते हैं। उनका signal लगभग आधा मीटर से दो मीटर प्रति सेकंड रेंगता है।",
      mode="bare", label=["~0.5 to 2 m/s", "thin, bare fibres"], source=PURVES),
    S("body_nerve", "Faster, lightly wrapped pain fibres bring the sharp jab. The slow, bare ones bring the ache that follows.",
      "तेज़, हल्के लिपटे दर्द वाले fibres तेज़ चुभन लाते हैं। धीमे, नंगे fibres बाद वाला दर्द लाते हैं।",
      mode="race", label=["TWO PATHS", "fast jab, slow ache"], source=PURVES),
    S("body_nerve", "From your toe, the slow message can lag by a second or more. That's why pain seems to arrive twice.",
      "पैर के अँगूठे से, धीमा संदेश एक सेकंड या उससे ज़्यादा पीछे रह सकता है। इसीलिए दर्द दो बार आता लगता है।",
      mode="race"),
    S("body_nerve", "And you often pull your foot back before the ache even arrives. That reflex is wired through your spinal cord, without waiting for the brain.",
      "और अक्सर दर्द पहुँचने से पहले ही आप पैर खींच लेते हैं। वह reflex आपकी रीढ़ की हड्डी से होकर चलता है, दिमाग़ का इंतज़ार किए बिना।",
      mode="myelin", label=["THE REFLEX", "through the spinal cord"], source=PURVES),
    S("body_nucleus", "Every one of these cells, nerve, white cell, marrow, is built from the same instructions.",
      "इनमें से हर कोशिका, nerve, सफ़ेद कोशिका, मज्जा, एक ही निर्देशों से बनी है।", dive=False),
    # ---- 9 DNA
    S("body_nucleus", "Chapter ten. How do two metres of DNA fit in every cell?",
      "अध्याय दस। हर कोशिका में दो मीटर DNA समाता कैसे है?", **C(10, "How Do Two Metres Of DNA Fit In Every Cell?")),
    S("body_nucleus", "Stretch out the DNA from one typical cell with a nucleus, and it is about two metres long.",
      "nucleus वाली एक आम कोशिका का DNA खींचकर फैलाइए, तो वह लगभग दो मीटर लंबा है।",
      label=["~2 METRES", "of DNA in one cell"], source=BIONUM),
    S("body_nucleus", "It has to fit in a nucleus only a few thousandths of a millimetre across.",
      "उसे ऐसे nucleus में समाना है जो सिर्फ़ कुछ हज़ारवाँ millimetre चौड़ा है।", label=["THE NUCLEUS", "a few micrometres"],
      source=BIONUM),
    S("body_nucleus", "It is split into forty six chromosomes, each keeping to its own region.",
      "वह छियालीस chromosomes में बँटा है, और हर एक अपने इलाक़े में रहता है।", label=["46 CHROMOSOMES", "each in its own space"],
      dive=False),
    S("body_dna", "Zoom in, and the thread is wound around the outside of tiny spools, each made of eight histone proteins, two of each of four kinds.",
      "पास जाइए, तो धागा नन्ही चरखियों के बाहर लिपटा है, हर चरखी आठ histone proteins से बनी है, चार तरह के, हर तरह के दो।",
      mode="spool", label=["HISTONES", "a spool of 8 proteins"], source=LUGER),
    S("body_dna", "Each spool takes about a hundred and forty six letters of DNA, wrapped one and two thirds times around.",
      "हर चरखी DNA के लगभग एक सौ छियालीस अक्षर लेती है, जो पौने दो बार लिपटे होते हैं।",
      mode="spool", label=["146 BASE PAIRS", "1.65 turns per spool"], source=LUGER),
    S("body_dna", "Spool after spool, like beads on a string, with another histone, H1, clipping each spool's linker. Then the string itself is folded again, and again.",
      "चरखी के बाद चरखी, जैसे धागे में मोती, और H1 नाम का एक और histone हर चरखी के जोड़ को थामे रहता है। फिर ख़ुद धागा भी बार-बार मोड़ा जाता है।", mode="string"),
    S("body_dna", "And the cell can loosen the spools to read a gene, and tighten them to hide it.",
      "और कोशिका किसी gene को पढ़ने के लिए चरखियाँ ढीली कर सकती है, और छिपाने के लिए कस सकती है।", mode="string",
      label=["LOOSEN TO READ", "tighten to hide"]),
    S("body_nucleus", "Two metres, packed, sorted and still readable, in almost every cell you have.",
      "दो मीटर, ठुँसा हुआ, सजा हुआ, और फिर भी पढ़ने लायक, आपकी लगभग हर कोशिका में।", dive=True),
    S("body_census", "Except one kind. Your red cells threw all of it away.", "एक तरह को छोड़कर। आपकी लाल कोशिकाओं ने यह सब फेंक दिया।",
      label=["NO DNA", "red cells gave it up"]),
    # ---- ending
    S("body_vessel", "So here is the whole loop. Your marrow makes red cells by the million.",
      "तो यह रहा पूरा चक्र। आपकी मज्जा लाखों में लाल कोशिकाएँ बनाती है।", speed=40, hero=True),
    S("body_capillary", "They fold through the narrowest pipes to deliver oxygen.", "वे सबसे पतली नलियों से मुड़कर ऑक्सीजन पहुँचाती हैं।",
      look_y=-30),
    S("atp_synthase", "The oxygen keeps your turbines spinning.", "ऑक्सीजन आपके turbines को घुमाती रहती है।", mode="spin", slow=0.6),
    S("body_spleen", "And after about four months, the spleen retires the worn out ones, and the iron comes back.",
      "और लगभग चार महीने बाद, तिल्ली थकी कोशिकाओं को हटा देती है, और लोहा वापस आ जाता है।"),
    S("body_census", "Every second you make about four million new cells, and most of your cells are red blood cells.",
      "हर सेकंड आप लगभग चालीस लाख नई कोशिकाएँ बनाते हैं, और आपकी ज़्यादातर कोशिकाएँ लाल रक्त कोशिकाएँ हैं।"),
    S("body_vessel", "And our red cell is still out there, somewhere in you. If it lives about a hundred and twenty days and goes round about once a minute, how many laps will it run?",
      "और हमारी लाल कोशिका अब भी कहीं आपके अंदर दौड़ रही है। अगर वह लगभग एक सौ बीस दिन जीती है और लगभग हर मिनट एक चक्कर लगाती है, तो वह कितने चक्कर लगाएगी?",
      speed=46, hero=True),
]

HI = {
    "INSIDE YOU, RIGHT NOW": "इस वक़्त, आपके अंदर", "an artery, ~0.05 mm wide": "एक धमनी, ~0.05 mm चौड़ी",
    "~4 MILLION A SECOND": "हर सेकंड ~40 लाख", "new cells, every second": "नई कोशिकाएँ, हर सेकंड",
    "~30 TRILLION": "~30 लाख करोड़", "human cells in an adult": "एक वयस्क में इंसानी कोशिकाएँ",
    "84 OF EVERY 100": "हर 100 में 84", "are red blood cells": "लाल रक्त कोशिकाएँ हैं",
    "~7.8 MICROMETRES": "~7.8 micrometre", "thin middle, thick rim": "बीच पतला, किनारा मोटा",
    "NO NUCLEUS": "nucleus नहीं", "room for haemoglobin": "haemoglobin के लिए जगह",
    "~5 LITRES A MINUTE": "हर मिनट ~5 लीटर", "your heart, at rest": "आपका दिल, आराम में",
    "ABOUT 1 MINUTE": "लगभग 1 मिनट", "for one lap of the body": "शरीर का एक चक्कर",
    "CAPILLARIES": "CAPILLARIES", "~5 to 10 micrometres": "~5 से 10 micrometre",
    "CELL ~7.8 MICROMETRES": "कोशिका ~7.8 micrometre", "wider than many capillaries": "कई नलियों से चौड़ी",
    "IT FOLDS": "वह मुड़ती है", "a cup, single file": "कटोरी, एक कतार",
    "FLEXIBLE": "लचीली", "or it gets stuck": "वरना अटक जाती है",
    "~120 DAYS": "~120 दिन", "then it is worn out": "फिर थक जाती है",
    "THE SPLEEN": "तिल्ली", "slits narrower than a cell": "कोशिका से पतली दरारें",
    "STUCK": "अटकी", "an old, stiff cell": "पुरानी, सख़्त कोशिका",
    "MACROPHAGE": "MACROPHAGE", "the clean-up cell": "सफ़ाई वाली कोशिका",
    "IRON": "लोहा", "recycled": "फिर इस्तेमाल",
    "~330 BILLION": "~33 हज़ार करोड़", "cells replaced a day": "हर दिन बदली कोशिकाएँ",
    "~3.8 MILLION": "~38 लाख", "every second": "हर सेकंड",
    "~86% BLOOD CELLS": "~86% ख़ून की कोशिकाएँ", "made in bone marrow": "हड्डी की मज्जा में बनी",
    "MITOCHONDRIA": "माइटोकॉन्ड्रिया", "folded power stations": "तह किए बिजलीघर",
    "OXYGEN + ELECTRONS": "ऑक्सीजन + electrons", "becomes water": "पानी बनता है",
    "~100 TURNS A SECOND": "हर सेकंड ~100 चक्कर", "shown slowed down": "धीमा करके दिखाया",
    "NEUTROPHIL": "NEUTROPHIL", "the commonest white cell": "सबसे आम सफ़ेद कोशिका",
    "FOLLOWING THE TRAIL": "निशान का पीछा", "chemicals from bacteria": "बैक्टीरिया के रसायन",
    "~17 MICROMETRES A MINUTE": "हर मिनट ~17 micrometre", "here sped up": "यहाँ तेज़ करके",
    "SWALLOWED": "निगल लिया", "and destroyed inside": "और अंदर नष्ट",
    "FIRST: SHARP": "पहले: तेज़ चुभन", "then: a slow ache": "फिर: धीमा दर्द",
    "MYELIN": "MYELIN", "the signal jumps gaps": "signal गैप लाँघता है",
    "UP TO ~120 m/s": "~120 m/s तक", "the fastest fibres": "सबसे तेज़ fibres",
    "~0.5 to 2 m/s": "~0.5 से 2 m/s", "thin, bare fibres": "पतले, नंगे fibres",
    "TWO PATHS": "दो रास्ते", "fast jab, slow ache": "तेज़ चुभन, धीमा दर्द",
    "~2 METRES": "~2 मीटर", "of DNA in one cell": "एक कोशिका में DNA",
    "THE NUCLEUS": "NUCLEUS", "a few micrometres": "कुछ micrometre",
    "46 CHROMOSOMES": "46 CHROMOSOMES", "each in its own space": "हर एक अपनी जगह",
    "HISTONES": "HISTONES", "a spool of 8 proteins": "8 proteins की चरखी",
    "146 BASE PAIRS": "146 base pairs", "1.65 turns per spool": "हर चरखी पर 1.65 लपेट",
    "LOOSEN TO READ": "पढ़ने को ढीला", "tighten to hide": "छिपाने को कसा",
    "BLUE BLOOD?": "नीला ख़ून?", "an old myth": "एक पुराना भ्रम",
    "ALWAYS RED": "हमेशा लाल", "darker when low in oxygen": "कम ऑक्सीजन में गहरा",
    "WHY VEINS LOOK BLUE": "नसें नीली क्यों दिखती हैं", "skin, depth, your eyes": "त्वचा, गहराई, आपकी आँखें",
    "THE REFLEX": "REFLEX", "through the spinal cord": "रीढ़ की हड्डी से होकर",
    "PLATELETS": "PLATELETS", "fragments of giant cells": "विशाल कोशिकाओं के टुकड़े",
    "ABOUT 10 DAYS": "लगभग 10 दिन", "smooth, flat, waiting": "चिकने, चपटे, इंतज़ार में",
    "COLLAGEN EXPOSED": "collagen खुला", "the signal to stick": "चिपकने का संकेत",
    "SPIKY AND STICKY": "काँटेदार और चिपचिपे", "more and more pile on": "और-और ढेर होते जाते",
    "THE PLUG": "डाट", "within minutes": "कुछ मिनटों में",
    "FIBRIN": "FIBRIN", "a net that traps red cells": "लाल कोशिकाओं को फँसाता जाल",
    "How Do Platelets Plug A Cut?": "platelets कट को कैसे बंद करते हैं?",
    "~1 MILLION YEARS": "~10 लाख साल", "counting one a second": "हर सेकंड एक गिनते हुए",
    "OUR RED CELL": "हमारी लाल कोशिका", "follow it": "इसके पीछे चलिए",
    "IT DEFORMS": "वह खिंचती है", "slits under 1 micrometre": "1 micrometre से पतली दरारें",
    "~9 IN 10": "~10 में 9", "are blood cells": "ख़ून की कोशिकाएँ",
    "~5 to 30 m/s": "~5 से 30 m/s", "the sharp-pain fibres": "तेज़ चुभन वाले fibres",
    "NO DNA": "DNA नहीं", "red cells gave it up": "लाल कोशिकाओं ने छोड़ा",
    "CHAPTER 1": "अध्याय एक", "CHAPTER 2": "अध्याय दो", "CHAPTER 3": "अध्याय तीन", "CHAPTER 4": "अध्याय चार",
    "CHAPTER 5": "अध्याय पाँच", "CHAPTER 6": "अध्याय छह", "CHAPTER 7": "अध्याय सात", "CHAPTER 8": "अध्याय आठ",
    "CHAPTER 9": "अध्याय नौ", "CHAPTER 10": "अध्याय दस",
    "What Are You Actually Made Of?": "आप असल में किस चीज़ से बने हैं?",
    "How Fast Does Your Blood Go Round?": "आपका ख़ून कितनी तेज़ी से चक्कर लगाता है?",
    "How Does A Cell Wider Than The Pipe Get Through?": "नली से चौड़ी कोशिका निकलती कैसे है?",
    "Where Do Old Red Cells Go?": "पुरानी लाल कोशिकाएँ कहाँ जाती हैं?",
    "How Many New Cells Do You Make Every Second?": "आप हर सेकंड कितनी नई कोशिकाएँ बनाते हैं?",
    "Where Does The Oxygen Go?": "ऑक्सीजन जाती कहाँ है?",
    "How Do White Cells Hunt?": "सफ़ेद कोशिकाएँ शिकार कैसे करती हैं?",
    "Why Does Pain Arrive Twice?": "दर्द दो बार क्यों पहुँचता है?",
    "How Do Two Metres Of DNA Fit In Every Cell?": "हर कोशिका में दो मीटर DNA कैसे समाता है?",
}

SOURCES = ("Sender, Fuchs & Milo 2016, PLoS Biology 14:e1002533 (about 30 trillion human cells; red blood cells about 84% "
           "of them); Sender & Milo 2021, Nature Medicine 27:45 (about 330 billion cells replaced a day, ~3.8 million a "
           "second, ~86% blood cells); Evans & Fung 1972, Microvascular Research 4:335 (red cell shape); Guyton & Hall, "
           "Textbook of Medical Physiology (cardiac output ~5 L/min, capillary size); Mebius & Kraal 2005, Nature Reviews "
           "Immunology 5:606 (spleen filtering, ~120-day red cell life); Butler et al. 2010, PLoS One 5:e11921 (neutrophil "
           "speed ~17 um/min); Purves et al., Neuroscience 2nd ed. (myelin, fast and slow pain pathways); Fix & Brueckner "
           "2009 via PMC7199464 (fibre speeds 80-120 m/s and 0.5-2 m/s); Milo & Phillips, Cell Biology by the Numbers "
           "(~2 m of DNA per cell); Luger et al. 1997, Nature 389:251 (146 bp in 1.65 turns per nucleosome); Watt et al. "
           "2010, PNAS 107:16823 (ATP synthase); Kienle et al. 1996, Applied Optics 35:1151 (why veins appear blue); Machlus & Italiano 2013, J Cell Biol 201:785 (platelets).")

FACTS = [
    "Sender R, Fuchs S, Milo R 2016, PLoS Biol 14:e1002533: about 3.0e13 human cells in a reference adult; red blood cells about 84% of the cell number.",
    "Sender R, Milo R 2021, Nat Med 27:45: about 0.33e12 cells replaced per day (~3.8 million per second); the abstract says close to 90% are blood cells (86% in the main text), so we say 'about nine in ten'; mostly made in the bone marrow; red cells and neutrophils among the largest contributors.",
    "Evans E, Fung YC 1972, Microvasc Res 4:335: red cell ~7.8 um diameter; thick rim (~2.4 um), thin centre (~0.8 um).",
    "Guyton & Hall: resting cardiac output ~5 L/min, about equal to total blood volume, so one circulation takes about a minute at rest; capillaries ~5-10 um; mature red cells have no nucleus.",
    "Moreau A et al. 2023, PNAS 120:e2300095120: red cells squeeze through rigid splenic-like slits as narrow as ~0.28 um at body temperature; the sinus wall is made of stave cells with slits between them (council 29 Nov: slits ~0.25-1.2 um high, ~2-3 um wide). Liver macrophages (Kupffer cells) also clear old red cells.",
    "Mebius RE, Kraal G 2005, Nat Rev Immunol 5:606, and reviews (Frontiers Physiol 2021): red cells live about 120 days; spleen red pulp inter-endothelial slits filter cells; macrophages remove old cells; iron is recycled.",
    "Butler KL et al. 2010, PLoS One 5:e11921: healthy human neutrophil chemotaxis toward fMLP ~17 +/- 6 um/min (microfluidic assay).",
    "Purves et al., Neuroscience: A-delta (thinly myelinated) ~5-30 m/s carries first, sharp pain; C (unmyelinated, in Remak bundles of Schwann cells) 0.5-2 m/s carries the later ache.",
    "Purves et al., Neuroscience 2nd ed. (NBK10965, NBK10921): myelin and saltatory conduction; fast and slow pain pathways carried by lightly myelinated A-delta and unmyelinated C fibres; StatPearls: A-delta gives 'first' pain, C fibres the later pain.",
    "Fix & Brueckner 2009 (table in PMC7199464): A-alpha fibres 80-120 m/s; C fibres 0.5-2 m/s.",
    "Milo & Phillips, Cell Biology by the Numbers / BioNumbers 104208: ~2 m of DNA in a human nucleus; nucleus a few to ~10 um across.",
    "Luger K et al. 1997, Nature 389:251: 146 bp of DNA wrapped in 1.65 turns of a left-handed superhelix around the histone octamer (two copies each of H2A, H2B, H3, H4).",
    "Machlus KR, Italiano JE 2013, J Cell Biol 201:785: platelets are anucleate fragments shed by megakaryocytes in the bone marrow. Guyton & Hall: platelet life span about 8-12 days; platelets stick to exposed collagen, change shape, recruit more platelets into a plug; a fibrin mesh traps red cells to form the clot.",
    "Counting: 3.0e13 cells at one a second = 3.0e13 s, about 950,000 years. Turnover ~3.8e6 cells/s x ~3 s to say a sentence = roughly 10 million. Neutrophils: normal count ~2,000-7,500 per microlitre (standard lab range), so a ~30-50 microlitre drop holds tens of thousands or more.",
    "Closing question: 120 days x 24 x 60 = 172,800 minutes, so roughly 170,000 laps at about one a minute (a rough estimate; the pace varies with activity).",
]


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def write():
    labels = {t for sh, _, _ in SC for t in sh.get("label", []) + sh.get("chapter", [])}
    missing = labels - set(HI)
    assert not missing, missing
    share = {"myth": "Your body is mostly muscle, bone and brain cells, and it stays the same body from day to day.",
             "truth": "About 84% of your ~30 trillion cells are red blood cells (Sender et al. 2016), and you replace about 3.8 million cells every second (Sender & Milo 2021).",
             "line": "Every second you make about four million new cells, and most of your cells are red blood cells."}
    tags = ["red blood cells", "cell biology", "human body", "DNA", "neutrophil", "nerves", "spleen", "3D animation",
            "science", "biology", "STEM"]
    for lang in ("", "_hi"):
        hi = bool(lang)
        sh_ = dict(share, line=SC[1][2]) if hi else share       # the Hindi film's line is the Hindi sentence it speaks
        sc = {"title_options": ["आपकी कोशिकाओं की गुप्त ज़िंदगी: शरीर के अंदर 3D में"] if hi else
                               ["The Secret Life Of Your Cells (Inside Your Body In 3D)"],
              "share": sh_, "facts": FACTS, "sources": SOURCES, "tags": tags + (["hindi"] if hi else []),
              "description": ("आपकी लगभग 84% कोशिकाएँ लाल रक्त कोशिकाएँ हैं, और आप हर सेकंड लगभग 38 लाख नई कोशिकाएँ बनाते हैं। दस "
                              "अध्यायों में शरीर के अंदर की यात्रा: ख़ून का एक मिनट का चक्कर, पतली नलियों में मुड़ती कोशिकाएँ, तिल्ली "
                              "का छन्ना, ऑक्सीजन कहाँ जाती है, बैक्टीरिया का पीछा करती सफ़ेद कोशिका, platelets कट कैसे बंद करते हैं, दर्द दो बार क्यों आता है, और "
                              "दो मीटर DNA हर कोशिका में कैसे समाता है। #hindi #science #biology") if hi else
                             ("About 84 of every 100 cells in your body are red blood cells, and you make about four million new "
                              "cells every second. A journey inside you in ten chapters: blood's one-minute lap, cells that fold "
                              "to fit through pipes narrower than themselves, the spleen's filter, where your oxygen really goes, a "
                              "white cell chasing a bacterium, how platelets plug a cut, why pain arrives twice, and how two metres of DNA fit in every cell."),
              "scenes": [{"narration": (h if hi else e)} for _, e, h in SC]}
        w(H / f"book_body{lang}" / "script.json", sc)
        shots = []
        for sh, _, _ in SC:
            s = dict(sh, seconds=0)
            if hi and s.get("chapter"):
                s["chapter"] = [HI[s["chapter"][0]], HI[s["chapter"][1]]]
            shots.append(s)
        spec = {"assets_dir": "assets/3d", "renderer": "micro", "aspect": "landscape", "long": True, "look": "v2",
                "caption_scale": 1.0, "end_beat_s": 0.8, "credits": None, "shots": shots}
        spec.pop("credits")
        if hi:
            spec["hi_labels"] = {k: HI[k] for k in sorted(labels)}
        w(H / f"book_body{lang}" / "spec.json", spec)
    print(len(SC), "scenes;", sum(len(e.split()) for _, e, _ in SC), "EN words;", len(labels), "labels")


def seconds():
    en = json.loads((H / "book_body" / "spec.json").read_text(encoding="utf-8"))
    hi = json.loads((H / "book_body_hi" / "spec.json").read_text(encoding="utf-8"))
    for a, b in zip(en["shots"], hi["shots"]):
        r = round(max(a["seconds"], b["seconds"]) + 0.1, 3)
        e = round(min(a["seconds"], b["seconds"]), 3)
        for s in (a, b):
            s["render_seconds"], s["event_seconds"] = r, e
    w(H / "book_body" / "spec.json", en)
    w(H / "book_body_hi" / "spec.json", hi)
    print("render seconds total", round(sum(s["render_seconds"] for s in en["shots"]), 1))


{"write": write, "seconds": seconds}[sys.argv[1]]()
