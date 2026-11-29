"""Agents 2 and 3 - Ideas, script, titles and description.

Learns from three places: what is trending (trends.json), what worked on
YOUR channel (learnings.json, written by the analytics agent), and what you
already made (history.json) so it never repeats a topic.
"""
import re

from .core import DATA, ROOT, add_lesson, config, llm_json, log, read_json
from . import playbook


def _context():
    trends = (read_json(DATA / "trends.json", {}) or {}).get("videos", [])[:25]
    learn = read_json(DATA / "learnings.json", {}) or {}
    history = read_json(DATA / "history.json", []) or []
    return trends, learn, [h["topic"] for h in history][-60:]


def _outliers():
    """Top titles from channels we studied (research/*.json), as format examples only."""
    import glob
    import json as _j
    rows = []
    for f in glob.glob(str(ROOT / "research" / "*.json")):
        try:
            rows += _j.load(open(f, encoding="utf-8")).get("videos", [])
        except Exception:
            pass
    rows.sort(key=lambda r: r.get("views", 0), reverse=True)
    return "; ".join(f'"{r["title"]}" ({r["views"] // 1000}k views)' for r in rows[:8]) or "none"


def sequel_topic(title, topic):
    """A follow-up to a video that took off: same hook shape, new true subject (or a deeper Part 2)."""
    out = llm_json(f"""A YouTube Short of ours did about three times better than our average.
Title: "{title}"  Topic: "{topic}"
Suggest ONE follow-up topic that keeps what made it work (the same format: contrast, hidden process,
stakes, or debate) on a closely related subject viewers will also wonder about - or a genuine
"Part 2" that answers the obvious next question. Scientifically TRUE, showable with real stock
footage, never a repeat. Return JSON: {{"topic": "...", "why": "..."}}""")
    log(f"writer: sequel to {title!r} -> {out.get('topic')}")
    return out


def _ideas(student=False):
    try:
        from . import ideas
        return ideas.brief(student)
    except Exception as e:
        log(f"ideas skipped: {str(e)[:60]}")
        return ""


def pick_topics(n=3):
    if config()["channel"].get("style") == "student":   # Why It Works has its own planner
        from . import student
        return student.pick_topics(n)
    cfg = config()["channel"]
    trends, learn, done = _context()
    prompt = f"""You plan YouTube Shorts for a channel about: {cfg['niche']}.
Audience: {cfg['audience']}.

Top performing Shorts in this niche for US viewers in the last 30 days (title, views per day):
{chr(10).join(f"- {t['title']} ({t['views_per_day']}/day)" for t in trends) or "- (no trend data)"}

What has worked on THIS channel so far: {learn.get('summary', 'no data yet')}

Topics already made (never repeat these): {done or 'none'}

Topics VIEWERS asked for in the comments (use one when it is true, showable and fits the channel):
{[r['topic'] for r in (read_json(DATA / 'viewer_requests.json', []) or [])][-15:] or 'none yet'}

{playbook.brief()}

{_ideas()}

PROVEN FORMATS (from a study of the biggest explainer Shorts, Nov 2026; a contrast video about two
fish hit 5 million views and 1,800 comments in two days). Use these shapes, never copy a title or idea:
- CONTRAST: "Why X has almost none of Y while Z is full of it" - two familiar things, one surprising
  difference, one clear scientific reason. The strongest format; aim for at least one per batch.
- HIDDEN PROCESS: "How X is really made / what happens to X before it reaches you".
- STAKES + NUMBER: a concrete, true number that sounds impossible (weight, price, speed, age).
- HIDDEN ENGINEERING: the clever design inside an everyday object or place people never notice
  (why a road has a groove, what the yellow box on a guardrail does, why a plane window is round).
  In the Nov 2026 study this was the fastest-growing format in our genre.
- HOW A MACHINE WORKS: what really happens inside something people use every day (a fridge, a lock,
  a microwave, an elevator), shown step by step.
- WHAT IF: a vivid, TRUE hypothetical worked out with real science ("What if humans had a
  hummingbird's heart rate"); the answer must follow from real numbers, never fantasy.
- HOW IT GETS YOU: what really happens, step by step, when something everyday acts on your body
  ("How a horsefly bite works"), told close up. Never gore, never fear for its own sake.
- EVERYDAY DEBATE: food, pets, kitchen and body habits people have opinions on (sushi, eggs, coffee,
  dogs, sleep), so viewers want to comment their own experience.
- BODY MYTH OR FEAR, SETTLED: a fear or myth people really have about their body or a danger
  (the rusty-nail tetanus myth, sucking out snake venom, bats and rabies, "you swallow spiders in your
  sleep"), settled with ONE surprising true number or mechanism. In the Nov 2026 study a channel grew
  to 65K subscribers in 4 weeks this way. Facts ONLY from established medicine (CDC, WHO, NIH level or
  peer-reviewed research); never personal treatment advice beyond "get medical help"; calm, never scary.
- SCIENCE NEWS, EXPLAINED: one real new finding from THIS WEEK'S SCIENCE HEADLINES above, told as
  "Scientists just found..." - what they found, how they know, why it matters to you. Never overstate
  ("a new study suggests"), and the study itself becomes the cited source. In the 15 Nov niche scan a
  channel built on this format had a 1.6M median per Short.
- TOP 3: a numbered list of three TRUE, checkable things around one surprising idea ("3 animals that
  never stop growing"), each with its one real number or reason, the most surprising last. Numbered
  lists drove the fastest-growing new fact channel of 2026 (1.16M subscribers since July).
- VIRAL CLAIM, CHECKED: a claim that spreads online or in everyday talk ("you lose most heat through
  your head", "goldfish have a 3-second memory", "lightning never strikes twice"), checked with the real
  evidence and one surprising true number. Calm and fair, never mocking. In the Nov 2026 study,
  fact-checking channels were among the fastest-growing Shorts channels; accuracy is this channel's edge.
- TRUE SCIENCE STORY: a real, well-documented person or moment behind a discovery, told as a story
  with stakes (the doctor who drank bacteria to prove what causes ulcers; the man whose head was hit by
  a particle-accelerator beam). In the Nov 2026 study, story Shorts about real people reached 850K views
  in a day on a 7-video channel. Only events confirmed by reliable history; no gossip, rumours or
  private lives of living people.
- ANY OTHER SCIENCE (space, physics, chemistry, earth, history of science, technology): welcome, as
  long as it is true, surprising, and can be SHOWN (see below).
Proven outlier titles in this space (patterns only): {_outliers()}

MIX (15 Nov niche scan): among the {n} topics include at least one SCIENCE NEWS, EXPLAINED (from the
headlines above) and at least one TOP 3, plus the channel's proven body / food / hidden-engineering
whys. Put the format name in "pattern".

Suggest {n} NEW topics. Every topic must be scientifically TRUE (settled science, the kind a
peer-reviewed paper or CDC/NASA/NIH page states), explainable in about a minute, and SHOWABLE: the
things named can be filmed (animals, food, nature, ocean, people, machines, roads, vehicles, buildings,
everyday objects, space from NASA footage), drawn as one clear object, or shown on a map. Avoid
topics that need diagrams of invisible things (electrons, sound waves, quantum, signals) as the
main picture. Prefer topics with a good chance of an open-access research paper behind them.
Return JSON: {{"topics": [{{"topic": "...", "why_it_will_work": "...", "pattern": "...",
 "wikipedia": "the exact title of the English Wikipedia article about the topic's core subject (e.g. 'Ear clearing', 'Gecko')"}}]}}"""
    out = llm_json(prompt)
    topics = out.get("topics", [])
    log("writer: topics -> " + " | ".join(t["topic"] for t in topics))
    return topics


