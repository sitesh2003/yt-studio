"""Daily growth check: WHY a channel is not spreading, and what the NEXT videos must change.

Owner, 30 Nov 2026: "why do we have just 1k 2k views not in millions ... make sure everyday u check
and keep changes to next videos".

Run once per channel (STUDIO_CHANNEL=main|hi|wiw). It pulls, for the last 28 days:
  - per video: views, stayed (did not swipe away), average % viewed, shares, subscribers
  - where the views came from (Shorts feed, search, browse, suggested, external ...)
  - thumbnail impressions and click rate when the API offers them (it does not for every channel)
  - the day-by-day views and subscribers trend
and scores every video published 2-21 days ago against the targets a Short needs before the feed
keeps widening its audience. It writes DATA/growth.json (read by the writer agent AND by every
hand-made 3D script: tools/hero_gate.py <name> script prints the rules) and research/growth/<date>_<channel>.md.

    STUDIO_CHANNEL=hi .venv/Scripts/python.exe tools/growth_check.py
"""
import datetime as dt
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.core import CHANNEL, DATA, log, read_json, write_json  # noqa: E402

# What a Short needs before the feed keeps widening it (owner's goal is reach, measured on shares).
TARGET = {"stayed_pct": 65.0, "averageViewPercentage": 70.0, "shares_per_1k": 2.0}
SOURCE_NAMES = {"SHORTS": "Shorts feed", "YT_SEARCH": "YouTube search", "SUBSCRIBER": "Subscribers",
                "YT_CHANNEL": "Channel page", "RELATED_VIDEO": "Suggested videos",
                "YT_OTHER_PAGE": "Other YouTube pages", "EXT_URL": "Outside YouTube (shared links)",
                "NO_LINK_OTHER": "Direct / unknown", "PLAYLIST": "Playlists", "NOTIFICATION": "Notifications",
                "END_SCREEN": "End screens", "HASHTAGS": "Hashtags", "SOUND_PAGE": "Sound page"}


def _analytics():
    from googleapiclient.discovery import build
    from agents.youtube import _creds
    return build("youtubeAnalytics", "v2", credentials=_creds(), cache_discovery=False)


def _q(an, **kw):
    r = an.reports().query(ids="channel==MINE", **kw).execute()
    cols = [c["name"] for c in r.get("columnHeaders", [])]
    return [dict(zip(cols, row)) for row in r.get("rows", [])]


def pull(days=28):
    an = _analytics()
    end = dt.date.today()
    start = (end - dt.timedelta(days=days)).isoformat()
    end = end.isoformat()
    out = {"window": f"{start} to {end}"}
    try:
        out["videos"] = _q(an, startDate=start, endDate=end, dimensions="video", sort="-views", maxResults=200,
                           metrics="views,engagedViews,averageViewPercentage,averageViewDuration,likes,"
                                   "subscribersGained,shares")
    except Exception as e:
        log(f"growth: engagedViews unavailable ({e}); falling back")
        out["videos"] = _q(an, startDate=start, endDate=end, dimensions="video", sort="-views", maxResults=200,
                           metrics="views,averageViewPercentage,averageViewDuration,likes,subscribersGained,shares")
    try:
        out["sources"] = _q(an, startDate=start, endDate=end, dimensions="insightTrafficSourceType",
                            metrics="views", sort="-views")
    except Exception as e:
        out["sources"] = []
        log(f"growth: traffic sources unavailable: {e}")
    try:
        out["impressions"] = _q(an, startDate=start, endDate=end, dimensions="video", sort="-views", maxResults=200,
                                metrics="views,videoThumbnailImpressions,videoThumbnailImpressionsClickRate")
    except Exception as e:
        out["impressions"] = []
        out["impressions_note"] = str(e)[:160]
    try:
        out["trend"] = _q(an, startDate=start, endDate=end, dimensions="day", sort="day",
                          metrics="views,subscribersGained")
    except Exception as e:
        out["trend"] = []
        log(f"growth: daily trend unavailable: {e}")
    return out


def _published():
    """video id -> history row (title, hook, publish_at) for this channel."""
    rows = read_json(DATA / "history.json", []) or []
    rows = rows if isinstance(rows, list) else rows.get("videos", [])
    return {(r.get("video_id") or r.get("id")): r for r in rows if (r.get("video_id") or r.get("id"))}


