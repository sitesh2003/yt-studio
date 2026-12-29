"""Record a story Short where every character speaks their own lines (17 Dec 2026, owner: "no mouth movement").

    STUDIO_CHANNEL=hi python tools/story_voice.py <name>      # (STUDIO_CHANNEL=main: English storyteller) needs script.json scenes with "lines": [{who, text}]

Each line uses that person's voice, pitch and pace (CAST). words.json carries "who" on every word, and toon.py moves
that character's lips from it. One free Edge voice per sex exists in Hindi, so pitch and pace make the different people.
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import edge_tts   # noqa: E402
from agents import voice as V   # noqa: E402

F, M = "hi-IN-SwaraNeural", "hi-IN-MadhurNeural"
# "nar" (24 Dec 2026): one storyteller, like the hits (male, ~240 words a minute, no dead air)
CAST = {"nar": (M, "+0Hz", 8), "sudha": (F, "-6Hz", 0), "officer": (F, "+26Hz", 2), "thug": (M, "-14Hz", 4), "beta": (M, "+16Hz", 4), "padosi": (M, "-26Hz", -2)}
HINDI_CH = {"hi", "aastha"}                                         # 29 Dec 2026: Aastha Ka Vigyan is a Hindi channel too
if os.environ.get("STUDIO_CHANNEL", "hi") not in HINDI_CH:          # English cut: one warm male storyteller
    # 29 Dec 2026 (owner picked "British male stock voice" after the That British Guy benchmark): the only British male
    # Edge voice (was Andrew, +12). First set +22% from a sample timed with its silences in; the pipeline trims those and
    # the first film came out at 222 wpm, so -7% total (BASE -6, -1 here) for ~170
    CAST["nar"] = ("en-GB-OliverNeural", "+0Hz", -1)
    # 26 Dec 2026: the family speaks Indian English in the English cut of a dialogue Short
    CAST.update({"sudha": ("en-IN-NeerjaExpressiveNeural", "-4Hz", 7), "beta": ("en-IN-PrabhatNeural", "+10Hz", 9),
                 "padosi": ("en-IN-PrabhatNeural", "-18Hz", -2), "officer": ("en-IN-NeerjaNeural", "+20Hz", 2),
                 "thug": ("en-IN-PrabhatNeural", "-12Hz", 4)})
BASE = -6     # 28 Dec 2026 (owner: "our voice is really fast"): ~170 wpm English, ~160 Hindi; was 20 (~240)


async def speak(text, who, rate, path):
    v, pitch, _ = CAST[who]
    words = []
    with open(path, "wb") as f:
        async for c in edge_tts.Communicate(text, v, rate=f"{rate:+d}%", pitch=pitch, boundary="WordBoundary").stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"start": c["offset"] / 1e7, "end": (c["offset"] + c["duration"]) / 1e7, "text": c["text"], "who": who})
    return words


def main():
    d = ROOT / "research" / "hero" / sys.argv[1]
    script = json.loads((d / "script.json").read_text(encoding="utf-8"))
    job = ROOT / "jobs" / f"_story_{sys.argv[1]}"
    shutil.rmtree(job, ignore_errors=True)
    job.mkdir(parents=True)
    flat = [(k, ln["who"], s) for k, sc in enumerate(script["scenes"]) for ln in sc["lines"] for s in V.sentences(ln["text"])]
    words, parts, t, starts = [], [], 0.0, {}
    for i, (k, who, s) in enumerate(flat):
        rate = BASE + CAST[who][2] - (4 if s.endswith("?") else 0) + int(script.get("rate_add", 0))  # 27 Dec: per-film pace
        if script.get("flow") and os.environ.get("STUDIO_CHANNEL") not in HINDI_CH and {q[1] for q in flat} == {"nar"} and "Oliver" not in CAST["nar"][0]:
            rate -= 18          # 28 Dec 2026: with breaths back this lands near 170 (was -12, ~245)
        for a in range(20):          # 28 Dec 2026: the free service failed ~60% in bursts; ride out ~15 min
            p = job / f"v{i:02d}.mp3"
            try:
                w = asyncio.run(speak(s, who, rate, p))
                if w:
                    break
            except Exception as e:  # noqa: BLE001  the free service drops a request now and then
                print("retry", i, type(e).__name__, flush=True)
            time.sleep(min(60, 5 * (a + 1)))
        else:
            sys.exit(f"no audio for: {s}")
        p, lead, cuts = V._shape_clip(p, w, 0.045 if s.endswith("?") else 0.0)
        starts.setdefault(k, t)

        def at(x):
            x -= lead
            return x - sum(n for pos, n in cuts if pos + n <= x + 1e-6) + t
        words += [x | {"start": at(x["start"]), "end": at(x["end"])} for x in w]
        nxt = flat[i + 1] if i + 1 < len(flat) else None
        gap = 0.0 if not nxt else V._gap_after(s, nxt[2], nxt[0] != k) + (0.08 if nxt[1] != who else 0)
        if nxt and script.get("flow"):
            # 25 Dec 2026: the explainers that win (PawThoughts, Vigyan Recharge) speak with 0-7 pauses a minute; ours had 26
            # (a ~0.3 s gap after every full stop). "flow" keeps one breath between thoughts and a short beat between scenes.
            gap = 0.12 if nxt[0] != k else 0.03
            if {q[1] for q in flat} == {"nar"}:
                # 28 Dec 2026 benchmark (owner: "properly human and clear"): Zack D. Films ~175 wpm with ~12 breaths a
                # minute; ours had 5 at 256 wpm and sounded like a machine. A narrator (no lips to keep in step) breathes
                # again; dialogue films keep the short gaps because their mouths were animated to them.
                gap = 0.5 if nxt[0] != k else 0.3
        parts.append((p, gap))
        t += V._exact_dur(p) + gap
    inp, ch = [], []
    for k, (p, g) in enumerate(parts):
        inp += ["-i", str(p)]
        ch.append(f"[{k}:a]aresample=24000,aformat=channel_layouts=mono,loudnorm=I=-17:TP=-2:LRA=7,aresample=24000,apad=pad_dur={g:.4f}[a{k}]")
    cat = "".join(f"[a{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", ";".join(ch) + ";" + cat, "-map", "[o]",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(d / "voice.mp3")], check=True)
    n = len(script["scenes"])
    first = {}
    i = 0
    for k in range(n):                                              # a scene starts on its first spoken word
        cnt = sum(1 for q in flat if q[0] == k)
        first[k] = starts[k]
        i += cnt
    sc = [(0.0 if k == 0 else first[k], first[k + 1] if k + 1 < n else words[-1]["end"] + 0.6) for k in range(n)]
    (d / "words.json").write_text(json.dumps(words, indent=1, ensure_ascii=False), encoding="utf-8")
    (d / "scenes.json").write_text(json.dumps(sc, indent=1), encoding="utf-8")
    (d / "voice_meta.json").write_text(json.dumps({"engine": "edge-tts", "cast": {w: list(CAST[w]) for w in {q[1] for q in flat}}}, indent=1), encoding="utf-8")
    print(f"{len(words)} words, {words[-1]['end']:.1f} s, {len(words) / words[-1]['end'] * 60:.0f} words a minute; file {V._exact_dur(d / 'voice.mp3'):.1f} s")


main()