_LABEL = None
_ASK = None


_LABEL2 = None


def strip_labels(script):
    """Words that must never be SPOKEN, removed from every scene before the voice is made (20 Nov 2026):
    - a script field leaking into the narration: the published "Dinosaur Blood" Short said "Turn? True."
      because the writer put "turn: true." at the start of a line instead of in the scene's "turn" field;
    - the "Drop your guess below" / "Tell me your guess" tag after the closing question (owner, 19 Nov:
      one closing question, nothing after it)."""
    import re
    global _LABEL, _ASK
    # a field name only counts with its value (turn: true) or at the very start of the line (speaker: ...),
    # so ordinary sentences like "the cell takes a turn: it splits" are left alone
    _LABEL = _LABEL or re.compile(r"\b(turn|predict)\s*[:=]\s*(true|false)\s*[.,;:]\s*|"
                                  r"^\s*(turn|predict)\s*[:=]\s*(true|false)\b\s*|"
                                  r"^\s*(speaker|key_idea|visual_query|narration)\s*[:=]\s*(host|explainer)?\s*[.,;:]?\s*",
                                  re.I)
    # 20 Nov 2026: Hindi scripts said "Turn: Lekin wahi agar..." aloud - a label word with a colon at the
    # START of a sentence, followed by ordinary words. The label goes, the sentence stays.
    global _LABEL2
    _LABEL2 = _LABEL2 or re.compile(r"(^|(?<=[.!?\u0964]))\s*(turn|predict|twist|hook|\u091f\u0930\u094d\u0928)\s*[:\-\u2013]\s+",
                                    re.I)
    _ASK = _ASK or re.compile(r"\s*(drop|tell me|share|leave|comment)\s+(your|a|me your)?\s*(guess|answer|thoughts?)"
                              r"(\s+(below|in the comments|down below))?[.!]*\s*$", re.I)
    for k, sc in enumerate(script.get("scenes", [])):
        t = sc.get("narration", "")
        new = _LABEL.sub("", t)
        new = _LABEL2.sub(lambda m: m.group(1) + " ", new)
        new = _ASK.sub("", new)
        new = re.sub(r"\s{2,}", " ", new).strip()
        if new and new[0].islower():
            new = new[0].upper() + new[1:]
        if new != t:
            if re.search(r"\bturn\s*[:=]\s*true", t, re.I):
                sc["turn"] = True
            log(f"writer: removed words that must not be spoken from scene {k + 1}: {t[:60]!r}")
            sc["narration"] = new
    return script


def tidy_countdown(script):
    """"Pause and guess" is said ONCE, straight before "three, two, one" (the maple-syrup Short said
    it twice: once before the question and again before the count). Any extra "Pause and guess" and
    any extra countdown are removed from the spoken lines, whatever the writer produced."""
    import re
    strip_labels(script)
    pg = re.compile(r"\s*pause and guess[.…!,:]*\s*", re.I)
    count = re.compile(r"three[,.…]*\s*two[,.…]*\s*one[.…!]*", re.I)
    scenes = script.get("scenes", [])
    if script.get("countdown") is False:          # the no-countdown arm: no count, no "pause and guess"
        for k, sc in enumerate(scenes):
            t = re.sub(r"\s{2,}", " ", count.sub("", pg.sub(" ", sc.get("narration", "")))).strip()
            if t != sc.get("narration", ""):
                log(f"writer: removed a countdown from scene {k + 1} (no-countdown video)")
                sc["narration"] = t
        return script
    hits = [(k, m) for k, sc in enumerate(scenes) for m in count.finditer(sc.get("narration", ""))]
    keep_scene = hits[-1][0] if hits else None
    for k, sc in enumerate(scenes):
        text = sc.get("narration", "")
        if k == keep_scene:
            spans = list(count.finditer(text))
            last = spans[-1]
            before, after = text[:last.start()], text[last.end():]
            before = count.sub("", before)            # a second countdown earlier in the scene
            before = pg.sub(" ", before).rstrip()      # every "pause and guess" ...
            text = f"{before} Pause and guess... three, two, one.{after}".strip()   # ... once, here
        elif keep_scene is not None:
            text = count.sub("", pg.sub(" ", text))
        text = re.sub(r"\s{2,}", " ", text).strip()
        if text != sc.get("narration", ""):   # a removed phrase can leave a sentence starting small
            text = re.sub(r"(^|(?<!\.\.)[.?!]\s+)([a-z])", lambda m: m[1] + m[2].upper(), text)
            log(f"writer: tidied the countdown in scene {k + 1}")
        sc["narration"] = text
    return script


def _fix_rule(fix):
    if not fix:
        return ""
    if fix.get("kind") == "countdown":
        # 19 Nov 2026, owner: the "Pause and guess... three, two, one" videos come back without the countdown
        return f"""- THIS IS A FRESH REMAKE of "{fix.get('title', '')}", held back because it used the old
  "Pause and guess... three, two, one" countdown (its facts were fine). Write a NEW script on the same topic:
  a stronger hook (a surprising true statement that makes people need the answer), a different running
  example and a different title. No countdown, no question in the middle, one closing question only.
"""
    if fix.get("kind") == "audio":
        # 16 Nov 2026: the content was right, the old render broke the sound; the remake must not be a copy
        # (a re-upload of the same video reads as reused content)
        return f"""- THIS IS A FRESH REMAKE of a video taken down because its SOUND broke (its facts were fine):
  "{fix.get('title', '')}". Write a NEW script on the same topic: a different hook, a different running
  example and a different title. Do not reuse the old title or its first sentence.
"""
    return f"""- THIS IS A CORRECTED REMAKE. An earlier version of this video was pulled before going public
  because it said: "{fix.get('false_sentence', '')}"
  That is wrong: {fix.get('why', '')}
  What is actually true: {fix.get('correct_version', '')}
  Build the new script around the TRUE version. Never repeat the wrong claim, not even as the hook;
  a hook that exaggerates is what caused this. The truth is surprising enough on its own.
"""