def score(raw, today=None):
    today = today or dt.datetime.now(dt.timezone.utc)
    hist = _published()
    imp = {r["video"]: r for r in raw.get("impressions", [])}
    ret = read_json(DATA / "retention.json", {}) or {}
    rows = []
    for v in raw.get("videos", []):
        h = hist.get(v["video"])
        if not h or not v.get("views"):
            continue
        try:
            age = (today - dt.datetime.fromisoformat(h["publish_at"])).total_seconds() / 86400
        except Exception:
            continue
        if age < 2:   # the feed has not finished its first test yet
            continue
        r = {"video": v["video"], "title": h.get("title", ""), "hook": h.get("hook", ""),
             "age_days": round(age, 1), "published": h["publish_at"][:10], "views": v["views"], "shares": v.get("shares", 0) or 0,
             "subs": v.get("subscribersGained", 0) or 0,
             "averageViewPercentage": round(v.get("averageViewPercentage") or 0, 1)}
        if v.get("engagedViews") is not None:
            r["stayed_pct"] = round(100 * v["engagedViews"] / v["views"], 1)
        r["shares_per_1k"] = round(1000 * r["shares"] / v["views"], 2)
        if v["video"] in imp:
            r["impressions"] = imp[v["video"]].get("videoThumbnailImpressions")
            r["click_rate"] = imp[v["video"]].get("videoThumbnailImpressionsClickRate")
        if v["video"] in ret:
            r["kept_at_end"] = ret[v["video"]].get("kept_at_end")
            r["biggest_drop"] = (ret[v["video"]].get("biggest_drops") or [{}])[0]
        r["misses"] = [k for k, t in TARGET.items() if r.get(k) is not None and r[k] < t]
        rows.append(r)
    return rows


def rules(rows, sources):
    """Concrete changes for the next videos, from this channel's own numbers (no generic advice)."""
    out = []
    if not rows:
        return ["Not enough videos older than 2 days yet: keep the 28 Nov hook rules."]
    med = lambda k: st.median([r[k] for r in rows if r.get(k) is not None]) if any(r.get(k) is not None for r in rows) else None
    stayed, avp, spk = med("stayed_pct"), med("averageViewPercentage"), med("shares_per_1k")
    by_stay = sorted([r for r in rows if r.get("stayed_pct") is not None and r["views"] >= 100],
                     key=lambda r: -r["stayed_pct"])   # a 1-view video is not an example
    if stayed is not None and stayed < TARGET["stayed_pct"]:
        top = "; ".join(f'"{r["hook"][:80]}" ({r["stayed_pct"]}%)' for r in by_stay[:3] if r.get("hook"))
        low = "; ".join(f'"{r["hook"][:80]}" ({r["stayed_pct"]}%)' for r in by_stay[-3:] if r.get("hook"))
        out.append(f"HOOK FIRST: median stayed {stayed:.0f}% vs the {TARGET['stayed_pct']:.0f}% the feed needs. "
                   f"Copy the shape of: {top or 'n/a'}. Never open like: {low or 'n/a'}.")
    if avp is not None and avp < TARGET["averageViewPercentage"]:
        drops = [r["biggest_drop"] for r in rows if r.get("biggest_drop", {}).get("at") is not None]
        when = st.median([d["at"] for d in drops]) if drops else None
        out.append(f"KEEP THEM: median {avp:.0f}% of each video watched (target {TARGET['averageViewPercentage']:.0f}%)"
                   + (f"; the biggest drop is at ~{when * 100:.0f}% of the runtime: put the payoff picture there, "
                      f"and cut every line that only sets up." if when is not None else ".")
                   + " Shorter wins when the drop is early: aim 20-30 s.")
    if spk is not None and spk < TARGET["shares_per_1k"]:
        out.append(f"SHAREABLE: {sum(r['shares'] for r in rows)} shares from {sum(r['views'] for r in rows):,} views "
                   f"(median {spk} per 1,000; target {TARGET['shares_per_1k']}). Pick topics a viewer SENDS to "
                   f"settle an argument or to look clever, and end on one quotable line with the number in it.")
    tot = sum(s["views"] for s in sources) or 0
    if tot:
        shorts = sum(s["views"] for s in sources if s["insightTrafficSourceType"] == "SHORTS") / tot
        ext = sum(s["views"] for s in sources if s["insightTrafficSourceType"] == "EXT_URL") / tot
        if shorts < 0.7:
            out.append(f"FEED: only {shorts:.0%} of views come from the Shorts feed; titles and the first frame "
                       f"must work for strangers, not for subscribers.")
        if ext < 0.02:
            out.append(f"OUTSIDE YOUTUBE: {ext:.1%} of views from shared links, so nobody is passing videos on yet.")
    by_views = sorted(rows, key=lambda r: -r["views"])
    if len(by_views) >= 6:
        out.append("MORE LIKE: " + "; ".join(r["title"][:60] for r in by_views[:3])
                   + ". LESS LIKE: " + "; ".join(r["title"][:60] for r in by_views[-3:]) + ".")
    return out


