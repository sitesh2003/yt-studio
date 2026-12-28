"""Put a hero Short together (20 Nov 2026): rendered shot frames + graphics + captions + narration.

    python tools/blender/hero/compose.py <name> <frames_dir>

<frames_dir>/s0, s1, ... hold each shot's PNG frames from shots.py. The graphics are drawn per frame in
step with the 3D (the gauge fills exactly as the bones turn red), using the same curves shots.py keys.
Captions, voice polish, ducked music, loudness and the corner logo are the channel's own (agents/editor),
and sound and picture are made separately then joined by copying, as editor.render does (15 Nov rule).
"""
import json
import math
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from agents import editor          # noqa: E402
from agents.core import config     # noqa: E402

FPS = 30
W, H = 1080, 1920
YEL, WHITE, BLACK, RED, CYAN, GREEN = (255, 222, 0), (255, 255, 255), (0, 0, 0), (255, 50, 40), (80, 220, 255), (90, 230, 120)
CLEAR = 800   # graphics stay above this line; the captions own the band around 0.62 x height
# LONG VIDEOS (16:9): the graphics are drawn on the same tall canvas as a Short, then set as a side panel on the
# left of the wide frame (scaled PANEL[0], cropped from portrait y PANEL[1], placed at x PANEL[2]); every layout
# that passed its checks in the Shorts stays exactly as it was
LAND = {"on": False}
CARD_EVENTS = []     # (start_s, end_s, ass_text): chapter cards and source lines, added to the caption file


def g_chapter(d, f, n, shot):
    """Chapter card: the words are drawn by libass (see card_events); nothing in the picture layer."""
    return


def card_events(shot, t0, t1):
    """A chapter card (shot['chapter'] = [small line, title]) and a source line (shot['source']) for one shot."""
    font_ = config()["captions"]["font"]
    fw, fh = OW, OH
    big = fh / 1080.0
    out = []
    if shot.get("chapter"):
        small, title = shot["chapter"]
        if HINDI["on"]:                    # 28 Nov 2026: the Hindi film had English chapter cards
            small, title = _hindi_of(small) or small, _hindi_of(title) or title
        end = min(t1, t0 + float(shot.get("card_s", 3.2)))
        # 07 Dec 2026: a fixed 104 px title ran off both edges at 44+ characters (book_body chapters 3 and 5,
        # wiw_rain chapter 9). Measured ~0.42 x size per character in this font; shrink to fit 92% of the width.
        tsize = min(104 * big, 0.92 * fw / (0.46 * max(1, len(title))))
        out.append((t0, end, f"{{\\an5\\pos({fw // 2},{int(fh * 0.13)})\\fn{font_}\\fs{int(46 * big)}\\c&H0000E5FF&"
                             f"\\bord5\\shad0\\fad(350,350)}}{small}"))
        out.append((t0, end, f"{{\\an5\\pos({fw // 2},{int(fh * 0.23)})\\fn{font_}\\fs{int(tsize)}\\c&H00FFFFFF&"
                             f"\\bord7\\shad0\\fad(350,350)}}{title}"))
    if shot.get("note"):                   # 17 Dec 2026: a small line that is not a source ("fictional story, real rule")
        out.append((t0, t1, f"{{\\an2\\pos({fw // 2},{int(fh * 0.955)})\\fn{font_}\\fs{int(44 * fh / 1920)}\\c&H00FFFFFF&\\bord4\\shad0}}{shot['note']}"))
    if shot.get("source"):
        # 25 Dec 2026: a 40-character English source ran off the right edge of a portrait Short (bb_dates); measured
        # ~0.6 x size per character in this font, so shrink to fit 96% of the width.
        ssize = min(26 * big, 0.96 * fw / (0.62 * max(1, len("Source: " + shot["source"]))))
        out.append((t0 + 0.3, t1, f"{{\\an1\\pos({int(fw * 0.02)},{int(fh * 0.985)})\\fn{font_}\\fs{int(ssize)}"
                                  f"\\c&H00FFFFFF&\\bord3\\shad0\\alpha&H30&\\fad(300,300)}}Source: {shot['source']}"))
    return out
OW, OH = W, H
PANEL = (0.6, 60, 30)
FONT = str(ROOT / "assets" / "fonts" / "ArchivoBlack-Regular.ttf")
_F = {}


def font(size):
    if size not in _F:
        _F[size] = ImageFont.truetype(FONT, size)
    return _F[size]