def _content_words(sentence):
    return {w for w in re.findall(r"[\w\u0900-\u097F']+", sentence.lower()) if len(w) > 3 and not w.isdigit()}


# Write for the EAR (16 Nov 2026, user: "make sure the narrator feels natural"). The voice pacing already matches a
# person (measured: ~0.3-0.5 s after a sentence, ~0.1 s at a comma, ~178 words a minute), so what still sounded
# robotic was the WORDING: "Step one: water molecules are polar, sticking strongly to each other while excluding
# nonpolar oil." A person explaining out loud never reads headings, and mixes short and long sentences.
SPOKEN = """- WRITE FOR THE EAR - it must sound like one person talking to a friend, not a textbook read aloud:
  * Never say list headings or labels out loud: no "Step one", "Step two", "First,", "Secondly", "Finally,",
    "Fact:", "In conclusion". Move on with how people talk: "So...", "Now...", "And here's the trick...",
    "But wait...", "That's it."
  * Contractions always (it's, that's, doesn't, you're, here's). Everyday words first; a science word only
    when it's needed, and then say what it means in the same breath ("polar - one end slightly negative").
  * Mix sentence lengths: some just 3-6 words ("Water hates oil." "That's the trick."), none over 18 words.
  * Talk to the viewer and react: "you", "your pan", "look at this", "wait, really?". One small
    reaction or aside per video, never forced.
  * No stacked clauses ("..., sticking ... while excluding ..."): split it into two short sentences."""

_HEADINGS = re.compile(r"(?:^|[.?!]\s+)(step (?:one|two|three|four|five|\d)|first(?:ly)?|second(?:ly)?|third(?:ly)?|"
                       r"finally|lastly|in conclusion|fact)\s*[:,]", re.I)


def spoken_issues(scenes):
    """Lines that will sound read-aloud rather than spoken (English channels)."""
    issues = []
    text = " ".join(x.get("narration", "") for x in scenes)
    m = _HEADINGS.findall(text)
    if m:
        issues.append(f"says list labels out loud ({', '.join(sorted(set(w.lower() for w in m)))}): "
                      "remove them and move on the way a person talks ('So...', 'Now...', 'And here's the trick...')")
    sents = [x for x in re.split(r"(?<=[.?!])\s+", text) if x.strip()]
    long = [x for x in sents if len(x.split()) > 18]
    if long:
        issues.append(f"{len(long)} sentence(s) over 18 words (e.g. \"{long[0][:70]}...\"): split into short spoken sentences")
    if len(sents) >= 5 and not any(len(x.split()) <= 6 for x in sents):
        issues.append("every sentence is medium-long: add one or two very short ones (3-6 words) so it sounds spoken")
    return issues


def hindi_script_issues(scenes):
    """22 Nov 2026, owner: the Hindi channel was 'adding English sentences, then Hindi, then English again'.
    Scripts came back as Hindi typed in English letters ('Barish ki pehli boond...') or as whole English sentences;
    the Hindi voice reads Latin letters with an English accent. Hindi = Devanagari grammar; English only as single
    words (at most 3 in a row), never a phrase or a sentence."""
    import re as _re
    out = []
    for k, sc in enumerate(scenes):
        text = sc.get("narration", "")
        for sent in [x for x in _re.split(r"(?<=[\u0964.?!])\s+", text) if x.strip()]:
            toks = _re.findall(r"[A-Za-z][A-Za-z'\-]*|[\u0900-\u097f]+|\d[\d,.%]*", sent)
            if not toks:
                continue
            dev = sum(1 for t in toks if _re.match(r"[\u0900-\u097f]", t))
            run, longest = 0, 0
            for t in toks:
                run = run + 1 if _re.match(r"[A-Za-z]", t) else 0
                longest = max(longest, run)
            if dev < len(toks) * 0.5:
                out.append(f"scene {k + 1}: write this sentence in Devanagari Hindi (English only as single words): \"{sent[:80]}\"")
            elif longest > 3:
                out.append(f"scene {k + 1}: {longest} English words in a row; keep English to single words: \"{sent[:80]}\"")
    return out


