"""Upload a finished, CHECKED 3D hero Short as PRIVATE, scheduled to go public later (20 Nov 2026).

    STUDIO_CHANNEL=<main|hi|wiw> python tools/hero_publish.py <name> [thumbnail_seconds]

Owner: "make a queue... private... then public", "keep it in bank". YouTube's private + scheduled state is
the bank for hero Shorts: nobody can see the video until its slot. At most ONE hero Short goes public per
day per channel (the latest slot of a day with no hero yet), so the daily videos keep their own slots.
Run only after the video was checked frame by frame and listened to."""
import datetime as dt
import json
import shutil
import subprocess
import sys

# 29 Nov 2026: both "6 Everyday Things" uploads lost their title translations because `python` on this laptop is
# the Hermes agent's venv (no google-genai). Run with yt-studio's own .venv\Scripts\python.exe.
if ".venv" not in sys.executable.replace("\\", "/").split("/yt-studio/")[-1]:
    print("WARNING: not running in yt-studio/.venv - title translations will be skipped. "
          "Use .venv/Scripts/python.exe tools/hero_publish.py ...", file=sys.stderr)
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agents import subtitles, youtube   # noqa: E402
from agents.core import CHANNEL, DATA, config, read_json, write_json   # noqa: E402

name = sys.argv[1]
thumb_t = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
d = ROOT / "research" / "hero" / name
script = json.loads((d / "script.json").read_text(encoding="utf-8"))
words = json.loads((d / "words.json").read_text(encoding="utf-8"))
job = ROOT / "jobs" / f"hero_{name}"
job.mkdir(parents=True, exist_ok=True)
# 08 Dec 2026: compose writes near-lossless CRF 12 (book_body = 1.3 GB for 8 min) and those uploads kept dying on
# this connection. YouTube re-encodes every upload, so a big file goes up as a CRF 17 copy (about half the size,
# no visible loss after YouTube's own encode); Shorts stay byte-for-byte.
src = d / f"{name}.mp4"
if src.stat().st_size > 400 * 1024 * 1024:
    # CRF alone barely shrank the detailed 3D frames (1411 -> 1316 MB): cap at 10 Mbps, above YouTube's own
    # 8 Mbps recommendation for 1080p30, so an 8-9 minute film is ~650 MB
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:v", "libx264", "-crf", "17",
                    "-maxrate", "10M", "-bufsize", "20M", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                    str(job / "final.mp4")], check=True)
    print(f"upload copy: {src.stat().st_size / 1e6:.0f} MB -> {(job / 'final.mp4').stat().st_size / 1e6:.0f} MB")
else:
    shutil.copy(src, job / "final.mp4")
spec = json.loads((d / "spec.json").read_text(encoding="utf-8")) if (d / "spec.json").exists() else {}
LONG = spec.get("aspect") == "landscape"      # 24 Nov 2026: long films (16:9, chapters), not Shorts
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(thumb_t), "-i", str(job / "final.mp4"),
                "-frames:v", "1", "-vf", "scale=1280:720" if LONG else "scale=720:1280", "-q:v", "3",
                str(job / "thumbnail.jpg")], check=True)

hist = read_json(DATA / "history.json", []) or []
GONE = ("replaced", "broken_upload", "deleted", "missing", "withdrawn", "pulled")   # 27 Dec: an upload YouTube lost may go up again
if any(h.get("job") == f"hero_{name}" and h.get("video_id") and h.get("status") not in GONE for h in hist):
    sys.exit(f"hero_{name} is already uploaded")

# the slot: the last slot of the first day (from tomorrow) that has no hero Short yet and a free slot
et = ZoneInfo("America/New_York")
hero_days = {dt.datetime.fromisoformat(h["publish_at"]).astimezone(et).date()
             for h in hist if h.get("hero_3d") and h.get("publish_at")}
p = config()["publish"]
used = set(read_json(DATA / "scheduled.json", []) or [])
try:
    used |= {dt.datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(et).isoformat()
             for t in youtube._scheduled_times()}
except Exception:
    pass
now = dt.datetime.now(et)
slot = None
for day in range(1, 40):
    day_ = (now + dt.timedelta(days=day)).date()
    if day_ in hero_days:
        continue
    for hhmm in reversed(p["slots_et"][:p["videos_per_day"]]):
        h_, m_ = map(int, hhmm.split(":"))
        t = dt.datetime(day_.year, day_.month, day_.day, h_, m_, tzinfo=et)
        if t.isoformat() not in used:
            slot = t
            break
    if slot:
        break

import os   # noqa: E402
if os.environ.get("HERO_AT"):   # a fixed slot (e.g. to place a Short between others), ISO time with offset
    slot = dt.datetime.fromisoformat(os.environ["HERO_AT"])
