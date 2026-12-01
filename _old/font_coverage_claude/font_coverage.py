"""Check which fonts cover every character used in arabic-lines.json.
Usage: python font_coverage.py [folder_with_fonts_and_json]
Outputs: console report + font_coverage_report.md + font_coverage_report.csv
(.woff2 files need: pip install brotli)
"""
import json, sys, csv, unicodedata
from collections import Counter
from pathlib import Path
from fontTools.ttLib import TTFont

folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else folder
IGNORE = set(" \n\r\t")   # whitespace; most fonts handle via fallback/space

# ---- load text ----
data = json.loads((folder / "arabic-lines.json").read_text(encoding="utf-8"))
lines = {k: v["text"] for k, v in data.items()}
usage = Counter(ch for t in lines.values() for ch in t if ch not in IGNORE)
needed = set(usage)
line_chars = {k: {c for c in t if c not in IGNORE} for k, t in lines.items()}

def cname(ch):
    return unicodedata.name(ch, f"U+{ord(ch):04X}")

# ---- load fonts ----
fonts = {}
for p in sorted(folder.iterdir()):
    if p.suffix.lower() in (".ttf", ".otf", ".woff", ".woff2"):
        try:
            f = TTFont(p, fontNumber=0, lazy=True)
            cmap = set(f.getBestCmap().keys())
            fonts[p.name] = cmap
        except Exception as e:
            print(f"! could not read {p.name}: {e}")

# ---- analyse ----
rows = []
for name, cmap in fonts.items():
    missing = {c for c in needed if ord(c) not in cmap}
    bad_lines = [k for k, cs in line_chars.items() if any(ord(c) not in cmap for c in cs)]
    covered_pct = 100 * (len(needed) - len(missing)) / len(needed)
    rows.append(dict(font=name, missing=missing, n_missing=len(missing),
                     lines_ok=len(lines) - len(bad_lines), lines_bad=len(bad_lines),
                     pct=covered_pct,
                     occurrences=sum(usage[c] for c in missing)))
rows.sort(key=lambda r: (r["n_missing"], r["occurrences"]))

full = [r for r in rows if r["n_missing"] == 0]

md = []
md.append(f"# Font coverage report\n")
md.append(f"- Text lines: **{len(lines)}**")
md.append(f"- Unique characters used: **{len(needed)}**  (total {sum(usage.values())} chars)")
md.append(f"- Fonts checked: **{len(rows)}**\n")
md.append("## Fully covering fonts\n")
md.append("\n".join(f"- ✅ {r['font']}" for r in full) or "_None: no single font covers all text._")
md.append("\n## All fonts (best first)\n")
md.append("| Font | Char coverage | Lines fully OK | Missing chars |\n|---|---|---|---|")
for r in rows:
    m = " ".join(f"{c}(U+{ord(c):04X})" for c in sorted(r["missing"]))
    md.append(f"| {r['font']} | {r['pct']:.1f}% | {r['lines_ok']}/{len(lines)} | {m or '—'} |")

md.append("\n## Characters used in the text\n")
md.append("| Char | Code | Name | Count | Fonts missing it |\n|---|---|---|---|---|")
for ch, n in sorted(usage.items(), key=lambda x: ord(x[0])):
    miss = [r["font"] for r in rows if ch in r["missing"]]
    md.append(f"| {ch} | U+{ord(ch):04X} | {cname(ch)} | {n} | {len(miss)} |")

report = "\n".join(md)
(out_dir / "font_coverage_report.md").write_text(report, encoding="utf-8")
with open(out_dir / "font_coverage_report.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["font", "coverage_pct", "lines_ok", "lines_total", "missing_count", "missing_chars"])
    for r in rows:
        w.writerow([r["font"], f"{r['pct']:.1f}", r["lines_ok"], len(lines), r["n_missing"],
                    " ".join(f"U+{ord(c):04X}" for c in sorted(r["missing"]))])
print(report)
