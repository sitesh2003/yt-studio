"""Benchmark the LONG Shorts (1:20 to 3:00) the owner saves: what holds people for two minutes, beat by beat,
and what each would take to make (owner, 16 Dec 2026). Same method as benchmark_watch.py: Gemini watches the public URL.

    python tools/benchmark_long.py [video_id ...]     -> research/benchmark/long_shorts.json
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
from google import genai  # noqa: E402
from google.genai import types  # noqa: E402

OUT = ROOT / "research/benchmark/long_shorts.json"
IDS = ["5HIOZIAeQmA", "W5kUj9POqyk", "pMDq3HNGr4g", "3KWZcK8dxdA", "I5te7Q_j5Jg", "6POJ6QVVNLk"]
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash"]
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
ASK = """Watch AND listen to this whole YouTube Short. It is long for a Short, and I want to learn what holds viewers to the
end and what it takes to make one in the same class (original topics and pictures, not a copy). Describe only what is
really there; write "unsure" rather than guess. Return JSON only:
{"language": "", "duration_s": 0,
 "voice": {"kind": "human / AI / none", "style": "", "words_per_minute": 0},
 "first_3_seconds": "seen and heard", "hook_promise": "the question or stake that makes you stay",
 "beats": [{"from_s": 0, "to_s": 0, "what_happens": "", "new_question_or_twist": "what keeps you watching here",
            "visual": "what kind of picture: 3D scene / cutaway / filmed / AI video / chart / map / photo", "place_and_people": ""}],
 "open_loops": "how it raises a new question before closing the last one, with times",
 "average_shot_seconds": 0, "distinct_scenes": 0, "camera": "", "people_or_characters": "",
 "callouts_and_captions": "", "music_and_sfx": "", "look": "lighting, materials, realism, in two sentences",
 "how_made": "most likely tools, and why you think so", "ending": "", "share_reason": "why would someone send it on",
 "hardest_thing_to_match": "", "weaknesses": "", "science_claims": ["claims stated as fact, with any that look doubtful marked"]}"""
done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
for vid in sys.argv[1:] or IDS:
    if vid in done:
        continue
    for a in range(6):
        m = MODELS[a % len(MODELS)]
        try:
            r = client.models.generate_content(
                model=m, contents=types.Content(parts=[
                    types.Part(file_data=types.FileData(file_uri=f"https://www.youtube.com/watch?v={vid}")),
                    types.Part(text=ASK)]),
                config=types.GenerateContentConfig(response_mime_type="application/json"))
            done[vid] = json.loads(r.text) | {"_model": m}
            OUT.write_text(json.dumps(done, indent=1, ensure_ascii=False), encoding="utf-8")
            print("ok", vid, m, flush=True)
            break
        except Exception as e:  # noqa: BLE001
            print("retry", vid, m, str(e)[:140], flush=True)
            time.sleep(20)
