#!/usr/bin/env python3
"""
quran_script_report.py
Full comparison report for three Quran text scripts (Imlaei, Uthmani, IndoPak)
plus per-script font coverage for every font in a folder.

Usage:
    python quran_script_report.py [folder] [output_folder] [--no-fonts]

The folder must contain the three JSON files (names containing "imlaei",
"uthmani", "indopak") and, optionally, .ttf/.otf/.woff/.woff2 fonts.
JSON format: {"1:1": {"verse_key": "1:1", "text": "..."}, ...}

Outputs (in output_folder):
    script_report.html       full visual report (open in a browser)
    char_inventory.csv       every character, code point, counts per script
    font_coverage.csv        font x script coverage numbers
    verse_differences.csv    word-level differences between scripts
    summary.json             machine-readable summary

Needs: pip install fonttools brotli      (brotli only for .woff2)
--no-fonts skips font embedding in the HTML (smaller file, no live specimens).
"""
import argparse, base64, csv, difflib, html, json, re, sys, unicodedata as ud
from collections import Counter
from pathlib import Path

try:
    from fontTools.ttLib import TTFont
except ImportError:
    sys.exit("Missing dependency: pip install fonttools brotli")

SCRIPTS = ["imlaei", "uthmani", "indopak"]
LABEL = {"imlaei": "Imlaei", "uthmani": "Uthmani", "indopak": "IndoPak"}
PAIRS = [("uthmani", "imlaei"), ("uthmani", "indopak"), ("imlaei", "indopak")]
FONT_EXT = {".ttf": ("font/ttf", "truetype"), ".otf": ("font/otf", "opentype"),
            ".woff": ("font/woff", "woff"), ".woff2": ("font/woff2", "woff2")}
SPECIMEN_KEYS = ["1:1", "1:2", "1:5", "2:2", "2:255"]
SPECIMEN_FONTS_PER_SCRIPT = 6

# ---------------------------------------------------------------- helpers
def esc(x): return html.escape(str(x))
def cp(c): return f"U+{ord(c):04X}"

def cname(c):
    try: return ud.name(c)
    except ValueError:
        o = ord(c)
        return "PRIVATE USE (custom glyph code)" if 0xE000 <= o <= 0xF8FF else "UNNAMED"

def kind(c):
    o, cat = ord(c), ud.category(c)
    if 0xE000 <= o <= 0xF8FF: return "private-use"
    if cat in ("Zs", "Cf", "Cc", "Zl", "Zp"): return "invisible/format"
    if cat.startswith("M") or cat == "Lm" or 0x06D6 <= o <= 0x06ED: return "mark"
    if cat.startswith("N"): return "digit"
    if cat.startswith("L"): return "letter"
    return "symbol/punctuation"

def is_ignorable(c):  # whitespace / format controls: not needed as glyphs
    return ud.category(c) in ("Zs", "Cf", "Cc", "Zl", "Zp")

def load_scripts(folder):
    data = {}
    for p in sorted(folder.glob("*.json")):
        n = p.name.lower()
        for s in SCRIPTS:
            if s in n and s not in data:
                raw = json.loads(p.read_text(encoding="utf-8-sig"))
                data[s] = {k: v["text"] for k, v in raw.items()}
                data[s + "_file"] = p.name
    missing = [s for s in SCRIPTS if s not in data]
    if missing: sys.exit(f"Could not find JSON file(s) for: {', '.join(missing)}")
    return data

# Letters that differ between conventions only by spelling/shape are folded so
# the comparison looks at the consonant skeleton.
FOLD = {'ٱ':'ا','أ':'ا','إ':'ا','آ':'ا','ک':'ك','ڪ':'ك','ی':'ي','ى':'ي','ئ':'ي','ؤ':'و',
        'ۃ':'ة','ہ':'ه','ھ':'ه','ٮ':'ي','ﺎ':'ا','ے':'ي'}
