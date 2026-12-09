"""Render micro-world specs shot by shot from ONE Python process (02 Dec 2026).

    .venv/Scripts/python.exe tools/blender/hero/render_queue.py book_body spoon_cold wiw_rain

Why: render_micro.sh run as a long Git Bash loop died four times between 30 Nov and 02 Dec with
"fork: Resource temporarily unavailable" (exit 4), and it printed "ALL SHOTS DONE" even when nothing rendered.
This driver calls Blender directly per shot (resumable: micro.py skips frames already on disk), then counts every
shot's frames against the spec and prints COMPLETE or INCOMPLETE per video, so success is measured, not assumed.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
FPS = 30


def expected(spec):
    return [round(s.get("render_seconds", s["seconds"]) * FPS) for s in spec["shots"]]


def render(name):
    spec_p = ROOT / "research" / "hero" / name / "spec.json"
    out = ROOT.parent / "yt-studio-assets" / "renders" / name
    spec = json.loads(spec_p.read_text(encoding="utf-8"))
    want = expected(spec)
    for i, n in enumerate(want):
        d = out / f"s{i}"
        if d.exists() and len(list(d.glob("*.png"))) >= n:
            continue
        sh = spec["shots"][i]
        if sh.get("footage") == "veo":   # hybrid rule 09 Dec 2026: a Veo clip becomes this shot's frames
            clip = ROOT.parent / "yt-studio-assets" / sh["clip"]
            d.mkdir(parents=True, exist_ok=True)
            vf = (f"fps={FPS},scale=1080:1920:flags=lanczos,setsar=1"
                  + (f",setpts=PTS/{sh['clip_speed']}" if sh.get("clip_speed") else ""))
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(sh.get("clip_in", 0)), "-i", str(clip),
                                "-vf", vf, "-frames:v", str(n), "-start_number", "1", str(d / "%05d.png")],
                               capture_output=True, text=True)
            got = len(list(d.glob("*.png")))
            if 0 < got < n:   # clip shorter than the shot: hold the last frame (a freeze, never a black gap)
                last = sorted(d.glob("*.png"))[-1].read_bytes()
                for k in range(got + 1, n + 1):
                    (d / f"{k:05d}.png").write_bytes(last)
            print(f"{name} s{i}: veo {sh['clip']} -> {len(list(d.glob('*.png')))}/{n} frames"
                  + (f" | {r.stderr.strip()[:120]}" if r.returncode else ""), flush=True)
            continue
        r = subprocess.run([BLENDER, "-b", "--disable-autoexec", "--python", str(ROOT / "tools/blender/hero/micro.py"),
                            "--", "--spec", str(spec_p), "--shot", str(i), "--out", str(d)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        bad = [l for l in (r.stdout + r.stderr).splitlines() if "Traceback" in l or l.startswith("Error:") and "Shadow buffer" not in l]
        print(f"{name} s{i}: exit {r.returncode}, {len(list(d.glob('*.png')))}/{n} frames" + (f" | {bad[-1][:120]}" if bad else ""),
              flush=True)
    have = [len(list((out / f"s{i}").glob("*.png"))) if (out / f"s{i}").exists() else 0 for i in range(len(want))]
    short = [(i, h, n) for i, (h, n) in enumerate(zip(have, want)) if h < n]
    print(f"{'COMPLETE' if not short else 'INCOMPLETE'} {name}: {sum(have)}/{sum(want)} frames"
          + (f"; short shots {short[:6]}" if short else ""), flush=True)
    return not short


if __name__ == "__main__":
    ok = [render(n) for n in sys.argv[1:]]
    print("QUEUE_DONE", "all complete" if all(ok) else "SOME INCOMPLETE", flush=True)
