"""Re-voice a finished story/cat Short at the owner's pace and rebuild it WITHOUT a new render (28 Dec 2026).

    STUDIO_CHANNEL=<main|hi|wiw> python tools/repace.py <name> [target_wpm]

Owner, 28 Dec 2026: "our voice is really fast" -> ~170 words a minute (Hindi ~160), "properly human and clear".
1. the fast take (voice, words, scenes, spec, script) is kept once in research/hero/<name>/fast_take/
2. story_voice.py records the same lines slower; the speed is measured and the rate nudged (max 4 takes)
3. the voice gate, timings.py (each shot's new length), spec "repaced": true
4. compose.py stretches every rendered shot to its new length (no Blender), then the video gate
Publishing stays a separate, looked-at step (contact sheet, then hero_unschedule + hero_publish).
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")
ASSETS = ROOT.parent / "yt-studio-assets" / "renders"
name = sys.argv[1]
ch = os.environ.get("STUDIO_CHANNEL", "main")
hindi = ch == "hi"
target = float(sys.argv[2]) if len(sys.argv) > 2 else (155.0 if hindi else 170.0)
d = ROOT / "research" / "hero" / name
env = dict(os.environ, PYTHONIOENCODING="utf-8", STUDIO_CHANNEL=ch)


def run(*a):
    r = subprocess.run([PY, *a], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode:
        sys.exit(f"FAILED {' '.join(a)}\n{out[-1500:]}")
    return out


def wpm():
    w = json.loads((d / "words.json").read_text(encoding="utf-8"))
    return len(w) / ((w[-1]["end"] - w[0]["start"]) / 60)


renders = ASSETS / name
if not renders.is_dir():
    sys.exit(f"no renders for {name} at {renders}")
keep = d / "fast_take"
if not keep.exists():
    keep.mkdir()
    for f in ("voice.mp3", "words.json", "scenes.json", "spec.json", "script.json", "voice_meta.json"):
        if (d / f).exists():
            shutil.copy(d / f, keep / f)
before = len(json.loads((keep / "words.json").read_text(encoding="utf-8")))
script = json.loads((d / "script.json").read_text(encoding="utf-8"))
script["rate_add"] = 0
if os.environ.get("REPACE_VOICE") == "chatterbox":
    # 28 Dec 2026 benchmark: the owner's fixed narrator (17 Nov: Chatterbox E2, its own voice, no clone) moves its
    # pitch more than Edge Andrew (14.6 vs 11.8 semitones), closest to Zack D. Films / Kurzgesagt. Narrator films only.
    for f in ("voice_orig.mp3", "words_orig.json", "scenes_orig.json"):
        (d / f).unlink(missing_ok=True)          # hero_slow must start from THIS take, not an older one
    vpy = str(ROOT / ".venv-voice" / "Scripts" / "python.exe")
    r = subprocess.run([vpy, "tools/hero_voice.py", name], cwd=ROOT, env=dict(env, STUDIO_CHANNEL="main"),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"FAILED chatterbox\n{((r.stdout or '') + (r.stderr or ''))[-1500:]}")
    now = wpm()
    print(f"chatterbox take: {now:.0f} words a minute")
    if abs(now - target) > 6:
        run("tools/hero_slow.py", name, f"{target / now:.4f}")
        now = wpm()
        print(f"set to {now:.0f} words a minute")
    takes = []
else:
    takes = range(4)
for take in takes:
    (d / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    run("tools/story_voice.py", name)
    now = wpm()
    print(f"take {take + 1}: rate_add {script['rate_add']:+d} -> {now:.0f} words a minute (target {target:.0f})")
    if abs(now - target) <= 6:
        break
    script["rate_add"] = int(script["rate_add"] + round(100 * (target / now - 1)))
else:
    if takes:
        sys.exit("pace did not settle; look at it by hand")
print(run("tools/hero_gate.py", name, "voice").strip().splitlines()[-1])
run("tools/blender/hero/timings.py", name)
spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
spec["repaced"] = True
(d / "spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
out = run("tools/blender/hero/compose.py", name, str(renders))
print(out.strip().splitlines()[-1])
g = run("tools/hero_gate.py", name, "video").strip().splitlines()
print("\n".join(l for l in g if "FAIL" in l or "speed" in l or "GATE" in l))
print(f"REPACED {name}: {before} words, now {now:.0f} wpm")