# ---------------------------------------------------------------- Hindi labels (owner, 22 Nov 2026)
# "Hindi means only Hindi: English words in between, never a phrase or a sentence." On the Hindi channel every
# on-screen label is Hindi (Devanagari; single English words allowed). PIL here cannot shape Devanagari (no raqm),
# so Hindi labels are written into the caption file and drawn by libass in the channel's own Hindi font.
HI_LABELS = {
    # long film (23 Nov 2026)
    'JANE AND PETEY': 'Jane और Petey',
    'about 13 and 15 years old': 'क़रीब 13 और 15 साल के',
    'SUE': 'Sue',
    'about 12 m long': 'क़रीब 12 m लंबा',
    '~8 TONNES': '~8 tonne',
    '= about 6 small cars': '= क़रीब 6 छोटी गाड़ियां',
    "SUE'S SKULL": 'Sue की खोपड़ी',
    '~1.4 m long': '~1.4 m लंबी',
    'SCALY SKIN': 'पपड़ीदार खाल',
    'neck, hips and tail': 'गर्दन, कूल्हे और पूंछ',
    'LIKE AN ELEPHANT': 'हाथी जैसी चाल',
    'fast, but never airborne': 'तेज़, पर कभी हवा में नहीं',
    'BIG SMELL LOBES': 'सूंघने का बड़ा हिस्सा',
    'a nose for food': 'खाना सूंघने वाली नाक',
    'LOW SOUNDS': 'गहरी आवाज़ें',
    'heard from far away': 'दूर से सुनाई देतीं',
    '~30 cm TEETH': '~30 cm के दांत',
    'root and all': 'जड़ समेत',
    'BITE MARKS': 'दांतों के निशान',
    'on a Triceratops hip': 'Triceratops के कूल्हे पर',
    'ABOUT 1 m': 'क़रीब 1 m',
    'two clawed fingers': 'पंजे वाली दो उंगलियां',
    "+ THINKING DISTANCE": "+ सोचने की दूरी", "+2 kg EVERY DAY": "हर दिन +2 kg", "30-50% BONE": "30-50% हड्डी",
    "= 1/2 x MASS x SPEED\u00b2": "= 1/2 × वज़न × speed\u00b2", "= ONE BITE": "= एक bite", "BITE FORCE": "Bite की ताकत",
    "BONE": "हड्डी पर", "STRESS": "दबाव", "Bela Barenyi": "बेला बारेनी", "CAR": "गाड़ी", "CARS": "गाड़ियां",
    "CHANGE IN SPEED x MASS": "speed का बदलाव × वज़न", "COMPUTER MODEL": "कंप्यूटर मॉडल", "COULDN'T": "दौड़ नहीं",
    "RUN?": "सकता था?", "FAR LESS": "बहुत कम", "FIRST PRODUCTION CAR: 1959": "पहली production car: 1959",
    "FORCE =": "force =", "FORCE ON YOU": "तुम पर force", "FOSSIL POOP": "Fossil potty",
    "LEG MUSCLE NEEDED": "ज़रूरी leg muscle", "MORE TIME = LESS FORCE": "ज़्यादा time = कम force",
    "MOVING ENERGY": "चलने की energy", "NEWTON'S SECOND LAW": "Newton का second law", "PATENTED 1952": "1952 में patent",
    "PRESSURE AT THE TOOTH TIP": "दांत की नोक पर दबाव", "SAME CAR": "वही car", "SAME SPEED": "वही speed",
    "SEVERAL TONNES": "कई tonne", "SHATTERS BONE": "हड्डी चूर", "STIFF vs FOLDING": "सख़्त vs पिचकने वाली",
    "T. REX HAD": "T. rex के पास था", "T. REX": "T. rex", "TIME TO STOP": "रुकने का time", "TIME": "time",
    "TOP SPEED": "Top speed", "likely from a T. rex": "शायद T. rex की", "of its whole body": "पूरे शरीर का",
    "the car keeps going": "car चलती रहती है", "while you react": "जब तक तुम react करते हो",
    "BONE BY BONE": "हड्डी दर हड्डी", "MUSCLE BY MUSCLE": "मांसपेशी दर मांसपेशी", "JAW MUSCLES": "जबड़े की muscles",
    "FEET": "पैर", "SHINS": "पिंडलियां", "THIGHS": "जांघें", "HIPS": "कूल्हे", "SPINE": "रीढ़", "RIBS": "पसलियां",
    "NECK": "गर्दन", "SKULL + TEETH": "खोपड़ी + दांत", "TAIL": "पूंछ", "ARMS": "हाथ", "THIGH MUSCLES": "जांघ की muscles",
    "CALF MUSCLES": "पिंडली की muscles", "TAIL-TO-THIGH MUSCLE": "पूंछ से जांघ तक muscle",
    "SCANNING...": "Scan हो रहा है...", "BONES + MUSCLES": "हड्डियां + muscles",
    "MORE THAN 2x": "2 गुना से ज़्यादा", "4x THE DISTANCE": "4 गुना दूरी", "2x THE DISTANCE": "2 गुना दूरी",
    "2x SPEED": "2 गुना speed", "4x ENERGY": "4 गुना energy", "4x BRAKING DISTANCE": "4 गुना braking दूरी",
    "HOW FAR IT MAY HAVE SEEN": "वो कितनी दूर देख पाता", "T. REX (estimate)": "T. rex (अनुमान)", "PEOPLE": "इंसान",
    "SALTWATER CROC (measured)": "खारे पानी का मगरमच्छ (नापा)", "T. REX (estimate)": "T. rex (अनुमान)",
    "SMALL DOG SIZE": "छोटे कुत्ते जितना", "a baby tyrannosaur": "एक baby tyrannosaur",
    "LONG, SLIM LEGS": "लंबी, पतली टांगें", "built for speed": "speed के लिए बनी",
    "SMALLER, QUICKER PREY": "छोटे, तेज़ शिकार", "the giants ignored": "जिन्हें बड़े छोड़ देते",
    "STANDING STILL?": "खड़े रहोगे?", "probably won't hide you": "शायद फिर भी दिख जाओगे",
    "REBUILT HEAD": "दोबारा बना सिर", "where each eye can look": "हर आंख कहां तक देखे",
    "55\u00b0 OVERLAP": "55\u00b0 overlap", "wider than a hawk's": "बाज़ से भी ज़्यादा", "DEPTH VISION": "Depth vision",
    "how far away you are": "तुम कितनी दूर हो", "LESS GRIP": "कम grip",
    "water gets between tyre and road": "tyre और सड़क के बीच पानी", "HALF THE GRIP": "आधी grip",
    "= TWICE THE DISTANCE": "= दोगुनी दूरी", "WORN TYRES": "घिसे हुए tyre", "can't push the water away": "पानी हटा नहीं पाते",
    "DRY": "सूखी", "WET": "गीली", "SAME ANIMAL": "एक ही जानवर", "very different weights": "वज़न बहुत अलग अलग",
    "LEG BONES SAY": "पैर की हड्डियां कहती हैं", "~34 tonnes = 23 cars": "~34 टन = 23 cars",
    "ANOTHER STUDY": "दूसरी study", "~18 tonnes = 12 cars": "~18 टन = 12 cars", "AIR SPACES": "हवा भरी जगहें",
    "in neck and back bones": "गर्दन और पीठ की हड्डियों में", "FASTER THAN SOUND?": "आवाज़ से तेज़?", "1997 COMPUTER MODEL": "1997 का computer model",
    "TAIL TIP (claimed)": "पूंछ का सिरा (दावा)", "SOUND": "आवाज़", "2022: REBUILT": "2022: दोबारा बनाई",
    "12 m of tail, section by section": "12 m पूंछ, हिस्सा हिस्सा", "FASTEST TAIL TIP (2022)": "सबसे तेज़ सिरा (2022)",
    "TAIL TIP": "पूंछ का सिरा", "HIGHWAY CAR": "Highway पर Car", "SPEED OF SOUND": "आवाज़ की रफ़्तार",
    "10x SLOWER": "10 गुना धीमा", "A WHIP TIP": "चाबुक जैसा सिरा", "would tear apart": "टूटकर बिखर जाता", "per tiny arm (estimate)": "हर छोटे हाथ में (अनुमान)",
    "WHAT ONE ARM MAY CURL": "एक हाथ कितना उठा पाता", "T. REX ARM (estimate)": "T. rex का हाथ (अनुमान)",
    "ONE ADULT": "एक बड़ा इंसान", "BICEPS": "Biceps", "worked out from the bones": "हड्डियों से पता चला",
    "ONE IDEA": "एक idea", "long arms get bitten": "लंबे हाथ काटे जाते", "SHORT + STRONG": "छोटे + मज़बूत",
    "out of the way of the teeth": "दांतों के रास्ते से दूर", "ARM MUSCLES": "हाथ की muscles", "STIFF": "सख़्त", "FOLDING": "पिचकने वाली",
}
HI_PATTERNS = [
    (r"^AGE (\d+)$", lambda m: f"उम्र {m.group(1)}"),
    (r"^stops in ~(\d+) m$", lambda m: f"~{m.group(1)} m में रुकी"),
    (r"^(\d+) SMALL CARS?$", lambda m: f"{m.group(1)} छोटी गाड़ी" if m.group(1) == "1" else f"{m.group(1)} छोटी गाड़ियां"),
]
HINDI = {"on": False}
CUR_FRAME = {"f": 0}
HI_EVENTS = {}      # (text, x, y, colour, anchor) -> {"frames": set, "size": max size}
FRAME_OFF = {"v": 0}


