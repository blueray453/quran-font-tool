#!/usr/bin/env python3
"""
qtool: one tool for Arabic / Qur'anic font questions.  Every result in the report is a
QUESTION followed by its ANSWER, so you can see what each check is for.

Arabic text comes from stdin, a file or --text.  Examples (jq prints one line per verse/word):

  jq -r '.[].text' uthmani.json | python qtool.py report --fonts ./fonts
  jq -r 'to_entries[] | select(.key|startswith("2:")) | .value.text' uthmani.json | python qtool.py pick --fonts ./fonts
  python qtool.py text --text "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَـٰلَمِينَ"
  python qtool.py ship --fonts ./fonts                       # font facts only, no text needed
  cat lines.txt | python qtool.py report --only 1,4,23 --format md
  python qtool.py                                            # fonts/ + input/*.txt -> output/ (package defaults)
  python qtool.py list                                       # which fonts were found, which were skipped

Commands (each runs a group of questions; `report` runs all):
  check  1 coverage, 3 decomposition, 5 Qur'anic marks, 7 shaping, 8 glyph health, 10 encoding
  pick   2 best fonts, 4 font combination for full coverage
  show   11 how the text looks, 12 how the pause signs look      (HTML only)
  ship   16 font licence/embedding, 17 script fit, 18 duplicates, 20 CSS, 21 subset fonts (--subset), 25 unicode-range values
  text   22 character inventory, 23 which script is this text, 24 unusual characters

Defaults (relative to this file, so it works from any folder):
  fonts   -> the fonts/ folder next to qtool.py (subfolders are searched too)
  text    -> stdin, --text or --text-file; if none, every input/*.txt next to qtool.py
  output  -> the output/ folder next to qtool.py
Common options: --fonts DIR (repeatable) --only 1,4,23 --out DIR --format html,md,json --no-input
Needs: pip install fonttools brotli
"""
from __future__ import annotations
import argparse, base64, collections, hashlib, html, json, re, sys, unicodedata as ud
from pathlib import Path
from urllib.parse import quote

__version__ = "1.1.0"
SCRIPT_DIR = Path(__file__).resolve().parent

try:
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
except ImportError:
    sys.exit("Missing dependency: pip install fonttools brotli")

FONT_EXT = {".ttf": ("font/ttf", "truetype"), ".otf": ("font/otf", "opentype"),
            ".woff": ("font/woff", "woff"), ".woff2": ("font/woff2", "woff2")}
GROUPS = {"check": [1, 3, 5, 7, 8, 10], "pick": [2, 4], "show": [11, 12],
          "ship": [16, 17, 18, 20, 21, 25], "text": [22, 23, 24]}

# ----------------------------------------------------------------------------- characters
cp = lambda c: f"U+{ord(c):04X}"
ARABIC_RE = re.compile("[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
LETTER_RE = re.compile("[\u0621-\u064A\u0671]")
PUA_RE = re.compile("[\ue000-\uf8ff]")

def cname(c):
    try: return ud.name(c)
    except ValueError: return "PRIVATE USE (custom glyph code)" if PUA_RE.match(c) else "UNNAMED"

def kind(c):
    o, cat = ord(c), ud.category(c)
    if PUA_RE.match(c): return "private-use"
    if cat in ("Zs", "Cf", "Cc", "Zl", "Zp"): return "invisible/format"
    if cat.startswith("M") or cat == "Lm" or 0x06D6 <= o <= 0x06ED: return "mark"
    if cat.startswith("N"): return "digit"
    if cat.startswith("L"): return "letter"
    return "symbol/punctuation"

ignorable = lambda c: ud.category(c) in ("Zs", "Cc", "Cf", "Zl", "Zp")
show_ch = lambda c: ("\u25CC" + c) if kind(c) == "mark" else (c if kind(c) != "invisible/format" else "␣")

# Marks that matter for Qur'anic text (Q5)
MARKS = [(0x06D6, "waqf: continuation preferred ۖ"), (0x06D7, "waqf: stop preferred ۗ"), (0x06D8, "waqf: compulsory stop ۘ"),
         (0x06D9, "waqf: no stop ۙ"), (0x06DA, "waqf: permissible stop ۚ"), (0x06DB, "waqf: either stop ۛ"),
         (0x06DC, "saktah ۜ"), (0x06DE, "rub el hizb ۞"), (0x06E9, "sajdah ۩"), (0xFDFA, "ﷺ"), (0xFDFD, "﷽"),
         (0x0670, "superscript alef"), (0x0671, "alef wasla ٱ"), (0x0640, "tatweel"), (0x06DF, "small high rounded zero"),
         (0x06E0, "small high upright zero"), (0x06E1, "IndoPak sukun"), (0x0652, "standard sukun"), (0x06E2, "small high meem"),
         (0x06ED, "small low meem"), (0x06E5, "small waw"), (0x06E6, "small yeh"), (0x06E4, "small high madda"),
         (0x0653, "maddah above"), (0x0655, "hamza below"), (0x0656, "subscript alef"), (0x0657, "inverted damma"),
         (0x0615, "small high tah"), (0x0674, "high hamza")]
WAQF = [0x06D6, 0x06D7, 0x06D8, 0x06D9, 0x06DA, 0x06DB, 0x06DC]
# Characters typical of each script (Q17); used to score each font per script
SIG = {
    "uthmani": [0x0671, 0x0670, 0x0640, 0x06E5, 0x06E6, 0x06DF, 0x0653, 0x06E2, 0x06ED, 0x06DE, 0x06E9] + WAQF,
    "imlaei": [0x0621, 0x0622, 0x0623, 0x0624, 0x0625, 0x0626, 0x0627, 0x0629, 0x0649, 0x064A, 0x064B, 0x064C,
               0x064D, 0x064E, 0x064F, 0x0650, 0x0651, 0x0652, 0x0670] + WAQF,
    "indopak": [0x06E1, 0x0615, 0x0656, 0x0657, 0x06E4, 0x0674, 0x06A9, 0x06CC, 0x06C1, 0x06BE, 0x06D2, 0x0670, 0x0651] + WAQF}
LABEL = {"uthmani": "Uthmani", "imlaei": "Imlaei", "indopak": "IndoPak"}
EQUIV = [(0x06E1, 0x0652, "IndoPak sukun U+06E1 vs standard sukun U+0652"), (0x0671, 0x0627, "alef wasla U+0671 vs plain alef U+0627")]

# ----------------------------------------------------------------------------- report blocks
T = lambda headers, rows: ("table", headers, rows)
P = lambda text: ("p", text)
CODE = lambda text: ("code", text)
RAW = lambda h, md="(see report.html for the rendered view)": ("raw", h, md)

def ar_html(s):
    e = html.escape(str(s))
    return re.sub(r"((?:[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]+[ ]?)+)", r'<span class="ar">\1</span>', e)

def blocks_html(bl):
    out = []
    for b in bl:
        if b[0] == "p": out.append(f"<p>{ar_html(b[1])}</p>")
        elif b[0] == "code": out.append(f"<pre>{html.escape(b[1])}</pre>")
        elif b[0] == "raw": out.append(b[1])
        elif b[0] == "table":
            out.append("<div class='scroll'><table><thead><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in b[1]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{ar_html(c)}</td>" for c in r) + "</tr>" for r in b[2]) + "</tbody></table></div>")
    return "\n".join(out)

