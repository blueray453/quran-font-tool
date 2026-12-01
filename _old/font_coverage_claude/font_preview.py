"""Generate a self-contained HTML preview of every font with a Quran surah,
a hadith, and a stress-test line taken from your own JSON.

Usage:  python font_preview.py [fonts_folder] [output.html]
Needs:  pip install fonttools brotli
Edit SAMPLES below to preview any other text. Fonts are embedded (base64),
so the HTML works offline and can be moved anywhere.
"""
import base64, html, json, sys
from pathlib import Path
from fontTools.ttLib import TTFont

folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out = Path(sys.argv[2] if len(sys.argv) > 2 else folder / "font_preview.html")

# Icon fonts etc. that have no Arabic letters are skipped automatically.
# NOTE: sample texts were typed from memory: verify against your mushaf/source.
SURAH_NAME = "سورة الفاتحة"
SURAH = [
    "بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ",
    "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَـٰلَمِينَ",
    "ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ",
    "مَـٰلِكِ يَوْمِ ٱلدِّينِ",
    "إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ",
    "ٱهْدِنَا ٱلصِّرَٰطَ ٱلْمُسْتَقِيمَ",
    "صِرَٰطَ ٱلَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ ٱلْمَغْضُوبِ عَلَيْهِمْ وَلَا ٱلضَّآلِّينَ",
]
HADITH_NAME = "حديث النيات"
HADITH = [
    "عَنْ أَمِيرِ الْمُؤْمِنِينَ أَبِي حَفْصٍ عُمَرَ بْنِ الْخَطَّابِ رَضِيَ اللَّهُ عَنْهُ قَالَ: "
    "سَمِعْتُ رَسُولَ اللَّهِ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ يَقُولُ:",
    "إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى، "
    "فَمَنْ كَانَتْ هِجْرَتُهُ إِلَى اللَّهِ وَرَسُولِهِ فَهِجْرَتُهُ إِلَى اللَّهِ وَرَسُولِهِ، "
    "وَمَنْ كَانَتْ هِجْرَتُهُ لِدُنْيَا يُصِيبُهَا أَوْ إِلَى امْرَأَةٍ يَنْكِحُهَا فَهِجْرَتُهُ إِلَى مَا هَاجَرَ إِلَيْهِ.",
]
# Stress test: a line from your JSON with waqf marks (key below), if present.
STRESS_KEY = "d002:1"
STRESS_FALLBACK = "إِنَّكَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ ۖ بِيَدِكَ الْخَيْرُ ۗ"

stress = STRESS_FALLBACK
jf = folder / "arabic-lines.json"
if jf.exists():
    stress = json.loads(jf.read_text(encoding="utf-8")).get(STRESS_KEY, {}).get("text", stress)

SAMPLES = [("Surah", SURAH_NAME, SURAH), ("Hadith", HADITH_NAME, HADITH),
           ("Stress test (your data)", STRESS_KEY, [stress])]
IGNORE = set(" \n\r\t:.،")  # punctuation is ignored in missing-glyph checks
MIME = {".ttf": ("font/ttf", "truetype"), ".otf": ("font/otf", "opentype"),
        ".woff": ("font/woff", "woff"), ".woff2": ("font/woff2", "woff2")}

fonts = []
for p in sorted(folder.iterdir(), key=lambda x: x.name.lower()):
    if p.suffix.lower() not in MIME:
        continue
    try:
        cmap = set(TTFont(p, fontNumber=0, lazy=True).getBestCmap())
    except Exception as e:
        print("skip", p.name, e); continue
    if 0x0627 not in cmap:        # no Arabic alef -> not an Arabic font
        print("skip (no Arabic):", p.name); continue
    fonts.append((p, cmap))

faces, cards = [], []
for i, (p, cmap) in enumerate(fonts):
    mime, fmt = MIME[p.suffix.lower()]
    b64 = base64.b64encode(p.read_bytes()).decode()
    faces.append(f"@font-face{{font-family:'F{i}';src:url(data:{mime};base64,{b64}) format('{fmt}');}}")
    blocks = []
    for label, title, lines in SAMPLES:
        text = " ".join(lines)
        missing = sorted({c for c in text if c not in IGNORE and ord(c) not in cmap})
        warn = ("<div class='warn'>⚠ missing glyphs: " +
                " ".join(f"<span class='m'>{html.escape(c)}</span> U+{ord(c):04X}" for c in missing) +
                "</div>") if missing else "<div class='ok'>✓ all characters present</div>"
        body = "".join(f"<p>{html.escape(l)}</p>" for l in lines)
        blocks.append(f"<div class='sample'><div class='lbl'>{label} · {html.escape(title)}</div>"
                      f"<div class='ar' style=\"font-family:'F{i}',serif\">{body}</div>{warn}</div>")
    cards.append(f"<section class='card' data-name='{html.escape(p.name.lower())}'>"
                 f"<h2>{html.escape(p.name)}</h2>{''.join(blocks)}</section>")

page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arabic font preview</title>
<style>
{chr(10).join(faces)}
:root{{--bg:#f6f5f1;--fg:#1d1d1b;--card:#fff;--mut:#6b6a64;--line:#e2e0d8;--ok:#2a7a3b;--bad:#b3261e;--fs:36px}}
@media(prefers-color-scheme:dark){{:root{{--bg:#16161a;--fg:#ece9e1;--card:#1f1f24;--mut:#9b998f;--line:#33333a;--ok:#6cc27f;--bad:#ff8a80}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}}
header{{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 20px;display:flex;gap:16px;flex-wrap:wrap;align-items:center}}
header h1{{font-size:17px;margin:0 8px 0 0}} input[type=search]{{padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg)}}
main{{max-width:1000px;margin:0 auto;padding:20px;display:grid;gap:18px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px}}
.card h2{{margin:0 0 10px;font-size:15px;font-family:ui-monospace,monospace}}
.sample{{border-top:1px solid var(--line);padding:12px 0}} .lbl{{color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.04em}}
.ar{{direction:rtl;text-align:right;font-size:var(--fs);line-height:2.1;margin:6px 0}} .ar p{{margin:0}}
.ok{{color:var(--ok);font-size:12px}} .warn{{color:var(--bad);font-size:13px}} .m{{font-size:20px;font-family:serif;background:rgba(179,38,30,.15);padding:0 4px;border-radius:4px}}
</style>
<header><h1>Arabic font preview ({len(fonts)} fonts)</h1>
<label>Size <input id="sz" type="range" min="20" max="72" value="36"> <span id="szv">36</span>px</label>
<input id="q" type="search" placeholder="Filter fonts…"></header>
<main id="list">{''.join(cards)}</main>
<script>
const r=document.getElementById('sz'),v=document.getElementById('szv');
r.oninput=()=>{{document.documentElement.style.setProperty('--fs',r.value+'px');v.textContent=r.value}};
document.getElementById('q').oninput=e=>{{const q=e.target.value.toLowerCase();
document.querySelectorAll('.card').forEach(c=>c.style.display=c.dataset.name.includes(q)?'':'none')}};
</script></html>"""
out.write_text(page, encoding="utf-8")
print(f"Wrote {out} ({out.stat().st_size/1e6:.1f} MB) with {len(fonts)} fonts")