def _hindi_of(s_):
    if s_ in HI_LABELS:
        return HI_LABELS[s_]
    for pat, fn in HI_PATTERNS:
        m = re.match(pat, s_)
        if m:
            return fn(m)
    return None


def _ass_colour(rgb):
    r, g, b = rgb[:3]
    return f"&H00{b:02X}{g:02X}{r:02X}"


def hindi_label_events():
    """The Hindi labels as caption-file lines: one line per unbroken run of frames."""
    out = []
    an = {"mm": 5, "lm": 4, "rm": 6}
    font = config()["captions"]["font"]
    for (txt, x, y, col, anc), v in HI_EVENTS.items():
        fr = sorted(v["frames"])
        runs, start = [], fr[0]
        for a_, b_ in zip(fr, fr[1:] + [None]):
            if b_ is None or b_ != a_ + 1:
                runs.append((start, a_))
                if b_ is not None:
                    start = b_
        for f0, f1 in runs:
            sz = v['size'] * (1.3 if len(txt) <= 16 else 1.12 if len(txt) <= 24 else 1.0)
            px, py = x, y
            if LAND["on"]:                 # same place in the side panel as the drawn graphics
                ps, cy_, x_ = PANEL
                px, py, sz = x * ps + x_, y * ps - cy_, sz * ps
            out.append(f"Dialogue: 2,{editor._ass_time((f0 - 1) / FPS)},{editor._ass_time(f1 / FPS)},Cap,,0,0,0,,"
                       f"{{\\an{an.get(anc, 5)}\\pos({int(px)},{int(py)})\\fn{font}\\fs{int(sz)}"
                       f"\\c{_ass_colour(col)}\\bord6\\shad0}}{txt}")
    return out


