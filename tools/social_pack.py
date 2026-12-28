"""Ready folder for Instagram Reels, Facebook Reels and WhatsApp Channel (owner, 28 Dec 2026: "why haven't we shared
these on insta and facebook ... or anywhere else", then "Open, I will do").

    python tools/social_pack.py            -> yt-studio-assets/social/<channel>/NN_<name>.mp4 + NN_<name>.txt

Each film goes in as the clean local file (no YouTube watermark, no licensed music), with a caption written for
Reels: the hook title, the share line, the what-to-do points, the source, 5 hashtags. A film with Veo footage says
so, and its .txt reminds the poster to switch on Meta's "AI info" label. Nothing is posted from here.
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "yt-studio-assets" / "social"
# most forwardable first: family safety, then money, then the rest; the cat films on their own page
ORDER = {
    "ever-thought-why": ["sb_rear", "lpg_code", "cooker_check", "upi_pin", "fridge_hot", "oil_kadhai", "helmet_isi"],
    "aakhir-kyun": ["fraud_five_days_hi", "lpg_code_hi", "cooker_check_hi", "upi_pin_hi", "fridge_hot_hi",
                    "helmet_isi_hi"],
    "cats": ["pet_box", "pet_blink", "pet_purr", "pet_tongue"],
}


def caption(name):
    d = ROOT / "research" / "hero" / name
    s = json.loads((d / "script.json").read_text(encoding="utf-8"))
    title = (s.get("title_options") or [name])[0]
    desc = (s.get("description") or "").strip()
    tags = ["#" + "".join(t.split()) for t in (s.get("tags") or [])[:5]]
    veo = any(sh.get("footage") == "veo" for sh in json.loads((d / "spec.json").read_text(encoding="utf-8"))["shots"])
    body = f"{title}\n\n{desc[:1600]}\n\n" + " ".join(tags)
    if veo:
        body += "\n\nSome scenes are AI-generated (labelled)."
    return body, veo


def main():
    for ch, names in ORDER.items():
        (OUT / ch).mkdir(parents=True, exist_ok=True)
        for k, name in enumerate(names, 1):
            mp4 = ROOT / "research" / "hero" / name / f"{name}.mp4"
            if not mp4.exists():
                print(f"skip {name}: no finished film yet")
                continue
            base = OUT / ch / f"{k:02d}_{name}"
            shutil.copy(mp4, base.with_suffix(".mp4"))
            text, veo = caption(name)
            note = ("POSTING NOTE: switch ON Meta's 'AI info' label for this one.\n\n" if veo else "")
            base.with_suffix(".txt").write_text(note + text, encoding="utf-8")
            print(f"{ch}/{base.name}: ready{' (AI label)' if veo else ''}")
    print(f"READY in {OUT}")


main()