def lint(s, words):
    """Problems a reader would notice that the fact-checker does not look for."""
    issues = []
    scenes = s.get("scenes") or []
    text = " ".join(x.get("narration", "") for x in scenes)
    sents = [x for x in re.split(r"(?<=[.?!])\s+", text) if len(_content_words(x)) >= 3]
    for i, a in enumerate(sents):
        for b in sents[i + 1:]:
            A, B = _content_words(a), _content_words(b)
            if len(A & B) / max(1, min(len(A), len(B))) >= 0.7:
                issues.append(f"says the same thing twice: \"{a}\" / \"{b}\"")
    try:   # no two videos should open the same way (YouTube's inauthentic-content rule)
        from .variety import hook_issue
        english = (config()["channel"].get("language") or "en")[:2] == "en"
        hi = hook_issue(scenes[0].get("narration", "")) if scenes and english else ""
        if hi:
            issues.append(hi)
        if scenes and english and not s.get("weekly"):
            from .variety import hook_weak
            hw = hook_weak(scenes[0].get("narration", ""))
            if hw:
                issues.append(hw)
        if scenes and english and not s.get("weekly"):
            issues += spoken_issues(scenes)
    except Exception:
        pass
    if (config()["channel"].get("language") or "en")[:2] == "hi":
        issues += hindi_script_issues(scenes)
    ex = _content_words(s.get("running_example", ""))
    if not ex:
        issues.append("no running_example: pick one concrete example and carry it through every scene")
    elif scenes:
        carried = sum(1 for x in scenes[1:-1] if ex & _content_words(x.get("narration", "")))
        if carried < max(2, (len(scenes) - 2) // 2):
            issues.append(f"the running example ({s.get('running_example')}) appears in only {carried} middle scenes: "
                          "build every step on that same example so the video is one connected lesson")
    missing = [i + 1 for i, x in enumerate(scenes) if not x.get("key_idea")]
    if missing:
        issues.append(f"scenes {missing} have no key_idea (2-5 words, one *key* word)")
    n = len(text.split())
    if n > words * 1.2:
        issues.append(f"{n} words, aim for about {words}: cut the weakest lines")
    pre = [x.get("narration", "") for x in scenes]
    k = next((i for i, x in enumerate(scenes) if x.get("predict") or x.get("turn") or "three, two, one" in x.get("narration", "").lower()), None)
    if k:
        after = " ".join(pre[k + 1:k + 2])
        leak = llm_json(f"""A science Short builds to a reveal. Lines BEFORE the "pause and guess" countdown:
{pre[:k + 1]}
The reveal line AFTER the countdown: "{after}"
Does any line before the countdown already give the same explanation as the reveal, in any words
(so a viewer who heard it learns nothing new after the countdown)? Naming the mechanism counts as giving
it away; a hint that leaves the viewer still guessing does not. Return JSON: {{"leaks": true or false, "line": "the leaking line or empty"}}""")
        if leak.get("leaks"):
            issues.append(f"gives the answer away before the countdown: \"{leak.get('line', '')}\" - keep it as a clue only")
    return issues[:5]


def _language_rule():
    """How the script is written: American English by default; the Hindi channel speaks natural
    everyday Hinglish the way the fastest-growing Hindi science channels do (15 Nov niche scan; Hinglish 17 Nov)."""
    lang = (config()["channel"].get("language") or "en-US")[:2]
    if lang == "hi":
        return ("LANGUAGE: write the NARRATION in DEVANAGARI Hindi (never Hindi typed in English letters, never a whole English "
                "phrase or sentence; English only as single everyday words, at most 3 in a row). Write it in HINGLISH, the "
                "Hindi-English mix people in India really speak (17 Nov 2026, owner: not pure Hindi). Hindi grammar "
                "and connecting words in Devanagari, but everyday and science words in English letters the way people "
                "say them: fingers, skin, body, blood vessels, decision, simple, easy, next time, actually, train, "
                "oxygen, battery, engine. Never a formal or bookish Hindi word where people would say the English one "
                "(say 'blood vessels', not 'रक्त नलिकाएं'; 'decision', not 'निर्णय'). Example: 'मतलब ये तुम्हारी body का "
                "decision है। छोटी blood vessels सिकुड़ती हैं, और skin में grooves बन जाते हैं।' "
                "TELL IT AS A STORY TO A FRIEND (20 Nov 2026, from the Hindi hits: 3D Wala Guru 897K, DevMonk 531K): talk "
                "to the viewer as 'तुम' (never 'आप'), and OPEN WITH A REAL MOMENT FROM INDIAN LIFE OR A REAL EVENT the "
                "viewer knows or can picture, then explain the science or system behind it: 'कोहरे में तुम आगे वाली गाड़ी "
                "की लाल बत्ती देखकर चलते हो…', 'मनाली में ₹180 की Maggi का payment किया…', 'Bulgaria के highway पर 86 "
                "गाड़ियाँ एक के पीछे एक टकरा गईं…'. Indian places, rupees, trains, monsoon, cricket, festivals, chai and "
                "street food where they truly fit; never a made-up event, and a real event must be true and checkable. "
                "Practical where it fits ('तो अगली बार कोहरे में ये करना…'). Numbers as digits, "
                "short sentences ending in '।' or '?'. Titles: Hinglish with the key English word, include one real "
                "number when possible, end with one emoji (😱 🤯 🤔). The closing question starts with 'कभी सोचा है' "
                "(the channel's signature) instead of 'Ever thought why'. Hashtags: #shorts #hindi plus 1-2 topic tags.")
    return "American English spelling."


def countdown_arm(topic):
    """THE COUNTDOWN EXPERIMENT (approved 13 Nov 2026). None of the fastest-growing channels in our
    genre uses a countdown, so half the Shorts keep "Pause and guess... three, two, one" and half ask
    the same question plainly with no count (a "turn"). The topic decides the arm, so a remake keeps
    its arm. Once analyst.experiment() names a winner (data/experiments.json), every video uses it."""
    import hashlib
    if config()["channel"].get("countdown") is False:   # a channel that never uses the 3-2-1
        return False
    win = ((read_json(DATA / "experiments.json", {}) or {}).get("countdown") or {}).get("winner")
    if win in ("countdown", "turn"):
        return win == "countdown"
    return int(hashlib.md5(topic.lower().strip().encode()).hexdigest(), 16) % 2 == 0


def length_arm(topic):
    """THE LENGTH EXPERIMENT (14 Nov 2026): the 2026 studies disagree on the best Shorts length (11-20 s,
    16-30 s, 50-60 s), so the channel tests its own: half the Shorts aim for about 28 s ("short"), half
    for the usual target ("standard"). A different hash from the countdown test, so the two do not
    line up. Once analyst.length_experiment() names a winner, every video uses it."""
    import hashlib
    win = ((read_json(DATA / "experiments.json", {}) or {}).get("length") or {}).get("winner")
    if win in ("short", "standard", "long"):
        return win
    # 15 Nov niche scan: several of the fastest-growing new channels run 110-170 s Shorts, so a third arm
    return ("short", "standard", "long")[int(hashlib.sha1(topic.lower().strip().encode()).hexdigest(), 16) % 3]


ARM = {
    True: {
        "giveaway": """- NEVER GIVE THE ANSWER AWAY BEFORE THE COUNTDOWN. The hook only asks or surprises; the middle gives
  clues; the actual answer is said for the first time right after "three, two, one".""",
        "middle": """- PAUSE AND PREDICT: around the middle, include ONE scene that sets up a prediction about what
  happens next and ends with exactly: "Pause and guess... three, two, one." Say "Pause and
  guess" only ONCE in the whole video, right before the count - never before the question as well. Mark that scene with
  "predict": true. The very next scene reveals the answer with a satisfying "here's why".
  (This is a different question from the closing enquiry.)""",
        "host": "runs the PAUSE AND PREDICT with the 3-2-1",
        "arc": """(3) PAUSE AND PREDICT with the
  3-2-1 countdown, first nudging which DIRECTION to think ("think about what the cold does to...");""",
    },
    False: {
        "giveaway": """- NEVER GIVE THE ANSWER AWAY BEFORE THE TURN. The hook only asks or surprises; the middle gives
  clues; the actual answer is said for the first time right after the turn question.""",
        "middle": """- THE TURN: around the middle, ONE scene where the narrator STATES the twist the video has been
  building to, as a statement, not a question to the viewer (e.g. "But the shell is not just armour. It is
  breathing."). The ONLY question to the viewer in the whole video is the closing one (owner, 19 Nov 2026).
  NO countdown: never say "pause and guess", "guess", "three, two, one" or ask the viewer to stop the video.
  Mark that scene with "turn": true. The very next scene gives the satisfying "here's why".""",
        "host": "states the twist in the middle",
        "arc": """(3) THE TURN: the twist that
  everything so far has built to, stated plainly, no question and no countdown;""",
    },
}


def write_script(topic, recap=None, fix=None):
    if config()["channel"].get("style") == "student":
        from . import student
        return student.write_script(topic, recap, fix)
    c = config()
    cd = countdown_arm(topic)
    arm = ARM[cd]
    ch, fmt = c["channel"], c["format"]
    learn = read_json(DATA / "learnings.json", {}) or {}
    secs = playbook.target_seconds(fmt["target_seconds"])
    la = length_arm(topic)
    if la == "short":
        secs = min(secs, 28)
    elif la == "long":
        secs = 130      # 110-170 s is where several fast-growing 2026 channels sit; still one idea
    words = int(secs * 2.55)         # ~2.55 words a second since 15 Nov (faster pace, short pauses)
    prompt = f"""Write a YouTube Short script for US viewers.
Channel: {ch['niche']}. Tone: {ch['voice_tone']}. {_language_rule()}
Topic: {topic}
What has worked on this channel: {learn.get('summary', 'no data yet')}
Where viewers LEFT our past videos (second-by-second retention, follow these): {(read_json(DATA / 'retention_lessons.json', {}) or {}).get('lessons') or 'no data yet'}
Mistakes this channel's checkers already caught (never repeat these): {[l['text'] for l in (read_json(DATA / 'lessons.json', []) or [])][-15:] or 'none yet'}
Daily growth check (this channel's own numbers, MUST follow): {(read_json(DATA / 'growth.json', {}) or {}).get('rules') or 'no data yet'}
{playbook.brief()}

Rules:
- About {words} words of narration in total ({secs} seconds when spoken). Short is strong:
  the biggest science Shorts run about 40 seconds, and a Short people finish gets shown to more people.
- The first line is the hook and must land in under 2 seconds: a surprising TRUE statement, never a
  question that repeats the title and never a scene set-up ("Your car swerves...", "Drop an apple...",
  "Ever noticed..."). Our numbers (18 Nov 2026): set-ups kept 16-25% and got about 100-300 views; stated
  surprises kept 50-65% and got 1,000-1,500. No "Did you know", no "In this video", no greeting.
  Our own numbers (16 Nov 2026): openings that state a TRUE surprise about the viewer or the object in
  under 12 words kept the most viewers ("Fresh pineapple is literally eating you back." 58% stayed; "Your
  fingers prune in water, but it is not because you are absorbing it like a sponge." 65%). Openings that
  repeat what people already know lost them ("Honey is famous for ... never truly spoils" 37%). Lead with
  the part that sounds wrong but is true; the famous fact, if needed, comes second.
- Open a curiosity loop early and close it near the end, so people watch to the end.
{{giveaway_rule}}
- Never say the same thing twice, even in different words.
- Any contrast between two things ("X sticks while Y slides off") must be TRUE for BOTH sides. If one
  side is a myth, pick a different contrast or drop it.
- One idea per sentence. Short words. Cut every word that does not earn its place.
{SPOKEN}
- 100% factually correct. If a number is uncertain, round it and say "about". Never state a myth,
  an exaggeration or a disputed claim as fact.
- Numbers must be easy to SAY: never write long decimals or strings of digits (no "99.9999999%").
  Use plain comparisons instead ("almost entirely empty", "a marble in a stadium", "about 100 elephants").
- END WITH AN ENQUIRY QUESTION (the last scene), in the style of a hands-on science centre:
  a small thinking mission the viewer can reason out using ONLY what the video just showed them,
  plus everyday experience. It should make them tinker in their head (or at home, safely), predict,
  or apply the idea to something new. Warm and curious, never a quiz or a test, no trick questions,
  no prior knowledge needed. The channel is called "Ever Thought Why?", so this closing question
  ALWAYS starts with "Ever thought why" or "Ever thought how" (the channel's signature). Example:
  "Ever thought why a cloud that heavy doesn't just fall out of the sky?" End on the question itself:
  never add "Drop your guess below", "comment", "tell me" or anything after it (owner, 19 Nov 2026: it
  was not working).
  The question must have ONE clear, correct answer that a curious 12-year-old can work out from what
  the video showed plus everyday experience. Never ask something whose answer needs advanced theory
  (no quantum mechanics, no equations) that the video did not explain.
{{middle_rule}}
{{recap_rule}}
- RETENTION: every 2-3 sentences, a small turn that keeps people watching ("But here's the weird
  part...", "And that's not even the strangest bit."). Never pad; each turn must lead to a new fact.
- COMMENTS: one moment that invites people to share their own experience (a habit, a food, a pet),
  without asking for comments directly until the closing question.
- ONE NARRATOR, one voice, talking straight to the viewer like a friend who can't wait to tell them
  this (16 Nov 2026, owner: two voices felt like an overheard conversation). The same person opens
  with the hook, wonders aloud ("Wait, really?" then answers it), {{host_rule}}, explains, and asks the
  closing "Ever thought why" question. Still mark scenes "speaker": "host" for the hook, the asides
  and the closing question and "explainer" for the rest (it sets the delivery, not a second voice).
  Never introduce yourself or use names.
- LOOP: Shorts replay automatically, and a replay counts. Make the very last words of the closing
  question lead naturally back into the first line, so the video feels like one circle (e.g. the
  question ends on the same object the hook opens with). End right after the question - no outro.
- NO "subscribe", "like", "share" or "follow" anywhere in the narration. The content earns it.
- SOUND LIKE A CURIOUS HUMAN, not a fact list: talk to one person ("you"), use contractions, let real
  wonder show ("Here's what got me...", "Wait, it gets stranger."), react to the surprising bit,
  vary sentence length. Never robotic lists, never "Fact one, fact two".
- ONE CONNECTED LESSON, NOT A LIST OF FACTS (the best explainers we studied all do this):
  * Pick ONE running example - a concrete case with real, checkable numbers or a specific object
    (e.g. "theory says 36 g, the lab gives 30 g", "a 2 kg block of ice", "one drop of dish soap in a
    greasy pan") - and carry it through EVERY scene. Each scene uses or extends that same example.
  * Each scene answers the question the previous scene left open, and ends by opening the next one
    ("So where did the missing 6 g go?"). A viewer should feel someone is asking them and walking them
    through it, one step at a time.
  * The same objects keep coming back on screen: say exactly what is seen so the pictures connect
    (the same beaker, the same pan, the same molecule), never an unrelated new picture each line.
  * For each scene give "key_idea": the main point in 2-5 words with the ONE key word in *asterisks*
    (e.g. "Compare with the *maximum*"). It is shown in a box under the picture.
- THE ENQUIRY ARC, always in this order: (1) hook; (2) explain; {{arc_rule}}
  (4) reveal the answer with the why; (5) close with the "Ever thought why/how" tinkering question
  that applies the idea to something new.
- Split into 8 to 11 scenes. For each scene give a stock-footage search query of 1-3 plain, concrete
  nouns that stock sites tag clips with, describing exactly what should be ON SCREEN while that line
  is spoken (for example "eye closeup", "tear drop", "elephant herd", "cumulus cloud"), plus 2
  alternative queries that would also show it. Avoid adjectives ("fluffy", "amazing") and abstract
  words ("secret", "hidden", "constantly") that stock sites can't film.
- MAPS: if a line is about WHERE something is on Earth, add "map": ["Country or continent name as
  written on a world map", ...] to that scene (e.g. "map": ["Japan"]); it is drawn from real map
  data. Only countries and continents, at most 2 map scenes, and only where the place truly matters.

Return JSON exactly in this shape:
{{
 "hook_options": ["...", "...", "..."],
 "running_example": "the one concrete example every scene builds on",
 "frame_title": "2-4 words naming the topic, shown at the top of the frame (e.g. 'Maple Sap')",
 "scenes": [{{"speaker": "host or explainer", "narration": "...", "key_idea": "2-5 words, one *key* word", "visual_query": "...", "alt_queries": ["...", "..."]}}],
 "title_options": ["4 to 8 words, max 60 characters, Title Case, NO hashtags, ending with exactly ONE face emoji that shows the feeling (one of: 🤔 😮 😨 😱 🤯 😳), like the biggest channel in the genre: one concrete object, place or moment and a curiosity gap that is TRUE (e.g. 'Why Plane Windows Are Never Square 🤔', 'How Horseflies Bite You 😨'); never the answer", "...", "..."],
 "description": "2-3 lines for US viewers that tease the answer without giving it, then 3 relevant hashtags including #shorts",
 "tags": ["...", "..."],
 "thumbnail": {{
   "layout": "split if the fact is a comparison (X = Y, X vs Y, before/after), otherwise single",
   "top_scene": 0, "bottom_scene": 3,
   "top_text": "split only: 1-3 words, e.g. 1 CLOUD",
   "bottom_text": "split only: 1-3 words, e.g. 100 ELEPHANTS",
   "connector": "split only: = or VS or ->",
   "scene": 0,
   "text": "single only: max 4 punchy words, a curiosity gap, never the full answer",
   "highlight": "the one word or number to colour yellow"
 }},
 "thumbnail_text": "max 4 words",
 "series": "exactly one of: Food Whys, Ocean Whys, Animal Whys, Body Whys, Everyday Whys, How Things Work",
 "question": "the enquiry question exactly as spoken in the last scene",
 "answer_comment": "the answer, posted as the channel's first comment once the video is public: start with 'The answer:', explain it in 2-4 friendly sentences a 12-year-old can follow, connect it back to the video, end by inviting a follow-up question. No links.",
 "fact_check": ["each factual claim made, including the answer, so a human can verify it"]
}}
The first scene's narration must be hook_options[0]."""
    for k, v in (("{giveaway_rule}", arm["giveaway"]), ("{middle_rule}", arm["middle"]),
                 ("{host_rule}", arm["host"]), ("{arc_rule}", arm["arc"]),
                 ("{recap_rule}", _recap_rule(recap) + _fix_rule(fix))):
        prompt = prompt.replace(k, v)
    s = llm_json(prompt)
    issues = lint(s, words)
    if issues:
        log(f"writer: script lint - {' | '.join(issues)}; rewriting once")
        again = llm_json(f"""Rewrite this YouTube Short script to fix ONLY these problems, keeping every true fact,
the speakers, the scene count and the JSON shape exactly:
{issues}
Script: {s}
Return the whole script JSON.""")
        if again.get("scenes") and len(lint(again, words)) < len(issues):
            s = again
    s["topic"] = topic
    s["countdown"] = cd
    s["length_arm"] = la
    if recap:
        s["recap_source"] = recap.get("video_id")
    log(f"writer: script ready, {sum(len(x['narration'].split()) for x in s['scenes'])} words, title {s['title_options'][0]!r}")
    return verify(s)


def _recap_rule(recap):
    if not recap:
        return ""
    names = recap.get("winners") or []
    shout = (f"then give a warm shout-out by name to {' and '.join(names)} who got it right"
             if names else "then say nobody cracked it yet, so today's is their chance")
    return f"""- YESTERDAY'S ANSWER: just before the closing question, add ONE short scene (max 25 words)
  that answers yesterday's question: "{recap['question']}". The correct answer is: "{recap['answer']}".
  Say the answer in one plain sentence, {shout}. Mark that scene with "recap": true.
  Never put this at the start: the first 2 seconds are always today's hook."""


def judge_guesses(question, answer, comments):
    """Which commenters got yesterday's enquiry right? Only first names/handles that are
    appropriate to say out loud on a family-friendly channel."""
    if not comments:
        return []
    out = llm_json(f"""A science Short asked viewers: "{question}"
The correct answer: "{answer}"
Here are viewer comments (author, text). Mark a comment correct only if it contains the key idea of
the answer, even in simple words. Then return up to 2 author names to thank on screen, best answers
first. Skip any name that is offensive, sexual, political, a brand promotion, contains a URL, or
looks like spam. Skip anyone whose comment is rude.
Comments: {comments}
Return JSON: {{"winners": ["name", "..."], "correct_count": 0}}""")
    return [w.lstrip("@").strip()[:30] for w in out.get("winners", []) if w and w.strip()][:2]


FLOW = ("- ONE CONNECTED PROGRAMME, NOT A LIST OF FACTS: each chapter carries one concrete running example "
        "with real numbers through all its scenes; each scene answers the question the previous one left "
        "open and opens the next; the same objects keep coming back on screen; every scene has a key_idea "
        "(2-5 words, the ONE key word in *asterisks*).\n")


def _weekly_research(week, per_topic=3):
    """RESEARCH BEFORE WRITING (user, 15 Nov: "make it big, research the topics properly"). For each of
    the week's topics: the Wikipedia overview, recorded figures from Wikidata, and the top open-access
    papers (non-retracted, with abstracts). The episode is written FROM these notes."""
    from . import demand, sources
    notes = []
    named = {}
    try:   # one small call: the model names the right article; the code checks it exists
        out = llm_json("For each science topic, give the exact title of the English Wikipedia article about its "
                       "core subject (e.g. 'Why garlic doesn't make you cry' -> 'Garlic', 'Why ice floats' -> 'Ice').\n"
                       + "\n".join(f"{k}: {w.get('topic') or w.get('title')}" for k, w in enumerate(week[:5]))
                       + '\nReturn JSON: {"articles": ["title for 0", "title for 1", ...]}')
        for k, t in enumerate(out.get("articles") or []):
            ok = demand._canonical(str(t)) if t else None
            if ok:
                named[k] = ok
    except Exception as e:
        log(f"weekly research: no article names ({str(e)[:50]})")
    for k, w in enumerate(week[:5]):
        topic = w.get("topic") or w.get("title", "")
        block = [f"TOPIC: {w.get('title')} (from the Short: {topic})"]
        try:
            art = named.get(k) or demand.article_for(topic)
            if art:
                block.append(f"  Wikipedia '{art}': {demand.lead(art, 1200)}")
                figs = demand.facts(art)
                if figs:
                    block.append("  Recorded figures (Wikidata): " + "; ".join(figs))
        except Exception as e:
            log(f"weekly research: no reference for {topic[:40]} ({str(e)[:50]})")
        try:
            q = " ".join(x for x in re.findall(r"[A-Za-z]{4,}", topic) if x.lower() not in
                         {"why", "does", "what", "when", "their", "they", "your", "with", "from", "that", "this"})[:120]
            if art:
                q = f"{art} {q}"[:150]
            cands = sources._search(q, n=10)
            if cands:
                # relevance check: raw search matched words, not meaning (15 Nov dry run: "Fertility
                # Cleansing" under garlic, a novel under the funny bone). Keep only papers that are
                # directly about this topic's science.
                pick = llm_json(f"Topic: {topic}\nWhich of these papers are DIRECTLY about the science of this "
                                "topic (its mechanism, chemistry, biology or physics)? Reject anything off-topic, "
                                "medical treatments unrelated to the question, fiction, or opinion pieces.\n"
                                + "\n".join(f"{k}: {p['title'][:150]} | {p['abstract'][:300]}" for k, p in enumerate(cands))
                                + '\nReturn JSON: {"keep": [indexes, best first]}')
                keep = [int(k) for k in (pick.get("keep") or []) if str(k).isdigit() and int(k) < len(cands)]
                for k in keep[:per_topic]:
                    p = cands[k]
                    block.append(f"  Paper: {sources.cite(p)} - \"{p['title'][:140]}\" - abstract: {p['abstract'][:600]}")
        except Exception as e:
            log(f"weekly research: no papers for {topic[:40]} ({str(e)[:50]})")
        notes.append("\n".join(block))
    log(f"weekly research: notes on {len(notes)} topics, {sum(n.count('Paper:') for n in notes)} open-access papers")
    return "\n\n".join(notes)


def write_weekly(week):
    """Weekly long-form episode (~10 minutes, widescreen): researched first, then written as one
    connected programme with a chapter per topic."""
    ch = config()["channel"]
    items = chr(10).join(f"- {w['title']} | question: {w.get('question','')} | answer: {w.get('answer_comment','')}"
                      for w in week)
    from . import library
    known = library.find(" ".join(w["title"] for w in week), n=10)
    verified = chr(10).join(f"- {e['title']}: claims {e.get('claims', [])[:5]}; sources {[s['cite'] for s in e.get('sources', [])]}"
                            for e in known) or "- (none yet)"
    research = _weekly_research(week)
    target = int(10 * 60 * 2.55)       # ten minutes at the narrator's pace (~2.55 words a second)
    closing = ('a "Try this:" question for the comments' if ch.get('style') == 'student'
               else 'a fresh "Ever thought why...?" question for the comments')
    prompt = f"""Write a weekly long-form YouTube episode for the channel "{ch.get('name', 'Ever Thought Why?')}" ({ch['niche']}).
Audience: {ch['audience']}. Tone: {ch['voice_tone']}. American English.
This week's Shorts - the episode goes much DEEPER on them:
{items}

RESEARCH NOTES (gathered for this episode: Wikipedia overviews, recorded figures, open-access papers with
their abstracts). Build every chapter FROM these notes. State only what they or settled textbook science
support. When a chapter relies on one of the papers, say so in the narration as "a study by <author>
in <year>" - only papers listed here, never invented ones:
{research}

ALREADY VERIFIED by this channel: {verified}

Rules:
- About {target} words of narration in total (about 10 minutes) - never under {target - 200}.
- A 10-second cold open with the most surprising idea of the week, then one line promising what they
  will understand by the end, and ONE thread that ties the chapters together (e.g. "hidden forces
  inside the kitchen") so it feels like one programme, not separate clips.
- 4 or 5 chapters, one per topic, each 250-350 words, in this order inside the chapter:
  the mystery -> the question -> a "pause and predict" moment ending exactly "Pause and guess... three,
  two, one." (mark that scene "predict": true) -> the reveal -> WHY it works, step by step -> HOW
  scientists found out (the study from the notes) -> where you meet it in everyday life -> a one-line
  bridge into the next chapter.
""" + FLOW + f"""- 100% accurate, plain spoken numbers, honest simplification only; explain any technical word.
- End with {closing} and a one-line tease of next week.
- Scenes of 2-4 sentences, each with a concrete 1-3 word stock-footage query and 2 alternatives.

Return JSON:
{{"topic": "weekly episode", "title_options": ["max 70 characters, Title Case, no emojis, concrete and true", "...", "..."],
 "hook_options": ["the cold open line"],
 "running_example": "the thread that ties the episode together",
 "frame_title": "2-4 words for the top of the frame",
 "scenes": [{{"narration": "...", "key_idea": "2-5 words, one *key* word", "visual_query": "...", "alt_queries": ["...", "..."], "chapter": "chapter title or empty"}}],
 "description": "3-4 lines, then a blank line (chapter timestamps are added automatically), then hashtags",
 "tags": ["..."],
 "thumbnail": {{"layout": "single", "text": "max 4 words", "highlight": "one word"}},
 "question": "the closing question for the comments",
 "answer_comment": "The answer: 2-4 friendly sentences",
 "fact_check": ["every factual claim"]}}"""
    s = llm_json(prompt)
    n = sum(len(x.get("narration", "").split()) for x in s.get("scenes", []))
    if n < target - 250 and s.get("scenes"):
        log(f"writer: weekly episode only {n} words, expanding to ~{target}")
        more = llm_json(f"""This weekly episode script is {n} words; it must be about {target} words (10 minutes).
Expand it using ONLY the research notes below: deepen the "why it works" and "how scientists found out"
parts of each chapter and add one more everyday example per chapter. Keep every true fact, the
chapters, the JSON shape and the closing question.
Research notes:
{research}
Script: {s}
Return the whole script JSON.""")
        if sum(len(x.get("narration", "").split()) for x in more.get("scenes", [])) > n:
            s = more
    s["topic"] = "weekly: " + ", ".join(w["title"] for w in week)[:120]
    log(f"writer: weekly episode, {sum(len(x['narration'].split()) for x in s['scenes'])} words")
    return verify(s)


_WIKI_HINT = {}   # topic -> the Wikipedia article the planner named (set by studio.daily)


def _reference(script):
    """The opening of the Wikipedia article on the video's subject, as a reference the checker can
    compare claims against (it may be incomplete; it is evidence, not the judge)."""
    try:
        from . import demand
        hint = script.get("wikipedia") or _WIKI_HINT.get(script.get("topic", ""))
        title = (demand._canonical(hint) if hint else None) or             demand.article_for(script.get("topic") or (script.get("title_options") or [""])[0])
        text = demand.lead(title) if title else ""
        try:
            nums = demand.facts(title) if title else []
        except Exception:
            nums = []
        if text:
            data = (f"\nRECORDED FIGURES for \"{title}\" from Wikidata (check every number in the script against these "
                    f"where they apply; mind the units; a value may belong to a newborn, a record or one specimen, so a "
                    f"mismatch means look closer, not automatically wrong):\n" + "\n".join(f"- {n}" for n in nums) + "\n") if nums else ""
            return (f"\nREFERENCE - the opening of the Wikipedia article \"{title}\" (may be incomplete or about a "
                    f"related subject; use it as evidence where it applies, flag any claim it contradicts):\n{text}\n{data}")
    except Exception as e:
        log(f"checker: no reference ({str(e)[:60]})")
    return ""


def verify(script, rounds=2):
    """Fact-checker agent: a second, sceptical pass over every claim and the answer.
    If anything is wrong or doubtful it sends exact fixes back and the script is corrected."""
    last_bad = []
    ref = _reference(script)
    for r in range(rounds + 1):  # check, fix, ... and always re-check the final fix
        text = " ".join(sc["narration"] for sc in script["scenes"])
        check = llm_json(f"""You are a strict science fact-checker for a YouTube channel. Be sceptical.
Check every factual claim in this narration, the enquiry question, and the posted answer.
Flag anything false, exaggerated, outdated, a common myth, or stated with more certainty than the
evidence allows. Honest simplification for a general audience is FINE ("almost entirely empty",
rounded numbers with "about"): only flag it if a viewer would come away believing something wrong.
Check that every number is attached to the RIGHT thing (e.g. water is densest at 4 C, but it
freezes at 0 C - "right before freezing, at 4 degrees" is WRONG even though both facts exist).
Check the TITLE and the first line (the hook) hardest: a hook or title that overstates ("makes it
worse" when it only fails to help, "always", "never", "100%") is WRONG, even if the rest is right.
Every fix must keep plain, spoken English: no long digit strings, no jargon. Also flag if the question does not have one clear correct answer, or if the answer
cannot be reasoned out from what the video showed.

Title: {(script.get('title_options') or [''])[0]}
Narration: {text}
Question: {script.get('question', '')}
Answer comment: {script.get('answer_comment', '')}
{ref}
Return JSON: {{"verdict": "pass" or "fix",
 "claims": [{{"claim": "...", "status": "correct|wrong|doubtful", "note": "why, with the correct figure"}}],
 "fixes": ["exact change to make, quoting the sentence"]}}""")
        script["fact_check_result"] = check
        bad = [c for c in (check.get("claims") or []) if isinstance(c, dict) and c.get("status") != "correct"]
        if not bad:  # every claim correct: remaining "fixes" are only style, not facts
            log(f"checker: passed ({len(check.get('claims', []))} claims verified)")
            return script
        last_bad = bad
        if r == rounds:
            break
        log(f"checker: {len(bad)} problem(s) found, rewriting (round {r + 1})")
        fixed = llm_json(f"""Apply these fact-check corrections to the YouTube Short script below. Change only what
is needed to make it correct; keep the hook strong, the length, scenes, structure and JSON shape the same.
Corrections: {check.get('fixes', [])}
Problems: {bad}
Script JSON: {script}
Return the corrected script as JSON in exactly the same shape.""")
        fixed["topic"] = script["topic"]
        script = fixed
    # last resort before giving up the topic: CUT whatever cannot be confirmed (a shorter true video
    # beats no video), then one final check
    bad = last_bad
    if bad:
        log("checker: removing the claims that could not be confirmed")
        cut = llm_json(f"""These claims in a YouTube Short script could not be confirmed: {bad}
Rewrite the script so it no longer makes them: replace each with something that is definitely true
and well established, or drop that sentence. If the title or hook relied on one, write a new true
hook and title. Keep the enquiry arc (hook, explain, pause-and-predict with 3-2-1, answer,
Ever-thought-why question), the JSON shape and roughly the length.
Script JSON: {script}
Return the corrected script as JSON in exactly the same shape.""")
        cut["topic"] = script["topic"]
        final = llm_json(f"""Strict science fact-check. Title: {(cut.get('title_options') or [''])[0]}
Narration: {" ".join(sc["narration"] for sc in cut.get("scenes", []))}
Question: {cut.get('question', '')}  Answer: {cut.get('answer_comment', '')}
Return JSON: {{"claims": [{{"claim": "...", "status": "correct|wrong|doubtful"}}]}}""")
        claims = [c for c in (final.get("claims") or []) if isinstance(c, dict)]
        if cut.get("scenes") and claims and all(c.get("status") == "correct" for c in claims):
            cut["fact_check_result"] = {"verdict": "pass", "claims": claims, "cut": True}
            log(f"checker: passed after cutting ({len(claims)} claims verified)")
            return cut
    for c in bad:
        add_lesson("unconfirmed", f"{c.get('claim', '')} -> {c.get('note', 'could not be confirmed')}")
    script.setdefault("fact_check_result", {})["unresolved"] = True
    log("checker: could not fully resolve; this topic is skipped")
    return script


def draft_replies(comments):
    """Agent 5 helper: classify comments and draft replies in the channel's voice."""
    ch = config()["channel"]
    prompt = f"""You manage comments for a YouTube channel about {ch['niche']}. Tone: {ch['voice_tone']}.
For each comment decide: "reply" (genuine question or kind comment), "skip" (low value), or "spam".
Replies: max 2 sentences, warm, specific to what they said, factually correct, no links, no emojis spam,
never argue, never promise anything. If a question needs a long answer, say it could be a future Short.
Comments: {comments}
Return JSON: {{"items": [{{"id": "...", "action": "reply|skip|spam", "reply": "..."}}]}}"""
    return llm_json(prompt).get("items", [])