def text(d, xy, s, size, fill=WHITE, anchor="mm", stroke=10):
    if size < 4:
        return
    # "₹" too (24 Dec 2026): the Latin title font has no rupee sign, so "−₹20,000" printed a box.
    if HINDI["on"] and (re.search(r"[A-Za-z]{2,}", s) or "₹" in s) and not re.fullmatch(r"[\d\s~.,+%x=\-]*(km/h|km|kg|m|N|%)?", s):
        h_ = _hindi_of(s)
        if h_ is not None:                # drawn later by libass, in the Hindi font
            k_ = (h_, xy[0], xy[1], tuple(fill), anchor)
            v_ = HI_EVENTS.setdefault(k_, {"frames": set(), "size": 0})
            v_["frames"].add(CUR_FRAME["f"] + FRAME_OFF["v"])
            v_["size"] = max(v_["size"], size)
            return
    d.text(xy, s, font=font(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=BLACK)


def lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def pop(f, f0, dur=6):
    """0 -> 1.15 -> 1 scale for a label appearing at frame f0."""
    t = (f - f0) / dur
    if t < 0:
        return 0.0
    return 1.0 + 0.15 * math.sin(min(1.0, t) * math.pi) if t < 1 else 1.0


# ---------------------------------------------------------------- one drawer per template
def g_run_at_camera(d, f, n, shot):
    hold = int(shot.get("freeze_s", 0.5) * FPS)
    f0 = n - hold
    if f >= f0:
        s = pop(f, f0, 5)
        text(d, (W / 2, H * 0.30), "COULDN'T", int(150 * s), RED, stroke=12)
        text(d, (W / 2, H * 0.30 + 165 * s), "RUN?", int(190 * s), WHITE, stroke=14)


def g_size_tower(d, f, n, shot):
    cars = shot.get("cars", 6)
    step = max(4, int((n * 0.75) / cars))
    landed = sum(1 for i in range(cars) if f >= 1 + i * step + 6)
    if landed:
        s = pop(f, 1 + (landed - 1) * step + 6, 5)
        text(d, (W * 0.30, H * 0.20), str(landed), int(220 * s), YEL, stroke=14)
        text(d, (W * 0.30, H * 0.20 + 150), "CAR" if landed == 1 else "CARS", 90, WHITE)
    if landed == cars:
        f1 = 1 + (cars - 1) * step + 12
        if f >= f1:
            s = pop(f, f1, 6)
            text(d, (W * 0.70, H * 0.20 + 30), "= 1", int(110 * s), WHITE)
            text(d, (W * 0.70, H * 0.20 + 150), "T. REX", int(100 * s), YEL)


SPEC = {}
NICE = {"ARM": "ARM MUSCLES", "TAIL-TO-THIGH": "TAIL-TO-THIGH MUSCLE", "THIGH": "THIGH MUSCLES", "CALF": "CALF MUSCLES",
        "NECK": "NECK", "JAW": "JAW MUSCLES"}


def _groups_now(f, names, t0, t1):
    """The group that appeared last at frame f, on the same timetable shots.py uses."""
    n = len(names)
    cur = None
    for i, nm in enumerate(names):
        if f >= int(round((t0 + (t1 - t0) * i / max(1, n)) * FPS)) + 1:
            cur = (i, nm)
    return cur


def g_xray_scan(d, f, n, shot):
    c = SPEC["creature"]
    rv = shot.get("reveal") or {"bones": [0.3, n / FPS * 0.5], "muscles": [n / FPS * 0.5, n / FPS * 0.85]}
    text(d, (W / 2, 330), "COMPUTER MODEL", 72, CYAN, stroke=9)
    mg = shot.get("muscle_groups") or c["muscle_groups"]
    bg = shot.get("bone_groups") or c["bone_groups"]
    mus = _groups_now(f, mg, *rv["muscles"])
    bone = _groups_now(f, bg, *rv["bones"])
    if mus:
        i, nm = mus
        head, col, total = ("JAW MUSCLES" if mg == ["JAW"] else "MUSCLE BY MUSCLE"), (255, 110, 120), len(mg)
    elif bone:
        i, nm = bone
        head, col, total = "BONE BY BONE", WHITE, len(bg)
    else:
        return
    text(d, (W / 2, 420), head, 58, col, stroke=8)
    p = (i + 1) / total                   # progress through this list
    d.rounded_rectangle([W / 2 - 300, 470, W / 2 + 300, 486], 8, fill=(20, 40, 60))
    d.rounded_rectangle([W / 2 - 300, 470, W / 2 - 300 + int(600 * p), 486], 8, fill=col)
    label = "SKULL + TEETH" if nm == "SKULL" else NICE.get(nm, nm) if mus else nm
    text(d, (W / 2, 545), label, 64 if len(label) < 16 else 52, YEL, stroke=9)


def g_stress_run(d, f, n, shot):
    st = lerp(0.05, 1.0, (f - 1) / (n * 0.7 - 1))
    x0, y0, y1, w = W - 190, 330, 1050, 90          # vertical gauge on the right
    d.rounded_rectangle([x0 - 8, y0 - 8, x0 + w + 8, y1 + 8], 20, fill=BLACK)
    d.rounded_rectangle([x0, y0, x0 + w, y1], 14, fill=(30, 30, 30))
    top = y1 - (y1 - y0) * st
    col = GREEN if st < 0.45 else YEL if st < 0.8 else RED
    d.rounded_rectangle([x0, top, x0 + w, y1], 14, fill=col)
    d.line([x0 - 20, y0 + (y1 - y0) * 0.15, x0 + w + 20, y0 + (y1 - y0) * 0.15], fill=WHITE, width=6)
    text(d, (x0 + w / 2, y0 - 120), "BONE", 52, WHITE, stroke=8)
    text(d, (x0 + w / 2, y0 - 60), "STRESS", 52, WHITE, stroke=8)
    if st > 0.85:
        blink = (f // 4) % 2 == 0
        text(d, (x0 - 230, y0 + (y1 - y0) * 0.15), "BREAK!", 110, RED if blink else WHITE, stroke=12)


g_stress = g_stress_run          # long-film spec names the overlay "stress"


def g_muscle_needed(d, f, n, shot):
    g0, g1, g2, g3 = (n * p for p in (0.08, 0.35, 0.68, 0.88))
    grow = ease((f - g0) / (g1 - g0)) if f < g2 else 1 - ease((f - g2) / (g3 - g2))
    x0, x1, y = 90, W - 90, 330
    text(d, (W / 2, y - 80), "LEG MUSCLE NEEDED", 64, WHITE, stroke=9)
    d.rounded_rectangle([x0 - 8, y - 8, x1 + 8, y + 78], 20, fill=BLACK)
    d.rounded_rectangle([x0, y, x1, y + 70], 14, fill=(40, 20, 25))
    need = 0.43
    d.rounded_rectangle([x0, y, x0 + (x1 - x0) * need * grow, y + 70], 14, fill=RED)
    if f >= g1 - 4:
        text(d, (x0 + (x1 - x0) * need + 30, y + 35), "40%+", 80, YEL, anchor="lm", stroke=10)
        text(d, (W / 2, y + 150), "of its whole body", 54, WHITE, stroke=8)
    if f >= g2 + (g3 - g2) * 0.5:
        s = pop(f, g2 + (g3 - g2) * 0.5, 6)
        text(d, (W / 2, 600), "T. REX HAD", int(84 * s), WHITE, stroke=11)
        text(d, (W / 2, 705), "FAR LESS", int(110 * s), YEL, stroke=12)


def g_speed_track(d, f, n, shot):
    kmh = shot["kmh"]
    cx, cy, r = W / 2, 520, 250
    d.ellipse([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12], fill=BLACK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(25, 25, 30))
    top = 100                                            # dial 0..100 km/h over 240 degrees
    for v in range(0, top + 1, 10):
        a = math.radians(210 - 240 * v / top)
        o, i_ = r - 15, r - (55 if v % 20 == 0 else 35)
        d.line([cx + o * math.cos(a), cy - o * math.sin(a), cx + i_ * math.cos(a), cy - i_ * math.sin(a)],
               fill=WHITE, width=7 if v % 20 == 0 else 4)
        if v % 20 == 0:
            text(d, (cx + (r - 95) * math.cos(a), cy - (r - 95) * math.sin(a)), str(v), 40, WHITE, stroke=0)
    shown = kmh * ease(f / (FPS * 0.8)) + (0.6 * math.sin(f / 3) if f > FPS * 0.8 else 0)
    a = math.radians(210 - 240 * shown / top)
    d.line([cx, cy, cx + (r - 40) * math.cos(a), cy - (r - 40) * math.sin(a)], fill=RED, width=14)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=RED)
    text(d, (cx, cy + 135), f"{round(shown)} km/h", 78, YEL, stroke=10)
    text(d, (cx, cy - r - 70), "TOP SPEED", 64, WHITE, stroke=9)


def g_race_pass(d, f, n, shot):
    s = pop(f, 3, 6)
    for k, (lbl, v, col) in enumerate((("T. REX", shot["kmh"], YEL), ("CAR", shot["car_kmh"], CYAN))):
        y = 300 + k * 170
        d.rounded_rectangle([70, y - 70, W - 70, y + 70], 30, fill=BLACK)
        text(d, (120, y), lbl, int(72 * s), col, anchor="lm", stroke=0)
        text(d, (W - 120, y), f"{v} km/h", int(80 * s), WHITE, anchor="rm", stroke=0)


def g_closeup_roar(d, f, n, shot):
    pass


def g_none(d, f, n, shot):
    pass


def _graph(d, f, n, curves, hit):
    """Force on the people inside against time. Both curves hold the same area (same change in speed):
    a stiff stop is a tall, narrow spike; a folding stop is low and wide."""
    x0, y0, x1, y1 = 110, 300, W - 90, 880
    d.rounded_rectangle([x0 - 30, y0 - 90, x1 + 30, y1 + 70], 26, fill=(0, 0, 0, 200))
    d.line([x0, y1, x1, y1], fill=WHITE, width=5)
    d.line([x0, y0, x0, y1], fill=WHITE, width=5)
    text(d, (x0 + 10, y0 - 50), "FORCE ON YOU", 46, WHITE, anchor="lm", stroke=0)
    text(d, (x1, y1 + 40), "TIME", 42, WHITE, anchor="rm", stroke=0)
    t = max(0.0, (f - hit) / (FPS * 1.2))          # the graph draws itself after the hit
    for width, colr, lbl in curves:
        height = 0.08 / width                        # area = height x width stays the same
        pts = []
        for i in range(0, 101):
            u = i / 100
            if u > t:
                break
            g = math.sin(math.pi * (u - 0.12) / width) if 0.12 <= u <= 0.12 + width else 0.0   # both start at impact
            pts.append((x0 + (x1 - x0) * u, y1 - (y1 - y0) * min(1.0, height) * g))
        if len(pts) > 1:
            d.line(pts, fill=colr, width=12, joint="curve")
        if t > 0.6:
            ly = max(y0 + 60, y1 - (y1 - y0) * min(1.0, height) * 0.6)
            text(d, (x0 + (x1 - x0) * (0.14 + width) + 20, ly), lbl, 46, colr, anchor="lm", stroke=7)


def g_same_speed(d, f, n, shot):
    s = pop(f, 4, 6)
    text(d, (W / 2, 330), "SAME CAR", int(90 * s), WHITE, stroke=11)
    text(d, (W / 2, 450), "SAME SPEED", int(90 * s), YEL, stroke=11)
    text(d, (W / 2, 590), "STIFF vs FOLDING", 66, CYAN, stroke=10)


def g_force_graph_rigid(d, f, n, shot):
    _graph(d, f, n, [(0.08, RED, "STIFF")], int(n * shot.get("hit_at", 0.25)))


def g_force_graph_both(d, f, n, shot):
    _graph(d, f, n, [(0.08, (235, 135, 125), "STIFF"), (0.5, CYAN, "FOLDING")], int(n * shot.get("hit_at", 0.25)) - 30)


def g_newton(d, f, n, shot):
    text(d, (W / 2, 300), "NEWTON'S SECOND LAW", 66, WHITE, stroke=9)
    s = pop(f, 10, 6)
    text(d, (W / 2, 450), "FORCE =", int(96 * s), YEL, stroke=11)
    text(d, (W / 2, 570), "CHANGE IN SPEED x MASS", int(58 * s), WHITE, stroke=9)
    d.line([160, 625, W - 160, 625], fill=WHITE, width=8)
    text(d, (W / 2, 690), "TIME TO STOP", int(64 * s), CYAN, stroke=9)
    if f > n * 0.55:
        s2 = pop(f, int(n * 0.55), 6)
        text(d, (W / 2, 780), "MORE TIME = LESS FORCE", int(66 * s2), YEL, stroke=10)


def g_history(d, f, n, shot):
    s = pop(f, 6, 6)
    text(d, (W / 2, 330), "PATENTED 1952", int(88 * s), WHITE, stroke=11)
    text(d, (W / 2, 440), "Bela Barenyi", int(58 * s), CYAN, stroke=8)
    if f > n * 0.5:
        s2 = pop(f, int(n * 0.5), 6)
        text(d, (W / 2, 590), "FIRST PRODUCTION CAR: 1959", int(60 * s2), YEL, stroke=9)


def g_cars_force(d, f, n, shot):
    """'like three small cars stacked on its teeth': the count as each car lands, then ONE BITE."""
    cars = shot.get("cars", 3)
    step = max(4, int((n * 0.75) / cars))
    landed = sum(1 for i in range(cars) if f >= 1 + i * step + 6)
    if landed:
        s = pop(f, 1 + (landed - 1) * step + 6, 5)
        text(d, (W / 2, 330), f"{landed} SMALL CAR{'S' if landed > 1 else ''}", int(96 * s), YEL, stroke=12)
    if landed == cars and f > n * 0.8:
        s = pop(f, int(n * 0.8), 6)
        text(d, (W / 2, 460), "= ONE BITE", int(110 * s), RED, stroke=12)


def g_bite_compare(d, f, n, shot):
    """Bars: the strongest bite ever measured (saltwater crocodile) against the T. rex estimate."""
    rows = shot["bars"]                    # [[label, newtons, colour-name], ...]
    top = max(v for _, v, _ in rows)
    text(d, (W / 2, 300), "BITE FORCE", 80, WHITE, stroke=10)
    for k, (lbl, v, col) in enumerate(rows):
        y = 430 + k * 210
        t0 = 6 + k * int(n * 0.28)
        grow = ease((f - t0) / (FPS * 0.9))
        if f < t0:
            continue
        colr = {"cyan": CYAN, "red": RED, "yellow": YEL}[col]
        text(d, (90, y), lbl, 54, colr, anchor="lm", stroke=8)
        d.rounded_rectangle([90, y + 45, 90 + int((W - 180) * v / top * grow), y + 125], 18, fill=colr)
        text(d, (W - 90, y + 85), f"{int(v * grow):,} N", 58, WHITE, anchor="rm", stroke=8)
    if f > n * 0.7:
        s = pop(f, int(n * 0.7), 6)
        text(d, (W / 2, 430 + len(rows) * 210 + 40), "MORE THAN 2x", int(96 * s), YEL, stroke=11)


def g_tooth_pressure(d, f, n, shot):
    st = lerp(0.1, 1.0, (f - n * 0.25) / (n * 0.5))
    x0, y0, x1 = 90, 330, W - 90
    text(d, (W / 2, y0 - 70), "PRESSURE AT THE TOOTH TIP", 58, WHITE, stroke=9)
    d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y0 + 78], 20, fill=BLACK)
    col = GREEN if st < 0.45 else YEL if st < 0.8 else RED
    d.rounded_rectangle([x0, y0, x0 + int((x1 - x0) * st), y0 + 70], 14, fill=col)
    if st > 0.85:
        blink = (f // 4) % 2 == 0
        text(d, (W / 2, y0 + 170), "SHATTERS BONE", 96, RED if blink else WHITE, stroke=12)


def g_coprolite(d, f, n, shot):
    text(d, (W / 2, 320), "FOSSIL POOP", 96, YEL, stroke=12)
    text(d, (W / 2, 420), "likely from a T. rex", 52, WHITE, stroke=8)
    if f > n * 0.6:
        s = pop(f, int(n * 0.6), 6)
        text(d, (W / 2, 560), "30-50% BONE", int(110 * s), WHITE, stroke=12)



STOP = set("a an the and or but so of to in on at by for from with as is are was were be been it its it's that this "
           "then than up out about into onto over".split())


def hero_captions(words, path):
    """21 Nov 2026, owner: the captions looked like they kept re-writing. Each card is at most TWO words,
    shown once for exactly as long as they are spoken (no word-by-word recolouring), the key word in yellow.
    Uses the channel's own caption style (font, outline, position), so Hindi keeps its font and shaping."""
    editor.captions([], path)                       # the channel's header and styles, no events
    head = path.read_text(encoding="utf-8")
    c, f = config()["captions"], config()["format"]
    norm = lambda w: re.sub(r"[^\w']", "", w.lower())
    cards, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]["start"] - w["end"] if i + 1 < len(words) else 9
        long_word = len(w["text"]) >= 9
        if len(cur) >= 2 or long_word or gap > 0.18 or w["text"].rstrip().endswith((".", ",", "?", "!", ";", ":", "\u0964")):
            cards.append(cur)
            cur = []
    if cur:
        cards.append(cur)
    lines = []
    for k, card in enumerate(cards):
        a = card[0]["start"]
        nxt = cards[k + 1][0]["start"] if k + 1 < len(cards) else card[-1]["end"] + 0.5
        b = nxt if nxt - card[-1]["end"] < 0.3 else card[-1]["end"] + 0.2
        keys = [g for g in card if norm(g["text"]) not in STOP]
        key = max(keys, key=lambda g: len(g["text"])) if keys else None
        txt = " ".join(("{\\c" + c["highlight"] + "}" + g["text"].upper() + "{\\c" + c["color"] + "}") if g is key
                       else g["text"].upper() for g in card)
        chars = sum(len(g["text"]) for g in card) + len(card) - 1
        size = int(c["size"] * 1.2)
        if chars > 11:
            size = max(int(c["size"] * 1.2 * 11 / chars), int(c["size"] * 0.75))
        lines.append(f"Dialogue: 0,{editor._ass_time(a)},{editor._ass_time(b)},Cap,,0,0,0,,"
                     f"{{\\pos({f['width'] // 2},{c['position_y']})\\fs{size}}}{txt}")
    path.write_text(head.rstrip("\n") + "\n" + "\n".join(lines) + "\n", encoding="utf-8")


