"""List the owner's private playlists on the main channel: what was added, with length, views and likes.

    STUDIO_CHANNEL=main python tools/playlist_watch.py     (read only)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agents.youtube import yt   # noqa: E402

y = yt()
for p in y.playlists().list(part="snippet,status,contentDetails", mine=True, maxResults=50).execute()["items"]:
    print("##", p["id"], p["snippet"]["title"], p["status"]["privacyStatus"], p["contentDetails"]["itemCount"])
    if p["status"]["privacyStatus"] != "private":
        continue
    tok = None
    while True:
        r = y.playlistItems().list(part="snippet,contentDetails", playlistId=p["id"], maxResults=50, pageToken=tok).execute()
        ids = [i["contentDetails"]["videoId"] for i in r["items"]]
        got = y.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids)).execute()["items"] if ids else []
        V = {v["id"]: v for v in got}
        for i in r["items"]:
            k = i["contentDetails"]["videoId"]
            v = V.get(k)
            print(i["snippet"]["publishedAt"], k, (v["snippet"]["title"], v["snippet"]["channelTitle"], v["contentDetails"]["duration"],
                  v["statistics"].get("viewCount"), v["statistics"].get("likeCount"), v["snippet"]["publishedAt"][:10]) if v else "UNAVAILABLE")
        tok = r.get("nextPageToken")
        if not tok:
            break