def report(raw, rows, rl):
    today = dt.date.today().isoformat()
    tot = sum(s["views"] for s in raw.get("sources", [])) or 1
    lines = [f"# Growth check, {CHANNEL}, {today}", "", f"Window: {raw.get('window')}", "",
             "## Changes for the next videos", ""] + [f"- {x}" for x in rl] + ["", "## Where views came from", ""]
    for s in raw.get("sources", [])[:8]:
        lines.append(f"- {SOURCE_NAMES.get(s['insightTrafficSourceType'], s['insightTrafficSourceType'])}: "
                     f"{s['views']:,} ({s['views'] / tot:.0%})")
    if not raw.get("impressions"):
        lines.append(f"- Impressions/click rate: not offered by the API here ({raw.get('impressions_note', '')[:80]})")
    tr = raw.get("trend", [])
    if tr:
        wk = lambda xs: sum(x["views"] for x in xs)
        lines += ["", f"Views last 7 days {wk(tr[-7:]):,} vs the 7 before {wk(tr[-14:-7]):,}; "
                      f"subscribers gained in 28 days {sum(x['subscribersGained'] for x in tr)}."]
    lines += ["", "## Videos 2+ days old (misses = targets not met)", "",
              "| Video | Days | Views | Stayed % | Watched % | Shares/1k | Misses |", "|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: r["age_days"]):
        lines.append(f"| {r['title'][:48]} | {r['age_days']} | {r['views']:,} | {r.get('stayed_pct', '')} | "
                     f"{r['averageViewPercentage']} | {r['shares_per_1k']} | {', '.join(r['misses']) or 'none'} |")
    p = ROOT / "research" / "growth" / f"{today}_{CHANNEL}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


# 30 Nov 2026 council experiments (research/council/2026-11-30.md). `titles` are matched against history titles, so a
# video joins its experiment the moment it is published; judged once every listed video is 48 h old.
EXPERIMENTS = {
    "main": {"name": "consequence-first opening", "started": "2026-11-30", "needs": 3,
             "titles": ["Straw", "Window Glass", "Steel Spoon"],
             "pass": {"stayed_pct": 55.0, "averageViewPercentage": 70.0}},
    "hi": {"name": "Hindi Shorts 23-28 s instead of 38-40 s", "started": "2026-11-30", "needs": 3,
           "titles": ["स्ट्रॉ", "शीशे", "चम्मच"],
           "pass": {"stayed_pct": 55.0, "averageViewPercentage": 65.0}},
    "wiw": {"name": "no textbook titles, familiar physics", "started": "2026-11-30", "needs": 3,
            "titles": [], "after": "2026-12-01", "pass": {"stayed_pct": 45.0, "averageViewPercentage": 70.0}},
}


def judge(rows):
    ex = EXPERIMENTS.get(CHANNEL)
    if not ex:
        return None
    if ex["titles"]:
        hits = [r for r in rows if any(t.lower() in r["title"].lower() for t in ex["titles"])]
    else:   # every video published from the start date (the writer reads the new rules from then on)
        hits = [r for r in rows if r.get("published", "") >= ex["after"]]
    out = {**ex, "videos": [r["title"] for r in hits]}
    if len(hits) < ex["needs"]:
        out["verdict"] = f"waiting ({len(hits)} of {ex['needs']} videos 2+ days old)"
        return out
    res = {k: round(st.median([r[k] for r in hits if r.get(k) is not None]), 1) for k in ex["pass"]}
    ok = all(res[k] >= v for k, v in ex["pass"].items())
    out["result"] = res
    out["verdict"] = ("PASS: keep this change for every next video" if ok else
                      "FAIL: the change alone did not lift the numbers; try the next lever")
    return out


def main():
    raw = pull()
    rows = score(raw)
    rl = rules(rows, raw.get("sources", []))
    exp = judge(rows)
    if exp:
        rl.append(f"EXPERIMENT ({exp['name']}): {exp['verdict']}")
    prev = read_json(DATA / "growth.json", {}) or {}
    hist = (prev.get("history") or [])[-60:]
    med = lambda k: round(st.median([r[k] for r in rows if r.get(k) is not None]), 1) if any(r.get(k) is not None for r in rows) else None
    today = dt.date.today().isoformat()
    hist = [h for h in hist if h.get("date") != today] + [{
        "date": today, "videos": len(rows), "views_28d": sum(s["views"] for s in raw.get("sources", [])),
        "stayed_med": med("stayed_pct"), "watched_med": med("averageViewPercentage"),
        "shares_per_1k_med": med("shares_per_1k"), "shares": sum(r["shares"] for r in rows)}]
    write_json(DATA / "growth.json", {"checked": today, "channel": CHANNEL, "targets": TARGET, "rules": rl,
                                      "experiment": exp, "sources": raw.get("sources", []), "videos": rows, "history": hist})
    p = report(raw, rows, rl)
    print(p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