def g_label(d, f, n, shot):
    """One or two lines of text from the spec, popped in: shot['label'] = ["LINE 1", "LINE 2"]."""
    s = pop(f, 4, 6)
    for k, line in enumerate(shot.get("label", [])):
        size = 96 if k == 0 else 70
        while size > 40 and font(size).getlength(line) > W - 140:     # always fits the width
            size -= 4
        text(d, (W / 2, 330 + k * 115), line, int(size * s), YEL if k == 0 else WHITE, stroke=11)


def g_grow(d, f, n, shot):
    a0, a1 = shot.get("ages", [14, 18])
    g0, g1 = n * 0.12, n * 0.85
    age = a0 + (a1 - a0) * ease((f - g0) / (g1 - g0))
    text(d, (W / 2, 320), f"AGE {age:.0f}", 120, YEL, stroke=13)
    text(d, (W / 2, 450), "+2 kg EVERY DAY", 80, WHITE, stroke=10)
    if f > g1:
        s = pop(f, int(g1), 6)
        text(d, (W / 2, 570), "SEVERAL TONNES", int(80 * s), CYAN, stroke=10)


def _brake_chips(d, shot, show_dist):
    sp = shot.get("speeds", [30, 60])
    dec = shot.get("decels") or [shot.get("decel", 7.0)] * len(sp)
    names = shot.get("lane_names") or [f"{kmh} km/h" for kmh in sp]
    for k, kmh in enumerate(sp):
        x = W * (0.27 + 0.46 * k)
        d.rounded_rectangle([x - 220, 255, x + 220, 395], 28, fill=BLACK)
        text(d, (x, 300), names[k], 62, YEL if k == 0 else CYAN if shot.get("lane_names") else RED, stroke=0)
        if show_dist:
            dist = (kmh / 3.6) ** 2 / (2 * dec[k]) + kmh / 3.6 * float(shot.get("react_s", 0.0))   # + thinking distance
            text(d, (x, 360), f"stops in ~{dist:.0f} m", 44, WHITE, stroke=0)


