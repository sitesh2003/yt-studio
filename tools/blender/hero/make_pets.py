"""Mishti the cat (26 Dec 2026): four funny cat Shorts for the animal channel (Why It Works), English, one storyteller.

    python tools/blender/hero/make_pets.py blink|tongue|box|purr|all   # writes research/hero/pet_<name>/{script,spec}.json

Owner, 26 Dec 2026: Why It Works becomes a funny animal channel; "think how we can make multiple funny videos"; bigger Shorts
(1-2 min) with a laughing end. Formula: the cat does an odd thing -> why -> a 3D look inside -> the published reason -> an
absurd "the more X, the more Y" joke. Our own cat (micro_pets.py), built from scratch; no downloaded clips or memes.

Facts, each checked against the paper's abstract or the university's release, 26 Dec 2026:
- blink: Humphrey, Proops, Forman, Spooner, McComb (2020) Scientific Reports 10:16503, doi:10.1038/s41598-020-73426-0.
  A slow blink = a series of half-blinks then a prolonged narrowing or closure of the eyes. Cats narrowed their eyes more
  after their owners slow-blinked at them than with no interaction (21 cats); cats were more likely to approach an
  unfamiliar experimenter after a slow blink than after a neutral face (24 cats). The authors suggest it may be positive
  communication between cats and humans; the release advises narrowing your eyes as in a relaxed smile, then closing them
  for a couple of seconds.
- tongue: Noel and Hu (2018) PNAS 115(49):12377-12382, doi:10.1073/pnas.1809544115. Papillae curve back toward the
  throat; CT scans show a hollow scoop at each tip that wicks saliva by surface tension and releases it into the fur, down
  to the skin; evaporating saliva helps cool the cat (thermal imaging); six species, domestic cat to lion; the team built a
  tongue-inspired grooming brush (TIGR).
- box: Vinke, Godijn, van der Leij (2014) Applied Animal Behaviour Science 160:86-93.
  19 newly arrived shelter cats, 10 with a hiding box, 9 without; the box group had lower Cat-Stress-Scores, reached the
  settled level by about day 3 while the others reached it by day 14. Smith et al. (2021) Applied Animal Behaviour Science
  240:105338, doi:10.1016/j.applanim.2021.105338: owners taped paper shapes on the floor; cats sat in an illusory (Kanizsa)
  square about as often as a real square (7 vs 8 choices) and rarely in the control (1).
- purr: Herbst et al. (2023) Current Biology 33(21):4727-4732, doi:10.1016/j.cub.2023.09.014. Eight excised larynges
  purred at 25-30 Hz with humidified warm air and no neural input; connective-tissue pads up to 4 mm in the vocal folds
  allow the low frequency; the classic muscle-twitch idea is not fully rejected.
Not said: any health claim, any claim that a box or a blink changes a cat's long-term welfare beyond the papers.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WHY = ("owner 26 Dec 2026: bigger 1-2 min Shorts with a laughing end; the animal-fact hits run 45-90 s")

FILMS = {
    "blink": {
        "title": "Your Cat Slow-Blinks At You? Here's What It Means 😺",
        "source": "Humphrey et al. 2020, Scientific Reports",
        "line": "Slow-blink at your cat, and it's more likely to blink back and come closer.",
        "myth": "When a cat slowly closes its eyes at you, it's just sleepy.",
        "truth": "A slow blink is a signal: cats slow-blink back at owners who do it, and approach strangers who do it "
                 "(Humphrey et al. 2020, Scientific Reports).",
        "stake": "Your own cat tonight: one blink you can try to tell it you're friendly",
        "case": "Mishti stares from the rug, then slowly narrows her eyes at the camera",
        "steps": ["The blink", "Owner test", "Stranger test", "Try it"],
        "sources": "Humphrey T, Proops L, Forman J, Spooner R, McComb K (2020) The role of cat eye narrowing movements in "
                   "cat-human communication. Scientific Reports 10:16503, doi:10.1038/s41598-020-73426-0; University of "
                   "Sussex release, Oct 2020. Read 26 Dec 2026.",
        "tags": ["cat", "cats", "slow blink", "cat behaviour", "funny cat", "cat facts", "shorts", "science"],
        "scenes": [
            ("pet_blink_hook", "Your cat just stared at you, then slowly closed its eyes. That's not sleep. "
                               "It's a message, and scientists have tested what it means.", ["THE SLOW BLINK", "not sleepy"]),
            ("pet_blink_eye", "Watch closely. A slow blink is a run of half-blinks, then the eyes narrow, or shut for a moment.",
             ["HALF-BLINKS", "then eyes narrow"]),
            ("pet_blink_owner", "In 2020, psychologists in the UK asked owners to slow-blink at their own cats. "
                                "The cats narrowed their eyes back far more than when nobody blinked at them.",
             ["OWNER BLINKS", "cat blinks back"]),
            ("pet_blink_stranger", "Then a total stranger tried it. After a slow blink, cats were more likely to come up to "
                                   "that stranger than after a blank face.", ["STRANGER BLINKS", "cat comes closer"]),
            ("pet_blink_smile", "The researchers think it's a friendly, relaxed signal between cats and people. "
                                "A bit like a smile, with your eyes.", ["A CAT SMILE?", "a friendly signal"]),
            ("pet_blink_try", "Try it tonight. Relax your eyes like a gentle smile, and close them for a couple of seconds. "
                              "Slow-blink at your cat, and it's more likely to blink back and come closer.",
             ["TRY IT", "narrow, close, wait"]),
            ("pet_blink_joke", "But careful. The more you slow-blink, the more your cat trusts you. "
                               "The more it trusts you, the more it sits on your laptop. "
                               "So one slow blink can cost you one whole homework.", ["1 SLOW BLINK", "= 1 lost homework"]),
        ]},
    "tongue": {
        "title": "Why Does Your Cat's Tongue Feel Like Sandpaper? 😺",
        "source": "Noel & Hu 2018, PNAS",
        "line": "A cat's tongue is covered in hollow hooks that carry saliva right down to the skin.",
        "myth": "A cat's tongue is rough just to scrape off dirt.",
        "truth": "Each of its hundreds of papillae has a hollow scoop that wicks saliva and delivers it through the fur to "
                 "the skin, which cleans and cools (Noel and Hu 2018, PNAS).",
        "stake": "The next time your cat licks your hand: what those tiny hooks are really doing",
        "case": "Mishti licks towards the camera, pink tongue out",
        "steps": ["The hooks", "Hollow tips", "Down to the skin", "Cooling"],
        "sources": "Noel AC, Hu DL (2018) Cats use hollow papillae to wick saliva into fur. PNAS 115(49):12377-12382, "
                   "doi:10.1073/pnas.1809544115. Read 26 Dec 2026.",
        "tags": ["cat", "cat tongue", "cats", "funny cat", "cat facts", "papillae", "shorts", "science"],
        "scenes": [
            ("pet_tongue_hook", "Ever been licked by a cat? It feels like sandpaper, and that's completely on purpose.",
             ["SANDPAPER TONGUE", "on purpose"]),
            ("pet_tongue_hooks", "Zoom in. The tongue is covered in hundreds of tiny hooks, called papillae, "
                                 "all curving back toward the throat.", ["HUNDREDS OF HOOKS", "called papillae"]),
            ("pet_tongue_scoop", "In 2018, engineers in the US scanned them in 3D, and found a surprise. "
                                 "Each hook has a hollow scoop at its tip, that soaks up saliva on its own.",
             ["HOLLOW TIP", "soaks up saliva"]),
            ("pet_tongue_fur", "When the cat licks, those hooks reach down through the fur. A cat's tongue is covered in "
                               "hollow hooks that carry saliva right down to the skin.", ["DEEP CLEAN", "saliva to the skin"]),
            ("pet_tongue_cool", "And as that saliva dries, it carries heat away. "
                                "Thermal cameras show grooming helps a cat cool down.", ["BUILT-IN COOLER", "spit dries, cat cools"]),
            ("pet_tongue_lion", "They found the same hollow hooks on six kinds of cats, from house cats all the way to lions. "
                                "A lion just carries a much bigger brush.",
             ["6 CAT SPECIES", "house cat to lion"]),
            ("pet_tongue_joke", "Scientists even built a hairbrush shaped like a cat's tongue. "
                                "So the more you brush your cat with it, the more your cat thinks you finally learned to lick. "
                                "Six species of cat, and not one of them is impressed.", ["TONGUE BRUSH", "you lick now"]),
        ]},
    "box": {
        "title": "Why Does Your Cat Pick The Box Over Your Gift? 📦",
        "source": "Vinke et al. 2014; Smith et al. 2021",
        "line": "A box lowers a new cat's stress, and cats even sit in squares that aren't really there.",
        "myth": "Cats sit in boxes for no reason, just to annoy you.",
        "truth": "Shelter cats given a hiding box had lower stress scores and settled in by about day three (Vinke et al. "
                 "2014), and cats sit in an illusory square about as often as a real one (Smith et al. 2021).",
        "stake": "The gift you buy your cat, and the box it actually wants",
        "case": "Mishti squeezes into a cardboard box much too small for her",
        "steps": ["The box", "Shelter test", "Less stress", "Fake square"],
        "sources": "Vinke CM, Godijn LM, van der Leij WJR (2014) Will a hiding box provide stress reduction for shelter cats? "
                   "Applied Animal Behaviour Science 160:86-93; Smith GE et al. (2021) "
                   "If I fits I sits: a citizen science investigation into illusory contour susceptibility in domestic cats. "
                   "Applied Animal Behaviour Science 240:105338, doi:10.1016/j.applanim.2021.105338. Read 26 Dec 2026.",
        "tags": ["cat", "cats", "cat box", "if i fits i sits", "funny cat", "cat facts", "shorts", "science"],
        "scenes": [
            ("pet_box_hook", "Buy your cat a fancy toy, and it sits in the box. Every single time. But why?",
             ["THE BOX WINS", "every time"]),
            ("pet_box_shelter", "In 2014, researchers in the Netherlands watched nineteen cats arriving at an animal shelter. "
                                "Ten got a hiding box. Nine did not.", ["19 SHELTER CATS", "10 got a box"]),
            ("pet_box_stress", "The cats with a box had lower stress scores, and settled in within about three days. "
                               "The others took until about day fourteen to catch up.", ["LESS STRESS", "settled in 3 days"]),
            ("pet_box_hide", "For a cat, hiding is how it copes with stress. A box is a safe little spot to watch the world from.",
             ["HIDING = COPING", "a safe spot"]),
            ("pet_box_fake", "Then, in 2021, cat owners tried something sillier. They taped four paper circles on the floor, "
                             "each with a slice cut out, so a square only seems to be there.", ["THE FAKE SQUARE", "only an illusion"]),
            ("pet_box_sits", "The cats sat in the fake square about as often as in a real one, and almost never in the "
                             "jumbled shapes. A box lowers a new cat's stress, and cats even sit in squares that aren't really there.",
             ["FAKE SQUARE", "still counts"]),
            ("pet_box_joke", "So remember. The more money you spend on the cat bed, the more your cat loves the box it came in. "
                             "Save the box, skip the bed, just draw a square. Then draw a smaller one, and a smaller one, until one day your cat lives in a matchbox!", ["FREE SQUARE", "best cat bed"]),
        ]},
    "purr": {
        "title": "How Does Your Cat Purr So Deep? Scientists Found Hidden Pads 😺",
        "source": "Herbst et al. 2023, Current Biology",
        "line": "A cat's voice box has built-in pads that let it purr deep, even on its own.",
        "myth": "The brain has to twitch a cat's voice-box muscles for every beat of a purr.",
        "truth": "Eight cat larynges purred at 25-30 beats a second with only warm air and no brain; pads up to 4 mm inside "
                 "the vocal folds make the low note possible (Herbst et al. 2023, Current Biology).",
        "stake": "The purr on your lap tonight, and the hidden pads that make it",
        "case": "Mishti lies on the rug, purring, sound rings rolling off her chest",
        "steps": ["The purr", "Old idea", "2023 test", "Hidden pads"],
        "sources": "Herbst CT, Prigge T, Garcia M, Hampala V, Hofer R, Weissengruber GE, Svec JG, Fitch WT (2023) Domestic "
                   "cat larynges can produce purring frequencies without neural input. Current Biology 33(21):4727-4732, "
                   "doi:10.1016/j.cub.2023.09.014. Read 26 Dec 2026.",
        "tags": ["cat", "cat purr", "cats", "how cats purr", "funny cat", "cat facts", "shorts", "science"],
        "scenes": [
            ("pet_purr_hook", "Your cat's purr is too deep for a voice box that small. So how does it do it?",
             ["THAT PURR", "too deep?"]),
            ("pet_purr_low", "A purr hums at about twenty-five to thirty beats a second. "
                             "That's about as low as the lowest key on a piano.", ["25-30 A SECOND", "piano's lowest key"]),
            ("pet_purr_old", "For decades, scientists thought the brain had to twitch the voice box muscles, "
                             "on and off, for every single beat.", ["OLD IDEA", "brain twitches muscles"]),
            ("pet_purr_test", "Then in 2023, researchers in Vienna tested eight cat voice boxes in the lab, with no brain "
                              "attached. They just blew warm, moist air through. And all eight purred.",
             ["2023 TEST", "no brain, still purrs"]),
            ("pet_purr_pads", "The secret is inside the vocal folds: soft pads of tissue, up to four millimetres wide. "
                              "They make the folds heavier, so they wobble slower, like a thick guitar string playing a low note.",
             ["HIDDEN PADS", "heavy folds, low note"]),
            ("pet_purr_own", "Muscles may still help in a living cat. "
                             "But a cat's voice box has built-in pads that let it purr deep, even on its own.",
             ["BUILT-IN PADS", "the purr engine"]),
            ("pet_purr_joke", "And the more you stroke a cat, the more it purrs. The more it purrs, the more you stroke. "
                              "Scientists call that a feedback loop. Your cat calls it your full-time job. Stroke it all day, and your cat goes on vibrate mode, like a phone!",
             ["FEEDBACK LOOP", "you work for the cat"]),
        ]},
}


def make(key):
    f = FILMS[key]
    D = ROOT / "research" / "hero" / ("pet_" + key)
    D.mkdir(parents=True, exist_ok=True)
    bullets = "\n".join("• " + n for _, n, _ in f["scenes"][1:-1])
    script = {
        "made": "2026-12-26",
        "title_options": [f["title"]],
        "flow": True,
        "length_test": {"cap_s": 75, "why": WHY},
        "share": {"myth": f["myth"], "truth": f["truth"], "line": f["line"]},
        "reach": {"stake": f["stake"], "case": f["case"], "case_at_s": 0.0, "title": f["title"], "steps": f["steps"],
                  "known_gap": "no news case: an everyday cat moment, by design for the animal channel"},
        "facts": [ln.strip() for ln in __doc__.split("Facts,")[1].split("Not said")[0].splitlines()[1:] if ln.strip()],
        "sources": f["sources"],
        "description": f["line"] + "\n\n" + bullets + "\n\nSources: " + f["sources"] +
                       "\n\n#shorts #cats #catfacts #funnycats #science",
        "tags": f["tags"],
        "scenes": [{"narration": n, "lines": [{"who": "nar", "text": n}]} for _, n, _ in f["scenes"]]}
    spec_p = D / "spec.json"
    old = json.loads(spec_p.read_text(encoding="utf-8"))["shots"] if spec_p.exists() else []
    shots = []
    for i, (kind, _, lab) in enumerate(f["scenes"]):
        s = {"kind": kind, "overlay": "label", "label": lab, "look": "eevee", "samples": 48, "seconds": 0,
             "source": f["source"]}
        if i < len(old) and old[i]["kind"] == kind:
            s.update({k: old[i][k] for k in ("seconds", "render_seconds", "event_seconds") if k in old[i]})
        shots.append(s)
    spec = {"assets_dir": "assets/3d", "renderer": "micro", "end_beat_s": 0.8, "shots": shots}
    (D / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    spec_p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(D.name, len(shots), "scenes,", sum(len(n.split()) for _, n, _ in f["scenes"]), "words")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "all"
    for k in (FILMS if a == "all" else [a]):
        make(k)