def skeleton(text):
    out = []
    for c in ud.normalize("NFD", text):
        cat = ud.category(c)
        if cat.startswith("M") or cat in ("Lm", "Zs", "Cf", "Nd") or ord(c) >= 0xE000 and ord(c) <= 0xF8FF:
            continue
        if c in "\u0640۞۩ۖۗۘۙۚۛۜ": continue
        out.append(FOLD.get(c, c))
    return re.sub("[اءويى]", "", "".join(out))

def word_diffs(a_text, b_text):
    aw = [(w, skeleton(w)) for w in a_text.split()]; aw = [x for x in aw if x[1]]
    bw = [(w, skeleton(w)) for w in b_text.split()]; bw = [x for x in bw if x[1]]
    sm = difflib.SequenceMatcher(a=[x[1] for x in aw], b=[x[1] for x in bw], autojunk=False)
    return [(" ".join(w for w, _ in aw[i1:i2]), " ".join(w for w, _ in bw[j1:j2]))
            for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"]

# ---------------------------------------------------------------- text analysis
def analyse_text(D):
    A = {"stats": {}, "counters": {}}
    for s in SCRIPTS:
        t = D[s]; cnt = Counter(c for v in t.values() for c in v if not c.isspace() or c in "\u2002\u2003")
        cnt_all = Counter(c for v in t.values() for c in v)
        A["counters"][s] = cnt_all
        A["stats"][s] = {
            "verses": len(t),
            "words": sum(len(v.split()) for v in t.values()),
            "characters": sum(len(v) for v in t.values()),
            "unique_characters": len(cnt_all),
            "private_use_chars": sum(n for c, n in cnt_all.items() if kind(c) == "private-use"),
            "format_chars": sum(n for c, n in cnt_all.items() if kind(c) == "invisible/format" and c != " "),
            "verses_changed_by_NFC": sum(ud.normalize("NFC", v) != v for v in t.values()),
        }
    A["same_keys"] = set(D["imlaei"]) == set(D["uthmani"]) == set(D["indopak"])
    A["pairs"] = {}; A["diff_rows"] = []
    for a, b in PAIRS:
        diffverses = 0; chunks = 0; rows = []
        for k in D[a]:
            if k not in D[b]: continue
            if skeleton(D[a][k]) == skeleton(D[b][k]):
                continue          # same consonants (spacing differences are ignored)
            d = word_diffs(D[a][k], D[b][k])
            if d:
                diffverses += 1; chunks += len(d)
                rows += [(f"{LABEL[a]} vs {LABEL[b]}", k, x, y) for x, y in d]
        n = len(D[a])
        A["pairs"][f"{a}|{b}"] = {"identical_skeleton_verses": n - diffverses,
                                   "different_verses": diffverses, "different_word_chunks": chunks, "total": n}
        A["diff_rows"] += rows
    # character inventory
    allc = sorted(set().union(*[set(c) for c in A["counters"].values()]), key=ord)
    A["inventory"] = [{"char": c, "code": cp(c), "name": cname(c), "kind": kind(c),
                       **{s: A["counters"][s].get(c, 0) for s in SCRIPTS}} for c in allc]
    return A

CONVENTIONS = [
    ("0652", "Sukun ْ", "Silent-letter mark in Imlaei/Uthmani; IndoPak mostly uses U+06E1 instead"),
    ("06E1", "Small high dotless head of khah ۡ", "IndoPak's sukun"),
    ("0671", "Alef wasla ٱ", "Uthmani only: joining alef of ال, ابن, etc."),
    ("0670", "Superscript (dagger) alef ٰ", "Long ā written as a small mark (Uthmani/IndoPak) vs a full alef (Imlaei)"),
    ("0640", "Tatweel ـ", "Carrier for marks in Uthmani and IndoPak"),
    ("06E5", "Small waw ۥ", "Uthmani pronoun/extension mark"),
    ("06E6", "Small yeh ۦ", "Uthmani pronoun/extension mark"),
    ("0653", "Maddah above ٓ", "Madd sign (Uthmani, IndoPak)"),
    ("06E4", "Small high madda ۤ", "IndoPak's madd sign"),
    ("06DF", "Small high rounded zero ۟", "Uthmani silent-letter marker"),
    ("0656", "Subscript alef ٖ", "IndoPak vowel mark"),
    ("0657", "Inverted damma ٗ", "IndoPak vowel mark"),
    ("0615", "Small high tah ؕ", "IndoPak compulsory-stop marker"),
    ("0655", "Hamza below ٕ", "IndoPak"),
    ("0674", "High hamza ٴ", "IndoPak writes hamza as a separate letter"),
    ("0649", "Alef maksura ى", "Word-final ī/ā sometimes written with ى (Uthmani, IndoPak) vs ي (Imlaei)"),
    ("064A", "Arabic yeh ي", ""),
    ("06CC", "Farsi yeh ی", "IndoPak (Perso-Arabic letter)"),
    ("0643", "Arabic kaf ك", ""),
    ("06A9", "Keheh ک", "IndoPak (Perso-Arabic letter)"),
    ("0622", "Alef with madda آ", "Imlaei/IndoPak; Uthmani writes ا + maddah"),
    ("06DE", "Start of rub el hizb ۞", "Uthmani"),
    ("06E9", "Place of sajdah ۩", ""),
    ("200B", "Zero-width space", "IndoPak formatting characters"),
    ("200F", "Right-to-left mark", "IndoPak formatting characters"),
    ("FEFF", "Zero-width no-break space (BOM)", "IndoPak formatting characters"),
]

# ---------------------------------------------------------------- fonts
def load_fonts(folder):
    fonts = []
    for p in sorted(folder.iterdir(), key=lambda x: x.name.lower()):
        if p.suffix.lower() not in FONT_EXT: continue
        try:
            f = TTFont(p, fontNumber=0, lazy=True)
            cm = set()
            for t in f["cmap"].tables:
                if t.isUnicode(): cm.update(t.cmap)
            if not cm: cm = set(f.getBestCmap() or {})
            if 0x0627 not in cm: print("skip (no Arabic):", p.name); continue
            name = f["name"].getDebugName(4) or p.stem
            fonts.append({"path": p, "file": p.name, "name": name, "cmap": cm,
                          "gsub_arab": "GSUB" in f and any(s.ScriptTag == "arab" for s in f["GSUB"].table.ScriptList.ScriptRecord),
                          "pua": sum(1 for c in cm if 0xE000 <= c <= 0xF8FF),
                          "target": guess_target(p.name + " " + name)})
        except Exception as e:
            print("skip", p.name, e)
    return fonts

def guess_target(s):
    s = s.lower()
    if any(x in s for x in ("indopak", "indo-pak", "saleem", "nastaleeq", "alqalam", "al_qalam", "al qalam")): return "IndoPak"
    if any(x in s for x in ("uthman", "hafs", "kfgqpc", "quran", "digitalkhatt")): return "Uthmani"
    return "General Arabic"

def rank_key(r):
    want = "General Arabic" if r["script"] == "imlaei" else LABEL[r["script"]]
    match = 0 if r["target"] == want else 1
    return (-r["verses_ok"], r["missing_occurrences"], match, r["file"])

def coverage(fonts, A):
    res = []
    for s in SCRIPTS:
        cnt = A["counters"][s]
        need = {c: n for c, n in cnt.items() if not is_ignorable(c)}
        total_occ = sum(need.values())
        for f in fonts:
            cm = f["cmap"]
            missing = {c: n for c, n in need.items() if ord(c) not in cm}
            decomp, truly = {}, {}
            for c, n in missing.items():
                d = ud.normalize("NFD", c)
                if d != c and all(ord(x) in cm for x in d): decomp[c] = n
                else: truly[c] = n
            miss_occ = sum(truly.values())
            vfull = sum(all(ord(c) in cm or (c in decomp) or is_ignorable(c) for c in set(v)) for v in A["texts"][s].values())
            pct = 100 * (total_occ - miss_occ) / total_occ
            frac = vfull / len(A["texts"][s])
            if not truly: rating = "Full" if not decomp else "Full (via decomposition)"
            elif frac >= 0.99: rating = "Near-full"
            elif frac >= 0.5: rating = "Partial"
            else: rating = "Poor"
            res.append({"script": s, "file": f["file"], "font": f["name"], "target": f["target"],
                        "rating": rating, "unique_missing": len(truly), "missing_occurrences": miss_occ,
                        "occurrence_coverage_pct": round(pct, 3),
                        "verses_ok": vfull, "verses_total": len(A["texts"][s]),
                        "missing_chars": truly, "decomposable_chars": decomp})
    return res

# ---------------------------------------------------------------- output
def write_csvs(out, A, cov, fonts):
    with open(out / "char_inventory.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["char", "code", "name", "kind"] + SCRIPTS)
        for r in A["inventory"]:
            w.writerow([r["char"] if r["kind"] not in ("invisible/format",) else "", r["code"], r["name"], r["kind"]] + [r[s] for s in SCRIPTS])
    with open(out / "font_coverage.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["script", "font_file", "font_name", "font_targets", "rating", "occurrence_coverage_pct",
                    "verses_ok", "verses_total", "unique_missing", "missing_occurrences", "missing_chars", "decomposable_chars"])
        for r in cov:
            w.writerow([LABEL[r["script"]], r["file"], r["font"], r["target"], r["rating"], r["occurrence_coverage_pct"],
                        r["verses_ok"], r["verses_total"], r["unique_missing"], r["missing_occurrences"],
                        " ".join(f"{cp(c)}({n})" for c, n in r["missing_chars"].items()),
                        " ".join(f"{cp(c)}({n})" for c, n in r["decomposable_chars"].items())])
    with open(out / "verse_differences.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["comparison", "verse", "first_script_words", "second_script_words"])
        w.writerows(A["diff_rows"])

def build_html(D, A, cov, fonts, embed):
    stats, pairs = A["stats"], A["pairs"]
    face_css, fam = [], {}
    spec_fonts = {}
    if embed:
        for s in SCRIPTS:
            order = sorted([r for r in cov if r["script"] == s], key=rank_key)
            spec_fonts[s] = [r["file"] for r in order[:SPECIMEN_FONTS_PER_SCRIPT]]
        need = sorted({f for v in spec_fonts.values() for f in v})
        for i, fn in enumerate(need):
            p = next(x["path"] for x in fonts if x["file"] == fn)
            mime, fmt = FONT_EXT[p.suffix.lower()]
            fam[fn] = f"S{i}"
            face_css.append(f"@font-face{{font-family:'S{i}';src:url(data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}) format('{fmt}');}}")

    def table(headers, rows, cls=""):
        return (f"<div class='scroll'><table class='{cls}'><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) +
                "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")

    # overview
    ov = table(["Measure"] + [LABEL[s] for s in SCRIPTS], [
        ["Source file"] + [esc(D[s + "_file"]) for s in SCRIPTS],
        ["Verses"] + [f"{stats[s]['verses']:,}" for s in SCRIPTS],
        ["Words (space-separated tokens)"] + [f"{stats[s]['words']:,}" for s in SCRIPTS],
        ["Characters"] + [f"{stats[s]['characters']:,}" for s in SCRIPTS],
        ["Unique characters"] + [str(stats[s]["unique_characters"]) for s in SCRIPTS],
        ["Private-use (custom glyph) characters"] + [f"{stats[s]['private_use_chars']:,}" for s in SCRIPTS],
        ["Invisible/format characters"] + [f"{stats[s]['format_chars']:,}" for s in SCRIPTS],
        ["Verses that change under Unicode NFC"] + [f"{stats[s]['verses_changed_by_NFC']:,}" for s in SCRIPTS],
    ])
    # pair table
    pr = []
    for a, b in PAIRS:
        p = pairs[f"{a}|{b}"]
        pr.append([f"{LABEL[a]} vs {LABEL[b]}", f"{p['identical_skeleton_verses']:,} / {p['total']:,}",
                   f"{p['different_verses']:,}", f"{p['different_word_chunks']:,}"])
    pair_tbl = table(["Comparison", "Verses with identical consonant skeleton", "Verses that differ", "Differing word groups"], pr)
    # sample diffs
    samples = []
    for a, b in PAIRS:
        lab = f"{LABEL[a]} vs {LABEL[b]}"
        rows = [r for r in A["diff_rows"] if r[0] == lab][:12]
        samples.append(f"<h3>{lab}</h3>" + table(["Verse", LABEL[a], LABEL[b]],
                       [[esc(r[1]), f"<span class='ar'>{esc(r[2]) or '—'}</span>", f"<span class='ar'>{esc(r[3]) or '—'}</span>"] for r in rows]))
    # conventions
    inv = {r["code"].replace("U+", ""): r for r in A["inventory"]}
    crow = []
    for code, label, note in CONVENTIONS:
        r = inv.get(code)
        counts = [f"{r[s]:,}" if r else "0" for s in SCRIPTS]
        crow.append([f"U+{code}", esc(label)] + counts + [esc(note)])
    conv = table(["Code", "Feature"] + [LABEL[s] for s in SCRIPTS] + ["Note"], crow)
    # exclusive chars
    excl = []
    for s in SCRIPTS:
        others = [t for t in SCRIPTS if t != s]
        only = [r for r in A["inventory"] if r[s] > 0 and all(r[o] == 0 for o in others)]
        excl.append(f"<h3>Only in {LABEL[s]} ({len(only)} characters)</h3>" + table(
            ["Char", "Code", "Name", "Kind", "Count"],
            [[f"<span class='ar big'>{esc(r['char']) if r['kind'] != 'invisible/format' else '␣'}</span>", r["code"], esc(r["name"]), r["kind"], f"{r[s]:,}"] for r in only]))
    # inventory
    inv_tbl = table(["Char", "Code", "Name", "Kind"] + [LABEL[s] for s in SCRIPTS],
                    [[f"<span class='ar big'>{esc(r['char']) if r['kind'] != 'invisible/format' else '␣'}</span>", r["code"], esc(r["name"]), r["kind"]] +
                     [f"{r[s]:,}" for s in SCRIPTS] for r in A["inventory"]], "inv")
    # font coverage per script
    cov_sections = []
    badge = {"Full": "g", "Full (via decomposition)": "g", "Near-full": "y", "Partial": "o", "Poor": "r"}
    for s in SCRIPTS:
        rows = sorted([r for r in cov if r["script"] == s], key=rank_key)
        body = []
        for r in rows:
            miss = " ".join(f"<span class='ar'>{esc(c)}</span> {cp(c)}×{n}" for c, n in list(r["missing_chars"].items())[:8])
            if len(r["missing_chars"]) > 8: miss += f" … +{len(r['missing_chars']) - 8} more"
            dec = " ".join(f"<span class='ar'>{esc(c)}</span>" for c in r["decomposable_chars"])
            warn = ""
            f = next(x for x in fonts if x["file"] == r["file"])
            if f["pua"] > 100: warn = " <span class='tag'>many private-use glyphs</span>"
            body.append([f"<b>{esc(r['font'])}</b><div class='sub'>{esc(r['file'])}</div>{warn}", esc(r["target"]),
                         f"<span class='b {badge[r['rating']]}'>{esc(r['rating'])}</span>",
                         f"{r['occurrence_coverage_pct']:.2f}%", f"{r['verses_ok']:,}/{r['verses_total']:,}",
                         miss or "—", dec or "—"])
        cov_sections.append(f"<h3>{LABEL[s]} text</h3>" + table(
            ["Font", "Built for (name guess)", "Rating", "Characters covered", "Verses fully covered", "Missing characters (× occurrences)", "Missing but decomposable"], body))
    # specimens
    spec = ""
    if embed:
        for s in SCRIPTS:
            blocks = []
            for fn in spec_fonts[s]:
                lines = "".join(f"<div class='sl'><span class='vk'>{k}</span><div class='ar spec' style=\"font-family:'{fam[fn]}',serif\">{esc(D[s][k])}</div></div>" for k in SPECIMEN_KEYS)
                r = next(x for x in cov if x["script"] == s and x["file"] == fn)
                blocks.append(f"<div class='card'><div class='cap'>{esc(r['font'])} <span class='b {badge[r['rating']]}'>{esc(r['rating'])}</span></div>{lines}</div>")
            spec += f"<h3>{LABEL[s]} text: best-covering fonts</h3>" + "".join(blocks)
    else:
        spec = "<p class='muted'>Specimens skipped (--no-fonts).</p>"

    best = {s: sorted([r for r in cov if r["script"] == s], key=rank_key)[0] for s in SCRIPTS}
    cards = "".join(f"<div class='stat'><b>{esc(best[s]['font'])}</b><span>top font for {LABEL[s]}: {best[s]['verses_ok']:,}/{best[s]['verses_total']:,} verses fully covered ({esc(best[s]['rating'])})</span></div>" for s in SCRIPTS)

    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quran scripts &amp; font report</title><style>
{chr(10).join(face_css)}
:root{{--bg:#f6f5f1;--fg:#1d1d1b;--card:#fff;--mut:#6b6a64;--line:#e2e0d8;--g:#2a7a3b;--y:#9a7a00;--o:#b35a00;--r:#b3261e}}
@media(prefers-color-scheme:dark){{:root{{--bg:#16161a;--fg:#ece9e1;--card:#1f1f24;--mut:#9b998f;--line:#33333a;--g:#6cc27f;--y:#e0c24a;--o:#f0a050;--r:#ff8a80}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 20px 80px}}h1{{margin:0 0 4px}}h2{{margin:38px 0 8px;border-bottom:1px solid var(--line);padding-bottom:6px}}h3{{margin:22px 0 6px}}
.muted,.sub{{color:var(--mut)}}.sub{{font-size:12px}}.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:13px;background:var(--card)}}
th,td{{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}th{{position:sticky;top:0;background:var(--card);font-size:12px;color:var(--mut)}}
.ar{{font-family:'Noto Naskh Arabic','Amiri',serif;direction:rtl;unicode-bidi:isolate}}.big{{font-size:22px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin:14px 0}}.stat,.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.stat b{{display:block}}.stat span{{color:var(--mut);font-size:12px}}.b{{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;border:1px solid currentColor}}
.b.g{{color:var(--g)}}.b.y{{color:var(--y)}}.b.o{{color:var(--o)}}.b.r{{color:var(--r)}}.tag{{font-size:11px;color:var(--o);border:1px solid var(--o);border-radius:6px;padding:0 5px}}
.card{{margin:10px 0}}.cap{{font-weight:600;margin-bottom:4px}}.sl{{display:flex;gap:12px;align-items:baseline;border-top:1px solid var(--line)}}.vk{{color:var(--mut);font-size:12px;min-width:44px;direction:ltr}}
.spec{{font-size:30px;line-height:2.1;flex:1}}.note{{background:var(--card);border-left:4px solid var(--o);padding:10px 14px;border-radius:6px}}
input{{padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);margin:8px 0}}
</style><main>
<h1>Quran scripts &amp; font report</h1>
<p class="muted">Imlaei vs Uthmani vs IndoPak: {stats['imlaei']['verses']:,} verses each; same verse keys across all three files: <b>{'yes' if A['same_keys'] else 'NO'}</b>. {len(fonts)} Arabic fonts checked.</p>
<div class="stats">{cards}</div>

<h2>1. Overview</h2>{ov}

<h2>2. How different are the three scripts?</h2>
<p>Each verse was reduced to its consonant skeleton (marks, waqf signs, spaces and the letters alef/waw/yeh/hamza ignored, letter variants such as ک/ك and ٱ/ا folded), then compared word by word. This shows whether the <i>wording</i> differs, separately from the many mark conventions listed in section 3.</p>
{pair_tbl}
<div class="note"><b>Reading the result:</b> a small number means the two scripts spell the words the same way and differ mainly in marks and letter shapes. Full word-level lists are in <code>verse_differences.csv</code>.</div>
{''.join(samples)}

<h2>3. Convention differences (counts across the whole Quran)</h2>{conv}
{''.join(excl)}

<h2>4. Full character inventory</h2>
<input id="q" placeholder="Filter by code, name or kind…" oninput="f()">{inv_tbl}

<h2>5. Font coverage per script</h2>
<p>Whitespace and invisible format characters are not counted as required glyphs. A missing character counts as <i>decomposable</i> when its Unicode decomposition (for example آ → ا + ٓ) is fully available in the font; that works only if the font positions the mark correctly, so check it visually. "Built for" is a guess from the font name only. A poor result for a font that targets the script usually means it expects a different <i>encoding</i> of the same text, for example DigitalKhattIndoPak lacks U+06E1, which this IndoPak text uses as sukun.</p>
{''.join(cov_sections)}

<h2>6. Specimens</h2>
<p>Real rendering of each script's own text in the best-covering fonts (fonts embedded in this file). A glyph that falls back to another font would still look plausible here, so use the coverage tables for the facts.</p>{spec}

<h2>7. Limitations</h2>
<ul><li>Coverage checks the font's character map, not shaping quality or mark placement.</li>
<li>The skeleton comparison deliberately ignores alef, waw, yeh and hamza spelling, so it is not a complete proof of identical wording.</li>
<li>Whether a font is "built for" a script is inferred from its name; confirm with the font's documentation.</li>
<li>Check each font's licence before embedding it in a website or app.</li></ul>
</main><script>function f(){{const q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('table.inv tbody tr').forEach(r=>r.style.display=r.innerText.toLowerCase().includes(q)?'':'none')}}</script></html>"""

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default=".")
    ap.add_argument("output", nargs="?", default=None)
    ap.add_argument("--no-fonts", action="store_true", help="do not embed fonts / render specimens")
    a = ap.parse_args()
    folder = Path(a.folder).resolve(); out = Path(a.output).resolve() if a.output else folder
    out.mkdir(parents=True, exist_ok=True)
    D = load_scripts(folder)
    A = analyse_text(D); A["texts"] = {s: D[s] for s in SCRIPTS}
    fonts = load_fonts(folder)
    if not fonts: sys.exit("No Arabic fonts found in the folder.")
    cov = coverage(fonts, A)
    write_csvs(out, A, cov, fonts)
    (out / "script_report.html").write_text(build_html(D, A, cov, fonts, not a.no_fonts), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({
        "stats": A["stats"], "pairs": A["pairs"], "same_keys": A["same_keys"],
        "font_coverage": [{k: (v if not isinstance(v, dict) else {cp(c): n for c, n in v.items()}) for k, v in r.items()} for r in cov]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote report to {out}")
    for s in SCRIPTS:
        top = sorted([r for r in cov if r["script"] == s], key=rank_key)[:3]
        print(f"  {LABEL[s]:8} best: " + "; ".join(f"{r['file']} ({r['rating']}, {r['occurrence_coverage_pct']}%)" for r in top))

if __name__ == "__main__":
    main()