def g_brake_speeds(d, f, n, shot):
    _brake_chips(d, shot, False)


def g_brake_result(d, f, n, shot):
    sp = shot.get("speeds", [30, 60])
    dec = shot.get("decels") or [shot.get("decel", 7.0)] * len(sp)
    t_end = int(n * shot.get("brake_at", 0.3)) + int((max(v / 3.6 / a for v, a in zip(sp, dec)) + float(shot.get("react_s", 0.0))) * FPS)
    _brake_chips(d, shot, f > int(n * shot.get("brake_at", 0.3)) + 8)
    if f > t_end:
        s = pop(f, t_end, 6)
        text(d, (W / 2, 500), shot.get("result_text", "4x THE DISTANCE"), int(96 * s), RED, stroke=12)


def g_bars(d, f, n, shot):
    """Generic comparison bars: shot['bars'] = [[label, value, colour], ...], shot['unit'], shot['title']."""
    rows = shot["bars"]
    top = max(v for _, v, _ in rows)
    ttl, ts = shot.get("title", ""), 76
    while ts > 40 and font(ts).getlength(ttl) > W - 140:     # always fits the width
        ts -= 4
    text(d, (W / 2, 300), ttl, ts, WHITE, stroke=10)
    for k, (lbl, v, col) in enumerate(rows):
        y = 420 + k * 190
        t0 = 6 + k * int(n * 0.25)
        if f < t0:
            continue
        grow = ease((f - t0) / (FPS * 0.9))
        colr = {"cyan": CYAN, "red": RED, "yellow": YEL, "white": WHITE, "green": GREEN}[col]
        text(d, (90, y), lbl, 52, colr, anchor="lm", stroke=8)
        d.rounded_rectangle([90, y + 40, 90 + int((W - 180) * v / top * grow), y + 115], 18, fill=colr)
        text(d, (W - 90, y + 78), f"~{v:g} {shot.get('unit', '')}", 56, WHITE, anchor="rm", stroke=8)


