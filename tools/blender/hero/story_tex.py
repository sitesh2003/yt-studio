"""Screens, signs and papers for the story Shorts (17 Dec 2026), drawn as HTML and photographed by headless Chrome, because
Blender's text and PIL here cannot join Devanagari letters properly. Nothing copies a real bank, app or bank note.

    python tools/blender/hero/story_tex.py      # -> yt-studio-assets/story/<name>.png
"""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT.parent / "yt-studio-assets" / "story"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FONT = (ROOT / "assets" / "fonts" / "Hind-Bold.ttf").as_uri()
CSS = f"""@font-face{{font-family:H;src:url('{FONT}')}}*{{box-sizing:border-box;margin:0}}
html,body{{width:100%;overflow:hidden;font-family:H,'Nirmala UI',sans-serif;font-weight:700}}
.c{{width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}"""


def sign(txt, bg, fg="#fff", size=200, sub=""):
    return (f'<div class="c" style="background:{bg};color:{fg}"><div style="font-size:{size}px;line-height:1.15">{txt}</div>'
            + (f'<div style="font-size:{int(size * .42)}px">{sub}</div>' if sub else "") + "</div>")


def day(n, on):
    return (f'<div class="c" style="background:{"#1f9d57" if on else "#f4efe4"};color:{"#fff" if on else "#3a3028"}">'
            f'<div style="font-size:330px;line-height:.95">{n}</div><div style="font-size:92px">{"दिन ✓" if on else "दिन"}</div></div>')


def cal(head, num, sub, col):
    return (f'<div style="height:100%;background:#fbf7ee;text-align:center;color:#2b2320">'
            f'<div style="background:{col};color:#fff;font-size:120px;padding:34px 0 18px">{head}</div>'
            f'<div style="font-size:560px;line-height:1.02;margin-top:30px;color:{col}">{num}</div>'
            f'<div style="font-size:100px;margin-top:-30px">{sub}</div></div>')


def row(a, b):
    return (f'<div style="display:flex;justify-content:space-between;border-bottom:4px solid #cfc6b4;padding:26px 0;font-size:54px">'
            f'<span>{a}</span><span style="color:#1b4f9c">{b}</span></div>')


def _note():
    """Our own story-bank 500 note: no emblem, portrait, signature or real bank name, so nobody can take it for money."""
    import math
    g = "".join(f'<ellipse cx="620" cy="270" rx="{60 + 11 * i}" ry="{210 - 6 * i}" transform="rotate({i * 15} 620 270)"/>' for i in range(12))
    w = "".join('<path d="M' + " ".join(f"{x},{40 + 26 * r + 9 * math.sin(x / 38 + r):.1f}" for x in range(0, 1241, 20)) + '"/>' for r in range(19))
    return (f'<svg width="1240" height="540" viewBox="0 0 1240 540" style="background:linear-gradient(100deg,#b9c4ae,#dfe3cf 45%,#b4c2b4)">'
            f'<g fill="none" stroke="#7f937e" stroke-width="2" opacity=".55">{w}</g><g fill="none" stroke="#4f6b58" stroke-width="3" opacity=".75">{g}</g>'
            '<rect x="16" y="16" width="1208" height="508" fill="none" stroke="#2f4a3c" stroke-width="10"/><rect x="34" y="34" width="1172" height="472" fill="none" stroke="#2f4a3c" stroke-width="3"/>'
            '<circle cx="620" cy="270" r="118" fill="#e9ecd9" stroke="#2f4a3c" stroke-width="6"/>'
            '<path d="M540 330h160v-18h-12v-70h12v-14l-80-50-80 50v14h12v70h-12zM566 242h22v70h-22zM609 242h22v70h-22zM652 242h22v70h-22z" fill="#2f4a3c" fill-rule="evenodd"/>'
            '<rect x="840" y="16" width="20" height="508" fill="#2f8f6a"/><g fill="#d9e6cf"><rect x="843" y="60" width="14" height="40"/><rect x="843" y="170" width="14" height="40"/><rect x="843" y="280" width="14" height="40"/><rect x="843" y="390" width="14" height="40"/></g>'
            '<g font-family="Nirmala UI,Arial" font-weight="700" fill="#21382c"><text x="70" y="190" font-size="150">₹500</text><text x="886" y="468" font-size="132">₹500</text>'
            '<text x="72" y="268" font-size="54">पाँच सौ</text><text x="896" y="120" font-size="44">कहानी बैंक</text><text x="72" y="470" font-size="40" font-family="Consolas">5KB 000500</text></g></svg>')