def blocks_md(bl):
    out = []
    for b in bl:
        if b[0] == "p": out.append(b[1] + "\n")
        elif b[0] == "code": out.append("```css\n" + b[1] + "\n```\n")
        elif b[0] == "raw": out.append(f"_{b[2]}_\n")
        elif b[0] == "table":
            esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
            out.append("| " + " | ".join(esc(h) for h in b[1]) + " |\n|" + "---|" * len(b[1]) + "\n" +
                       "\n".join("| " + " | ".join(esc(c) for c in r) + " |" for r in b[2]) + "\n")
    return "\n".join(out)

# ----------------------------------------------------------------------------- fonts
def iter_font_files(paths):
    seen = set()
    for d in paths:
        d = Path(d)
        if d.is_file(): cands = [(d, d.parent)]
        else: cands = [(p, d) for p in sorted(d.rglob("*"), key=lambda p: str(p).lower()) if p.is_file()]
        for p, root in cands:
            if p.suffix.lower() not in FONT_EXT: continue
            if any(part.startswith(".") or part == "__MACOSX" for part in p.relative_to(root).parts): continue
            rp = p.resolve()
            if rp in seen: continue
            seen.add(rp); yield p, root

def load_fonts(paths):
    fonts, skipped = [], []
    for p, root in iter_font_files(paths):
        rel = p.relative_to(root).as_posix()
        try:
            f = TTFont(p, fontNumber=0, lazy=True)
            cm = set()
            for t in f["cmap"].tables:
                if t.isUnicode(): cm.update(t.cmap)
            if 0x0627 not in cm: skipped.append(f"{rel} (no Arabic letters)"); continue
            nm = f["name"]; g = lambda i: (nm.getDebugName(i) or "").strip()
            feats, scripts = set(), set()
            for tab in ("GSUB", "GPOS"):
                if tab in f:
                    try:
                        feats |= {r.FeatureTag for r in f[tab].table.FeatureList.FeatureRecord}
                        scripts |= {r.ScriptTag for r in f[tab].table.ScriptList.ScriptRecord}
                    except Exception: pass
            fonts.append({"path": p, "file": rel, "full": g(4) or p.stem, "family": g(1), "version": g(5),
                          "license": g(13), "license_url": g(14), "copyright": g(0), "glyphs": f["maxp"].numGlyphs,
                          "fstype": f["OS/2"].fsType if "OS/2" in f else None, "cmap": cm, "feats": feats, "scripts": scripts,
                          "pua": sum(1 for c in cm if 0xE000 <= c <= 0xF8FF), "size": p.stat().st_size,
                          "sha": hashlib.sha256(p.read_bytes()).hexdigest()[:12]})
        except Exception as e:
            skipped.append(f"{rel} ({e})")
    return fonts, skipped

safe_stem = lambda f: re.sub(r"[^A-Za-z0-9._-]+", "_", f["path"].stem)

def embed_label(v):
    if v is None: return "unknown"
    if v == 0: return "installable (no restriction flag)"
    out = [l for bit, l in ((0x2, "restricted"), (0x4, "preview & print"), (0x8, "editable"), (0x100, "no subsetting"), (0x200, "bitmap only")) if v & bit]
    return ", ".join(out) or f"flags {v}"

def script_score(f, s): return 100 * sum(c in f["cmap"] for c in SIG[s]) / len(SIG[s])

# ----------------------------------------------------------------------------- text analysis
def identify_line(t):
    ind = uth = 0
    if "\u06E1" in t: ind += 2
    if PUA_RE.search(t): ind += 2
    if re.search("[کیہھے]", t): ind += 2
    if re.search("[\u0615\u0656\u0657\u06E4]", t): ind += 1
    if "\u0671" in t: uth += 2
    if "\u0640" in t: uth += 1
    if re.search("[\u06E5\u06E6\u06DF]", t): uth += 1
    if ind > uth: return "indopak"
    if uth > ind: return "uthmani"
    if ind == uth and ind: return "mixed"
    return "imlaei-like" if re.search("[\u064B-\u0652]", t) else "unmarked"

def load_refs(d):
    refs = {}
    for p in sorted(Path(d).glob("*.json")):
        if "wbw" in p.name.lower(): continue
        try: data = json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception: continue
        for k, v in (data.items() if isinstance(data, dict) else enumerate(data)):
            t = v.get("text") if isinstance(v, dict) else v
            if isinstance(t, str): refs.setdefault(" ".join(t.split()), []).append((p.stem, str(k)))
    return refs

