"""Find uploads that never finished on YouTube (07 Dec 2026).

    STUDIO_CHANNEL=<main|hi|wiw> python tools/upload_check.py

A dropped connection left glass_flow (02 Dec) and book_body (07 Dec) as EMPTY videos: duration P0D, stuck
in "processing", 0 views. glass_flow went public that way and nobody noticed for a day. This lists every
uploaded video in history.json and flags any that YouTube does not hold as a processed video with a length.
Exit code 1 when one is broken, so a daily run can say so.
"""
import datetime as dt
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agents.core import CHANNEL, DATA, read_json   # noqa: E402
from agents.youtube import yt   # noqa: E402

GONE = ("replaced", "broken_upload", "deleted", "missing", "withdrawn", "pulled")   # already known to be off YouTube
hist = read_json(DATA / "history.json", []) or []
ids = [h["video_id"] for h in hist if h.get("video_id") and h.get("status") not in GONE]
bad, seen = [], {}
for i in range(0, len(ids), 50):
    r = yt().videos().list(part="status,contentDetails,processingDetails,snippet", id=",".join(ids[i:i + 50])).execute()
    for v in r.get("items", []):
        seen[v["id"]] = v
for vid in ids:
    v = seen.get(vid)
    if not v:
        bad.append((vid, "not on YouTube", ""))
        continue
    dur = v["contentDetails"].get("duration")
    proc = v.get("processingDetails", {}).get("processingStatus")
    up = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
    if dt.datetime.now(dt.timezone.utc) - up < dt.timedelta(hours=2):
        continue   # just uploaded: still processing is normal for a while
    if dur in ("P0D", "PT0S") or v["status"].get("uploadStatus") not in ("processed",):
        bad.append((vid, f"{v['status']['privacyStatus']}, upload {v['status'].get('uploadStatus')}, "
                         f"processing {proc}, length {dur}", v["snippet"]["title"][:50]))
print(f"{CHANNEL}: {len(ids)} uploads checked, {len(bad)} broken")
for b in bad:
    print("  BROKEN", *b)
sys.exit(1 if bad else 0)