NOTE = _note()
T = {
    # best before vs use by (24 Dec 2026): no brand, no logo; the words on the packs are the ones printed on real Indian packs
    "pk_bisc": (800, 520, '<div class="c" style="background:linear-gradient(160deg,#e8a33b,#c4661c);color:#fff8e6;gap:10px">'
                '<div style="display:flex;gap:26px">' + "".join('<div style="width:150px;height:150px;border-radius:50%;background:#d9a35a;'
                'box-shadow:inset 0 0 0 10px #c98c43,0 8px 0 #8a4f14;display:grid;place-items:center;font-size:30px;color:#a06a2c">● ●<br>● ●</div>' for _ in range(3))
                + '</div><div style="font-family:Arial Black,Arial;font-size:96px;letter-spacing:6px">BISCUITS</div></div>'),
    "pk_paneer": (800, 600, '<div class="c" style="background:linear-gradient(#ffffff,#e8eef5);color:#1b4f9c;gap:8px">'
                  '<div style="width:520px;height:250px;border-radius:30px;background:#fbf6e8;box-shadow:inset 0 -14px 0 #efe4c8,0 6px 0 #c9bfa5"></div>'
                  '<div style="font-family:Arial Black,Arial;font-size:110px;letter-spacing:4px">PANEER</div>'
                  '<div style="font-family:Arial;font-size:44px;color:#4a5a70">KEEP REFRIGERATED</div></div>'),
    "lbl_bb": (700, 300, '<div class="c" style="background:#fff;color:#222;border:12px solid #222;font-family:Arial Black,Arial;white-space:nowrap;line-height:1.1">'
               '<div style="font-size:70px">BEST BEFORE</div><div style="font-size:76px;color:#8a5a2b">10 DEC 2026</div></div>'),
    "lbl_ub": (700, 300, '<div class="c" style="background:#fff;color:#c2261f;border:12px solid #c2261f;font-family:Arial Black,Arial;white-space:nowrap;line-height:1.1">'
               '<div style="font-size:96px">USE BY</div><div style="font-size:76px">22 DEC 2026</div></div>'),
    "cal_today": (700, 820, '<div style="height:100%;background:#fbf7ee;text-align:center;color:#2b2320;font-family:Arial Black,Arial">'
                  '<div style="background:#c2261f;color:#fff;font-size:120px;padding:26px 0 14px">DEC</div>'
                  '<div style="font-size:430px;line-height:1.05;color:#c2261f">24</div><div style="font-size:80px;margin-top:-10px">2026</div></div>'),
    "senses": (900, 420, sign('<span style="white-space:nowrap">👀 👃 👅</span>', "#fde68a", size=170)),
    "cold": (600, 600, sign("❄", "#2563eb", size=380)),
    # 25 Dec 2026 back-seat belt (make_story_sb.py): numbers only, so one render serves Hindi and English
    "sb_50": (600, 600, sign("50", "#1d4ed8", size=300, sub="km/h")),
    "sb_x2": (600, 600, sign("×2+", "#c2261f", size=270)),
    "sb_25": (600, 600, sign("−25%", "#1f9d57", size=210)),
    "sb_fine": (800, 600, sign("₹1,000", "#b45309", size=210, sub="194B")),
    "sb_sack": (600, 420, sign("60 KG", "#f3e3c3", fg="#7a4b12", size=170, sub="🌾")),
    "day1": (600, 600, sign("⏱ 24h", "#7a3aa8", size=150)),
    # 26 Dec 2026 kadhai oil (make_story_oil.py): numbers and pictures only, one texture serves both languages
    "oil_gauge": (800, 520, '<div style="height:100%;background:#fbf7ee;position:relative;overflow:hidden">'
                  '<div style="position:absolute;left:100px;top:90px;width:600px;height:600px;border-radius:50%;'
                  'background:conic-gradient(from 270deg,#1f9d57 0deg 45deg,#c2261f 45deg 180deg,transparent 180deg)"></div>'
                  '<div style="position:absolute;left:190px;top:180px;width:420px;height:420px;border-radius:50%;background:#fbf7ee"></div>'
                  '<div style="position:absolute;left:0;right:0;top:300px;text-align:center;font-size:150px;color:#2b2320">%</div>'
                  '<div style="position:absolute;left:186px;top:120px;font-size:64px;color:#1f9d57">25</div>'
                  '<div style="position:absolute;left:40px;top:400px;font-size:56px;color:#555">0</div>'
                  '<div style="position:absolute;right:20px;top:400px;font-size:56px;color:#555">100</div></div>'),
    "oil_fresh": (500, 600, sign("🌻", "#f2c230", size=330)),
    "oil_bio": (700, 600, sign("🛢️➜⛽", "#1f9d57", size=170)),
    "oil_3d": (600, 420, sign("3 ×", "#7a3aa8", size=210, sub="📅")),
    # 27 Dec 2026 family films (make_story_fam.py): numbers and symbols only, one texture serves both languages
    "lpg_ring": (1000, 260, '<div class="c" style="background:#c8c3b8;color:#222;font-size:200px;letter-spacing:12px;'
                 'font-family:Consolas,monospace">B-27</div>'),
    "lpg_q": (900, 620, '<div style="height:100%;background:#fbf7ee;display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:26px">'
              + "".join(f'<div class="c" style="background:{c};color:#fff;border-radius:22px"><div style="font-size:150px;line-height:1">{q}</div>'
                        f'<div style="font-size:60px">{m}</div></div>' for q, m, c in (("A", "1-3", "#7f8a96"), ("B", "4-6", "#c2261f"),
                                                                                      ("C", "7-9", "#7f8a96"), ("D", "10-12", "#7f8a96")))
              + "</div>"),
    "lpg_10": (900, 420, sign("10 ➜ 5 ➜ 5", "#1b4f9c", size=150, sub="📅")),
    "s1906": (700, 700, sign("1906", "#c2261f", size=250, sub="📞")),
    "reg_off": (600, 600, sign("⏻", "#1f9d57", size=360)),
    "no_sw": (600, 600, sign("💡", "#c2261f", size=300, sub="✕")),
    "no_ph": (600, 600, sign("📱", "#c2261f", size=300, sub="✕")),
    "window": (600, 600, sign("🪟", "#2f7fb8", size=320)),
    "upi_win": (540, 1080, '<div class="c" style="background:linear-gradient(#5b2a86,#22103a);color:#fff;gap:36px">'
                '<div style="font-size:150px">🎁</div><div style="font-size:120px">₹5,000</div>'
                '<div style="font-size:90px;letter-spacing:18px;background:#fff;color:#22103a;border-radius:20px;padding:10px 30px">PIN ●●●●</div></div>'),
    "upi_out": (540, 1080, '<div class="c" style="background:#fff;color:#c81e1e;gap:30px"><div style="font-size:150px">🏦</div>'
                '<div style="font-size:130px">−₹5,000</div><div style="font-size:140px">➜</div></div>'),
    "upi_in": (540, 1080, '<div class="c" style="background:#fff;color:#1f9d57;gap:30px"><div style="font-size:150px">🏦</div>'
               '<div style="font-size:130px">+₹500</div><div style="font-size:120px">✓</div></div>'),
    "upi_qr": (600, 600, '<div style="height:100%;background:#fff;padding:40px;display:grid;grid-template-columns:repeat(9,1fr);gap:6px">'
               + "".join('<div style="background:%s"></div>' % ("#111" if (i * 7 + i // 9 * 3) % 5 < 2 else "#fff") for i in range(81)) + "</div>"),
    "s1930n": (700, 700, sign("1930", "#c2261f", size=250, sub="📞")),
    "fr_zone": (900, 520, '<div style="height:100%;background:linear-gradient(90deg,#2f7fb8 0 18%,#c2261f 18% 82%,#e07a1f 82%);'
                'display:flex;align-items:center;justify-content:space-around;color:#fff;font-size:120px"><span>4°</span><span>🦠</span><span>60°</span></div>'),
    "fr_2h": (700, 520, sign("⏱ 2h", "#1f9d57", size=190)),
    "fr_1h": (700, 520, sign("32°C ➜ 1h", "#b45309", size=130)),
    "fr_ok": (600, 600, sign("❄️ ✓", "#2f7fb8", size=240)),
    # cooker and helmet films (27 Dec 2026): symbols and numbers only, one look for Hindi and English
    "ck_23": (600, 600, sign("⅔", "#1f9d57", size=330, sub="MAX")),
    "ck_12": (600, 600, sign("½", "#b45309", size=330, sub="🍚")),
    "ck_whistle": (600, 600, sign("💨", "#2f7fb8", size=300, sub="1")),
    "ck_plug": (600, 600, sign("🔩", "#5b6672", size=300, sub="2")),
    "ck_gasket": (600, 600, sign("⭕", "#c2261f", size=300, sub="3")),
    "ck_force": (600, 600, sign("✋", "#c2261f", size=300, sub="✕")),
    "ck_year": (700, 520, sign("📅 1", "#1b4f9c", size=170, sub="🔩 + ⭕")),
    "hel_isi": (600, 400, '<div class="c" style="background:#fff;color:#111"><div style="border:14px solid #111;padding:10px 40px;font-size:170px;letter-spacing:10px">ISI</div></div>'),
    "hel_isi_ok": (600, 400, '<div class="c" style="background:#fff;color:#111;gap:10px"><div style="border:14px solid #111;padding:4px 40px;font-size:140px;letter-spacing:10px">ISI</div>'
                   '<div style="font-size:64px;color:#1b4f9c">CM/L-XXXXXXX</div></div>'),
    "hel_2021": (700, 520, sign("JUN 2021", "#1b4f9c", size=130, sub="IS 4151")),
    "hel_fine": (700, 520, sign("₹1,000", "#c2261f", size=160, sub="+ 3 📅")),
    "hel_app": (540, 1080, '<div class="c" style="background:linear-gradient(#0f3d7a,#071d3d);color:#fff;gap:50px">'
                '<div style="font-size:120px">🔎</div><div style="font-size:66px;background:#fff;color:#071d3d;border-radius:16px;padding:16px 24px">CM/L-XXXXXXX</div>'
                '<div style="font-size:120px">🏷 ?</div></div>'),
    "hel_match": (700, 520, sign("🏷 = 🪖", "#1f9d57", size=150)),
    # burn first aid (28 Dec 2026): symbols and numbers only; the tube carries no brand
    "bn_tap": (700, 520, sign("🚰 20′", "#2f7fb8", size=170, sub="⏱")),
    "bn_ice": (600, 600, sign("🧊", "#c2261f", size=300, sub="✕")),
    "bn_oil": (600, 600, sign("🫗", "#c2261f", size=300, sub="✕")),
    "bn_butter": (600, 600, sign("🧈", "#c2261f", size=300, sub="✕")),
    "bn_paste": (600, 600, sign("🪥", "#c2261f", size=300, sub="✕")),
    "bn_ring": (600, 600, sign("💍", "#1b4f9c", size=300, sub="✋ ➜")),
    "bn_cloth": (600, 600, sign("🩹", "#1f9d57", size=300, sub="✓")),
    "bn_hosp": (600, 600, sign("🏥", "#c2261f", size=280, sub="⚡ 🧪")),
    "bn_tube": (900, 260, '<div style="height:100%;background:linear-gradient(90deg,#ffffff 0 62%,#d6e8f7 62% 70%,#ffffff 70%);'
               'display:flex;align-items:center;padding-left:60px;gap:26px"><div style="width:120px;height:120px;border-radius:50%;background:#2f7fb8"></div>'
               '<div style="width:300px;height:36px;border-radius:18px;background:#c2261f"></div></div>'),
    "tiles": (800, 800, '<div style="height:100%;background:#e9eef0;background-image:linear-gradient(#b9c3c7 6px,transparent 6px),'
              'linear-gradient(90deg,#b9c3c7 6px,transparent 6px);background-size:200px 200px"></div>'),
    # angithi Short (24 Dec 2026): no words on these, so one render serves the Hindi and the English video
    "call112": (540, 1080, '<div class="c" style="background:linear-gradient(#0f5132,#06281a);color:#fff;gap:40px">'
                '<div style="font-size:250px;line-height:1">112</div><div style="width:200px;height:200px;border-radius:50%;'
                'background:#22c55e;font-size:120px;line-height:200px">📞</div></div>'),
    "ache": (600, 600, sign("🤕", "#fde68a", size=330)),
    "dizzy": (600, 600, sign("😵‍💫", "#fecaca", size=330)),
    "sick": (600, 600, sign("🤢", "#bbf7d0", size=330)),
    "nox": (600, 600, sign("✕", "#c2261f", size=420)),
    "yes": (600, 600, sign("✓", "#1f9d57", size=420)),
    "call": (540, 1080, '<div class="c" style="background:linear-gradient(#26324a,#0c1220);color:#fff;gap:34px">'
             '<div style="font-size:54px;opacity:.85">फ़ोन आ रहा है</div><div style="width:230px;height:230px;border-radius:50%;background:#5b6b8c;'
             'font-size:170px;line-height:250px">?</div><div style="font-size:72px">अनजान नंबर</div></div>'),
    "debit": (900, 420, '<div style="height:100%;background:#fff;border-radius:0;padding:44px 54px;color:#222">'
              '<div style="font-size:50px;color:#777">बैंक का संदेश</div><div style="font-size:128px;color:#c81e1e;line-height:1.25">−₹20,000</div>'
              '<div style="font-size:62px">आपके खाते से निकले</div></div>'),
    "form": (800, 1080, '<div style="height:100%;background:#fdfbf4;padding:60px;color:#2b2320"><div style="font-size:84px;text-align:center;'
             'border-bottom:8px solid #1b4f9c;padding-bottom:16px;margin-bottom:24px">शिकायत</div>' + row("नाम", "सुधा") + row("नुकसान", "₹20,000")
             + row("कब हुआ", "आज") + row("1930 को बताया", "हाँ ✓") + row("शिकायत नंबर", "लिखा है ✓") + "</div>"),
    "slip": (900, 460, '<div class="c" style="background:#fff6c9;color:#2b2320;border:14px dashed #b98a1c"><div style="font-size:84px">शिकायत नंबर</div>'
             '<div style="font-size:120px;letter-spacing:14px;color:#1b4f9c">● ● ● ● ● ●</div><div style="font-size:60px">संभालकर रखें</div></div>'),
    "cal0": (900, 1080, cal("दिसंबर", "31", "2026", "#8a5a2b")),
    "cal1": (900, 1080, cal("जनवरी", "1", "2027", "#c2261f")),
    "s1930": (700, 700, sign("1930", "#c2261f", size=250, sub="हेल्पलाइन")),
    "sbank": (700, 700, sign("बैंक", "#1b4f9c", size=250, sub="शिकायत")),
    "bank": (1400, 380, sign("बैंक", "#1b4f9c", size=250)),
    "counter": (900, 200, sign("शिकायत काउंटर", "#f4efe4", "#1b4f9c", 110)),
    "ok": (700, 700, sign("✓", "#1f9d57", size=215, sub="सच्ची शिकायत")),
    "once": (700, 700, sign("1 बार", "#7a3aa8", size=190, sub="ज़िंदगी में")),
    "cash": (1240, 540, NOTE),
    "list": (900, 560, '<div style="height:100%;background:#071018;padding:34px;color:#39d98a;font-size:46px;line-height:1.5">'
             + "".join(f"<div>नंबर ●●●●●●{k} &nbsp; {t}</div>" for k, t in ((1, "उठाया नहीं"), (2, "काट दिया"), (3, "बात जारी…"), (4, "बाकी"), (5, "बाकी"), (6, "बाकी"))) + "</div>"),
    "art": (600, 760, '<div style="height:100%;background:#f3e3c3;position:relative"><div style="position:absolute;left:150px;top:120px;width:300px;'
            'height:300px;border-radius:50%;background:#e2762b"></div><div style="position:absolute;left:0;right:0;bottom:0;height:300px;background:#2f7f79;'
            'clip-path:polygon(0 40%,30% 0,55% 45%,78% 12%,100% 50%,100% 100%,0 100%)"></div></div>'),
}
for n_ in range(1, 6):
    T[f"d{n_}"] = (460, 460, day(n_, False))
    T[f"d{n_}on"] = (460, 460, day(n_, True))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        import sys
        only = sys.argv[1:]
        for name, (w, h, body) in T.items():
            if only and name not in only:
                continue
            page = Path(tmp) / f"{name}.html"
            page.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body><div style='width:{w}px;height:{h}px;overflow:hidden'>{body}</div>", encoding="utf-8")
            # a tall window, then cut: headless Chrome keeps part of the window height for itself
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/u",
                            "--allow-file-access-from-files", f"--window-size={max(w, 520)},{h + 200}", f"--screenshot={OUT / (name + '.png')}",
                            page.as_uri()], capture_output=True, timeout=90)
            from PIL import Image
            p = OUT / f"{name}.png"
            Image.open(p).convert("RGB").crop((0, 0, w, h)).save(p)
    print(len(list(OUT.glob("*.png"))), "textures in", OUT)


if __name__ == "__main__":
    main()