# ----------------------------------------------------------------------------- context
class Ctx:
    def __init__(s, args, fonts, skipped, lines):
        s.a, s.fonts, s.skipped, s.lines = args, fonts, skipped, lines
        s.cache, s.face_css, s.fam = {}, [], {}
        s.counter = collections.Counter(c for l in lines for c in l)
        s.needed = {c: n for c, n in s.counter.items() if not ignorable(c)}

    def has_text(s): return bool(s.lines)

    def ident(s):
        if "ident" not in s.cache:
            c = collections.Counter(identify_line(l) for l in s.lines); n = len(s.lines) or 1
            ind, uth = c["indopak"], c["uthmani"]; dec = ind + uth
            if dec == 0: v = "imlaei" if c["imlaei-like"] else None
            elif uth >= 3 * ind and uth / n >= 0.2: v = "uthmani"
            elif ind >= 3 * uth and ind / n >= 0.2: v = "indopak"
            elif dec / n < 0.2: v = "imlaei"
            else: v = "mixed"
            s.cache["ident"] = (v, c, dec)
        return s.cache["ident"]

    def coverage(s):
        if "cov" not in s.cache:
            res = {}
            sets = [set(l) for l in s.lines]
            for f in s.fonts:
                cm = f["cmap"]
                miss = {c: n for c, n in s.needed.items() if ord(c) not in cm}
                # A character the font could only assemble from parts (decomposition) is
                # still MISSING: the font must map the real code point to work (see Q3).
                dec = {c: n for c, n in miss.items() if (lambda d: d != c and all(ord(x) in cm for x in d))(ud.normalize("NFD", c))}
                ok = sum(all(ord(c) in cm or ignorable(c) for c in st) for st in sets)
                tot = sum(s.needed.values()) or 1; frac = ok / (len(s.lines) or 1)
                rating = "Full" if not miss else "Near-full" if frac >= 0.99 else "Partial" if frac >= 0.5 else "Poor"
                res[f["file"]] = {"missing": miss, "decomp": dec, "lines_ok": ok, "rating": rating,
                                  "pct": 100 * (tot - sum(miss.values())) / tot, "miss_occ": sum(miss.values())}
            s.cache["cov"] = res
        return s.cache["cov"]

    def ranked(s):
        if not s.has_text(): return sorted(s.fonts, key=lambda f: f["file"].lower())
        cov = s.coverage(); ident = s.ident()[0]
        def issues(f):
            try: b, z, sp, nb = font_health(s, f); return len(b) + len(z) + (not sp) + (not nb)
            except Exception: return 0
        return sorted(s.fonts, key=lambda f: (-cov[f["file"]]["lines_ok"], cov[f["file"]]["miss_occ"], issues(f),
                                              -(script_score(f, ident) if ident in SIG else 0), f["pua"], f["file"].lower()))

    def stack(s):
        if "stack" not in s.cache:
            ranked = s.ranked(); cov = s.coverage()
            prim = next((f for f in ranked if s.a.primary in (f["file"], f["path"].name)), None) if s.a.primary else ranked[0]
            if prim is None: prim = ranked[0]
            left = dict(cov[prim["file"]]["missing"]); chain = [(prim, None)]
            while left:
                best = max((f for f in ranked if f is not prim), key=lambda f: sum(n for c, n in left.items() if ord(c) in f["cmap"]), default=None)
                got = {c: n for c, n in left.items() if best and ord(c) in best["cmap"]}
                if not got: break
                chain.append((best, got)); [left.pop(c) for c in got]
            s.cache["stack"] = (chain, left)
        return s.cache["stack"]

    def face(s, f):
        if f["file"] not in s.fam:
            fam = f"S{len(s.fam)}"; s.fam[f["file"]] = fam
            mime, fmt = FONT_EXT[f["path"].suffix.lower()]
            s.face_css.append(f"@font-face{{font-family:'{fam}';src:url(data:{mime};base64,{base64.b64encode(f['path'].read_bytes()).decode()}) format('{fmt}');}}")
        return s.fam[f["file"]]

    def show_fonts(s):
        r = s.ranked()
        return [] if s.a.embed == "none" else r if s.a.embed == "all" else r[:6]

def ranges(chars):
    cps = sorted({ord(c) if isinstance(c, str) else int(c) for c in chars})
    if not cps: return ""
    out, a = [], cps[0]; b = a
    for c in cps[1:]:
        if c == b + 1: b = c
        else: out.append((a, b)); a = b = c
    out.append((a, b))
    return ",".join(f"U+{x:04X}" if x == y else f"U+{x:04X}-{y:04X}" for x, y in out)

# ----------------------------------------------------------------------------- questions
Q = {}
def question(qid, text, needs_text=True):
    def deco(fn): Q[qid] = (text, needs_text, fn); return fn
    return deco

@question(1, "Does each font cover my text, and which characters or lines break?")
def q1(c):
    cov, rows = c.coverage(), []
    for f in c.ranked():
        v = cov[f["file"]]
        dec = v["decomp"]
        miss = "  ".join(f"{ch} {cp(ch)}×{n}{'†' if ch in dec else ''}" for ch, n in sorted(v["missing"].items(), key=lambda x: -x[1])[:6])
        rows.append([f["file"], v["rating"], f"{v['pct']:.2f}%", f"{v['lines_ok']:,}/{len(c.lines):,}", miss or "—"])
    full = [f["file"] for f in c.fonts if cov[f["file"]]["rating"] == "Full"]
    return (f"{len(full)} of {len(c.fonts)} fonts cover every line. " + (f"Fully covering: {', '.join(full[:6])}{' …' if len(full) > 6 else ''}." if full else "No single font covers everything.") +
            " Coverage requires the actual code point: a character that could only be assembled from parts still counts as missing (†, Q3).",
            "ok" if full else "attention", [T(["Font", "Rating", "Characters covered", "Lines fully covered", "Missing characters (× uses, † = only its parts are in the font)"], rows),
            P("† = the font lacks this character; a shaping engine could build it from parts the font has (Q3), but the font does not work for it by itself.")])

@question(2, "Which fonts are best for my text, in order?")
def q2(c):
    cov, ident = c.coverage(), c.ident()[0]
    top = c.ranked()[:5]; rows = []
    for i, f in enumerate(top, 1):
        v = cov[f["file"]]
        rows.append([str(i), f["file"], v["rating"], f"{v['lines_ok']:,}/{len(c.lines):,}",
                     f"{script_score(f, ident):.0f}%" if ident in SIG else "n/a"])
    cov_key = lambda f: (cov[f["file"]]["lines_ok"], cov[f["file"]]["miss_occ"])
    ties = [f for f in c.ranked() if cov_key(f) == cov_key(top[0])]
    note = (f"{len(ties)} fonts tie on coverage; the order among them follows the tie-breaks below, so judge the look in Q11. " if len(ties) > 1 else "") + f"Ranking: lines fully covered, fewest missing characters, fewest glyph problems (Q8), fit with the detected script ({LABEL.get(ident, 'none detected')}), then fewest private-use glyphs."
    return ((f"Top: {top[0]['file']}, then " + ", ".join(f["file"] for f in top[1:3]) + ".") + (f" ({len(ties)} fonts tie on coverage.)" if len(ties) > 1 else ""), "ok",
            [T(["#", "Font", "Rating", "Lines covered", "Script fit"], rows), P(note)])