lines = [s["narration"] for s in script["scenes"]]
chapters = ""
if LONG:   # YouTube chapters: 0:00 first, then each chapter card's cut (voice times = the cuts, gated)
    spans = json.loads((d / "scenes.json").read_text(encoding="utf-8"))
    hindi = CHANNEL == "hi"
    rows = [(0, "शुरुआत" if hindi else "Intro")]
    for i, sh in enumerate(spec["shots"]):
        if sh.get("chapter"):
            nm = sh["chapter"][1]
            rows.append((int(spans[i][0]), nm if hindi else nm.title().replace("T. Rex", "T. rex")))
    chapters = "\n\n" + "\n".join(f"{t // 60}:{t % 60:02d} {nm}" for t, nm in rows)
credits = spec.get("credits") or (
    "3D: every model built from scratch in Blender (procedural; no stock models or footage)."
    if spec.get("renderer") == "micro" else
    "3D models: Quaternius, Animated LowPoly Dinosaurs (CC0); Kenney, Car Kit (CC0). Animated in Blender.")
if isinstance(credits, list):   # older specs keep credits as a list of lines
    credits = "3D credits: " + "; ".join(credits) + ". Animated in Blender."
desc = (script.get("description", "") + chapters + "\n\nSources: " + script.get("sources", "") + "\n" +
        credits + "\n\n"
        "How this was made: the script is researched and fact-checked against published research (sources above), "
        "then animated in 3D in Blender.")
# 25 Dec 2026 owner: viewers skip anything that says AI. YouTube's label is required only for REALISTIC synthetic
# footage (Veo shots below keep it); a narrator voice that copies no real person and 3D animation need none.
# Hybrid rule (owner, 09 Dec 2026): Veo only for real-world shots; science stays Blender. Any AI shot labels the
# upload as altered/synthetic (YouTube policy) and says which shots in the description.
ai_shots = [i + 1 for i, sh in enumerate(spec["shots"]) if sh.get("footage") == "veo"]
if ai_shots:
    desc += ("\n\nAI footage: the realistic live-action shots (scene " + ", ".join(map(str, ai_shots)) +
             ") were generated with Google Veo and checked against the sources; every science diagram is 3D "
             "built in Blender.")
meta = {"title": script["title_options"][0], "description": desc, "tags": script.get("tags", []),
        "thumbnail": "thumbnail.jpg", "scene_lines": lines,   # captions are burned in: no second track
        "contains_synthetic_media": bool(ai_shots)}
write_json(job / "meta.json", meta)
vid, when = youtube.upload(job, meta, slot)
print(f"UPLOADED {CHANNEL} {vid} private, goes public {when}; thumbnail: {meta.get('thumbnail_set')}")
if ai_shots:
    # 10 Dec 2026: videos.insert did NOT keep containsSyntheticMedia (read back empty on finger_prune); set it with an
    # update, and trust the UPDATE's response (videos.list never returns this field, even when it is set).
    y_ = youtube.yt()
    st = y_.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    keep = {k: st[k] for k in ("privacyStatus", "publishAt", "selfDeclaredMadeForKids", "embeddable", "license",
                               "publicStatsViewable") if k in st}
    got = y_.videos().update(part="status", body={"id": vid, "status": {**keep, "containsSyntheticMedia": True}}
                             ).execute()["status"].get("containsSyntheticMedia")
    print(f"AI LABEL {'SET' if got else 'NOT SET - label it in YouTube Studio before it goes public'} on {vid}")
hist = read_json(DATA / "history.json", []) or []
hist.append({"job": f"hero_{name}", "topic": script["title_options"][0], "title": meta["title"], "description": desc,
             "tags": meta["tags"], "hook": lines[0], "status": "scheduled", "narration": " ".join(lines),
             "voice_engine": config()["voice"].get("engine"), "countdown": False, "hero_3d": True,
             "question": lines[-1], "video_id": vid, "publish_at": when, "thumbnail_set": meta.get("thumbnail_set")})
write_json(DATA / "history.json", hist)
qf = DATA.parent / "hero_queue.json" if CHANNEL != "main" else DATA / "hero_queue.json"
q = read_json(qf, {}) or {}
for it in q.get("queue", []):
    if it.get("name") == os.environ.get("HERO_QNAME", name):
        it.update(status="uploaded", video_id=vid, public_at=when)
        break
else:
    q.setdefault("queue", []).append({"name": os.environ.get("HERO_QNAME", name), "channel": CHANNEL, "title": meta["title"], "status": "uploaded",
                                      "video_id": vid, "public_at": when})
write_json(qf, q)
