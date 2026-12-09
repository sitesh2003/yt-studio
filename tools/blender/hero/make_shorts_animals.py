"""Four Shorts for 17-20 Dec (council 08 Dec 2026, research/council/2026-12-08.md): mantis shrimp, elephant, dog
drinking, magnet in a copper pipe. One render each, two voices (make_pair); the magnet also goes to Why It Works
(magnet_pipe_wiw, same render). 3D: micro_animals.py, look v2.

Growth rules (08 Dec): consequence first, claim in the first words, 6 scenes, 22-28 s in both languages, a numbered
quotable closing line, Hindi written to be said to a friend.

Facts checked at the source on 08 Dec:
- Patek & Caldwell 2005, J Exp Biol 208:3655 (abstract): limb impact forces 400-1,501 N; cavitation peaks up to 504 N;
  two peaks 390-480 microseconds apart. Patek, Korff & Caldwell 2004, Nature 428:819: spring-loaded strike.
- Hutchinson, Famini, Lair & Kram 2003, Nature 422:493: Asian elephants up to 6.8 m/s (25 km/h); no aerial phase;
  some features of the gait conform to definitions of running.
- Gart, Socha, Vlachos & Jung 2015, PNAS 112:15798: 19 dogs; the tongue accelerates up and pulls a water column,
  the jaws close on it before it falls.
- Levin, da Silveira & Rizzato 2006, Am J Phys 74:815: copper pipe 1.7 m, 6 g magnet, 22.9 s to pass through.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "research" / "hero"
PC05 = "Patek & Caldwell 2005, J Exp Biol 208:3655"
PK04 = "Patek, Korff & Caldwell 2004, Nature 428:819"
HUT = "Hutchinson et al. 2003, Nature 422:493"
GART = "Gart et al. 2015, PNAS 112:15798"
LEV = "Levin et al. 2006, Am J Phys 74:815"  # short: the full line ran off a 1080 px frame


def S(kind, en, hi, **k):
    return dict(kind=kind, overlay="label" if "label" in k else "none", lens=k.pop("lens", 30), look="v2", **k), en, hi


SHORTS = {
    "mantis_punch": dict(
        title="This Shrimp Hits Twice With One Punch 🦐", title_hi="ये झींगा एक मुक्के में दो बार मारता है 🦐",
        myth="A mantis shrimp's punch is just a very hard single hit.",
        truth="Each strike hits twice: the club's impact (400 to 1,501 newtons measured) and then the collapse of cavitation bubbles (up to 504 newtons), 390 to 480 microseconds apart (Patek & Caldwell 2005, J Exp Biol).",
        facts=["Patek & Caldwell 2005, J Exp Biol 208:3655: impact forces 400-1,501 N; cavitation peaks up to 504 N; two force peaks 390-480 microseconds apart.",
               "Patek, Korff & Caldwell 2004, Nature 428:819: the strike is spring-loaded and makes cavitation bubbles."],
        line="One strike, two hits: up to fifteen hundred newtons, then a collapsing bubble hits again.",
        line_hi="एक वार, दो चोट: पंद्रह सौ न्यूटन तक, फिर फूटता बुलबुला दोबारा मारता है।",
        tags=["mantis shrimp", "cavitation", "animal biomechanics", "ocean", "science", "shorts"],
        scenes=[
            S("an_shrimp", "One punch from this shrimp hits its prey twice.",
              "ये झींगा एक ही मुक्के में शिकार को दो बार मारता है।", mode="strike", strikes=[0.04],
              label=["TWO HITS", "from one punch"]),
            S("an_shrimp", "Its club is spring-loaded. It snaps out so fast the water tears open into a bubble.",
              "इसका हथौड़ा स्प्रिंग से कसा है। इतनी तेज़ छूटता है कि पानी फटकर बुलबुला बनता है।",
              mode="spring", strikes=[0.6], burst=False, label=["SPRING-LOADED", "the club snaps out"], source=PK04),
            S("an_shrimp", "Hit one: the club smashes the shell with up to fifteen hundred newtons. The weight of two grown men.",
              "पहली चोट: खोल पर पंद्रह सौ न्यूटन तक। दो बड़े आदमियों के वज़न जितनी।",
              mode="strike", strikes=[0.15], label=["HIT ONE", "up to 1,501 N"], source=PC05),
            S("an_shrimp", "Hit two: the bubble collapses and slams the shell again.",
              "दूसरी चोट: बुलबुला फूटता है और खोल पर फिर से वार करता है।",
              mode="bubble", strikes=[0.2], burst=False, label=["HIT TWO", "the bubble collapses"], source=PC05),
            S("an_shrimp", "Both hits land less than half a thousandth of a second apart.",
              "दोनों चोटों में आधे मिलीसेकंड से भी कम का फ़ासला।",
              mode="bubble", strikes=[0.1, 0.6], burst=False, label=["UNDER 0.5 ms", "between the two hits"], source=PC05),
            S("an_shrimp", "One strike, two hits: up to fifteen hundred newtons, then a collapsing bubble hits again.",
              "एक वार, दो चोट: पंद्रह सौ न्यूटन तक, फिर फूटता बुलबुला दोबारा मारता है।", mode="strike", strikes=[0.3]),
        ]),
    "elephant_run": dict(
        title="Elephants Run Without Ever Leaving The Ground 🐘", title_hi="हाथी दौड़ता है, पर कभी हवा में नहीं उठता 🐘",
        myth="Elephants are too heavy to run; they can only walk fast.",
        truth="Asian elephants reach 6.8 m/s (25 km/h). They never have a moment with all feet off the ground, yet their body bounces in a way that meets biomechanical definitions of running (Hutchinson et al. 2003, Nature).",
        facts=["Hutchinson, Famini, Lair & Kram 2003, Nature 422:493: Asian elephants moved at up to 6.8 m/s (25 km/h).",
               "Same paper: no aerial phase was seen, but some features of their locomotion conform to definitions of running."],
        line="Twenty-five kilometres an hour, and never all four feet in the air. Elephants run their own way.",
        line_hi="पच्चीस किलोमीटर प्रति घंटा, और चारों पैर कभी हवा में नहीं। हाथी अपने तरीके से दौड़ता है।",
        tags=["elephant", "animal biomechanics", "running", "animals", "science", "shorts"],
        scenes=[
            S("an_elephant", "An elephant hits twenty-five kilometres an hour without ever leaving the ground.",
              "हाथी पच्चीस किलोमीटर प्रति घंटा दौड़ता है, और ज़मीन कभी नहीं छोड़ता।", mode="run",
              label=["25 km/h", "never airborne"], source=HUT),
            S("an_elephant", "When you run, there's a moment with both feet in the air. Horses too.",
              "आप दौड़ते हैं तो एक पल दोनों पैर हवा में होते हैं। घोड़े के भी।", mode="feet",
              label=["RUNNING", "usually means flying"]),
            S("an_elephant", "Filmed at full speed, an elephant always keeps at least one foot down.",
              "पूरी रफ़्तार पर भी, हाथी का कम से कम एक पैर ज़मीन पर रहता है।", mode="feet",
              label=["ALWAYS ONE FOOT DOWN", "even at top speed"], source=HUT),
            S("an_elephant", "But its body bounces up and down like a runner's.",
              "पर उसका शरीर दौड़ने वाले की तरह ऊपर-नीचे उछलता है।", mode="bounce",
              label=["IT BOUNCES", "like a runner"], source=HUT),
            S("an_elephant", "So by the physics, it is running. Just without the flying part.",
              "तो विज्ञान के हिसाब से ये दौड़ ही है। बस उड़ने वाला हिस्सा नहीं।", mode="run",
              label=["IT IS RUNNING", "just never airborne"]),
            S("an_elephant", "Twenty-five kilometres an hour, and never all four feet in the air. Elephants run their own way.",
              "पच्चीस किलोमीटर प्रति घंटा, और चारों पैर कभी हवा में नहीं। हाथी अपने तरीके से दौड़ता है।", mode="run"),
        ]),
    "dog_lap": dict(
        title="Your Dog Doesn't Scoop Water 🐶", title_hi="आपका कुत्ता पानी चम्मच की तरह नहीं पीता 🐶",
        myth="Dogs scoop water into their mouths with their curled tongue like a spoon.",
        truth="The tongue hits the water and accelerates back up, pulling a column of water with it; the dog bites down on the column before it falls (Gart et al. 2015, PNAS, 19 dogs filmed).",
        facts=["Gart, Socha, Vlachos & Jung 2015, PNAS 112:15798: lapping was filmed in 19 dogs; acceleration of the tongue pulls up a water column, and the jaws close to catch it."],
        line="Nineteen dogs filmed, one trick: yank the water up, then bite it.",
        line_hi="उन्नीस कुत्तों पर रिसर्च, एक ही तरीका: पानी ऊपर खींचो, फिर काट लो।",
        tags=["dog", "dogs", "fluid dynamics", "animal biomechanics", "pets", "science", "shorts"],
        scenes=[
            S("an_dog", "Your dog doesn't scoop water. It yanks a column up and bites it.",
              "आपका कुत्ता पानी चम्मच की तरह नहीं उठाता। वो पानी ऊपर खींचकर काटता है।", mode="lap",
              label=["NOT A SCOOP", "a column, then a bite"]),
            S("an_dog", "The tongue curls back and slaps into the water.",
              "जीभ पीछे मुड़ती है और पानी में धप से लगती है।", mode="slow",
              label=["TONGUE IN", "curled back"], source=GART),
            S("an_dog", "Then it whips up so fast, a column of water follows it.",
              "फिर इतनी तेज़ी से ऊपर आती है कि पानी की धार पीछे-पीछे चली आती है।", mode="slow",
              label=["WATER COLUMN", "pulled up behind it"], source=GART),
            S("an_dog", "The jaws snap shut just before the column falls back.",
              "धार गिरने से ठीक पहले जबड़ा बंद हो जाता है।", mode="slow",
              label=["SNAP", "before it falls"], source=GART),
            S("an_dog", "Scientists filmed nineteen dogs, from small terriers to Great Danes. All did it.",
              "वैज्ञानिकों ने छोटे से बड़े, उन्नीस कुत्तों को रिकॉर्ड किया। सबने यही किया।", mode="lap",
              label=["19 DOGS", "all lap this way"], source=GART),
            S("an_dog", "Nineteen dogs filmed, one trick: yank the water up, then bite it.",
              "उन्नीस कुत्तों पर रिसर्च, एक ही तरीका: पानी ऊपर खींचो, फिर काट लो।", mode="lap"),
        ]),
    "magnet_pipe": dict(
        title="A Magnet Takes 23 Seconds To Fall Through Copper 🧲", title_hi="ताँबे की नली में चुंबक 23 सेकंड में गिरता है 🧲",
        title_wiw="Why Does A Magnet Fall So Slowly Through Copper? 🧲",
        myth="A magnet falls slowly through a copper pipe because copper is magnetic.",
        truth="Copper is not magnetic. The falling magnet induces eddy currents in the pipe whose magnetic field opposes the change and brakes it; a 6 g magnet took 22.9 s to pass through a 1.7 m copper pipe (Levin, da Silveira & Rizzato 2006, Am J Phys).",
        facts=["Levin, da Silveira & Rizzato 2006, Am J Phys 74:815: copper pipe 1.7 m long; 6 g neodymium magnet; time of passage 22.9 s (two magnets stuck together: 26.7 s).",
               "Same paper: the magnet quickly reaches a constant terminal velocity, its lost potential energy dissipated as heat by eddy currents in the pipe."],
        line="Six grams, one point seven metres of copper, almost twenty-three seconds to fall.",
        line_hi="छह ग्राम का चुंबक, एक दशमलव सात मीटर ताँबा, गिरने में लगभग तेईस सेकंड।",
        tags=["magnet", "eddy currents", "Lenz's law", "electromagnetism", "physics", "science", "shorts"],
        scenes=[
            S("an_magnet", "Dropped down a copper pipe, a magnet takes almost twenty-three seconds.",
              "ताँबे की नली में गिरता चुंबक लगभग तेईस सेकंड लेता है।", mode="race", frame="top",
              label=["~23 SECONDS", "to fall 1.7 m"], source=LEV),
            S("an_magnet", "Copper isn't magnetic. In a plastic pipe, the magnet drops in under a second.",
              "ताँबा चुंबकीय नहीं है। प्लास्टिक की नली में यही चुंबक एक सेकंड से पहले गिर जाता है।", mode="race",
              frame="whole", label=["COPPER", "isn't magnetic"]),
            S("an_magnet", "But the moving magnet makes electric currents swirl round the copper.",
              "पर गिरता चुंबक ताँबे में बिजली की धाराएँ घुमा देता है।", mode="eddy",
              label=["EDDY CURRENTS", "swirl in the pipe"], source=LEV),
            S("an_magnet", "Those currents make their own magnetic field, and it pushes back.",
              "ये धाराएँ अपना चुंबकीय क्षेत्र बनाती हैं, जो उल्टा धकेलता है।", mode="eddy", t_offset=3.0,
              label=["IT PUSHES BACK", "Lenz's law"]),
            S("an_magnet", "The faster it falls, the harder they brake. So it drifts down at one steady speed.",
              "जितना तेज़ गिरे, उतना ज़ोर का ब्रेक। इसलिए ये एक ही धीमी रफ़्तार से उतरता है।", mode="race",
              frame="bottom", t_offset=4.0, label=["STEADY SPEED", "the brake matches gravity"], source=LEV),
            S("an_magnet", "Six grams, one point seven metres of copper, almost twenty-three seconds to fall.",
              "छह ग्राम का चुंबक, एक दशमलव सात मीटर ताँबा, गिरने में लगभग तेईस सेकंड।", mode="race", frame="top"),
        ]),
}

HI = {
    "TWO HITS": "दो चोट", "from one punch": "एक मुक्के से",
    "SPRING-LOADED": "स्प्रिंग जैसा कसा", "the club snaps out": "हथौड़ा झटके से छूटता है",
    "HIT ONE": "पहली चोट", "up to 1,501 N": "1,501 N तक",
    "HIT TWO": "दूसरी चोट", "the bubble collapses": "बुलबुला फूटता है",
    "UNDER 0.5 ms": "0.5 ms से कम", "between the two hits": "दोनों चोटों के बीच",
    "25 km/h": "25 km/h", "never airborne": "कभी हवा में नहीं",
    "RUNNING": "दौड़ना", "usually means flying": "यानी हवा में एक पल",
    "ALWAYS ONE FOOT DOWN": "एक पैर हमेशा ज़मीन पर", "even at top speed": "पूरी रफ़्तार पर भी",
    "IT BOUNCES": "शरीर उछलता है", "like a runner": "धावक की तरह",
    "IT IS RUNNING": "ये दौड़ ही है", "just never airborne": "बस हवा में नहीं",
    "NOT A SCOOP": "चम्मच नहीं", "a column, then a bite": "पहले धार, फिर काट",
    "TONGUE IN": "जीभ अंदर", "curled back": "पीछे मुड़ी",
    "WATER COLUMN": "पानी की धार", "pulled up behind it": "पीछे-पीछे ऊपर",
    "SNAP": "झपाक", "before it falls": "गिरने से पहले",
    "19 DOGS": "19 कुत्ते", "all lap this way": "सब ऐसे ही पीते हैं",
    "~23 SECONDS": "~23 सेकंड", "to fall 1.7 m": "1.7 m गिरने में",
    "COPPER": "ताँबा", "isn't magnetic": "चुंबकीय नहीं",
    "EDDY CURRENTS": "भँवर धाराएँ", "swirl in the pipe": "नली में घूमती हैं",
    "IT PUSHES BACK": "उल्टा धक्का", "Lenz's law": "लेंज़ का नियम",
    "STEADY SPEED": "एक-सी रफ़्तार", "the brake matches gravity": "ब्रेक = गुरुत्व",
}


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


for name, d in SHORTS.items():
    labels = {t for sh, _, _ in d["scenes"] for t in sh.get("label", [])}
    missing = labels - set(HI)
    assert not missing, (name, missing)
    srcs = sorted({sh["source"] for sh, _, _ in d["scenes"] if sh.get("source")})
    w(H / name / "shots.json", {"shots": [sh for sh, _, _ in d["scenes"]], "hi_labels": {k: HI[k] for k in sorted(labels)}})
    variants = ["", "_hi"] + (["_wiw"] if d.get("title_wiw") else [])
    for lang in variants:
        hi = lang == "_hi"
        title = d["title_hi"] if hi else d.get("title_wiw") if lang == "_wiw" else d["title"]
        desc = (d["line_hi"] if hi else d["line"]) + (" #shorts #hindi #science" if hi else " #shorts #physics #science" if lang == "_wiw" else " #shorts #science")
        w(H / f"{name}{lang}" / "script.json", {
            "title_options": [title],
            "share": {"myth": d["myth"], "truth": d["truth"], "line": d["line_hi"] if hi else d["line"]},
            "facts": d["facts"], "sources": "; ".join(srcs),
            "description": desc,
            "tags": d["tags"] + (["hindi"] if hi else []),
            "scenes": [{"narration": h if hi else e} for _, e, h in d["scenes"]]})
    print(name, len(d["scenes"]), "scenes,", sum(len(e.split()) for _, e, _ in d["scenes"]), "EN words,",
          sum(len(h.split()) for _, _, h in d["scenes"]), "HI words")
