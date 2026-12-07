"""Why It Works long film: "Why Don't Raindrops Hit Like Bullets?" (council 29 Nov 2026, research/council/2026-11-29.md).

Worked numbers (each checked or computed here):
  no air, from a 2 km cloud base: v = sqrt(2 g h) = sqrt(2 x 9.81 x 2000) = 198 m/s = 713 km/h  (kinematics)
  terminal speeds in still air (Gunn & Kinzer 1949): 1 mm 4.0 m/s, 2 mm 6.5 m/s, 5 mm 9.1 m/s (= 33 km/h)
  drag F = 1/2 rho C A v^2 -> double the speed, four times the drag; vT = sqrt(2 m g / (rho C A))  (OpenStax UP 6.4)
  size: weight ~ d^3, area ~ d^2 -> bigger drops have more weight per area of air to push, so fall faster
  cloud droplet 20 um: Stokes law v = 2 r^2 g rho_w / (9 mu) = 2 (1e-5)^2 (9.81)(1000) / (9 x 1.8e-5) = 0.012 m/s
  big drops (above ~4.5 mm radius) become a bag and break up (USGS; Villermaux & Bossa 2009 bag breakup)
  skydiver: ~200 km/h spread, ~350 km/h head-first (OpenStax College Physics 5.2)
  air density: vT ~ 1/sqrt(rho); at ~5 km the air is roughly 60% as dense as at sea level -> sqrt(1/0.6) = 1.29
    (US Standard Atmosphere 1976: 0.736 kg/m^3 at 5 km vs 1.225 at sea level = 0.60)
  energy: at constant speed kinetic energy stays the same, so the lost gravitational energy goes into the air
    1 g of water falling 1 km: m g h = 0.001 x 9.81 x 1000 = 9.8 J

    python tools/blender/hero/make_wiw_rain.py write   -> research/hero/wiw_rain/script.json + spec.json
    then STUDIO_CHANNEL=wiw voice, timings.py, render_micro.sh, compose, gate, publish
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "research" / "hero"
GK = "Gunn & Kinzer 1949, J Meteorol 6:243"
OS_UP = "OpenStax University Physics Vol 1, 6.4"
OS_CP = "OpenStax College Physics 2e, 5.2"
USGS = "USGS Water Science School: raindrop shapes"
VB = "Villermaux & Bossa 2009, Nature Physics 5:697"
ATM = "US Standard Atmosphere 1976"
KIN = "Kinematics: v = sqrt(2gh)"
NSSL = "NOAA National Severe Storms Laboratory: Severe Weather 101, hail"
FAI = "FAI record, Felix Baumgartner, 14 Oct 2012"


def S(kind, en, **k):
    return dict(kind=kind, overlay="label" if "label" in k else "none", **k), en


def C(n, title):
    return {"chapter": [f"CHAPTER {n}", title]}


SC = [
    S("rain_fall", "Rain does not keep speeding up all the way down. If it did, it would hurt.", start="terminal", d=3.0,
      label=["~9 m/s, NOT 700 km/h", "how fast big raindrops land"], source=GK),
    S("rain_graph", "Without air, a drop falling from a cloud two kilometres up would arrive at about seven hundred kilometres an hour.",
      label=["NO AIR: ~713 km/h", "from a 2 km cloud base"], source=KIN),
    S("rain_graph", "Real raindrops land at about thirty kilometres an hour at most. Air is the difference. Here is how.",
      label=["REAL DROPS: ~33 km/h", "the biggest ones"], source=GK),
    S("rain_fall", "In this film we work it out step by step, with the forces drawn on the drop, so you can do the same sum for anything that falls.",
      start="terminal", d=3.0),
    # 1
    S("rain_fall", "Chapter one. If gravity pulls non stop, why doesn't rain hit like bullets?", start="rest", d=3.0,
      **C(1, "If Gravity Pulls Non-Stop, Why Doesn't Rain Hit Like Bullets?")),
    S("rain_fall", "Gravity pulls a raindrop down with the same force the whole way. That is its weight, the yellow arrow.",
      start="rest", d=3.0, label=["WEIGHT", "the same all the way down"]),
    S("rain_fall", "On its own, a steady force means steady acceleration: about ten metres per second faster, every second.",
      start="rest", d=3.0, label=["g = 9.8 m/s²", "speed added each second"], source=OS_UP),
    S("rain_graph", "That is Newton's second law. With only weight acting, the speed climbs in a straight line, and over a two kilometre fall it reaches about two hundred metres per second.",
      label=["v = g t", "a straight line, no limit"], source=OS_UP),
    S("rain_fall", "Something must be taking that speed away. It is not the ground. It is the air the drop is falling through.",
      start="rest", d=3.0),
    S("rain_fall", "But the drop is not alone. It has to shove air out of the way, and the air shoves back. That is drag, the blue arrow.",
      start="rest", d=3.0, label=["DRAG", "air pushing back"]),
    # 2
    S("rain_fall", "Chapter two. How does drag grow as the drop speeds up?", start="rest", d=3.0,
      **C(2, "How Does Drag Grow As The Drop Speeds Up?")),
    S("rain_fall", "At first the drop is slow, and drag is tiny. Then it speeds up, and drag grows fast.", start="rest", d=3.0, slow=0.5),
    S("rain_skydiver", "Think of holding your hand out of a car window. At walking pace you barely feel the air. At motorway speed it shoves your hand back hard.",
      only="belly", label=["HAND OUT OF A WINDOW", "faster, much harder push"]),
    S("rain_fall", "Go faster and you hit more air every second, and you hit each bit of it harder. Those two effects multiply, and that is where the square comes from.",
      start="rest", d=3.0, slow=0.6, label=["MORE AIR, HIT HARDER", "v × v = v²"]),
    S("rain_skydiver", "That is why drag hardly matters for a ball you gently toss to a friend, but matters enormously for a car on the motorway, or a raindrop that has fallen a kilometre.",
      only="belly"),
    S("rain_graph", "For a raindrop, drag grows with the square of speed. Double the speed and the drag becomes four times bigger.",
      label=["DRAG GROWS AS v²", "2x speed, 4x drag"], source=OS_UP, noair=False),
    S("rain_fall", "Drag depends on the air's density, the drop's size and shape, and above all on how fast it is going.",
      start="rest", d=3.0, label=["F = ½ rho C A v²", "density, shape, area, speed²"], source=OS_UP),
    # 3
    S("rain_fall", "Chapter three. What happens when drag equals weight?", start="rest", d=3.0, slow=0.8,
      **C(3, "What Happens When Drag Equals Weight?")),
    S("rain_fall", "Watch the arrows. When the blue arrow grows as long as the yellow one, the two forces cancel.",
      start="rest", d=3.0, slow=0.9, label=["DRAG = WEIGHT", "the forces cancel"]),
    S("rain_fall", "No overall force means no more acceleration. The drop does not stop. It just stops getting faster.",
      start="terminal", d=3.0, label=["TERMINAL SPEED", "no faster, no slower"]),
    S("rain_fall", "That is Newton's first law. Balanced forces do not mean no motion. They mean no change in motion.",
      start="terminal", d=3.0, label=["NEWTON'S FIRST LAW", "balanced = steady speed"], source=OS_UP),
    S("rain_graph", "And a raindrop gets there quickly: within ten metres or so for the biggest drops, and much less for small ones. For almost the whole fall, it moves at a steady speed.",
      label=["IN ~10 m", "then steady all the way"], source="v(t) = vT tanh(g t / vT)"),
    S("rain_graph", "That top speed is called terminal speed. On the graph, the curve bends over and runs flat.",
      label=["TERMINAL SPEED", "the curve goes flat"]),
    S("rain_graph", "Set drag equal to weight and solve for speed, and you get this. Heavier means faster. Bigger area or denser air means slower.",
      label=["vT = √(2mg / (rho C A))", "drag = weight, solved"], source=OS_UP, noair=False),
    # 4
    S("rain_shapes", "Chapter four. Why do small drops fall slower than big ones?", **C(4, "Why Do Small Drops Fall Slower Than Big Ones?")),
    S("rain_shapes", "Make a drop twice as wide and its weight goes up eight times, but the area of air it pushes goes up only four times.",
      label=["2x WIDER", "8x weight, 4x area"]),
    S("rain_shapes", "So big drops have more weight for each bit of air in their way, and they fall faster.",
      label=["BIGGER = FASTER", "more weight per area"]),
    S("rain_graph", "Put that into the formula: mass grows with diameter cubed, area with diameter squared, so terminal speed grows roughly with the square root of the diameter.",
      label=["vT grows as √d", "roughly, for round drops"], source=OS_UP, noair=False),
    S("rain_fall", "Check it against the measurements. From one millimetre to four, four times wider, the speed goes from about four to almost nine metres a second. Roughly double, as the square root says.",
      start="terminal", d=4.0, label=["1 mm → 4 mm", "~4 → ~8.8 m/s"], source=GK),
    S("rain_fall", "A drop one millimetre across settles at about four metres a second.", start="terminal", d=1.0,
      label=["1 mm: ~4 m/s", "about 14 km/h"], source=GK),
    S("rain_fall", "Two millimetres, about six and a half. Five millimetres, about nine.", start="terminal", d=5.0,
      label=["5 mm: ~9 m/s", "about 33 km/h"], source=GK),
    S("rain_fall", "Drizzle, with drops about a fifth of a millimetre across, falls at under a metre a second. That is why it seems to hang in the air.",
      start="terminal", d=0.5, dist=2.0, label=["DRIZZLE: < 1 m/s", "it seems to hang"], source=GK),
    S("rain_density", "And the droplets that make up a cloud, a fiftieth of a millimetre across, drift down at only about a centimetre a second.",
      label=["CLOUD DROPLETS", "~1 cm per second"], source="Stokes' law (textbook)"),
    S("rain_density", "That is why clouds seem to float. They are falling, just extremely slowly, and rising air holds them up.",
      label=["CLOUDS FALL TOO", "very, very slowly"]),
    # 5
    S("rain_breakup", "Chapter five. So why don't huge drops get even faster?", **C(5, "So Why Don't Huge Drops Get Even Faster?")),
    S("rain_breakup", "Because they cannot stay huge. Above about nine millimetres across, the air pushing up from below wins.",
      label=["TOO BIG TO LAST", "above ~9 mm across"], source=USGS),
    S("rain_breakup", "Surface tension tries to hold the drop together. Air pressure on its underside tries to flatten it. For big drops, the air wins.",
      label=["A TUG OF WAR", "surface tension vs air"]),
    S("rain_breakup", "The drop flattens, then its middle is blown up into a thin bag with a thick rim.",
      label=["THE BAG", "a thin film, a thick rim"], source=VB),
    S("rain_breakup", "The bag bursts into a mist of tiny droplets, and the rim breaks into a ring of drops one to four millimetres across.",
      label=["BURST", "mist + a ring of drops"], source=VB),
    S("rain_fall", "That sets a speed limit for rain. Even the biggest drops that survive land at under ten metres a second.",
      start="terminal", d=5.0, label=["THE LIMIT", "under 10 m/s"], source=GK),
    # 6
    S("rain_shapes", "Chapter six. What shape is a raindrop, really?", teardrop=True, **C(6, "What Shape Is A Raindrop, Really?")),
    S("rain_shapes", "Not a teardrop. That shape is a drawing, not a real drop.", teardrop=True,
      label=["NOT A TEARDROP", "that's just a drawing"], source=USGS),
    S("rain_shapes", "Small drops are almost perfect spheres. Surface tension pulls them round.", label=["SMALL: SPHERES", "surface tension wins"],
      source=USGS),
    S("rain_shapes", "Bigger ones are flattened underneath by the air rushing past, more like the top of a burger bun.",
      label=["BIGGER: A BUN", "flat underneath"], source=USGS),
    S("rain_breakup", "And the biggest get a dent in the bottom, the first step toward the bag that tears them apart.",
      label=["A DENT", "the start of the bag"], source=USGS),
    # 7
    S("rain_skydiver", "Chapter seven. Why does a skydiver fall faster head down?", **C(7, "Why Does A Skydiver Fall Faster Head Down?")),
    S("rain_skydiver", "A person follows exactly the same rule. Weight down, drag up, until they match.", label=["SAME RULE", "weight vs drag"]),
    S("rain_skydiver", "Spread out flat, belly to the ground, a skydiver presents a lot of area and settles at about two hundred kilometres an hour.",
      only="belly", label=["SPREAD: ~200 km/h", "big area, more drag"], source=OS_CP),
    S("rain_skydiver", "Dive head first, and the area shrinks. Drag only catches up at a much higher speed, about three hundred and fifty.",
      only="head", label=["HEAD-DOWN: ~350 km/h", "small area, less drag"], source=OS_CP),
    S("rain_skydiver", "Same person, same weight. Only the area changed, and it nearly doubled the top speed.",
      label=["ONLY THE AREA CHANGED", "same weight"]),
    S("rain_skydiver", "Drop both from the same height at the same moment, and the head-down diver arrives first, even though both weigh exactly the same.",
      label=["SAME WEIGHT", "different arrival"]),
    S("rain_skydiver", "That is how skydivers control their speed in the air: spread out to slow down, tuck in to catch up with a friend.",
      label=["CHANGE SHAPE", "change speed"]),
    S("rain_skydiver", "A parachute takes the idea to the extreme. A huge area means drag matches weight at only a few metres a second.",
      only="belly", label=["PARACHUTE", "huge area, gentle landing"]),
    # 8
    S("rain_density", "Chapter eight. Does thinner air change the speed?", **C(8, "Does Thinner Air Change The Speed?")),
    S("rain_density", "Yes. Fewer air molecules in the way means less drag at the same speed.", label=["THIN AIR", "less drag"]),
    S("rain_density", "Five kilometres up, the air is only about sixty percent as dense as at sea level.", label=["5 km UP", "~60% as dense"],
      source=ATM),
    S("rain_density", "Terminal speed goes as one over the square root of density, so up there the same drop falls nearly thirty percent faster.",
      label=["~29% FASTER", "√(1/0.6) ≈ 1.29"], source=OS_UP),
    S("rain_density", "As it falls into thicker air, it slows down again, to its sea level speed.", label=["SLOWS AGAIN", "in thicker air"]),
    S("rain_skydiver", "Take it to the limit. In 2012, Felix Baumgartner jumped from about thirty nine kilometres up, where there is almost no air, and fell faster than sound.",
      only="head", label=["FASTER THAN SOUND", "from ~39 km up"], source=FAI),
    S("rain_skydiver", "As he fell into thicker air, drag grew and slowed him down again, long before he opened his parachute.",
      only="head", label=["THICKER AIR", "drag slowed him"]),
    # 9
    S("rain_energy", "Chapter nine. If the drop isn't speeding up, where does its energy go?", **C(9, "If It Isn't Speeding Up, Where Does The Energy Go?")),
    S("rain_energy", "Every metre it falls, the drop loses gravitational energy. Normally that would turn into speed.",
      label=["ENERGY LOST", "every metre it falls"]),
    S("rain_energy", "At terminal speed, the drop's speed stays the same, so its energy of motion stays the same too.",
      label=["SAME SPEED", "same kinetic energy"]),
    S("rain_energy", "So all of it goes into the air: a swirling wake behind the drop, which ends up as a tiny bit of heat.",
      label=["INTO THE AIR", "swirls, then heat"]),
    S("rain_energy", "One gram of rain falling one kilometre hands the air about ten joules. Rain warms the air it falls through, a little.",
      label=["1 g, 1 km: ~10 J", "m × g × h"], source="m g h = 0.001 × 9.81 × 1000"),
    S("rain_energy", "None of the energy is lost. Energy is always conserved. It just ends up somewhere less obvious: in the moving, warming air.",
      label=["CONSERVED", "moved, not lost"]),
    # 10 hail
    S("rain_energy", "To keep it in proportion: when one gram of water vapour first condensed into the cloud, it released about two thousand two hundred joules, over two hundred times more.",
      label=["CONDENSING 1 g", "~2,260 J released"], source="Latent heat of vaporisation, OpenStax"),
    S("rain_fall", "Chapter ten. So why can hail hurt, when rain can't?", hail=True, d=20.0, start="terminal",
      **C(10, "So Why Can Hail Hurt, When Rain Can't?")),
    S("rain_fall", "Hail falls through the same air and follows the same rule. But hail is solid ice, so it cannot break apart the way a big raindrop does.",
      hail=True, d=20.0, start="terminal", label=["SOLID ICE", "it can't break up"]),
    S("rain_fall", "Inside a storm, a hailstone can keep growing, layer on layer, far past the size where a raindrop would burst.",
      hail=True, d=30.0, start="terminal", label=["LAYER ON LAYER", "it keeps growing"]),
    S("rain_fall", "Bigger means faster. Hail under two and a half centimetres falls at roughly fifteen to forty kilometres an hour.",
      hail=True, d=20.0, start="terminal", label=["< 2.5 cm: ~15-40 km/h", "small hail"], source=NSSL),
    S("rain_fall", "Hail five to ten centimetres across can fall at seventy to over one hundred kilometres an hour. And it is heavy. That is why it dents cars.",
      hail=True, d=60.0, start="terminal", label=["5-10 cm: ~70-115 km/h", "big hail"], source=NSSL),
    S("rain_fall", "A golf ball sized hailstone is about four and a half centimetres across, five times wider than the biggest raindrop that survives.",
      hail=True, d=44.0, start="terminal", label=["GOLF BALL: ~4.4 cm", "5x the widest raindrop"], source=NSSL),
    S("rain_shapes", "Rain has a built in limit: grow too big and it tears itself apart. Hail has no such limit.",
      label=["RAIN: A LIMIT", "hail: none"]),
    # ending
    S("rain_fall", "So rain falls fast, but air stops it getting faster. Weight pulls, drag grows, and they meet at a speed that cannot hurt you.",
      start="terminal", d=3.0),
    S("rain_fall", "Which leaves a question for you: how big would a raindrop have to be to land as fast as a golf ball sized hailstone, and why can it never get there?",
      start="terminal", d=5.0),
]

FACTS = [
    "Kinematics: v = sqrt(2 g h) = sqrt(2 x 9.81 x 2000) = 198 m/s = 713 km/h with no air from 2 km.",
    "Gunn R, Kinzer GD 1949, J Meteorol 6:243: terminal speeds in still air at sea level, 1.0 mm 4.03 m/s, 2.0 mm 6.49 m/s, 5.0 mm 9.09 m/s (transcribed table; the standard reference).",
    "OpenStax University Physics Vol 1, 6.4: drag F = 1/2 C rho A v^2 at high speed; terminal speed vT = sqrt(2mg / (rho C A)).",
    "Scaling: weight ~ d^3, cross-section ~ d^2, so a drop twice as wide has 8x the weight and 4x the area.",
    "Stokes law for a 20 um droplet: v = 2 r^2 g rho / (9 mu) ~ 0.012 m/s (textbook).",
    "USGS Water Science School: drops under ~1 mm radius are spheres; ~2-3 mm diameter flattened 'hamburger bun' with a dent; above ~4.5 mm radius they distort into a parachute/bag and break up; never teardrop-shaped.",
    "Villermaux E, Bossa B 2009, Nature Physics 5:697: bag breakup of large (~6 mm) drops into fragments ~1 to just under 4 mm. (Debated as THE source of the raindrop size distribution - Barros et al. 2010 - but the breakup itself is observed.)",
    "OpenStax College Physics 2e, 5.2: skydiver ~350 km/h head-first, ~200 km/h spread-eagle.",
    "US Standard Atmosphere 1976: density 1.225 kg/m^3 at sea level, 0.736 at 5 km (60%); vT ~ 1/sqrt(rho) -> x1.29.",
    "NOAA NSSL Severe Weather 101 (hail): under 1 inch 9-25 mph (~15-40 km/h); 1-1.75 in 25-40 mph; 2-4 in 44-72 mph (~70-115 km/h); over 4 in can exceed 100 mph.",
    "Felix Baumgartner, 14 Oct 2012 (Red Bull Stratos; FAI-ratified): jumped from ~39 km and exceeded the speed of sound in free fall.",
    "Hand out of a car window / parachutes: qualitative drag examples (OpenStax 6.4 / 5.2).",
    "Time to terminal: v(t) = vT tanh(g t / vT); for a 5 mm drop (vT 9.1 m/s) ~96% of vT after ~11 m; for 1 mm (4 m/s) after ~2 m.",
    "Drizzle 0.2 mm: 0.72 m/s (Gunn & Kinzer 1949 table).",
    "Latent heat of vaporisation of water ~2.26 MJ/kg = ~2,260 J per gram (OpenStax), vs 9.8 J for 1 g falling 1 km: ~230x. NSSL: golf-ball hail = 1.75 in = 4.4 cm; biggest surviving raindrops ~9 mm (USGS) -> ~5x.",
    "Energy: at constant speed KE is constant, so the lost potential energy (m g h = 9.8 J for 1 g over 1 km) goes to the air (turbulent wake, then heat).",
]


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def write():
    sc = {"title_options": ["Why Don't Raindrops Hit Like Bullets? (Terminal Velocity In 3D)"],
          "share": {"myth": "Rain keeps speeding up all the way down from the cloud.",
                    "truth": "Drag grows with the square of speed until it equals weight; big raindrops then fall at only ~9 m/s (Gunn & Kinzer 1949), not the ~700 km/h they would reach with no air.",
                    "line": "So rain falls fast, but air stops it getting faster."},
          "facts": FACTS,
          "sources": "; ".join([GK, OS_UP, OS_CP, USGS, VB, ATM, NSSL, FAI]),
          "description": ("With no air, a raindrop from a 2 km cloud would land at about 700 km/h. Real ones land at about 30 km/h at "
                          "most. Ten chapters on terminal velocity: weight and drag, drag growing with speed squared, why small "
                          "drops fall slower, why big drops break up, the real shape of a raindrop, skydivers belly-down vs "
                          "head-down, thin air, where the energy goes, and why hail can hurt when rain cannot."),
          "tags": ["terminal velocity", "drag", "physics", "raindrops", "air resistance", "Newton's laws", "3D animation", "STEM"],
          "scenes": [{"narration": e} for _, e in SC]}
    w(H / "wiw_rain" / "script.json", sc)
    w(H / "wiw_rain" / "spec.json", {"assets_dir": "assets/3d", "renderer": "micro", "aspect": "landscape", "long": True,
                                    "look": "v2", "caption_scale": 1.0, "end_beat_s": 0.8,
                                    "credits": "3D: every model built from scratch in Blender (procedural; no stock models or footage).",
                                    "shots": [dict(sh, seconds=0) for sh, _ in SC]})
    print(len(SC), "scenes;", sum(len(e.split()) for _, e in SC), "words")


def seconds():
    p = H / "wiw_rain" / "spec.json"
    sp = json.loads(p.read_text(encoding="utf-8"))
    for s in sp["shots"]:
        s["render_seconds"] = round(s["seconds"] + 0.1, 3)
        s["event_seconds"] = s["seconds"]
    w(p, sp)
    print("render seconds", round(sum(s["render_seconds"] for s in sp["shots"]), 1))


{"write": write, "seconds": seconds}[sys.argv[1]]()
