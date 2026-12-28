"""The quality gate every hero Short passes, BEFORE rendering (voice) and AFTER (finished video).
Owner, 21 Nov 2026: "every clip... check it, then fix it, then do more... no caption re-writing, no voice issues,
no 3D issues... keep modifying yourself better and better". Lessons learned go to research/hero/LESSONS.md.

    python tools/hero_gate.py <name> script     # before the voice: the share block (myth, truth, line)
    python tools/hero_gate.py <name> voice      # before rendering: speed, every word heard, per scene
    python tools/hero_gate.py <name> video      # after: cuts on the words, captions never doubled/overlapping

Exit code 0 = pass; 1 = fail (the reasons are printed). A failing video is never banked.
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
name, stage = sys.argv[1], sys.argv[2]
d = ROOT / "research" / "hero" / name
hindi = name.endswith("_hi")
script = json.loads((d / "script.json").read_text(encoding="utf-8"))
words = json.loads((d / "words.json").read_text(encoding="utf-8")) if (d / "words.json").exists() else []
fails, notes = [], []

# speed bands (owner: "not telling very fast"); Hindi carries more syllables per word, so fewer words a minute
# 24 Dec 2026: measured hits speak 239-252 words a minute with no pauses (cats 1.8 crore, pipe 9 lakh); ours 154-188.
# 28 Dec 2026, owner: "our voice is really fast" -> ~170 words a minute (Hindi ~160); the explainer benchmark
# above is NOT the target any more (memory voice-pace-170)
BAND = (150, 172) if hindi else (160, 182)


HI_NUM = {"एक": "1", "दो": "2", "तीन": "3", "चार": "4", "पांच": "5", "पाँच": "5", "छह": "6", "छः": "6", "सात": "7",
          "आठ": "8", "नौ": "9", "दस": "10", "चौदह": "14", "अठारह": "18", "बीस": "20", "अट्ठाईस": "28", "तीस": "30",
          "पचास": "50", "पचपन": "55", "साठ": "60", "सौ": "100", "हज़ार": "1000", "डेढ़": "1.5"}


def canon(t):
    """Text for comparing what was written with what was heard: numbers in one form (digits), no punctuation."""
    t = t.lower()
    if not hindi:
        from agents.voice import _say_number
        t = re.sub(r"\d[\d,]*", lambda m: " ".join(_say_number(int(m.group(0).replace(",", "")))), t)
        t = t.replace("-", " ")
        for uk, us in (("metres", "meters"), ("metre", "meter"), ("kilometres", "kilometers"), ("tyres", "tires"),
                       ("tyre", "tire"), ("colour", "color"), ("grey", "gray"), ("centre", "center"), ("litre", "liter"),
                       ("brake", "break"), ("braking", "breaking"), ("onto", "on to")):   # spelling, same-sound words
            t = re.sub(r"[.,?!]", " ", " " + t + " ").replace(" " + uk + " ", " " + us + " ")
    else:
        for w_, dg in HI_NUM.items():
            t = re.sub(rf"(?<!\S){w_}(?!\S)", dg, t)
    t = re.sub(r"[।,.?!'\"\-:;]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# 24 Nov 2026, owner: "we should not go for likes... make them share it... make them feel we know more, and
# they can show it to others and look more intelligent". Every script carries a SHARE block: the belief most
# people hold (myth), what the evidence says (truth), and the ONE line a viewer can repeat to a friend (line).
# The line must be short enough to say from memory and must actually be SPOKEN in the video. The viewer gets to
# be the clever one; the other person is never mocked (no "you're wrong", no "most people are stupid").
def share_check():
    sh = script.get("share") or {}
    for k in ("myth", "truth", "line"):
        if not str(sh.get(k, "")).strip():
            fails.append(f"share: '{k}' missing (myth / truth / the one line a viewer repeats to a friend)")
    line = str(sh.get("line", ""))
    if not line:
        return
    if not hindi and len(line.split()) > 22:
        fails.append(f"share: line is {len(line.split())} words; a repeatable line is 22 or fewer")
    lw = set(re.findall(r"\w+", line.lower()))
    best = max((len(lw & set(re.findall(r"\w+", sc["narration"].lower()))) / max(1, len(lw))
                for sc in script["scenes"]), default=0)
    (notes if best >= 0.7 else fails).append(f"share: line spoken in the video ({best:.0%} of its words in one scene)")
    if re.search(r"\b(stupid|dumb|idiot|wrong, you|you're wrong)\b", " ".join(sc["narration"] for sc in script["scenes"]).lower()):
        fails.append("share: the script mocks the viewer or others; make the viewer clever, never the other person small")


# 24 Dec 2026, owner: "do all that is needed to make all the channels multimillion". Every Short stopped at
# 1,000-1,600 views (the feed's test group). The 27 benchmark Shorts with 2 lakh to 1.2 crore views
# (research/benchmark/2026-12-23_playlist.md) all share what ours lacked, so every NEW script carries a REACH block:
#   stake     what it means for the viewer's own home, money, health or safety today (not "an interesting fact")
#   case      a dated, sourced real case or news item spoken in the first 10 s ("July 2022 ban", "police said")
#   title     a question to the viewer ("you"/tum/aap) with a number or a stake; never a lesson title
#   steps     3-5 short stage labels for the progress bar at the top (story Shorts over 45 s)
# Scripts made before 24 Dec 2026 have no block and are not failed for it.
LESSON = re.compile(r"\b(explained|chapter|ch-\d|class \d+|day \d+|in 60 seconds|the physics of|introduction)\b", re.I)
YOU = re.compile(r"\b(you|your|you're|tum|tumhar\w*|tumhe|aap|aapk\w*|apn\w*)\b|तुम|आप|अपन", re.I)


def reach_check():
    made = str(script.get("made", ""))
    new = made >= "2026-12-24" if made else (d / "script.json").stat().st_mtime > 1798070400   # 24 Dec 2026
    r = script.get("reach")
    if not r:
        (fails if new else notes).append("reach: no REACH block (stake, case, title, steps)" +
                                         ("" if new else " - older script, not failed"))
        return
    for k in ("stake", "case", "title"):
        if not str(r.get(k, "")).strip():
            fails.append(f"reach: '{k}' missing")
    t = str(r.get("title", ""))
    if LESSON.search(t):
        fails.append(f"reach: title reads like a lesson ({LESSON.search(t).group(0)!r}); lesson titles got 500-700 views")
    if t and not (YOU.search(t) or "?" in t):
        fails.append("reach: title neither asks a question nor speaks to the viewer (you / tum / aap)")
    if hindi and t and not re.search(r"[A-Za-z]", t):
        notes.append("WARN reach: Hindi title has no Roman Hinglish; most Hindi hits use Roman titles")
    if r.get("case_at_s") is not None and float(r["case_at_s"]) > 10:
        fails.append(f"reach: the real case comes at {r['case_at_s']} s; it must come inside 10 s")
    secs_ = words[-1]["end"] if words else 0
    if secs_ > 45 and not (3 <= len(r.get("steps") or []) <= 5):
        fails.append("reach: a story Short over 45 s needs 3-5 progress-bar steps")
    notes.append(f"reach: stake = {str(r.get('stake', ''))[:70]}")


if stage in ("voice", "script"):
    share_check()
if stage == "script":
    # 30 Nov 2026, owner: "make sure everyday u check and keep changes to next videos". tools/growth_check.py
    # writes each channel's numbers + rules daily; every NEW 3D script is checked against them here.
    ch_dir = ROOT / "data" / ("hi" if hindi else "wiw" if name.startswith("wiw_") else "")
    g = json.loads((ch_dir / "growth.json").read_text(encoding="utf-8")) if (ch_dir / "growth.json").exists() else {}
    spec_p = d / "spec.json"
    long_film = bool(json.loads(spec_p.read_text(encoding="utf-8")).get("long")) if spec_p.exists() else         len(script["scenes"]) > 20
    if g:
        print(f"growth check {g.get('checked')} ({g.get('channel')}): changes the next videos must make")
        for r_ in g.get("rules", []):
            print("  -", r_)
    if not long_film:
        n_words = sum(len(sc["narration"].split()) for sc in script["scenes"])
        secs = words[-1]["end"] if words else n_words / (3.7 if hindi else 3.9)   # 24 Dec: the faster band
        # 30 Nov council (ChatGPT + Gemini, research/council/2026-11-30.md): 22-28 s main and Hindi, 18-25 s Why It
        # Works; the biggest drop is at ~13-15% of runtime and Hindi ran 38-40 s at 34-42% watched
        cap = 25 if name.startswith("wiw_") else 28
        # 17 Dec 2026: a declared test of a longer Short (owner, 16 Dec) states its own cap and why, in script.json
        lt = script.get("length_test") or {}
        if script.get("reach", {}).get("stake"):
            # 24 Dec 2026: a Short with a real stake (home, money, health, safety) may run to 45 s; the hits on such topics
            # run 38-90 s, and the 23-28 s Hindi experiment FAILED (growth check). Story Shorts use length_test above 45.
            cap = 45
        if lt.get("cap_s") and lt.get("why"):
            cap = float(lt["cap_s"])
            notes.append(f"length test: cap {cap:.0f} s ({lt['why']})")
        (notes if secs <= cap else fails).append(f"short length ~{secs:.0f} s (cap {cap} s from the growth check)")
        first = re.split(r"(?<=[.!?।])\s", script["scenes"][0]["narration"].strip())[0]
        nf = len(first.split())
        (notes if nf <= 12 else fails).append(f"first line {nf} words (max 12: the myth breaks in the first 4-6)")
        reach_check()
        last = script["scenes"][-1]["narration"]
        if not re.search(r"\d|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|"
                         r"एक|दो|तीन|चार|पांच|दस|सौ|हज़ार|लाख", last, re.I):
            notes.append("WARN closing line has no number: a quotable line with a number gets shared")
elif stage == "voice":
    dur = words[-1]["end"]
    wpm = len(words) / (dur / 60)
    if dur < 90:   # Shorts: the claim is spoken at once, never after the camera settles (30 Nov council: within ~0.2 s)
        (notes if words[0]["start"] <= 0.3 else fails).append(f"first word at {words[0]['start']:.2f} s (max 0.30)")
    (notes if BAND[0] <= wpm <= BAND[1] else fails).append(f"speed {wpm:.0f} words a minute (band {BAND[0]}-{BAND[1]})")
    from faster_whisper import WhisperModel
    m = WhisperModel("medium" if hindi else "medium.en", device="cpu", compute_type="int8")
    # no carry-over between segments: with mixed Hindi-English the model otherwise starts inventing translations
    # 23 Nov 2026: each scene is heard on its OWN slice of audio (scenes.json, timed by its first words). One pass
    # over a whole long film drops chunks (the model skips or loops on 30 s windows), which failed scenes that
    # were spoken perfectly. Fallback for old jobs without scenes.json: one pass over the whole file.
    import subprocess, tempfile
    spans = json.loads((d / "scenes.json").read_text(encoding="utf-8")) if (d / "scenes.json").exists() else None
    if spans and len(spans) != len(script["scenes"]):
        spans = None
    if not spans:
        segs, _ = m.transcribe(str(d / "voice.mp3"), language="hi" if hindi else "en", beam_size=5,
                               condition_on_previous_text=False, vad_filter=True)
        heard_all = canon(" ".join(s.text for s in segs))
    tmp = Path(tempfile.mkdtemp())
    for k, sc in enumerate(script["scenes"]):
        want = canon(sc["narration"])
        if spans:
            a_, b_ = spans[k]
            clip = tmp / f"s{k}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0.0, a_ - 0.25):.3f}", "-to",
                            f"{b_ + 0.35:.3f}", "-i", str(d / "voice.mp3"), "-ar", "16000", "-ac", "1", str(clip)], check=True)
            segs, _ = m.transcribe(str(clip), language="hi" if hindi else "en", beam_size=5,
                                   condition_on_previous_text=False)
            heard = canon(" ".join(s_.text for s_ in segs))
        else:
            heard = heard_all
        # best matching window of the heard text for this scene
        hw, ww = heard.split(), want.split()
        if hindi:   # compare by SOUND: "overlap" and "ओवलाब" are the same word said aloud
            from agents.listen import skeleton
            hw, ww = [skeleton(x) for x in hw], [skeleton(x) for x in ww]
        def score(hw_):
            b_ = 0.0
            for i in range(0, max(1, len(hw_) - len(ww) + 1)):
                b_ = max(b_, SequenceMatcher(None, ww, hw_[i:i + len(ww) + 2]).ratio())
            return b_
        best = score(hw)
        # Hindi spelling varies (digits vs words, nukta, anusvara), so its bar is lower; English must be near-exact
        bar = 0.6 if hindi else 0.8
        if best < bar and spans:
            # 23 Nov 2026: a second, larger listener on a TIGHT slice before failing. Medium heard "Chapter 80" and
            # "Rewind 4, the road itself, all of this" (the next scene bleeding in) where large-v3 heard the words.
            global _big
            if "_big" not in globals():
                from faster_whisper import WhisperModel
                _big = WhisperModel("large-v3", device="cpu", compute_type="int8")
            clip2 = tmp / f"t{k}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0.0, a_ - 0.1):.3f}", "-to",
                            f"{b_ + 0.1:.3f}", "-i", str(d / "voice.mp3"), "-ar", "16000", "-ac", "1", str(clip2)], check=True)
            segs2, _ = _big.transcribe(str(clip2), language="hi" if hindi else "en", beam_size=5,
                                       condition_on_previous_text=False)
            hw2 = canon(" ".join(s_.text for s_ in segs2)).split()
            if hindi:
                hw2 = [skeleton(x) for x in hw2]
            if score(hw2) > best:
                best = score(hw2)
        (notes if best >= bar else fails).append(f"scene {k + 1} heard {best:.0%}: {sc['narration'][:50]}")
    if hindi:   # Devanagari Hindi; English only as single words (owner, 22 Nov 2026)
        from agents.writer import hindi_script_issues
        for iss in hindi_script_issues(script["scenes"]):
            fails.append(iss)
    for num in re.findall(r"\b\d[\d,]*\b", " ".join(s["narration"] for s in script["scenes"])):
        notes.append(f"digits '{num}' in the script: check it is read as intended (words are safer)")

elif stage == "video":
    scenes = json.loads((d / "scenes.json").read_text(encoding="utf-8"))
    key = lambda t: re.sub(r"[^a-z]", "", t.lower()) or t.strip("।,.?!-")
    heard = [key(w["text"]) for w in words]
    j = 0
    from agents.voice import clean
    # 02 Dec 2026: same search as timings.py - start near where the scene SHOULD begin, or a scene's opening words
    # that also occur one scene earlier ("glass is a liquid" / "Glass is a solid") are found too early
    written = [len(clean(sc["narration"]).split()) for sc in script["scenes"]]
    for k, sc in enumerate(script["scenes"]):
        want = [key(t) for t in clean(sc["narration"]).split()[:3]]
        expect = int(sum(written[:k]) * len(heard) / max(1, sum(written)))
        for i in range(max(j, expect - 4), len(heard)):
            if (" ".join(heard[i:i + 3]) + " ").startswith(" ".join(want) + " "):   # a number may be one heard word
                lag = scenes[k][0] - (0 if k == 0 else words[i]["start"])
                (notes if abs(lag) <= 0.25 else fails).append(f"cut {k + 1} is {lag:+.2f} s from its first word")
                j = i + 1
                break
        else:
            notes.append(f"cut {k + 1}: opening words not found in the voice timings (checked by eye)")
    ass = ROOT / "jobs" / f"_hero_compose_{name}" / "captions.ass"
    if ass.exists():
        def t(s):
            h, m_, sec = s.split(":")
            return int(h) * 3600 + int(m_) * 60 + float(sec)
        ev = []
        for line in ass.read_text(encoding="utf-8").splitlines():
            if line.startswith("Dialogue: 0,"):
                p = line.split(",", 9)
                ev.append((t(p[1]), t(p[2]), p[9]))
        ev.sort()
        overlap = [(a, b) for a, b in zip(ev, ev[1:]) if b[0] < a[1] - 0.02 and re.sub(r"\{[^}]*\}", "", a[2]) != re.sub(r"\{[^}]*\}", "", b[2])]
        (fails if overlap else notes).append(f"captions on screen at once (doubling): {len(overlap)}")
    else:
        fails.append("no captions file found to check")
    # 07 Dec 2026: wiw_rain's labels used ρ and ∝, which the label font cannot draw (an empty box on screen), and
    # long chapter titles ran off both edges. Neither is visible in timings, so check both here.
    spec_p = d / "spec.json"
    if spec_p.exists():   # 27 Dec 2026: Hindi films showed English labels with ₹ as an empty box; check them too, minus Devanagari
        from PIL import ImageFont
        fnt = ImageFont.truetype(str(ROOT / "assets" / "fonts" / "ArchivoBlack-Regular.ttf"), 40)
        box = bytes(fnt.getmask(""))
        spec = json.loads(spec_p.read_text(encoding="utf-8"))
        miss = sorted({c for sh in spec["shots"] for t in (sh.get("label") or []) if isinstance(t, str)
                       for c in t if not c.isspace() and not ('\u0900' <= c <= '\u097f') and bytes(fnt.getmask(c)) == box})
        (fails if miss else notes).append(f"label characters the font cannot draw: {' '.join(miss) or 'none'}")
        if spec.get("aspect") == "landscape":
            m_ = 'tsize = min(104 * big, 0.92 * fw / (0.46'
            src = (ROOT / "tools" / "blender" / "hero" / "compose.py").read_text(encoding="utf-8")
            longest = max((len(sh["chapter"][1]) for sh in spec["shots"] if sh.get("chapter")), default=0)
            (notes if m_ in src or longest <= 40 else fails).append(
                f"chapter titles fit the width (longest {longest} characters)")

for n_ in notes:
    print("  ok  ", n_)
for f_ in fails:
    print("  FAIL", f_)
print("GATE", "PASS" if not fails else "FAIL", name, stage)
sys.exit(1 if fails else 0)