@question(3, "Which missing characters can a font still build from parts (decomposition)?")
def q3(c):
    cov, rows = c.coverage(), []
    for f in c.fonts:
        for ch, n in cov[f["file"]]["decomp"].items():
            d = ud.normalize("NFD", ch); rows.append([f["file"], f"{ch} {cp(ch)}", " + ".join(f"{x} {cp(x)}" for x in d), str(n)])
    if not rows: return "No font lacks a character whose parts it has — nothing here would need decomposition.", "ok", []
    return (f"{len({r[0] for r in rows})} font(s) lack a character but have its parts. These characters are MISSING (they count against coverage in Q1): "
            f"the font does not work for them by itself. Relying on decomposition means the engine must substitute parts and position the combining mark itself — "
            f"which Qur'anic fonts are not designed for. Replace the character in the text or pick a font that maps the real code point.", "attention",
            [T(["Font", "Missing (counts as missing)", "Could be built from", "Uses"], rows),
             P("The font should work without decomposition: these parts are listed only to explain why the character fails and what a substitute would need.")])

@question(4, "Which fonts should I combine to cover all of my text?")
def q4(c):
    chain, left = c.stack(); rows = []
    for i, (f, got) in enumerate(chain):
        rows.append(["primary" if i == 0 else "fallback", f["file"], "everything it has" if got is None else " ".join(sorted(got)) + f"  ({ranges(got)})"])
    ans = (f"Use {chain[0][0]['file']} alone." if len(chain) == 1 else
           f"Use {chain[0][0]['file']} as primary plus " + ", ".join(f['file'] for f, _ in chain[1:]) + ".")
    if left: ans += " No font you have covers: " + " ".join(f"{ch} {cp(ch)}" for ch in left) + "."
    return ans, "attention" if left else "ok", [T(["Role", "Font", "Characters it supplies"], rows)] + \
        ([P("Fix the uncovered characters in the text (replace them) or add a font that has them.")] if left else [])

@question(5, "Does each font have the Qur'anic marks (waqf signs, saktah, ﷺ, ۞, ۩ …)?", needs_text=False)
def q5(c):
    used = {ord(ch) for ch in c.needed}; rows = []; allok = withall = 0
    for f in c.fonts:
        miss = [(o, l) for o, l in MARKS if o not in f["cmap"]]
        mu = [o for o, _ in miss if o in used]
        withall += not miss; allok += not mu
        rows.append([f["file"], f"{len(MARKS) - len(miss)}/{len(MARKS)}", " ".join(f"U+{o:04X}" for o, _ in miss) or "—",
                     " ".join(f"U+{o:04X}" for o in mu) or "—"])
    leg = [[f"U+{o:04X}", l, str(sum(n for ch, n in c.needed.items() if ord(ch) == o)) if c.has_text() else "–"] for o, l in MARKS]
    ans = f"{withall} font(s) have all {len(MARKS)} checklist marks" + (f"; {allok} have every mark your text uses." if c.has_text() else ".")
    return ans, "info", [T(["Font", "Marks present", "Missing (checklist)", "Missing and used in your text"], rows),
                         T(["Code", "Mark", "Uses in your text"], leg)]

@question(7, "Will Arabic shaping and mark positioning work (OpenType features)?", needs_text=False)
def q7(c):
    rows, bad = [], []
    for f in c.fonts:
        ft = f["feats"]; join = [x for x in ("init", "medi", "fina", "calt", "rclt", "rlig") if x in ft]
        mark = [x for x in ("mark", "abvm", "blwm") if x in ft]
        base = "arab" in f["scripts"] and join and mark
        verdict = "good" if base and "mkmk" in ft else "no mark-to-mark (stacked marks may collide)" if base else "limited"
        if verdict != "good": bad.append(f["file"])
        rows.append([f["file"], "yes" if "arab" in f["scripts"] else "no", " ".join(join) or "none", " ".join(mark) or "none",
                     "yes" if "mkmk" in ft else "no", verdict])
    return ((f"{len(c.fonts) - len(bad)} of {len(c.fonts)} fonts look fully equipped." + (f" Not fully: {', '.join(bad[:6])}{' …' if len(bad) > 6 else ''}." if bad else "")),
            "attention" if bad else "ok", [T(["Font", "Arabic script tables", "Joining features", "Mark positioning", "Mark-to-mark", "Verdict"], rows),
                                           P("Features present does not guarantee good output; check the specimens in Q11.")])

def font_health(c, f):
    key = ("health", f["file"])
    if key not in c.cache:
        tt = TTFont(f["path"], fontNumber=0); gs = tt.getGlyphSet(); cm = tt.getBestCmap() or {}; hm = tt["hmtx"] if "hmtx" in tt else None
        blank, zero = [], []
        for ch in c.needed:
            name = cm.get(ord(ch))
            if not name: continue
            try:
                pen = BoundsPen(gs); gs[name].draw(pen)
            except Exception: continue
            if pen.bounds is None: blank.append(ch)
            elif kind(ch) == "letter" and hm and hm[name][0] == 0: zero.append(ch)
        c.cache[key] = (blank, zero, 0x20 in f["cmap"], 0xA0 in f["cmap"])
    return c.cache[key]

@question(8, "Do the glyphs work: any blank glyphs, zero-width letters, or no space/no-break space?")
def q8(c):
    rows, bad = [], 0
    for f in c.ranked():
        blank, zero, sp, nb = font_health(c, f)
        prob = bool(blank or zero or not sp or not nb); bad += prob
        rows.append([f["file"], " ".join(f"{show_ch(x)} {cp(x)}" for x in blank) or "—", " ".join(zero) or "—", "yes" if sp else "NO", "yes" if nb else "NO"])
    return (f"{bad} of {len(c.fonts)} fonts have a glyph or spacing problem." if bad else "No glyph problems found.", "attention" if bad else "ok",
            [T(["Font", "Blank glyphs (mapped but empty)", "Zero-width letters", "Space", "No-break space"], rows),
             P("A missing no-break space matters when verse numbers are separated with U+00A0.")])

@question(10, "Does my text use private-use codes or a different encoding of the same script?")
def q10(c):
    pua = sorted({ch for ch in c.needed if PUA_RE.match(ch)}); rows = []; notes = []
    for f in c.fonts:
        mapped = [ch for ch in pua if ord(ch) in f["cmap"]]
        why = []
        for a, b, label in EQUIV:
            if chr(a) in c.needed and a not in f["cmap"] and b in f["cmap"]: why.append(f"expects {label.split(' vs ')[1]}")
        if pua and len(mapped) < len(pua): why.append(f"maps {len(mapped)}/{len(pua)} private-use codes")
        if why: rows.append([f["file"], "; ".join(why)])
    ans = []
    if pua: ans.append(f"Text uses {len(pua)} private-use code(s) ({sum(c.needed[x] for x in pua):,} uses): only fonts built for that encoding will show them.")
    ans.append(f"{len(rows)} font(s) expect a different encoding or lack the private-use codes." if rows else "No encoding conflicts found.")
    return " ".join(ans), "attention" if rows or pua else "ok", ([T(["Font", "Problem"], rows)] if rows else [])