def g_energy(d, f, n, shot):
    text(d, (W / 2, 300), "MOVING ENERGY", 84, WHITE, stroke=10)
    s = pop(f, 10, 6)
    text(d, (W / 2, 420), "= 1/2 x MASS x SPEED\u00b2", int(72 * s), YEL, stroke=10)


def g_four(d, f, n, shot):
    rows = [("2x SPEED", WHITE), ("4x ENERGY", YEL), ("4x BRAKING DISTANCE", RED)]
    for k, (t_, col) in enumerate(rows):
        f0 = 6 + k * int(n * 0.22)
        if f >= f0:
            s = pop(f, f0, 6)
            text(d, (W / 2, 320 + k * 120), t_, int(84 * s), col, stroke=11)


def g_react(d, f, n, shot):
    s = pop(f, 6, 6)
    text(d, (W / 2, 320), "+ THINKING DISTANCE", int(66 * s), YEL, stroke=10)
    text(d, (W / 2, 420), "the car keeps going", int(52 * s), WHITE, stroke=8)
    text(d, (W / 2, 485), "while you react", int(52 * s), WHITE, stroke=8)

def _no_overlap(path):
    """A caption ends no later than the next one starts (two lines were on screen together for 0.06 s)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = [i for i, l in enumerate(lines) if l.startswith("Dialogue: 0,")]
    tt = lambda x: sum(float(p_) * m for p_, m in zip(x.split(":"), (3600, 60, 1)))
    for a_, b_ in zip(idx, idx[1:]):
        pa, pb = lines[a_].split(",", 9), lines[b_].split(",", 9)
        if tt(pb[1]) < tt(pa[2]):
            pa[2] = pb[1]
            lines[a_] = ",".join(pa)
    lines = [l for l in lines if not (l.startswith("Dialogue: 0,")
                                     and tt(l.split(",", 9)[2]) <= tt(l.split(",", 9)[1]))]   # no empty captions
    path.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")


# ---------------------------------------------------------------- assembly
def run(cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True)


def main():
    name, frames = sys.argv[1], Path(sys.argv[2])
    d = ROOT / "research" / "hero" / name
    spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
    SPEC.update(spec)
    HI_LABELS.update(spec.get("hi_labels", {}))     # each video can carry its own label translations
    HINDI["on"] = (config()["channel"].get("language") or "en")[:2] == "hi"
    global OW, OH
    if spec.get("aspect") == "landscape":
        LAND["on"] = True
        OW, OH = 1920, 1080
    words = json.loads((d / "words.json").read_text(encoding="utf-8"))
    job = ROOT / "jobs" / f"_hero_compose_{name}"
    shutil.rmtree(job, ignore_errors=True)
    (job / "ov").mkdir(parents=True)
    shutil.copy(d / "voice.mp3", job / "voice.mp3")
    # 1) each shot's frames -> one clip; the clips joined
    segs, gf = [], 0
    for i, shot in enumerate(spec["shots"]):
        n = int(round(shot["seconds"] * FPS))
        src = frames / f"s{i}"
        clip = frames / f"s{i}.mp4"
        # 27 Nov 2026: a shot may be a packed clip (archive_frames.sh) or a clip reused from another film
        # (render once, publish many). A clip up to 15 frames short holds its last frame.
        if not (src.is_dir() and any(src.glob("*.png"))) and clip.exists():
            have = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=nb_frames", "-of", "csv=p=0", str(clip)],
                                      capture_output=True, text=True).stdout.strip() or 0)
            if spec.get("repaced") and have < n:
                # 28 Dec 2026 (owner: "our voice is really fast"): the voice was re-recorded slower (repace.py), so
                # the shot rendered at the old pace is stretched to its new length; no Blender re-render
                inp = ["-i", str(clip), "-vf", f"setpts={n / have:.5f}*PTS,fps={FPS},tpad=stop_mode=clone:stop=15"]
            elif have + 15 < n:
                raise SystemExit(f"shot {i}: clip has {have} of {n} frames")
            else:
                inp = ["-i", str(clip), "-vf", "tpad=stop_mode=clone:stop=15"]
        else:
            have = len(list(src.glob("*.png")))
            if spec.get("repaced") and 0 < have < n:
                inp = ["-framerate", str(FPS), "-i", str(src / "%05d.png"), "-vf",
                       f"setpts={n / have:.5f}*PTS,fps={FPS},tpad=stop_mode=clone:stop=15"]
            elif have < n:
                raise SystemExit(f"shot {i}: {have} of {n} frames rendered")
            else:
                inp = ["-framerate", str(FPS), "-i", str(src / "%05d.png")]
        if shot["kind"].startswith("st_"):                           # story films: richer colour, like a family cartoon
            rich = "eq=saturation=1.18"
            if "-vf" in inp:
                inp[inp.index("-vf") + 1] += "," + rich
            else:
                inp += ["-vf", rich]
        run(["ffmpeg", "-y", "-loglevel", "error", *inp,
             "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
             f"shot{i}.mp4"], job)
        segs.append(f"shot{i}.mp4")
        CARD_EVENTS.extend(card_events(shot, gf / FPS, (gf + n) / FPS))
        draw = globals()[f"g_{shot.get('overlay') or shot['kind']}"]
        FRAME_OFF["v"] = gf
        for f in range(1, n + 1):          # 2) the graphics, frame by frame, in step with the 3D
            CUR_FRAME["f"] = f
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw(ImageDraw.Draw(im), f, n, shot)
            if LAND["on"]:
                ps, cy_, x_ = PANEL
                sm = im.resize((int(W * ps), int(H * ps)), Image.LANCZOS).crop((0, cy_, int(W * ps), cy_ + OH))
                im = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
                im.paste(sm, (x_, 0), sm)
            im.save(job / "ov" / f"{gf + f:05d}.png", optimize=False, compress_level=1)
        gf += n
    (job / "list.txt").write_text("".join(f"file '{s}'\n" for s in segs), encoding="utf-8")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy",
         "visual.mp4"], job)
    # 3) captions in the channel's own style
    # 21 Nov 2026, owner: keep the channel's own caption lines (same wording and grouping), just SMALLER
    from agents.core import set_override
    cap = dict(config()["captions"])
    cap["size"] = int(cap["size"] * float(spec.get("caption_scale", 0.8)))
    ov_ = {"captions": cap}
    if LAND["on"]:          # the long-video caption band (as the weekly episodes had it)
        cap.update(size=int(70 * float(spec.get("caption_scale", 1.0))), position_y=955, words_per_line=5, outline=5)
        ov_["format"] = {"width": OW, "height": OH, "type": "long"}
    set_override(ov_)
    # the Hindi voice service sometimes reports a word starting before the previous one: keep times in order
    for i_ in range(1, len(words)):
        words[i_]["start"] = max(words[i_]["start"], words[i_ - 1]["start"] + 0.02)
        words[i_]["end"] = max(words[i_]["end"], words[i_]["start"] + 0.05)
    editor.captions(words, job / "captions.ass")
    set_override({})
    _no_overlap(job / "captions.ass")
    if CARD_EVENTS:
        cap = job / "captions.ass"
        lines_ = [f"Dialogue: 3,{editor._ass_time(a_)},{editor._ass_time(b_)},Cap,,0,0,0,,{t_}" for a_, b_, t_ in CARD_EVENTS]
        cap.write_text(cap.read_text(encoding="utf-8").rstrip("\n") + "\n" + "\n".join(lines_) + "\n", encoding="utf-8")
    if HINDI["on"] and HI_EVENTS:
        cap = job / "captions.ass"
        cap.write_text(cap.read_text(encoding="utf-8").rstrip("\n") + "\n" + "\n".join(hindi_label_events()) + "\n",
                       encoding="utf-8")
    shutil.copytree(ROOT / "assets" / "fonts", job / "fonts", dirs_exist_ok=True)
    # 4) sound on its own: polished voice + ducked music, levelled
    total = gf / FPS
    music = sorted((ROOT / "assets" / "music").glob("*.mp3"))
    vol = config()["music"]["volume"]
    voice_s = editor._dur(job / "voice.mp3")
    if music:
        random.seed(name)
        audio = (f"[0:a]{editor.VOICE_POLISH},apad,asplit=2[vo][key];[1:a]volume={vol}[m0];"
                 f"[m0][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=450[m];"
                 f"[vo][m]amix=inputs=2:duration=shortest:dropout_transition=0:normalize=0,"
                 f"atrim=0:{{total:.3f}},afade=t=out:st={{fade:.3f}}:d=0.9,{editor.LOUDNESS}[a]")
        ains = ["-i", "voice.mp3", "-stream_loop", "-1", "-i", str(random.choice(music))]
        audio = audio.format(total=total, fade=max(0.0, total - 0.9))
    else:
        audio, ains = f"[0:a]{editor.VOICE_POLISH},{editor.LOUDNESS}[a]", ["-i", "voice.mp3"]
    run(["ffmpeg", "-y", "-loglevel", "error"] + ains + ["-filter_complex", audio + ";[a]apad[ap]", "-map", "[ap]",
         "-t", f"{total:.3f}", "-c:a", "aac", "-b:a", "160k", "sound.m4a"], job)
    # 5) picture: 3D + graphics, scaled to 2K, captions and logo drawn crisp at full size
    f = config()["format"]
    k = max(1.0, float(f.get("upload_short_side", 1080)) / 1080)
    UW, UH = int(OW * k) // 2 * 2, int(OH * k) // 2 * 2
    own = config()["channel"].get("logo")
    logo = ROOT / own if own else ROOT / "assets" / "brand" / "logo-800.png"
    vin = ["-i", "visual.mp4", "-framerate", str(FPS), "-i", "ov/%05d.png"]
    chain = (f"[0:v][1:v]overlay=0:0:format=auto[g];[g]scale={UW}:{UH}:flags=lanczos,noise=alls=3:allf=t,"
             f"ass=captions.ass:fontsdir=fonts[c]")
    if logo.exists():
        vin += ["-i", str(logo)]
        size, pad = int(UW * 0.11), int(UW * 0.045)
        pos = f"{pad}:{int(UH * 0.06)}"
        if LAND["on"]:                     # the left side is the graphics panel: the mark goes top right
            size = int(UW * 0.055)
            pos = f"{UW - size - int(UW * 0.025)}:{int(UH * 0.04)}"
        chain += f";[2:v]scale={size}:-1,format=rgba,colorchannelmixer=aa=0.85[lg];[c][lg]overlay={pos}[v]"
    else:
        chain = chain.replace("[c]", "[v]")
    run(["ffmpeg", "-y", "-loglevel", "error"] + vin + ["-filter_complex", chain, "-map", "[v]", "-an",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "picture.mp4"], job)
    # 6) join by copying
    out = d / f"{name}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", "picture.mp4", "-i", "sound.m4a", "-map", "0:v", "-map", "1:a",
         "-c", "copy", "-shortest", "-movflags", "+faststart", str(out)], job)
    print(f"hero: {out} ({total:.1f}s picture, {voice_s:.1f}s voice)")


if __name__ == "__main__":
    main()