def pick_samples(lines, n):
    out = []
    for cand in (lines[0], max(lines, key=len), max(lines, key=lambda l: len(set(l) & set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670")))):
        if cand not in out: out.append(cand)
    for l in lines:
        if len(out) >= n: break
        if l not in out: out.append(l)
    return out[:n]

@question(11, "How does my text actually look in each font?")
def q11(c):
    fonts = c.show_fonts()
    if not fonts or not c.has_text(): return "Skipped: needs text and --embed top|all.", "skipped", []
    cov = c.coverage(); samples = pick_samples(c.lines, c.a.sample_lines); cards = []
    for f in fonts:
        v = cov[f["file"]]; fam = c.face(f)
        warn = ("<div class='warn'>missing: " + " ".join(f"{html.escape(ch)} {cp(ch)}" for ch in v["missing"]) + "</div>") if v["missing"] else "<div class='ok'>all characters present</div>"
        body = "".join(f"<div class='ar spec' style=\"font-family:'{fam}',serif\">{html.escape(l)}</div>" for l in samples)
        cards.append(f"<div class='card'><b>{html.escape(f['file'])}</b> <span class='b'>{v['rating']}</span>{body}{warn}</div>")
    return (f"Specimens for the {len(fonts)} best-ranked fonts ({len(samples)} sample lines each).", "info",
            [RAW("<label>Size <input id='sz' type='range' min='20' max='72' value='34' oninput=\"document.documentElement.style.setProperty('--fs',this.value+'px')\"></label>" + "".join(cards),
                 "Specimens are only in report.html (fonts are embedded there).")])

@question(12, "How do the pause (waqf) signs look in each font?", needs_text=False)
def q12(c):
    fonts = c.show_fonts() if c.has_text() else (c.fonts[:6] if c.a.embed != "none" else [])
    if not fonts: return "Skipped: --embed none.", "skipped", []
    head = "".join(f"<th>{cp(chr(o))}</th>" for o in WAQF)
    rows = []
    for f in fonts:
        fam = c.face(f)
        cells = "".join(f"<td class='ar spec2 {'' if o in f['cmap'] else 'miss'}' style=\"font-family:'{fam}',serif\">بَابٌ{chr(o)}</td>" for o in WAQF)
        rows.append(f"<tr><td>{html.escape(f['file'])}</td>{cells}</tr>")
    return ("Each pause sign drawn on the same word; a red cell means the font has no such glyph.", "info",
            [RAW(f"<div class='scroll'><table><thead><tr><th>Font</th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>")])

@question(16, "Who made each font, and what do its licence and embedding flags allow?", needs_text=False)
def q16(c):
    rows, flags = [], collections.Counter()
    for f in c.fonts:
        lab = embed_label(f["fstype"]); flags[lab] += 1
        rows.append([f["file"], f["family"], f["version"][:30], f"{f['glyphs']:,}", lab, (f["license"] or f["copyright"])[:90] or "—", f["license_url"][:60] or "—"])
    risky = sum(v for k, v in flags.items() if k not in ("installable (no restriction flag)",))
    return (f"{risky} of {len(c.fonts)} fonts carry an embedding restriction flag; read each licence before shipping.", "attention" if risky else "ok",
            [T(["Font", "Family", "Version", "Glyphs", "Embedding flags", "Licence / copyright text", "Licence URL"], rows),
             P("The flags are a hint, not legal advice. The licence text is what counts.")])

@question(17, "Which fonts have the characters typical of Uthmani, Imlaei and IndoPak text?", needs_text=False)
def q17(c):
    rows = [[f["file"]] + [f"{script_score(f, s):.0f}%" for s in SIG] + [f"{f['pua']:,}"] for f in sorted(c.fonts, key=lambda f: f["file"].lower())]
    best = {s: max(c.fonts, key=lambda f: (script_score(f, s), -f["pua"])) for s in SIG}
    return ("Most complete: " + "; ".join(f"{LABEL[s]} → {best[s]['file']} ({script_score(best[s], s):.0f}%)" for s in SIG) + ". Many fonts tie at 100%, so use Q2/Q11 to choose.", "info",
            [T(["Font", "Uthmani", "Imlaei", "IndoPak", "Private-use glyphs"], rows),
             P("Score = share of that script's typical characters the font maps. It says nothing about the look of the font. A large private-use count means the font may need text in its own encoding.")])

@question(18, "Are any of my font files duplicates or the same font in two files?", needs_text=False)
def q18(c):
    groups = collections.defaultdict(list)
    for f in c.fonts: groups[("same file", f["sha"])].append(f["file"]); groups[("same font", f["full"], f["version"], f["glyphs"], len(f["cmap"]))].append(f["file"])
    seen, rows = set(), []
    for k, v in groups.items():
        if len(v) > 1 and tuple(v) not in seen: seen.add(tuple(v)); rows.append([k[0], " = ".join(v)])
    return (f"{len(rows)} duplicate group(s) found." if rows else "No duplicates found.", "info" if rows else "ok", [T(["Kind", "Files"], rows)] if rows else [])

def css_for(c):
    chain, _ = c.stack(); fam = c.a.family; out = []
    for i, (f, got) in enumerate(chain):
        if c.a.subset: url, fmt = f"{c.a.css_path}{safe_stem(f)}.subset.woff2", "woff2"
        else: url, fmt = f"{c.a.css_path}{quote(f['file'])}", FONT_EXT[f["path"].suffix.lower()][1]
        # Primary: unicode-range = everything the font maps (its full character map).
        # Fallbacks: only the characters they supply on top of the primary (Q25 has the values).
        ur = ranges(f["cmap"]) if got is None else ranges(got)
        out.append(f"@font-face {{\n  font-family: '{fam}';\n  src: url('{url}') format('{fmt}');\n" +
                   (f"  unicode-range: {ur};\n" if ur else "") + "  font-display: swap;\n}")
    out.append(f".quran {{ font-family: '{fam}', serif; direction: rtl; }}")
    return "\n".join(out)

@question(20, "What CSS do I put on my page to use the chosen fonts?")
def q20(c):
    css = css_for(c); (Path(c.a.out) / "fonts.css").write_text(css + "\n", encoding="utf-8")
    return ("CSS written to fonts.css: every @font-face now carries its unicode-range value (primary = its full character map, "
            "each fallback = only the characters it supplies). The per-font values for all fonts are in Q25.", "ok", [CODE(css)])

@question(21, "Can I make the font files smaller by keeping only the characters I use?")
def q21(c):
    chain, _ = c.stack(); rows = []
    if not c.a.subset:
        return "Not run. Add --subset to create .woff2 files with only your characters.", "info", [T(["Font", "Current size"], [[f["file"], f"{f['size']/1024:.0f} KB"] for f, _ in chain])]
    from fontTools import subset
    outdir = Path(c.a.out) / "fonts"; outdir.mkdir(parents=True, exist_ok=True)
    keep = {ord(ch) for ch in c.needed} | {0x20, 0xA0} | {ord(ch) for ch in c.a.keep}
    for ch in c.needed: keep |= {ord(x) for x in ud.normalize("NFD", ch)}
    for f, _ in chain:
        kept = keep & f["cmap"]
        ur = ranges(kept)
        if f["fstype"] and f["fstype"] & 0x100: rows.append([f["file"], f"{f['size']/1024:.0f} KB", "skipped", "font forbids subsetting", "—"]); continue
        opts = subset.Options(); opts.layout_features = ["*"]; opts.notdef_outline = True; opts.name_IDs = ["*"]; opts.flavor = "woff2"
        try:
            font = subset.load_font(str(f["path"]), opts); s = subset.Subsetter(opts); s.populate(unicodes=sorted(kept)); s.subset(font)
            dst = outdir / f"{safe_stem(f)}.subset.woff2"; subset.save_font(font, str(dst), opts); font.close()
            rows.append([f["file"], f"{f['size']/1024:.0f} KB", f"{dst.stat().st_size/1024:.0f} KB", str(dst.relative_to(c.a.out)), ur])
        except Exception as e:
            rows.append([f["file"], f"{f['size']/1024:.0f} KB", "failed", str(e)[:80], ur])
    return "Subset fonts written to the fonts folder. Use the same unicode-range value in your @font-face for the subset file (last column).", "ok", \
        [T(["Font", "Before", "After", "File / note", "unicode-range for the subset"], rows),
         P("Some licences require renaming a modified font; check yours before publishing a subset.")]

@question(25, "What is the unicode-range value to put for each font?", needs_text=False)
def q25(c):
    rows, code = [], []
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        full_ur = ranges(f["cmap"])
        text_ur = ranges({ord(ch) for ch in c.needed if ord(ch) in f["cmap"]} | {x for x in (0x20, 0xA0) if x in f["cmap"]}) if c.has_text() else "—"
        rows.append([f["file"], str(len(full_ur.split(","))) if full_ur else "0", f"{sum(1 for cp_ in f['cmap']):,}", text_ur, full_ur])
        if c.has_text():
            code.append(f"/* {f['file']} — your text only ({len(text_ur.split(','))} ranges) */\nunicode-range: {text_ur};")
    head = ("Copy-paste the value after `unicode-range:` in the @font-face of that font. "
            "“Your text only” is the short value that limits the font to the characters your text uses (plus space and no-break space); "
            "“whole font” is the full value covering everything the font maps — use it when the font may see any text.") if c.has_text() else \
           ("Copy-paste the value after `unicode-range:` in the @font-face of that font. "
            "This is the whole-font value (no text given, so no text-scoped value was computed).")
    ans = (f"The unicode-range value for each of the {len(c.fonts)} fonts is in the last column (whole font) and, with text given, in the second-to-last column (your text only)." )
    return ans, "info", [P(head), T(["Font", "Ranges", "Mapped code points", "unicode-range (your text only)", "unicode-range (whole font)"], rows)] + \
        ([CODE("\n\n".join(code))] if code else [])

@question(22, "Which characters does my text use, and how often?")
def q22(c):
    rows = [[show_ch(ch), cp(ch), cname(ch).title(), kind(ch), f"{n:,}"] for ch, n in sorted(c.counter.items(), key=lambda x: ord(x[0])) if ch not in "\n\r"]
    kinds = collections.Counter(kind(ch) for ch in c.counter if ch not in "\n\r")
    return (f"{len(c.lines):,} lines, {sum(c.counter.values()):,} characters, {len(c.counter)} unique ({', '.join(f'{v} {k}' for k, v in kinds.most_common())}).", "ok",
            [T(["Char", "Code", "Name", "Kind", "Uses"], rows)])

@question(23, "Which script is my text: Uthmani, Imlaei or IndoPak?")
def q23(c):
    v, cnt, dec = c.ident(); n = len(c.lines)
    names = {"uthmani": "Uthmani", "imlaei": "Imlaei-style / standard Arabic", "indopak": "IndoPak", "mixed": "Mixed scripts", None: "cannot tell (no diacritics or script signs)"}
    conf = "strong" if dec >= 10 or (v == "imlaei" and cnt["imlaei-like"] > 10) else "weak: only a few lines"
    sig = collections.Counter()
    for ch, k in c.counter.items():
        if ch in "\u0671\u0640\u06E5\u06E6\u06DF": sig[f"{show_ch(ch)} {cp(ch)} (Uthmani sign)"] += k
        elif ch in "\u06E1\u0615\u0656\u0657\u06E4کیہھے" or PUA_RE.match(ch): sig[f"{show_ch(ch)} {cp(ch)} (IndoPak sign)"] += k
    ans = f"{names[v]} ({conf})."
    blocks = [T(["Line type", "Lines"], [[k, f"{x:,}"] for k, x in cnt.most_common()]),
              T(["Signature character", "Uses"], [[k, f"{x:,}"] for k, x in sig.most_common(8)] or [["none found", "0"]]),
              P("Many verses are spelled identically in Uthmani and Imlaei, so a single short line cannot be told apart; longer passages and reference matching are more reliable.")]
    if c.a.refs:
        refs = load_refs(c.a.refs); hits = collections.defaultdict(list)
        for l in c.lines:
            for src, key in refs.get(" ".join(l.split()), []): hits[src].append(key)
        rows = [[src, f"{len(k):,}", ", ".join(k[:4])] for src, k in sorted(hits.items(), key=lambda x: -len(x[1]))]
        matched = sum(" ".join(l.split()) in refs for l in c.lines)
        ans += f" {matched:,} of {len(c.lines):,} lines match a reference verse exactly (see table for the sources)." if matched else " No line matched the reference texts exactly."
        blocks.append(T(["Reference file", "Matching lines", "First verse keys"], rows or [["—", "0", "—"]]))
    else: blocks.append(P("Pass --refs DIR (folder of Quran JSON files) to also match lines to verse keys."))
    return ans, "info", blocks

@question(24, "Are there unusual characters or encoding problems in my text?")
def q24(c):
    L, cn = c.lines, c.counter; rows = []
    def add(name, n, lines, note=""): rows.append([name, f"{n:,}", f"{lines:,}", note])
    nfc = sum(ud.normalize("NFC", l) != l for l in L); add("Lines that change under Unicode NFC", nfc, nfc, "mark order differs; most fonts handle both")
    add("Tatweel U+0640", cn["\u0640"], sum("\u0640" in l for l in L))
    zw = {ch: n for ch, n in cn.items() if ud.category(ch) == "Cf"}; add("Zero-width / bidi / BOM characters", sum(zw.values()), sum(any(z in l for z in zw) for l in L), " ".join(cp(z) for z in zw))
    pua = {ch: n for ch, n in cn.items() if PUA_RE.match(ch)}; add("Private-use characters", sum(pua.values()), sum(any(p in l for p in pua) for l in L), "need a font built for that encoding")
    pf = {ch: n for ch, n in cn.items() if (0xFB50 <= ord(ch) <= 0xFDFF or 0xFE70 <= ord(ch) <= 0xFEFF) and ord(ch) not in (0xFDFA, 0xFDFD)}
    add("Arabic presentation forms", sum(pf.values()), sum(any(p in l for p in pf) for l in L), "pre-joined glyphs; prefer plain letters")
    pers = {ch: n for ch, n in cn.items() if any(k in cname(ch) for k in ("FARSI", "KEHEH", "HEH GOAL", "DOACHASHMEE", "TCHEH", "GAF", "JEH", "PEH", "NOON GHUNNA", "YEH BARREE", "TTEH", "DDAL", "RREH"))}
    add("Persian/Urdu letters", sum(pers.values()), sum(any(p in l for p in pers) for l in L), " ".join(pers))
    dig = {"ASCII 0-9": sum(n for ch, n in cn.items() if "0" <= ch <= "9"), "Arabic-Indic ٠-٩": sum(n for ch, n in cn.items() if "\u0660" <= ch <= "\u0669"),
           "Persian ۰-۹": sum(n for ch, n in cn.items() if "\u06F0" <= ch <= "\u06F9")}
    add("Digits (mixed styles if more than one)", sum(dig.values()), 0, ", ".join(f"{k}: {v}" for k, v in dig.items() if v))
    add("Latin letters", sum(n for ch, n in cn.items() if ch.isascii() and ch.isalpha()), sum(bool(re.search("[A-Za-z]", l)) for l in L))
    orphan = sum(bool(re.search(r"(^|\s)[\u064B-\u065F\u0670\u06DD-\u06ED]", l)) for l in L); add("Lines with a mark that has no letter before it (waqf signs excluded)", orphan, orphan)
    dbl = sum("  " in l for l in L); add("Lines with double spaces", dbl, dbl)
    attention = any(r[1] != "0" and r[0].startswith(("Private", "Arabic presentation", "Lines with a mark")) for r in rows) or sum(zw.values()) > 0
    return ("Some items need attention: " + ", ".join(r[0] for r in rows if r[1] != "0" and r[0].startswith(("Private", "Arabic presentation", "Lines with a mark", "Zero-width"))) + "." if attention
            else "Nothing unusual found."), "attention" if attention else "ok", [T(["Check", "Occurrences", "Lines", "Note"], rows)]

# ----------------------------------------------------------------------------- run + output
def run(ctx, ids):
    results = []
    for qid in ids:
        text, needs_text, fn = Q[qid]
        if needs_text and not ctx.has_text():
            results.append({"id": qid, "question": text, "answer": "Skipped: this question needs Arabic text (stdin, --text or --text-file).", "status": "skipped", "blocks": []}); continue
        try: ans, status, blocks = fn(ctx)
        except Exception as e: ans, status, blocks = f"Failed: {e}", "error", []
        results.append({"id": qid, "question": text, "answer": ans, "status": status, "blocks": blocks})
    return results

CSS = """:root{--bg:#f6f5f1;--fg:#1d1d1b;--card:#fff;--mut:#6b6a64;--line:#e2e0d8;--g:#2a7a3b;--y:#9a7a00;--r:#b3261e;--fs:34px}
@media(prefers-color-scheme:dark){:root{--bg:#16161a;--fg:#ece9e1;--card:#1f1f24;--mut:#9b998f;--line:#33333a;--g:#6cc27f;--y:#e0c24a;--r:#ff8a80}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif}main{max-width:1100px;margin:0 auto;padding:24px 20px 80px}
h1{margin:0}.muted{color:var(--mut)}section.q{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--mut);border-radius:10px;padding:14px 18px;margin:16px 0}
section.ok{border-left-color:var(--g)}section.attention{border-left-color:var(--y)}section.error{border-left-color:var(--r)}
h3{margin:0 0 6px;font-size:16px}.qid{background:var(--line);border-radius:6px;padding:1px 8px;margin-right:8px;font-size:13px}
.a{margin:4px 0 10px}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:6px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{color:var(--mut);font-size:12px}
.ar{font-family:'Noto Naskh Arabic','Amiri',serif;direction:rtl;unicode-bidi:isolate}.spec{font-size:var(--fs);line-height:2.1}.spec2{font-size:30px;text-align:center}td.miss{background:rgba(179,38,30,.18)}
pre{background:var(--bg);border:1px solid var(--line);padding:10px;border-radius:8px;overflow-x:auto}.card{border-top:1px solid var(--line);padding:8px 0}.warn{color:var(--r);font-size:13px}.ok{color:var(--g);font-size:12px}
.b{font-size:12px;border:1px solid var(--mut);border-radius:99px;padding:0 8px;color:var(--mut)}ul.toc{list-style:none;padding:0}ul.toc li{padding:3px 0;border-bottom:1px solid var(--line)}"""

def write_reports(results, ctx, out, fmts, meta):
    out.mkdir(parents=True, exist_ok=True)
    if "json" in fmts:
        (out / "report.json").write_text(json.dumps({"meta": meta, "questions": [{k: v for k, v in r.items() if k != "blocks"} | {"details": [b for b in r["blocks"] if b[0] == "table"]} for r in results]},
                                                    ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    if "md" in fmts:
        md = [f"# Font and text report\n\n{meta['summary']}\n"]
        for r in results: md.append(f"## Q{r['id']}. {r['question']}\n\n**Answer:** {r['answer']}\n\n{blocks_md(r['blocks'])}")
        (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    if "html" in fmts:
        toc = "".join(f"<li><a href='#q{r['id']}'><b>Q{r['id']}</b> {html.escape(r['question'])}</a><br><span class='muted'>{ar_html(r['answer'])}</span></li>" for r in results)
        secs = "".join(f"<section class='q {r['status']}' id='q{r['id']}'><h3><span class='qid'>Q{r['id']}</span>{html.escape(r['question'])}</h3>"
                       f"<p class='a'><b>Answer.</b> {ar_html(r['answer'])}</p>{blocks_html(r['blocks'])}</section>" for r in results)
        (out / "report.html").write_text(f"<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Font and text report</title><style>{chr(10).join(ctx.face_css)}\n{CSS}</style>"
                                         f"<main><h1>Font and text report</h1><p class='muted'>{html.escape(meta['summary'])}</p><ul class='toc'>{toc}</ul>{secs}</main></html>", encoding="utf-8")

def print_fonts(fonts, skipped, folders):
    print("Font folder(s): " + ", ".join(str(Path(x).resolve()) for x in folders))
    print(f"{len(fonts)} Arabic font(s) found:")
    for f in fonts: print(f"  {f['file']:<52} {f['glyphs']:>6,} glyphs {f['size']/1024:>6.0f} KB  {embed_label(f['fstype'])}")
    for x in skipped: print(f"  skipped: {x}")

def read_stdin_lines():
    try:
        import select, os, time
        # Read piped text, but never hang: stop at EOF, after 0.2s of silence,
        # or after 3s / 8 MB in total (guards against a stream that never ends).
        fd = sys.stdin.buffer.fileno(); data = b""; start = time.monotonic()
        while select.select([fd], [], [], 0.2)[0]:
            chunk = os.read(fd, 1 << 16)
            if not chunk: break
            data += chunk
            if len(data) > (8 << 20) or time.monotonic() - start > 3.0: break
        return data.decode("utf-8-sig", errors="replace").splitlines()
    except Exception: return []

def main():
    ap = argparse.ArgumentParser(prog="qtool", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="report", choices=["report", "list", *GROUPS])
    ap.add_argument("--version", action="version", version=f"qtool {__version__}")
    ap.add_argument("--fonts", action="append", default=[], help="folder or file (repeatable; default: fonts/ next to qtool.py)")
    ap.add_argument("--text"); ap.add_argument("--text-file", action="append", default=[]); ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--no-input", action="store_true", help="do not fall back to input/*.txt when no text is given")
    ap.add_argument("--only", help="comma-separated question numbers, e.g. 1,4,23")
    ap.add_argument("--out", default=str(SCRIPT_DIR / "output"), help="output folder (default: output/ next to qtool.py)")
    ap.add_argument("--format", default="html,md,json")
    ap.add_argument("--family", default="Quran", help="CSS font-family name (Q20)"); ap.add_argument("--primary", help="force this font file as primary (Q4)")
    ap.add_argument("--refs", help="folder of Quran JSON files for verse matching (Q23)")
    ap.add_argument("--sample-lines", type=int, default=3); ap.add_argument("--embed", choices=["top", "all", "none"], default="top")
    ap.add_argument("--subset", action="store_true", help="write subset .woff2 files (Q21)"); ap.add_argument("--keep", default="", help="extra characters to keep when subsetting")
    ap.add_argument("--css-path", default="fonts/"); ap.add_argument("-q", "--quiet", action="store_true")
    a = ap.parse_args()
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    folders = a.fonts or ([str(SCRIPT_DIR / "fonts")] if (SCRIPT_DIR / "fonts").is_dir() else ["."])
    fonts, skipped = load_fonts(folders)
    if a.command == "list":
        print_fonts(fonts, skipped, folders); return
    sources, lines = [], []
    if a.text: lines += a.text.splitlines(); sources.append("--text")
    for tf in a.text_file: lines += Path(tf).read_text(encoding="utf-8-sig").splitlines(); sources.append(tf)
    if not lines and sys.stdin is not None and (a.stdin or not sys.stdin.isatty()):
        got = read_stdin_lines()
        if got: lines += got; sources.append("stdin")
    if not lines and not a.no_input:
        files = sorted((SCRIPT_DIR / "input").glob("*.txt"), key=lambda p: p.name.lower())
        for tf in files: lines += tf.read_text(encoding="utf-8-sig").splitlines()
        if files: sources.append("input/" + ", ".join(p.name for p in files))
    lines = [re.sub(r"[\u200e\u200f\ufeff]", "", l).strip() for l in lines]; lines = [l for l in lines if l]
    if not fonts and a.command != "text":
        sys.exit(f"No Arabic fonts found in: {', '.join(folders)}\nPut .ttf/.otf/.woff/.woff2 files in the fonts/ folder, or pass --fonts DIR.")
    ctx = Ctx(a, fonts, skipped, lines)
    ids = sorted(Q) if a.command == "report" else GROUPS[a.command]
    if a.only: ids = [i for i in (int(x) for x in a.only.split(",") if x.strip().isdigit()) if i in Q]
    if a.command == "text": ids = [i for i in ids if i in GROUPS["text"] or a.only]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    results = run(ctx, ids)
    summary = (f"{len(lines):,} text line(s)" + (f" from {', '.join(sources)}" if sources else "") + f", {len(fonts)} Arabic font(s) from {', '.join(folders)}" +
               (f". Skipped: {'; '.join(skipped)}" if skipped else "") + ".")
    write_reports(results, ctx, out, set(a.format.split(",")), {"summary": summary, "fonts": [f["file"] for f in fonts], "version": __version__})
    if not a.quiet:
        print(summary)
        for r in results: print(f"\nQ{r['id']}. {r['question']}\n    → {r['answer']}")
        print(f"\nReport written to {out.resolve()}  ({', '.join(sorted(a.format.split(',')))})")

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:      # e.g. `python qtool.py list | head`
        sys.stderr.close()
