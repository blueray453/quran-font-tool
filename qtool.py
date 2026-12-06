#!/usr/bin/env python3
"""
qtool 2.0: one tool for Arabic / Qur'anic font and text questions.

Every result in the report is a QUESTION followed by its ANSWER. The report has three tabs,
and every check lives in exactly one of them:

  Fonts        (F1-F5)  about the font files only:  identity and duplicates, licence, script
                        compatibility, Qur'anic marks, shaping and metrics.   No text needed.
  Text         (T1-T3)  about your text only:       what is wrong with it, which script it is,
                        every Unicode point it uses.                          No fonts needed.
  Fonts x Text (C1-C5)  about the two together:     ranked list of ALL fonts (score, sample
                        lines, per-font answers), which characters/lines are not rendered and
                        by which font, font combination, unicode-range.

Text sources (first match wins; every report says which one was used):
  --json FILE      a JSON file: {"id": {"id":..,"text":..}, ...} or a list of such objects
                   (--text-key text  --id-key id  --group-key dua; the group key is auto-detected)
  --text-file F    plain text, one line per verse; a line may be  ID<TAB>text  to keep your own IDs
  --text "..."     text on the command line
  stdin            e.g.  jq -r '.[] | [.id,.text] | @tsv' lines.json | python qtool.py
  (nothing given)  every input/*.json and input/*.txt next to qtool.py

Examples:
  python qtool.py                                  # fonts/ + input/  ->  output/
  python qtool.py --json my.json --group-key dua
  python qtool.py font                             # font facts only (no text needed)
  python qtool.py text --json my.json              # text facts only
  python qtool.py report --only F1,T1,C1
  python qtool.py list                             # fonts found / skipped
Needs: pip install fonttools brotli
"""
from __future__ import annotations
import argparse, base64, collections, csv, difflib, hashlib, html, io, json, logging, re, sys, unicodedata as ud
from datetime import datetime, timedelta
from pathlib import Path
__version__ = "2.2.0"
SCRIPT_DIR = Path(__file__).resolve().parent
logging.getLogger("fontTools").setLevel(logging.ERROR)   # silence font-subsetting chatter

try:
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib.tables.O_S_2f_2 import OS2_UNICODE_RANGES
    from fontTools import subset as ftsubset
except ImportError:
    sys.exit("Missing dependency: pip install fonttools brotli")
try:                                   # optional but recommended: real shaping to verify glyphs that draw nothing
    import uharfbuzz as hb
except ImportError:
    hb = None

FONT_EXT = {".ttf": ("font/ttf", "truetype"), ".otf": ("font/otf", "opentype"),
            ".woff": ("font/woff", "woff"), ".woff2": ("font/woff2", "woff2")}
TABS = [("font", "Fonts", "About the font files only. No text needed."),
        ("text", "Text", "About your text only. No fonts needed."),
        ("both", "Fonts × Text", "About the fonts and the text together."),
        ("variable", "Variable fonts", "Interactive: move the axes of each variable font, see the result and copy the CSS.")]
GROUPS = {"font": "font", "text": "text", "both": "both", "variable": "variable"}
GROUP_KEYS = ("group", "dua", "surah", "chapter", "category")

# ----------------------------------------------------------------------------- characters
cp = lambda c: f"U+{ord(c):04X}"
ARABIC_RE = re.compile("[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
PUA_RE = re.compile("[\ue000-\uf8ff]")
# Arabic-block format characters that ARE drawn (end of ayah, number signs): never ignored
ARABIC_CF = set(range(0x0600, 0x0606)) | {0x06DD, 0x08E2}
BLOCKS = [(0x0000, 0x007F, "Basic Latin"), (0x0080, 0x00FF, "Latin-1 Supplement"), (0x0600, 0x06FF, "Arabic"),
          (0x0750, 0x077F, "Arabic Supplement"), (0x08A0, 0x08FF, "Arabic Extended-A"), (0x2000, 0x206F, "General Punctuation"),
          (0x2980, 0x29FF, "Misc. Mathematical Symbols-B"), (0xE000, 0xF8FF, "Private Use Area"),
          (0xFB50, 0xFDFF, "Arabic Presentation Forms-A"), (0xFE70, 0xFEFF, "Arabic Presentation Forms-B")]

def block(ch):
    o = ord(ch)
    return next((n for a, b, n in BLOCKS if a <= o <= b), "other")

def cname(c):
    try: return ud.name(c)
    except ValueError: return "PRIVATE USE (custom glyph code)" if PUA_RE.match(c) else "UNNAMED"

def kind(c):
    o, cat = ord(c), ud.category(c)
    if PUA_RE.match(c): return "private-use"
    if o in ARABIC_CF: return "mark"
    if cat in ("Zs", "Cf", "Cc", "Zl", "Zp"): return "invisible/format"
    if cat.startswith("M") or cat == "Lm" or 0x06D6 <= o <= 0x06ED: return "mark"
    if cat.startswith("N"): return "digit"
    if cat.startswith("L"): return "letter"
    return "symbol/punctuation"

ignorable = lambda c: ud.category(c) in ("Zs", "Cc", "Zl", "Zp") or (ud.category(c) == "Cf" and ord(c) not in ARABIC_CF)
show_ch = lambda c: ("\u25CC" + c) if kind(c) == "mark" else (c if kind(c) != "invisible/format" else "␣")

# Score buckets: every character counts, nothing is dropped before scoring
BUCKETS = ("letters", "marks", "other")
BLABEL = {"letters": "Arabic letters", "marks": "Arabic marks & signs", "other": "Non-Arabic (Latin, digits, punctuation, symbols)"}
def bucket(ch):
    if ARABIC_RE.match(ch) or PUA_RE.match(ch):
        return "letters" if kind(ch) in ("letter", "private-use") else "marks"
    return "other"
severity = lambda ch: "blocking" if bucket(ch) != "other" else "fallback"

# Score weights (sum 100); change with --weights letters=30,marks=22,...
WEIGHTS = {"letters": 30, "marks": 22, "other": 12, "lines": 16, "health": 5, "shaping": 10, "script": 5}
WLABEL = {"letters": "Arabic letters rendered (share of uses)", "marks": "Arabic marks & signs rendered (share of uses)",
          "other": "Non-Arabic characters rendered (share of uses)", "lines": "Lines rendered completely",
          "health": "Glyph health (no zero-width letters, space and no-break space present)",
          "shaping": "Shaping and mark positioning (OpenType)", "script": "Fit with the script of your lines (Uthmani / Imlaei / IndoPak)"}

# Marks that matter for Qur'anic text (F4)
# Qur'anic annotation signs (54 code points) plus the marks that differ between scripts; used by F4
PAUSE_LABEL = {0x06D6: "Madinah pause: continuation preferred", 0x06D7: "Madinah pause: pause preferred", 0x06D8: "Madinah pause: compulsory",
               0x06D9: "Madinah pause: pause forbidden", 0x06DA: "Madinah pause: permissible", 0x06DB: "Madinah pause: either place",
               0x06DC: "saktah", 0x06DD: "end of ayah", 0x06DE: "rub el hizb", 0x06E9: "sajdah"}
ANNOTATIONS = [0x0615, 0x0617, 0x0618, 0x0619, 0x061A, *range(0x06D6, 0x06EE), *range(0x08CC, 0x08D1), *range(0x08D3, 0x08E3), *range(0x08F0, 0x08F4)]
EXTRA_MARKS = [0x0670, 0x0671, 0x0640, 0x0652, 0x0653, 0x0655, 0x0656, 0x0657, 0x0674, 0xFDFA, 0xFDFD]
def _mark_label(o):
    if o in PAUSE_LABEL: return PAUSE_LABEL[o]
    try: n = ud.name(chr(o)).replace("ARABIC ", "").replace("LETTER ", "").lower()
    except ValueError: n = "unassigned in this Python's Unicode data"
    return n
MARKS = [(o, _mark_label(o)) for o in ANNOTATIONS + EXTRA_MARKS]
WAQF = [0x06D6, 0x06D7, 0x06D8, 0x06D9, 0x06DA, 0x06DB, 0x06DC]
MARKSET = set(map(chr, [*range(0x064B, 0x0660), 0x0670, *range(0x06D6, 0x06EE)]))
# Characters typical of each script (F3); used to score each font per script
SIG = {
    "uthmani": [0x0671, 0x0670, 0x0640, 0x06E5, 0x06E6, 0x06DF, 0x0653, 0x06E2, 0x06ED, 0x06DE, 0x06E9] + WAQF,
    "imlaei": [0x0621, 0x0622, 0x0623, 0x0624, 0x0625, 0x0626, 0x0627, 0x0629, 0x0649, 0x064A, 0x064B, 0x064C,
               0x064D, 0x064E, 0x064F, 0x0650, 0x0651, 0x0652, 0x0670] + WAQF,
    "indopak": [0x06E1, 0x0615, 0x0656, 0x0657, 0x06E4, 0x0674, 0x06A9, 0x06CC, 0x06C1, 0x06BE, 0x06D2, 0x0670, 0x0651] + WAQF}
LABEL = {"uthmani": "Uthmani", "imlaei": "Imlaei", "indopak": "IndoPak"}
LINE_SCRIPT = {"imlaei-like": ["imlaei"], "unmarked": ["imlaei"], "uthmani": ["uthmani"], "indopak": ["indopak"], "mixed": ["uthmani", "indopak"]}
LINE_LABEL = {"imlaei-like": "Imlaei-like (standard Arabic with diacritics)", "unmarked": "no diacritics", "uthmani": "Uthmani-sign",
              "indopak": "IndoPak-style", "mixed": "mixed Uthmani/IndoPak signs"}
EQUIV = [(0x06E1, 0x0652, "IndoPak sukun U+06E1", "standard sukun U+0652"), (0x0671, 0x0627, "alef wasla U+0671", "plain alef U+0627")]
# What each sign is used for in the Qur'an scripts (T3)
CONVENTIONS = {
    0x0652: "Sukun: silent-letter mark in Imlaei/Uthmani; IndoPak mostly uses U+06E1 instead",
    0x06E1: "IndoPak sukun (small high dotless head of khah)",
    0x0671: "Alef wasla: Uthmani only, the joining alef of ال, ابن …",
    0x0670: "Superscript (dagger) alef: long ā as a small mark (Uthmani/IndoPak) vs a full alef (Imlaei)",
    0x0640: "Tatweel: carrier for marks in Uthmani and IndoPak",
    0x06E5: "Small waw: Uthmani pronoun/extension mark", 0x06E6: "Small yeh: Uthmani pronoun/extension mark",
    0x0653: "Maddah above: madd sign (Uthmani, IndoPak)", 0x06E4: "Small high madda: IndoPak's madd sign",
    0x06DF: "Small high rounded zero: Uthmani silent-letter marker", 0x0656: "Subscript alef: IndoPak vowel mark",
    0x0657: "Inverted damma: IndoPak vowel mark (absent from many Uthmani fonts)", 0x0615: "Small high tah: IndoPak compulsory-stop marker",
    0x0655: "Hamza below: IndoPak", 0x0674: "High hamza: IndoPak writes hamza as a separate letter",
    0x0649: "Alef maksura: word-final ī/ā sometimes written with ى (Uthmani, IndoPak) vs ي (Imlaei)", 0x064A: "Arabic yeh",
    0x06CC: "Farsi yeh: IndoPak (Perso-Arabic letter); compare Arabic yeh U+064A and alef maksura U+0649",
    0x0643: "Arabic kaf", 0x06A9: "Keheh: IndoPak (Perso-Arabic letter); compare Arabic kaf U+0643",
    0x0622: "Alef with madda: Imlaei/IndoPak; Uthmani writes ا + maddah", 0x06DE: "Rub el hizb sign: Uthmani", 0x06E9: "Sajdah sign",
    0x06DD: "End of ayah sign: drawn around the verse number", 0x00A0: "No-break space: often placed before a verse number",
    0x06D6: "Madinah pause sign: continuation preferred", 0x06D7: "Madinah pause sign: pause preferred", 0x06D8: "Madinah pause sign: compulsory pause",
    0x06D9: "Madinah pause sign: pause forbidden", 0x06DA: "Madinah pause sign: permissible pause", 0x06DB: "Madinah pause sign: pause at either place",
    0x06DC: "Saktah: a brief stop without breath", 0x200B: "Zero-width space: IndoPak formatting character",
    0x200F: "Right-to-left mark: IndoPak formatting character", 0xFEFF: "Zero-width no-break space (BOM): IndoPak formatting character"}
PERSO_ARABIC = {
    0x067E: ("Peheh", "Persian/Urdu-associated letter"), 0x0679: ("Tteh", "Urdu-associated letter"), 0x0686: ("Tcheh", "Persian/Urdu-associated letter"),
    0x0688: ("Ddal", "Urdu-associated letter"), 0x0691: ("Rreh", "Urdu-associated letter"), 0x0698: ("Jeh", "Persian/Urdu-associated letter"),
    0x06A4: ("Veh", "Persian/Urdu and other language letter"), 0x06A9: ("Keheh", "Persian/Urdu-associated form; compare Arabic ك U+0643"),
    0x06AF: ("Gaf", "Persian/Urdu-associated letter"), 0x06BA: ("Noon Ghunna", "Urdu-associated letter"), 0x06BE: ("Heh Doachashmee", "Urdu-associated letter"),
    0x06C0: ("Heh with Yeh Above", "Persian/Urdu-associated letter"), 0x06C1: ("Heh Goal", "Urdu-associated form; compare Arabic ه U+0647"),
    0x06C2: ("Heh Goal with Hamza Above", "Urdu-associated letter"), 0x06C3: ("Teh Marbuta Goal", "Urdu-associated form; compare Arabic ة U+0629"),
    0x06CC: ("Farsi Yeh", "Persian/Urdu-associated yeh; compare Arabic ي U+064A"), 0x06D2: ("Yeh Barree", "Urdu-associated letter"),
    0x06D3: ("Yeh Barree with Hamza Above", "Urdu-associated letter")}
PERSIAN_DISTINCTIVE = {0x067E, 0x0686, 0x0698, 0x06AF, 0x06CC, 0x06A9}
URDU_DISTINCTIVE = {0x0679, 0x0688, 0x0691, 0x06BA, 0x06BE, 0x06C1, 0x06C2, 0x06C3, 0x06D2, 0x06D3}

# ----------------------------------------------------------------------------- report blocks
T = lambda headers, rows: ("table", headers, rows)
P = lambda text: ("p", text)
CODE = lambda text: ("code", text)
RAW = lambda h, md="(see report.html for the rendered view)": ("raw", h, md)

class Html(str):
    """A table cell that carries its own HTML; the plain string is what Markdown and JSON get."""
    def __new__(cls, plain, markup):
        o = super().__new__(cls, plain); o.markup = markup; return o

BADGE = {"Full": "ok", "Full (via decomposition)": "ok", "Near-full": "warn", "Partial": "warn", "Poor": "bad", "problem": "bad", "blocking": "bad", "DIFFERENT": "bad", "not compatible": "bad", "limited": "bad", "error": "bad",
         "warning": "warn", "partial": "warn", "fallback": "warn", "mostly": "warn", "no mark-to-mark": "warn",
         "note": "info", "same": "ok", "compatible": "ok", "good": "ok"}
def badge(text, cls): return Html(text, f"<span class='badge {cls}'>{html.escape(text)}</span>")
yesno = lambda v, bad="warn": badge("yes", "ok") if v else badge("no", bad)

def spans_by_char(text, cls_of):
    out = []
    for i, ch in enumerate(text):
        k = cls_of(ch)
        if k:
            if out and out[-1][1] == i and out[-1][2] == k: out[-1] = (out[-1][0], i + 1, k)
            else: out.append((i, i + 1, k))
    return out

def hl_html(text, spans):
    """Escape text and wrap spans (start, end, css-class) in <span>; invisible characters inside a span are made visible."""
    out, pos, wide = [], 0, []
    for a, b, k in spans:            # widen to the whole letter + marks cluster so a lone mark is easy to see
        while a > 0 and kind(text[a]) == "mark": a -= 1
        while b < len(text) and kind(text[b]) == "mark": b += 1
        wide.append((a, b, k))
    for a, b, k in sorted(wide):
        if a < pos: continue
        seg = "".join(f"‹{cp(ch)}›" if ud.category(ch) in ("Cf", "Cc") and ord(ch) not in ARABIC_CF else ch for ch in text[a:b])
        out.append(html.escape(text[pos:a])); out.append(f"<span class='{k}'>{html.escape(seg)}</span>"); pos = b
    out.append(html.escape(text[pos:])); return "".join(out)

def excerpt(text, spans, width=34):
    """A window of the line around its first highlighted span (never cut inside a letter + marks cluster)."""
    if not spans or len(text) <= 2 * width + 10: return text, spans, False, False
    a, b = max(0, spans[0][0] - width), min(len(text), spans[0][1] + width)
    while a < spans[0][0] and kind(text[a]) == "mark": a += 1
    while b < len(text) and kind(text[b]) == "mark": b += 1
    return text[a:b], [(x - a, y - a, k) for x, y, k in spans if x >= a and y <= b], a > 0, b < len(text)

def ctx_html(text, spans, width=34):
    t, sp, pre, post = excerpt(text, spans, width)
    return ("… " if pre else "") + hl_html(t, sp) + (" …" if post else "")

def matrix(corner, rows, cols, cells, col_titles=None, ok_sym="✓", bad_sym="×"):
    """A grid of font x item cells (green = fine, red = problem), HTML plus a Markdown twin."""
    col_titles = col_titles or [""] * len(cols)
    h = ("<div class='scroll'><table class='hm'><thead><tr><th>" + html.escape(corner) + "</th>" +
         "".join(f"<th title=\"{html.escape(t)}\">{html.escape(c)}</th>" for c, t in zip(cols, col_titles)) + "</tr></thead><tbody>")
    for lab, row in zip(rows, cells):
        h += "<tr><th class='rl'>" + (lab.markup if isinstance(lab, Html) else html.escape(str(lab))) + "</th>" + "".join(
            f"<td class='{'x' if v else 'o'}'>{bad_sym if v else ok_sym}</td>" for v in row) + "</tr>"
    h += "</tbody></table></div>"
    md = "| " + corner + " | " + " | ".join(cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n" + "\n".join(
        "| " + str(lab) + " | " + " | ".join(bad_sym if v else ok_sym for v in row) + " |" for lab, row in zip(rows, cells))
    return RAW(h, md)

def cell_html(c):
    if isinstance(c, Html): return c.markup
    s = str(c)
    if s in BADGE: return f"<span class='badge {BADGE[s]}'>{html.escape(s)}</span>"
    m = re.fullmatch(r"(\d+%) — (compatible|mostly|partial|not compatible)", s)
    if m: return f"<span class='badge {BADGE[m.group(2)]}'>{m.group(1)} {m.group(2)}</span>"
    return ar_html(s)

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
                       + "".join("<tr>" + "".join(f"<td>{cell_html(c)}</td>" for c in r) + "</tr>" for r in b[2]) + "</tbody></table></div>")
    return "\n".join(out)

def blocks_md(bl):
    out = []
    for b in bl:
        if b[0] == "p": out.append(b[1] + "\n")
        elif b[0] == "code": out.append("```css\n" + b[1] + "\n```\n")
        elif b[0] == "raw": out.append(b[2] + "\n")
        elif b[0] == "table":
            esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
            out.append("| " + " | ".join(esc(h) for h in b[1]) + " |\n|" + "---|" * len(b[1]) + "\n" +
                       "\n".join("| " + " | ".join(esc(c) for c in r) + " |" for r in b[2]) + "\n")
    return "\n".join(out)

def fmt_ids(ids, n=8):
    ids = list(ids)
    return ", ".join(ids[:n]) + (f" … +{len(ids) - n}" if len(ids) > n else "")

def short_list(items, n=5):
    items = list(items)
    return ", ".join(items[:n]) + (f" … +{len(items) - n}" if len(items) > n else "")

def ranges(chars, gap=0, exclude_pua=False):
    """CSS unicode-range text. gap>0 merges ranges separated by at most that many code points; exclude_pua drops private-use code points."""
    cps = sorted({ord(c) if isinstance(c, str) else int(c) for c in chars})
    if exclude_pua: cps = [x for x in cps if not 0xE000 <= x <= 0xF8FF]
    if not cps: return ""
    out, a = [], cps[0]; b = a
    for c in cps[1:]:
        if c <= b + 1 + gap: b = c
        else: out.append((a, b)); a = b = c
    out.append((a, b))
    return ",".join(f"U+{x:04X}" if x == y else f"U+{x:04X}-{y:04X}" for x, y in out)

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

WEIGHT_LABEL = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
WIDTH_LABEL = {1: "UltraCondensed", 2: "ExtraCondensed", 3: "Condensed", 4: "SemiCondensed", 5: "Normal", 6: "SemiExpanded", 7: "Expanded", 8: "ExtraExpanded", 9: "UltraExpanded"}
ARABIC_BLOCKS_RANGES = [(0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)]

def _date(v):
    try: d = datetime(1904, 1, 1) + timedelta(seconds=int(v))
    except Exception: return ""
    return d.strftime("%Y-%m-%d") if d.year >= 1990 else ""     # 0 / Unix-epoch values mean "not recorded"

def load_fonts(paths):
    fonts, skipped = [], []
    for p, root in iter_font_files(paths):
        rel = p.relative_to(root).as_posix()
        try:
            f = TTFont(p, fontNumber=0, lazy=True)
            cm, glyphs_mapped = set(), set()
            for t in f["cmap"].tables:
                if t.isUnicode(): cm.update(t.cmap); glyphs_mapped.update(t.cmap.values())
            if 0x0627 not in cm: skipped.append(f"{rel} (no Arabic letters)"); continue
            nm = f["name"]; g = lambda i: (nm.getDebugName(i) or "").strip()
            feats, scripts = set(), set()
            for tab in ("GSUB", "GPOS"):
                if tab in f:
                    try:
                        feats |= {r.FeatureTag for r in f[tab].table.FeatureList.FeatureRecord}
                        scripts |= {r.ScriptTag for r in f[tab].table.ScriptList.ScriptRecord}
                    except Exception: pass
            try:
                upem = f["head"].unitsPerEm; hh = f["hhea"]
                line_h = (hh.ascent - hh.descent + hh.lineGap) / upem
            except Exception: line_h = None
            os2 = f["OS/2"] if "OS/2" in f else None; head = f["head"]
            subs = sorted({(t.platformID, t.platEncID, t.format) for t in f["cmap"].tables})
            declared, declared_empty, bits = [], [], set()
            if os2 is not None:
                try: bits = set(os2.getUnicodeRanges())
                except Exception: bits = set()
                for bit in sorted(bits):          # one bit can stand for several ranges: it is empty only if none has a character
                    if bit < len(OS2_UNICODE_RANGES):
                        entries = OS2_UNICODE_RANGES[bit]; declared.append(" / ".join(n for n, _ in entries))
                        if not any(any(lo <= c <= hi for c in cm) for _, (lo, hi) in entries): declared_empty.append(" / ".join(n for n, _ in entries))
            fonts.append({"path": p, "file": rel, "full": g(4) or p.stem, "family": g(1), "version": g(5),
                          "license": g(13), "license_url": g(14), "copyright": g(0), "glyphs": f["maxp"].numGlyphs,
                          "fstype": os2.fsType if os2 is not None else None, "cmap": cm, "feats": feats, "scripts": scripts,
                          "pua": sum(1 for c in cm if 0xE000 <= c <= 0xF8FF), "size": p.stat().st_size, "line_h": line_h,
                          "sha": hashlib.sha256(p.read_bytes()).hexdigest()[:12],
                          "designer": g(9), "manufacturer": g(8), "vendor_url": g(11), "description": g(10), "trademark": g(7),
                          "vendor_id": (str(os2.achVendID).strip("\x00 ") if os2 is not None else ""),
                          "created": _date(head.created), "modified": _date(head.modified), "revision": round(float(head.fontRevision), 3),
                          "weight": WEIGHT_LABEL.get(getattr(os2, "usWeightClass", 0), str(getattr(os2, "usWeightClass", "?"))),
                          "width": WIDTH_LABEL.get(getattr(os2, "usWidthClass", 0), str(getattr(os2, "usWidthClass", "?"))),
                          "outline": "CFF2" if "CFF2" in f else "CFF" if "CFF " in f else "glyf" if "glyf" in f else "?",
                          "flavor": f.flavor or "plain sfnt", "cmap_subs": subs,
                          "win_cmap": any(pl == 3 and en in (1, 10) for pl, en, _ in subs),
                          "colour": [t.strip() for t in ("COLR", "CPAL", "SVG ", "sbix", "CBDT", "CBLC") if t in f],
                          "axes": [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in f["fvar"].axes] if "fvar" in f else [],
                          "axis_names": {a.axisTag: (nm.getDebugName(a.axisNameID) or a.axisTag) for a in f["fvar"].axes} if "fvar" in f else {},
                          "instances": [{"name": nm.getDebugName(i.subfamilyNameID) or "?", "coords": dict(i.coordinates)} for i in f["fvar"].instances] if "fvar" in f else [],
                          "mapped_glyphs": len(glyphs_mapped), "declared": declared, "declared_empty": declared_empty, "arab_declared": 13 in bits,
                          "ar_count": sum(1 for c in cm if any(lo <= c <= hi for lo, hi in ARABIC_BLOCKS_RANGES)),
                          "hint_text": " ".join([p.stem, g(1), g(16), g(17), g(4), g(10)]).lower()})
        except Exception as e:
            skipped.append(f"{rel} ({e})")
    return fonts, skipped

STYLE_TOKENS = [("Nastaleeq", ("nastaleeq", "nastaliq")), ("Naskh", ("naskh",)), ("Kufi", ("kufi", "kufic")), ("Thuluth", ("thuluth",)),
                ("Maghribi", ("maghribi", "maghriby")), ("Ruq'ah", ("ruqah", "ruq'ah", "ruqaa"))]
PRODUCT_TOKENS = [("KFGQPC/QPC", ("kfgqpc", "qpc", "uthman taha", "uthmanic")), ("DigitalKhatt", ("digital khatt", "digitalkhatt")),
                  ("IndoPak", ("indopak", "indo-pak")), ("Amiri", ("amiri",)), ("Noto", ("noto",)), ("Adobe", ("adobe arabic", "adobearabic", "font-arabic")),
                  ("Scheherazade", ("scheherazade",))]
RIWAYAH_TOKENS = [("Hafs", ("hafs",)), ("Warsh", ("warsh",)), ("Qalun", ("qalun", "qaloon")), ("Shu'bah", ("shuabah", "shubah", "shu'bah"))]

def name_hints(f):
    """Labels read from the font's file name and name table only: hints about the product, not proof."""
    h = f["hint_text"]; out = []
    for tokens in (STYLE_TOKENS, PRODUCT_TOKENS, RIWAYAH_TOKENS):
        out += [lab for lab, ts in tokens if any(t in h for t in ts)]
    return out

def encoding_model(f):
    if f["ar_count"] < 60 and f["pua"] >= 100: return "Page-glyph codes (QCF-style): needs matching coded text"
    if f["pua"] >= 100: return f"Unicode text + {f['pua']} private-use glyphs"
    if f["glyphs"] and (f["glyphs"] - f["mapped_glyphs"]) / f["glyphs"] >= 0.85: return "Unicode text; glyphs built by shaping"
    return "Unicode text"

OFL_RE = re.compile(r"open font license|\bOFL\b|scripts\.sil\.org/OFL|openfontlicense", re.I)
RESTRICT_RE = re.compile(r"(prohibit|forbid|not (?:be )?(?:permitted|allowed)|may not|must not|shall not|no right)[^.]{0,160}(modif|alter|reverse|adapt|derivative)"
                         r"|(modif|alter|reverse engineer)[^.]{0,100}(prohibit|forbid|not (?:be )?permitted|not allowed)", re.I)
def licence_signal(f):
    """(label, css class) from the licence strings stored in the font: a hint, not legal advice."""
    txt = " ".join([f["copyright"], f["license"], f["license_url"], f["trademark"]])
    if OFL_RE.search(txt): return "open licence (SIL OFL)", "ok"
    if RESTRICT_RE.search(txt): return "restricts modification", "bad"
    if not f["license"] and not f["license_url"]: return "no licence text in the font", "warn"
    return "read the licence", "warn"

def embed_label(v):
    if v is None: return "unknown"
    if v == 0: return "installable (no restriction flag)"
    out = [l for bit, l in ((0x2, "restricted"), (0x4, "preview & print"), (0x8, "editable"), (0x100, "no subsetting"), (0x200, "bitmap only")) if v & bit]
    return ", ".join(out) or f"flags {v}"

def script_score(f, s): return 100 * sum(c in f["cmap"] for c in SIG[s]) / len(SIG[s])

def shaping(f):
    ft = f["feats"]; join = [x for x in ("init", "medi", "fina", "calt", "rclt", "rlig") if x in ft]
    mark = [x for x in ("mark", "abvm", "blwm") if x in ft]
    base = "arab" in f["scripts"] and join and mark
    verdict = "good" if base and "mkmk" in ft else "no mark-to-mark" if base else "limited"
    return {"verdict": verdict, "join": join, "mark": mark, "mkmk": "mkmk" in ft, "arab": "arab" in f["scripts"],
            "score": {"good": 1.0, "no mark-to-mark": 0.7, "limited": 0.3}[verdict]}

def _tt(c, f):
    key = ("tt", f["file"])
    if key not in c.cache:
        tt = TTFont(f["path"], fontNumber=0)
        c.cache[key] = (tt, tt.getGlyphSet(), tt.getBestCmap() or {}, tt["hmtx"] if "hmtx" in tt else None)
    return c.cache[key]

def _hb_handle(c, f):
    key = ("hb", f["file"])
    if key not in c.cache:
        tt, gs, _, _ = _tt(c, f)
        if f["path"].suffix.lower() in (".woff", ".woff2"):       # HarfBuzz cannot read WOFF/WOFF2: give it plain font data
            plain = TTFont(f["path"], recalcTimestamp=False); plain.flavor = None; buf = io.BytesIO(); plain.save(buf); blob = hb.Blob(buf.getvalue())
        else: blob = hb.Blob.from_file_path(str(f["path"]))
        c.cache[key] = (hb.Font(hb.Face(blob)), gs, tt.getGlyphOrder(), {})
    return c.cache[key]

def _bounds(c, f, gname):
    memo = c.cache.setdefault(("gb", f["file"]), {})
    if gname not in memo:
        try: pen = BoundsPen(_tt(c, f)[1]); _tt(c, f)[1][gname].draw(pen); memo[gname] = pen.bounds
        except Exception: memo[gname] = None
    return memo[gname]

def _hb_run(c, f, text):
    """Shape text and measure it: total advance, highest and lowest ink in font units (mark positioning included). None without HarfBuzz."""
    if hb is None: return None
    font, gs, order, _ = _hb_handle(c, f); memo = c.cache.setdefault(("hbr", f["file"]), {})
    if text in memo: return memo[text]
    try:
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); buf.direction = "rtl"; buf.script = "Arab"; buf.language = "ar"
        hb.shape(font, buf, {}); adv, top, low = 0, None, None
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            adv += pos.x_advance; b = _bounds(c, f, order[info.codepoint])
            if b:
                t_, l_ = b[3] + pos.y_offset, b[1] + pos.y_offset
                top = t_ if top is None else max(top, t_); low = l_ if low is None else min(low, l_)
        memo[text] = {"adv": adv, "top": top, "low": low}
    except Exception: memo[text] = None
    return memo[text]

def _hb_shape(c, f, text):
    """Shape text with HarfBuzz: (glyphs that draw something, whether .notdef appears); None if HarfBuzz is not installed."""
    if hb is None: return None
    font, gs, order, memo = _hb_handle(c, f)
    if text in memo: return memo[text]
    try:
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); buf.direction = "rtl"; buf.script = "Arab"; buf.language = "ar"
        hb.shape(font, buf, {}); ink, notdef = 0, False
        for info in buf.glyph_infos:
            notdef |= info.codepoint == 0
            pen = BoundsPen(gs); gs[order[info.codepoint]].draw(pen); ink += pen.bounds is not None
        memo[text] = (ink, notdef)
    except Exception: memo[text] = None
    return memo[text]

def char_state(c, f, ch):
    """One decision per (font, character), shared by the text report and the Qur'an corpora:
       ok | decomp (no glyph of its own but drawn from base + mark) | fixed / unverified (empty nominal glyph, drawn by shaping) |
       zero (letter with zero width) | fail (not rendered). Returns (state, note)."""
    memo = c.cache.setdefault(("cs", f["file"]), {})
    if ch in memo: return memo[ch]
    cm = f["cmap"]; res = ("ok", "")
    if ord(ch) not in cm:
        nfd = ud.normalize("NFD", ch); why = "the font has no glyph for it"
        for a_, b_, la, lb in EQUIV:
            if ord(ch) == a_ and b_ in cm: why = f"the font has no glyph for it (it has {lb} instead: a different encoding)"
        if PUA_RE.match(ch): why = "private-use code: only fonts built for that encoding have it"
        res = ("fail", why)
        if nfd != ch and all(ord(x) in cm for x in nfd):
            shaped = _hb_shape(c, f, ("\u0628" + ch) if kind(ch) == "mark" else ch)
            if shaped is None or (shaped[0] > 0 and not shaped[1]):
                res = ("decomp", " + ".join(show_ch(x) for x in nfd) + (" (checked with HarfBuzz)" if shaped else " (by Unicode decomposition; install uharfbuzz to verify)"))
    else:
        tt, gs, bcm, hm = _tt(c, f); name = bcm.get(ord(ch))
        if name:
            try:
                pen = BoundsPen(gs); gs[name].draw(pen); empty = pen.bounds is None
            except Exception: empty = False
            if empty and not ignorable(ch):
                base = "\u0627" if kind(ch) == "mark" else ""
                x, y = _hb_shape(c, f, base + ch), (_hb_shape(c, f, base) if base else (0, False))
                if x is not None and y is not None: res = ("fixed", "") if x[0] > y[0] else ("fail", "the glyph exists but is empty (draws nothing)")
                elif kind(ch) == "letter" and {"init", "medi", "fina", "calt", "rlig", "rclt"} & f["feats"]: res = ("unverified", "")
                else: res = ("fail", "the glyph exists but is empty (draws nothing)")
            elif not empty and kind(ch) == "letter" and hm and hm[name][0] == 0: res = ("zero", "")
    memo[ch] = res
    return res

ARABIC_LETTERS = [chr(x) for x in range(0x0621, 0x064B) if x != 0x0640]

def font_metrics(c, f):
    """Vertical metrics, x-height / cap height, advance widths and Arabic extents, all in font units (divide by upem for em)."""
    key = ("fm", f["file"])
    if key in c.cache: return c.cache[key]
    tt, gs, bcm, hm = _tt(c, f); upem = tt["head"].unitsPerEm; hh = tt["hhea"]; os2 = tt["OS/2"] if "OS/2" in tt else None
    m = {"upem": upem, "hhea": (hh.ascent, hh.descent, hh.lineGap), "typo": None, "win": None, "use_typo": False, "xh": None, "cap": None,
         "xh_measured": False, "cap_measured": False, "xavg": None}
    if os2 is not None:
        m.update(typo=(os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap), win=(os2.usWinAscent, os2.usWinDescent), use_typo=bool(os2.fsSelection & (1 << 7)),
                 xh=getattr(os2, "sxHeight", 0) or None, cap=getattr(os2, "sCapHeight", 0) or None, xavg=os2.xAvgCharWidth)
    def top_of(ch):
        n = bcm.get(ord(ch)); b = _bounds(c, f, n) if n else None
        return b[3] if b else None
    if not m["xh"] and (v := top_of("x")): m["xh"], m["xh_measured"] = v, True
    if not m["cap"] and (v := top_of("H")): m["cap"], m["cap_measured"] = v, True
    adv, lows = {}, {}; alef = None
    for ch in ARABIC_LETTERS:
        if ord(ch) not in f["cmap"]: continue
        r = _hb_run(c, f, ch)
        if r: adv[ch] = r["adv"]; lows[ch] = r["low"]; alef = r["top"] if ch == "\u0627" else alef
        else:
            n = bcm.get(ord(ch)); b = _bounds(c, f, n) if n else None
            if hm and n: adv[ch] = hm[n][0]
            if b: lows[ch] = b[1]; alef = b[3] if ch == "\u0627" else alef
    m["adv"] = adv; m["alef_top"] = alef
    lows = {k: v for k, v in lows.items() if v is not None}
    m["deepest"] = min(lows.items(), key=lambda kv: kv[1]) if lows else None
    sp = bcm.get(0x20); m["space"] = hm[sp][0] if hm and sp else None
    tr = _hb_run(c, f, "\u0640") if 0x640 in f["cmap"] else None; tn = bcm.get(0x640)
    m["tatweel"] = tr["adv"] if tr else (hm[tn][0] if hm and tn else None)
    c.cache[key] = m
    return m

def kerning_info(c, f):
    """Built-in kerning: pairs in the legacy kern table and in GPOS pair adjustments (explicit pairs and class pairs expanded to glyph pairs)."""
    key = ("kern", f["file"])
    if key in c.cache: return c.cache[key]
    tt = _tt(c, f)[0]; kern_pairs = explicit = expanded = 0; arab_kern = has_feature = False
    if "kern" in tt:
        for st in tt["kern"].kernTables: kern_pairs += len(getattr(st, "kernTable", None) or {})
    if "GPOS" in tt:
        g = tt["GPOS"].table
        for lk in (g.LookupList.Lookup if g.LookupList else []):
            for st in lk.SubTable:
                typ = lk.LookupType
                if typ == 9: typ, st = st.ExtensionLookupType, st.ExtSubTable
                if typ != 2: continue
                if st.Format == 1: explicit += sum(len(ps.PairValueRecord) for ps in st.PairSet)
                elif st.Format == 2:
                    cd1 = st.ClassDef1.classDefs if st.ClassDef1 else {}; cd2 = st.ClassDef2.classDefs if st.ClassDef2 else {}
                    size1 = collections.Counter(cd1.values()); size2 = collections.Counter(cd2.values())
                    size1[0] = max(len(st.Coverage.glyphs) - sum(v for k, v in size1.items() if k), 0)
                    for i1, rec1 in enumerate(st.Class1Record):
                        for i2, rec2 in enumerate(rec1.Class2Record):
                            v = rec2.Value1
                            if i2 and v is not None and any(getattr(v, a_, 0) for a_ in ("XAdvance", "XPlacement", "YPlacement", "YAdvance")): expanded += size1.get(i1, 0) * size2.get(i2, 0)
        if g.FeatureList:
            has_feature = any(r.FeatureTag == "kern" for r in g.FeatureList.FeatureRecord)
            for r in (g.ScriptList.ScriptRecord if g.ScriptList else []):
                if r.ScriptTag == "arab":
                    ls = [r.Script.DefaultLangSys] + [x.LangSys for x in r.Script.LangSysRecord]
                    idx = {i for l in ls if l for i in l.FeatureIndex}
                    arab_kern = any(g.FeatureList.FeatureRecord[i].FeatureTag == "kern" for i in idx)
    c.cache[key] = {"kern_table": kern_pairs, "gpos_explicit": explicit, "gpos_class": expanded, "arab_kern": arab_kern, "kern_feature": has_feature}
    return c.cache[key]

def font_health(c, f):
    """What c.needed looks like in this font: blank (not drawn), fixed / unverified (empty nominal glyph, drawn by shaping), zero width, decomposed."""
    key = ("health", f["file"])
    if key not in c.cache:
        st = {ch: char_state(c, f, ch) for ch in c.needed}
        c.cache[key] = {"blank": [ch for ch, (s_, w) in st.items() if s_ == "fail" and "empty" in w], "zero": [ch for ch, (s_, _) in st.items() if s_ == "zero"],
                        "space": 0x20 in f["cmap"], "nbsp": 0xA0 in f["cmap"], "fixed": [ch for ch, (s_, _) in st.items() if s_ == "fixed"],
                        "unverified": [ch for ch, (s_, _) in st.items() if s_ == "unverified"],
                        "decomp": {ch: w for ch, (s_, w) in st.items() if s_ == "decomp"}}
    return c.cache[key]

def embed_face(c, f, text):
    """Embed a font in the HTML as a subset holding only the characters of the sample lines (shaping tables kept)."""
    if f["file"] in c.fam: return c.fam[f["file"]]
    fam = f"S{len(c.fam)}"; c.fam[f["file"]] = fam
    try:
        o = ftsubset.Options(); o.layout_features = ["*"]; o.flavor = "woff2"; o.hinting = False; o.notdef_outline = True
        o.name_IDs = [1, 2]; o.drop_tables += ["DSIG"]
        font = ftsubset.load_font(str(f["path"]), o); ss = ftsubset.Subsetter(o); ss.populate(text=text); ss.subset(font)
        buf = io.BytesIO(); ftsubset.save_font(font, buf, o); data, mime, fmt = buf.getvalue(), "font/woff2", "woff2"
    except Exception:
        data = f["path"].read_bytes(); mime, fmt = FONT_EXT[f["path"].suffix.lower()]
    c.face_css.append(f"@font-face{{font-family:'{fam}';src:url(data:{mime};base64,{base64.b64encode(data).decode()}) format('{fmt}');}}")
    return fam

# ----------------------------------------------------------------------------- text loading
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

# ----------------------------------------------------------------------------- Qur'an reference texts
SCRIPT_FILE_TOKENS = [("indopak", ("indopak", "indo-pak", "nastaleeq", "nastaliq")),
                      ("uthmani", ("uthmani", "uthmanic", "hafs", "qpc", "madani", "madinah")), ("imlaei", ("imlaei", "imlai", "simple", "clean"))]
FOLD = str.maketrans({"ک": "ك", "ی": "ي", "ہ": "ه", "ھ": "ه", "ۃ": "ه", "ۀ": "ه", "ة": "ه", "ى": "ي", "ٱ": "ا"})
MATCH_LABEL = {0: "exact", 1: "same consonants (marks or spelling differ)", 2: "your line is part of a verse", 3: "your line quotes verse(s)", 4: "near match (letters differ)"}

def norm_text(t): return " ".join(ud.normalize("NFC", t.replace("\u0640", "")).split())

def _strip(t):
    """Letters only: marks, tatweel, signs, digits and format characters removed; hamza/alef/yeh/heh variants folded."""
    out = []
    for ch in ud.normalize("NFD", t):
        cat = ud.category(ch)
        if ch == " ": out.append(ch); continue
        if cat[0] in "MCZ" or cat in ("Nd", "Lm") or PUA_RE.match(ch) or ch in "\u0640\u06DE\u06E9": continue
        out.append(ch)
    return "".join(out).translate(FOLD)

def skel_heavy(t): return [w for w in (re.sub("[اءويى]", "", w) for w in _strip(t).split()) if w]

def word_diff(line, ref):
    """Compare your words with a reference verse: spans in your line (css 'gm' = different letters, 'gi' = only marks/spelling) and a list of differences."""
    lw = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", line)]; rw = ref.split()
    sm = difflib.SequenceMatcher(None, [_strip(w[2]) for w in lw], [_strip(w) for w in rw], autojunk=False)
    spans, diffs = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                if norm_text(lw[i1 + k][2]) != norm_text(rw[j1 + k]):
                    spans.append((lw[i1 + k][0], lw[i1 + k][1], "gi")); diffs.append(("marks/spelling", lw[i1 + k][2], rw[j1 + k]))
        elif tag in ("replace", "delete"):
            spans += [(lw[k][0], lw[k][1], "gm") for k in range(i1, i2)]
            diffs.append(("letters" if tag == "replace" else "extra word", " ".join(w[2] for w in lw[i1:i2]), " ".join(rw[j1:j2])))
        elif tag == "insert": diffs.append(("missing word", "", " ".join(rw[j1:j2])))
    return spans, diffs

class Corpus:
    """One reference Qur'an text: verse key -> text, with the lookup tables used for matching."""
    def __init__(s, name, path, rows, script, label, source=""):
        s.name, s.path, s.rows, s.script, s.label, s.source = name, path, rows, script, label, source
        s.keys = [k for k, _ in rows]; s.texts = [t for _, t in rows]; s.ready = False
        s.short = LABEL.get(script, name)
    def prepare(s):
        if s.ready: return
        s.exact, s.skel, s.vsk, s.widx = collections.defaultdict(list), collections.defaultdict(list), [], collections.defaultdict(list)
        for i, (k, t) in enumerate(s.rows):
            hw = skel_heavy(t); sk = " ".join(hw)
            s.exact[norm_text(t)].append(k); s.skel[sk].append(k); s.vsk.append((k, " " + sk + " ", len(hw)))
            for w in set(hw): s.widx[w].append(i)
        s.ready = True

def read_corpus(path, manifest=None):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    entries = list(data.items()) if isinstance(data, dict) else [(None, v) for v in data]; rows = []
    for n, (k, v) in enumerate(entries, 1):
        if isinstance(v, dict):
            t = v.get("text")
            key = v.get("verse_key") or (k if k is not None else None) or (f"{v['surah']}:{v['ayah']}" if "surah" in v and "ayah" in v else str(n))
        elif isinstance(v, str): t, key = v, (k if k is not None else n)
        else: continue
        if isinstance(t, str) and t.strip(): rows.append((str(key), t.translate({ord(x): None for x in INVISIBLE}).strip()))
    if len(rows) < 10: return None
    stem = Path(path).stem; low = stem.lower(); m = (manifest or {}).get(Path(path).name, {})
    script = m.get("script") or next((sc for sc, toks in SCRIPT_FILE_TOKENS if any(t in low for t in toks)), None)
    if not script:
        cnt = collections.Counter(identify_line(t) for _, t in rows[:600]); top = max(cnt, key=cnt.get)
        script = {"imlaei-like": "imlaei", "unmarked": "imlaei"}.get(top, top)
    return Corpus(stem, Path(path), rows, script, m.get("label") or f"{stem} ({LABEL.get(script, script)})", m.get("source", ""))

def collect_corpora(paths):
    corpora, seen = [], set()
    for p in paths:
        p = Path(p); manifest = {}
        files = sorted(p.glob("*.json"), key=lambda x: x.name.lower()) if p.is_dir() else [p]
        mf = (p if p.is_dir() else p.parent) / "manifest.json"
        if mf.exists():
            try: manifest = {e["file"]: e for e in json.loads(mf.read_text(encoding="utf-8-sig")).get("references", []) if "file" in e}
            except Exception: pass
        for f in files:
            if f.name.lower().startswith("manifest") or "wbw" in f.name.lower() or f.resolve() in seen: continue
            try: corp = read_corpus(f, manifest)
            except Exception: corp = None
            if corp: corpora.append(corp); seen.add(f.resolve())
    return corpora

def match_lines(c):
    """Find which of your lines are Qur'anic verses: exact, same consonant skeleton, part of / quoting a verse, or near (typo)."""
    cs = c.corpora; [x.prepare() for x in cs]; out = []
    for i, l in enumerate(c.lines):
        n = norm_text(l); hw = skel_heavy(l); sk = " ".join(hw); hit = None
        ex = [(x, x.exact[n]) for x in cs if n in x.exact]
        if ex: hit = {"tier": 0, "corpus": ex[0][0], "keys": ex[0][1][:4], "also": [x.short for x, _ in ex[1:]]}
        elif sk:
            sm = [(x, x.skel[sk]) for x in cs if sk in x.skel]
            if sm: hit = {"tier": 1, "corpus": sm[0][0], "keys": sm[0][1][:4], "also": [x.short for x, _ in sm[1:]]}
        if not hit and len(hw) >= 3:
            sp = " " + sk + " "
            for x in cs:
                ks = [k for k, vs, _ in x.vsk if sp in vs]
                if ks: hit = {"tier": 2, "corpus": x, "keys": ks[:4], "also": []}; break
            if not hit:
                for x in cs:
                    ks = [k for k, vs, nw in x.vsk if nw >= 3 and vs in sp]
                    if ks: hit = {"tier": 3, "corpus": x, "keys": ks[:6], "also": []}; break
        if not hit and len(hw) >= 4:
            want = set(hw)
            for x in cs:
                cnt = collections.Counter(vi for w in want if len(x.widx.get(w, ())) <= 400 for vi in x.widx[w])
                for vi, k in cnt.most_common(4):
                    if k < max(3, 0.7 * len(want)): break
                    if difflib.SequenceMatcher(None, hw, x.vsk[vi][1].split(), autojunk=False).ratio() >= 0.85:
                        hit = {"tier": 4, "corpus": x, "keys": [x.keys[vi]], "also": []}; break
                if hit: break
        if hit:
            hit.update(id=c.ids[i], idx=i, spans=[], diffs=[])
            if hit["tier"] in (1, 4):
                x = hit["corpus"]; hit["spans"], hit["diffs"] = word_diff(l, x.texts[x.keys.index(hit["keys"][0])])
            out.append(hit)
    return out

INVISIBLE = "\u200e\u200f\ufeff"
def make_rows(src, items):
    """items: (id, raw text, group) -> rows with cleaned text; what was cleaned is remembered so the report can say so."""
    rows = []
    for i, raw, g in items:
        t = raw.translate({ord(x): None for x in INVISIBLE}); stripped = t.strip()
        rows.append({"id": i, "raw": raw, "text": stripped, "group": g, "src": src,
                     "had_invisible": t != raw, "trimmed": t != stripped})
    return rows

def read_json_rows(path, tkey, ikey, gkey):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    entries = list(data.items()) if isinstance(data, dict) else [(f"L{n + 1}", v) for n, v in enumerate(data)]
    if not gkey:
        first = next((v for _, v in entries if isinstance(v, dict)), {})
        gkey = next((k for k in GROUP_KEYS if k in first), None)
    items = []
    for k, v in entries:
        if isinstance(v, dict):
            t = v.get(tkey)
            if not isinstance(t, str): continue
            ident = v.get(ikey) if ikey else None
            if ident is None and not isinstance(data, dict): ident = v.get("verse_key", v.get("id"))
            items.append((str(ident if ident is not None else k), t, (str(v[gkey]) if gkey and gkey in v else None)))
        elif isinstance(v, str): items.append((str(k), v, None))
    return items, gkey

def read_text_items(src, lines):
    items = []
    for n, l in enumerate(lines, 1):
        if "\t" in l:
            a, b = l.split("\t", 1)
            if not ARABIC_RE.search(a) and len(a) <= 40: items.append((a.strip(), b, None)); continue
        items.append((f"{src}:{n}", l, None))
    return items

# ----------------------------------------------------------------------------- context + analysis
def rating_of(frac_ok, has_fail, via_decomposition):
    if not has_fail: return "Full (via decomposition)" if via_decomposition else "Full"
    return "Near-full" if frac_ok >= 0.99 else "Partial" if frac_ok >= 0.5 else "Poor"

class Ctx:
    def __init__(s, args, fonts, skipped, rows, weights, gkey=None, corpora=None):
        s.a, s.fonts, s.skipped, s.rows, s.weights, s.gkey = args, fonts, skipped, rows, weights, gkey
        s.corpora = corpora or []
        s.cache, s.face_css, s.fam, s.vfam = {}, [], {}, {}
        s.all_rows = rows
        s.rows = [r for r in rows if r["text"]]
        s.lines = [r["text"] for r in s.rows]; s.ids = [r["id"] for r in s.rows]; s.groups = [r["group"] for r in s.rows]
        s.counter = collections.Counter(c for l in s.lines for c in l)
        s.needed = {c: n for c, n in s.counter.items() if not ignorable(c)}
        s.char_ids = collections.defaultdict(list)
        for i, l in enumerate(s.lines):
            for ch in dict.fromkeys(l): s.char_ids[ch].append(s.ids[i])

    def has_text(s): return bool(s.lines)
    def has_refs(s): return bool(s.corpora)

    def ref_matches(s):
        if "rm" not in s.cache: s.cache["rm"] = match_lines(s) if s.corpora and s.lines else []
        return s.cache["rm"]

    def corpus_cov(s):
        """How well each font renders each whole reference Qur'an text (same per-character decision as the text report)."""
        if "cc" in s.cache: return s.cache["cc"]
        out = []
        for x in s.corpora:
            chars = collections.Counter(ch for t in x.texts for ch in t if not ignorable(ch)); uses = sum(chars.values())
            vsets = [frozenset(ch for ch in t if not ignorable(ch)) for t in x.texts]; rows = {}
            for f in s.fonts:
                st = {ch: char_state(s, f, ch) for ch in chars}
                fail = {ch for ch, (a_, _) in st.items() if a_ == "fail"}; dec = {ch: w for ch, (a_, w) in st.items() if a_ == "decomp"}
                ok = sum(1 for v in vsets if fail.isdisjoint(v)); lost = sum(chars[ch] for ch in fail)
                rows[f["file"]] = {"verses_ok": ok, "verses": len(vsets), "fail": sorted(fail, key=ord), "decomp": dec,
                                   "uses_ok_pct": 100 * (uses - lost) / uses if uses else 100.0, "rating": rating_of(ok / len(vsets), bool(fail), bool(dec))}
            out.append({"corpus": x, "chars": chars, "rows": rows})
        s.cache["cc"] = out
        return out

    def ltypes(s):
        if "lt" not in s.cache: s.cache["lt"] = [identify_line(l) for l in s.lines]
        return s.cache["lt"]

    def ident(s):
        if "ident" not in s.cache:
            c = collections.Counter(s.ltypes()); n = len(s.lines) or 1
            ind, uth = c["indopak"], c["uthmani"]; dec = ind + uth
            if dec == 0: v = "imlaei" if c["imlaei-like"] else None
            elif uth >= 3 * ind and uth / n >= 0.2: v = "uthmani"
            elif ind >= 3 * uth and ind / n >= 0.2: v = "indopak"
            elif dec / n < 0.2: v = "imlaei"
            else: v = "mixed"
            s.cache["ident"] = (v, c, dec)
        return s.cache["ident"]

    def same_font(s):
        if "dups" not in s.cache:
            g = collections.defaultdict(set)
            for f in s.fonts:
                g[("sha", f["sha"])].add(f["file"]); g[("fp", f["full"], f["version"], f["glyphs"], len(f["cmap"]))].add(f["file"])
            m = collections.defaultdict(set)
            for v in g.values():
                if len(v) > 1:
                    for x in v: m[x] |= v - {x}
            s.cache["dups"] = {k: sorted(v) for k, v in m.items()}
        return s.cache["dups"]

    def analyses(s):
        """Per font: which characters are not rendered and why, sub-scores, and the 0-100 score."""
        if "an" in s.cache: return s.cache["an"]
        res = {}
        for f in s.fonts:
            cm = f["cmap"]; h = font_health(s, f); blank, zero, sp, nb = h["blank"], h["zero"], h["space"], h["nbsp"]
            fail = {ch: why for ch in s.needed for st, why in [char_state(s, f, ch)] if st == "fail"}
            tot = {b: 0 for b in BUCKETS}; ok = dict(tot)
            for ch, n in s.needed.items():
                b = bucket(ch); tot[b] += n; ok[b] += 0 if ch in fail else n
            bad_idx = [i for i, l in enumerate(s.lines) if any(ch in fail for ch in set(l))]
            sh = shaping(f)
            fit, fit_detail = 1.0, {}
            if s.has_text():
                types = collections.Counter(s.ltypes()); acc = 0
                for t, n in types.items():
                    sc = sum(script_score(f, x) for x in LINE_SCRIPT[t]) / len(LINE_SCRIPT[t]) / 100; fit_detail[t] = (n, sc); acc += sc * n
                fit = acc / (sum(types.values()) or 1)
            health_items = len(zero) + (not sp) + (not nb)
            parts = {b: (ok[b] / tot[b] if tot[b] else None) for b in BUCKETS}
            parts.update({"lines": 1 - len(bad_idx) / (len(s.lines) or 1), "health": max(0.0, 1 - 0.25 * health_items),
                          "shaping": sh["score"], "script": fit})
            w = {k: v for k, v in s.weights.items() if parts.get(k) is not None}
            score = 100 * sum(w[k] * parts[k] for k in w) / (sum(w.values()) or 1)
            enc = [f"your text has {la} but this font only has {lb}" for a, b, la, lb in EQUIV if chr(a) in s.needed and a not in cm and b in cm]
            pua = sorted(ch for ch in s.needed if PUA_RE.match(ch))
            if pua and sum(ord(ch) in cm for ch in pua) < len(pua): enc.append(f"your text has {len(pua)} private-use code(s); this font maps {sum(ord(ch) in cm for ch in pua)}")
            res[f["file"]] = {"decomp": h["decomp"], "fail": fail, "parts": parts, "score": score, "bad_idx": bad_idx, "blank": blank, "zero": zero, "space": sp,
                              "nbsp": nb, "fixed": h["fixed"], "unverified": h["unverified"], "shaping": sh, "fit": fit, "fit_detail": fit_detail, "enc": enc, "tot": tot, "ok": ok}
        s.cache["an"] = res
        return res

    def ranked(s):
        if not s.has_text(): return sorted(s.fonts, key=lambda f: f["file"].lower())
        an = s.analyses()
        return sorted(s.fonts, key=lambda f: (-round(an[f["file"]]["score"], 4), len(an[f["file"]]["fail"]), f["file"].lower()))

    def stack(s):
        if "stack" not in s.cache:
            ranked, an = s.ranked(), s.analyses()
            prim = next((f for f in ranked if s.a.primary in (f["file"], f["path"].name)), None) if s.a.primary else None
            prim = prim or ranked[0]
            left = {ch: s.needed[ch] for ch in an[prim["file"]]["fail"]}; chain = [(prim, None)]
            while left:
                best = max((f for f in ranked if f is not prim and f not in [x for x, _ in chain]),
                           key=lambda f: sum(n for ch, n in left.items() if ch not in an[f["file"]]["fail"]), default=None)
                got = {ch: n for ch, n in left.items() if best and ch not in an[best["file"]]["fail"]}
                if not got: break
                chain.append((best, got)); [left.pop(ch) for ch in got]
            s.cache["stack"] = (chain, left)
        return s.cache["stack"]

    def common_samples(s):
        """A few lines of your text that stress a font differently; shown for every font in C1."""
        if "samp" in s.cache:
            return s.cache["samp"]
        L, n = s.lines, s.a.samples; picks = []
        def add(i, why):
            if i is not None and len(picks) < n and i not in [p for p, _ in picks]: picks.append((i, why))
        if L:
            add(max(range(len(L)), key=lambda i: sum(ch in MARKSET for ch in L[i])), "most marks")
            add(max(range(len(L)), key=lambda i: len(L[i])), "longest")
            add(next((i for i, l in enumerate(L) if any(chr(w) in l for w in WAQF)), None), "has pause (waqf) signs")
            add(next((i for i, l in enumerate(L) if any(bucket(ch) == "other" and not ignorable(ch) for ch in l)), None), "has non-Arabic characters")
            for i in range(len(L)): add(i, "first lines")
        s.cache["samp"] = picks
        return picks

# ----------------------------------------------------------------------------- questions
Q = {}
def question(qid, tab, text, needs_text=True, needs_refs=False):
    def deco(fn): Q[qid] = (tab, text, needs_text, fn, needs_refs); return fn
    return deco

def norm_name(s): return re.sub(r"[^a-z0-9]+", "", (s or "").lower())

# ============================================================================= FONTS TAB (no text needed)
@question("F1", "font", "Is each font file really the font its name suggests, and is any font stored twice?", needs_text=False)
def f1(c):
    dup = c.same_font(); rows, diff, errs = [], [], []
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        try:
            tt = TTFont(f["path"], fontNumber=0, lazy=True)
            ps = (tt["name"].getDebugName(6) or "").strip()
            tables = sorted(tt.reader.tables.values(), key=lambda t: -t.length)
            top = " ".join(f"{t.tag} {max(1, t.length // 1024)}K" for t in tables[:6])
            stem, fam, fulln, psn = norm_name(f["path"].stem), norm_name(f["family"]), norm_name(f["full"]), norm_name(ps)
            same = bool(stem) and (stem in (fam, fulln, psn) or fam in stem or fulln in stem or stem in fulln or stem in psn)
            if not same: diff.append(f["file"])
            dups_here = ", ".join(dup.get(f["file"], []))
            rows.append([f["file"], "same" if same else "DIFFERENT", f["family"] or "—", f["full"] or "—", ps or "—", (f["version"] or "—")[:28],
                         f"{f['size'] / 1024:.0f} KB", f"{f['glyphs']:,} / {len(f['cmap']):,}", str(len(tables)), top, f["sha"],
                         Html(dups_here or "—", f"<span class='dupe'>{html.escape(dups_here)}</span>" if dups_here else "—")])
            tt.close()
        except Exception as e:
            errs.append(f["file"]); rows.append([f["file"], "error", "—", "—", "—", str(e)[:40], f"{f['size'] / 1024:.0f} KB", "—", "—", "—", f["sha"], "—"])
    groups = {tuple(sorted({k, *v})) for k, v in dup.items()}
    ans = (f"{len(diff)} of {len(c.fonts)} files carry a file name that differs from the font's internal name"
           + (f": {', '.join(diff)}." if diff else "; all names agree.")
           + (f" {len(groups)} group(s) of files are the same font stored more than once: " + "; ".join(" = ".join(g) for g in sorted(groups)) + "." if groups else " No font is stored twice."))
    if errs: ans += f" {len(errs)} file(s) could not be read fully: {', '.join(errs)}."
    if c.skipped: ans += f" {len(c.skipped)} file(s) in the font folder were skipped (listed below the table)."
    skipped_block = [RAW("<p class='skipnote'><b>Skipped, not analysed:</b> " + "; ".join(html.escape(x) for x in c.skipped) + ". They have no Arabic letters, so they cannot be used for Arabic text.</p>",
                         "**Skipped, not analysed:** " + "; ".join(c.skipped) + ".")] if c.skipped else []
    return (ans, "attention" if diff or groups or c.skipped else "ok",
            [T(["File", "File name vs font name", "Family (name ID 1)", "Full name (ID 4)", "PostScript (ID 6)", "Version (ID 5)", "File size",
                "Glyphs / mapped characters", "Tables", "Largest tables (size)", "SHA-256 (first 12)", "Same font as"], rows),
             P("The file name proves nothing: vendors rename files, strip spaces, append version numbers or localise them. The name table inside the font is the identity, "
               "and the table directory (which tables, how big) with the glyph count is the fingerprint: two files with the same internal name but different sizes or tables are not the same font. "
               "“Same font as” lists files with an identical checksum, or the same name, version, glyph count and character count.")] + skipped_block)

@question("F2", "font", "Who made each font, and what do its licence and embedding flags allow?", needs_text=False)
def f2(c):
    rows, restricted, norecord = [], 0, 0
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        lab = embed_label(f["fstype"]); free = lab.startswith("installable")
        sig, cls = licence_signal(f); restricted += cls == "bad"; norecord += sig.startswith("no licence")
        when = " · ".join(x for x in (f["created"], f["modified"]) if x)
        rows.append([f["file"], f["designer"] or "—", f["manufacturer"] or f["vendor_id"] or "—", when or "—",
                     badge(lab, "ok" if free else "bad" if "restricted" in lab else "warn"), badge(sig, cls),
                     (f["license"] or f["copyright"])[:110] or "—", (f["license_url"] or f["vendor_url"])[:60] or "—"])
    risky = sum(1 for f in c.fonts if not embed_label(f["fstype"]).startswith("installable"))
    return (f"{restricted} font(s) carry a licence that restricts modification (so no subsetting or editing), {risky} carry an embedding restriction flag, and {norecord} have no licence text; read each licence before shipping.",
            "attention" if restricted or risky or norecord else "ok",
            [T(["Font", "Designer", "Manufacturer / vendor", "Created · modified", "Embedding flags (OS/2 fsType)", "Licence signal", "Licence / copyright text stored in the font", "Licence / vendor URL"], rows),
             P("The flags and the licence signal are hints, not legal advice. “Restricts modification” is read from the licence text stored in the font (words such as prohibits modification, alteration, reverse engineering); "
               "SIL OFL fonts are marked open. Dates help tell two files with the same name apart (the version string is in F1).")])

@question("F3", "font", "Which Quranic scripts is each font compatible with, and what kind of text does it expect?", needs_text=False)
def f3(c):
    def verdict(p): return "compatible" if p >= 95 else "mostly" if p >= 80 else "partial" if p >= 50 else "not compatible"
    rows, scores = [], {}
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        cells, miss = [], []
        for s_ in SIG:
            p = script_score(f, s_); scores.setdefault(s_, []).append(p); cells.append(f"{p:.0f}% — {verdict(p)}")
            m = [o for o in SIG[s_] if o not in f["cmap"]]
            miss.append(f"{LABEL[s_]}: " + (" ".join(f"{o:04X}" for o in m) if m else "none"))
        em = encoding_model(f)
        rows.append([f["file"]] + cells + ["; ".join(miss), badge(em, "bad" if em.startswith("Page-glyph") else "warn") if em != "Unicode text" else em,
                                           " · ".join(name_hints(f)) or "—"])
    best = {s_: max(c.fonts, key=lambda f: (script_score(f, s_), -f["pua"])) for s_ in SIG}
    paged = [f["file"] for f in c.fonts if encoding_model(f).startswith("Page-glyph")]
    ans = ("Fully compatible fonts per script: " + "; ".join(
        f"{LABEL[s_]} → {sum(1 for p in scores[s_] if p >= 95)} of {len(c.fonts)} (most complete: {best[s_]['file']})" for s_ in SIG) + "."
        + (f" Page-glyph (QCF-style) fonts that cannot show ordinary text: {', '.join(paged)}." if paged else " No page-glyph (QCF-style) font among them."))
    return (ans, "attention" if paged else "info",
            [T(["Font", "Uthmani", "Imlaei", "IndoPak", "Signature characters the font lacks (hex code points)", "Encoding model", "Name hints (style · product · riwayah)"], rows),
             P("Compatibility = share of that script's signature characters the font maps (95–100% compatible, 80–94% mostly, 50–79% partial, below 50% not compatible). "
               "It measures character support, not visual style: a font can map every IndoPak sign and still be drawn in Naskh. "
               "Encoding model: Unicode fonts show ordinary Arabic text; page-glyph (QCF) fonts hold one glyph per word behind private-use codes and need matching coded text; "
               "a font with many private-use glyphs next to ordinary Arabic (IndoPak) needs text that uses them. Name hints come only from the file name and name table: hints, not proof of the font's style or riwayah. "
               "How your own lines fit each font is in C1.")])

@question("F4", "font", "Does each font have the Qur'anic marks (waqf signs, saktah, ﷺ, ۞, ۩ …)?", needs_text=False)
def f4(c):
    fonts = sorted(c.fonts, key=lambda f: f["file"].lower()); allok = 0; rows, cells = [], []
    for f in fonts:
        miss = [o for o, _ in MARKS if o not in f["cmap"]]; allok += not miss
        rows.append(f["file"] + f"  ({len(MARKS) - len(miss)}/{len(MARKS)})"); cells.append([o not in f["cmap"] for o, _ in MARKS])
    grid = matrix("Font (marks present)", rows, [show_ch(chr(o)) for o, _ in MARKS], cells, [f"U+{o:04X} {l}" for o, l in MARKS])
    leg = [[f"U+{o:04X}", Html(l, f"<span class='ar'>{html.escape(l)}</span>"), f"{sum(1 for f in c.fonts if o not in f['cmap'])} of {len(c.fonts)}"] for o, l in MARKS]
    return (f"{allok} font(s) have all {len(MARKS)} checklist marks. Red cells show the missing ones.", "info",
            [grid, T(["Code", "Mark", "Fonts that lack it"], leg),
             P("Green ✓ = the font maps the mark, red × = it does not. Hover a column head for its code point and name. Which of these marks your text actually uses, and which fonts fail on them, is in C1 and C2.")])

@question("F5", "font", "Will Arabic shaping and mark positioning work (OpenType features)?", needs_text=False)
def f5(c):
    rows, bad = [], []
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        sh = shaping(f); nb = 0xA0 in f["cmap"]
        if sh["verdict"] != "good" or not nb or 0x20 not in f["cmap"]: bad.append(f["file"])
        rows.append([f["file"], yesno(sh["arab"], "bad"), " ".join(sh["join"]) or "none", " ".join(sh["mark"]) or "none", yesno(sh["mkmk"]),
                     yesno(0x20 in f["cmap"], "bad"), yesno(nb), sh["verdict"]])
    return (f"{len(c.fonts) - len(bad)} of {len(c.fonts)} fonts have everything checked here." + (f" Missing something: {', '.join(bad)}." if bad else ""),
            "attention" if bad else "ok",
            [T(["Font", "Arabic script tables", "Joining features", "Mark positioning", "Mark-to-mark", "Space glyph", "No-break space glyph", "Verdict"], rows),
             P("Features present do not guarantee good output; they show the font was built for Arabic shaping. Without mark-to-mark, stacked marks (shadda + vowel + small alef) may collide. "
               "Line heights and the other vertical metrics are in F7. A missing no-break space makes browsers fall back to another font for that character.")])

@question("F6", "font", "How is each font built (outlines, colour, variable axes, cmap tables, shaping-only glyphs)?", needs_text=False)
def f6(c):
    rows, win_missing, colour, var, mism = [], [], [], [], []
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        only = f["glyphs"] - f["mapped_glyphs"]
        if not f["win_cmap"]: win_missing.append(f["file"])
        if f["colour"]: colour.append(f["file"])
        if f["axes"]: var.append(f["file"])
        if f["declared_empty"] or not f["arab_declared"]: mism.append(f["file"])
        rows.append([f["file"], f["outline"], f["flavor"], f"{f['weight']} / {f['width']}", " ".join(f"({a},{b},f{c_})" for a, b, c_ in f["cmap_subs"]),
                     yesno(f["win_cmap"], "bad"), badge(" ".join(f["colour"]), "info") if f["colour"] else "none",
                     badge("variable: " + ", ".join(t for t, *_ in f["axes"]), "info") if f["axes"] else "none",
                     f"{only:,} ({100 * only // max(f['glyphs'], 1)}%)", yesno(f["arab_declared"]),
                     ", ".join(f["declared_empty"][:3]) or "—"])
    ans = (f"{len(colour)} colour font(s)" + (f" ({', '.join(colour)})" if colour else "") + f", {len(var)} variable font(s), "
           f"{len(win_missing)} without a Windows Unicode cmap" + (f" ({', '.join(win_missing)})" if win_missing else "") +
           f"; {len(mism)} font(s) whose OS/2 Unicode-range bits disagree with their character map.")
    return (ans, "attention" if win_missing or mism else "info",
            [T(["Font", "Outlines", "Container", "Weight / width", "cmap tables (platform, encoding, format)", "Windows Unicode cmap", "Colour tables", "Variable",
                "Shaping-only glyphs (not in cmap)", "OS/2 declares Arabic", "Declared ranges with no characters"], rows),
             P("Browsers need a Windows Unicode cmap (3,1) or (3,10). Colour tables (COLR/CPAL, SVG, bitmap) draw coloured signs only where the application supports them, and monochrome elsewhere. "
               "“Shaping-only” glyphs have no character of their own (ligatures, joined forms, mark variants): a font with a high share needs a real shaping engine, as DigitalKhatt does. "
               "Axes, defaults and named instances of variable fonts, with live sliders, are in the Variable fonts tab. "
               "OS/2 Unicode-range bits are what the font claims; a claimed range with no mapped character, or Arabic not claimed at all, can mislead font selection.")])

EM = lambda v, u: f"{v / u:.3f}"

@question("F7", "font", "How tall is each font? (vertical metrics, x-height, cap height, line height and the Arabic extents)", needs_text=False)
def f7(c):
    rows, differ, measured, neither = [], [], [], []
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        m = font_metrics(c, f); u = m["upem"]; ha, hd, hg = m["hhea"]
        lh = [(ha - hd + hg) / u, (m["typo"][0] - m["typo"][1] + m["typo"][2]) / u if m["typo"] else None, (m["win"][0] + m["win"][1]) / u if m["win"] else None]
        vals = [v for v in lh if v is not None]; agree = max(vals) - min(vals) <= 0.05
        if not agree: differ.append(f["file"])
        xh = "—" if not m["xh"] else EM(m["xh"], u) + (" (measured)" if m["xh_measured"] else "")
        cap = "—" if not m["cap"] else EM(m["cap"], u) + (" (measured)" if m["cap_measured"] else "")
        if not m["xh"] and not m["cap"]: neither.append(f["file"])
        if m["xh_measured"] or m["cap_measured"]: measured.append(f["file"])
        trio = " / ".join("—" if v is None else f"{v:.2f}" for v in lh)
        rows.append([f["file"], f"{u:,}", xh, cap, f"{ha / u:.2f} / {hd / u:.2f} / {hg / u:.2f}",
                     "—" if not m["typo"] else f"{m['typo'][0] / u:.2f} / {m['typo'][1] / u:.2f} / {m['typo'][2] / u:.2f}",
                     "—" if not m["win"] else f"{m['win'][0] / u:.2f} / {m['win'][1] / u:.2f}", yesno(m["use_typo"]),
                     Html(trio, f"<span class='{'okt' if agree else 'wt'}'>{trio}</span>"),
                     "—" if m["alef_top"] is None else EM(m["alef_top"], u), "—" if not m["deepest"] else f"{m['deepest'][1] / u:.3f} ({m['deepest'][0]})"])
    ans = (f"Line height differs between the hhea, typo and win metrics in {len(differ)} of {len(c.fonts)} fonts"
           + (f" ({short_list(differ, 6)}): browsers and operating systems pick different sets, so the same font can space lines differently." if differ else ".")
           + f" {len(measured)} font(s) have no x-height or cap height in OS/2 and were measured from the glyphs; {len(neither)} have neither (no Latin letters).")
    return (ans, "attention" if differ else "ok",
            [T(["Font", "Units per em", "x-height", "Cap height", "hhea ascender / descender / gap", "Typo ascender / descender / gap", "Win ascent / descent",
                "Uses typo metrics", "Line height hhea / typo / win", "Alef height", "Deepest letter below baseline"], rows),
             P("All values are in em (font units ÷ units per em). x-height and cap height come from OS/2 (sxHeight, sCapHeight); where they are missing they are measured from the glyphs x and H, and “—” means the font has no Latin letters. "
               "Arabic has no x-height: the alef height is the analogue of the cap height, and the deepest letter (measured after shaping) shows how far letters hang below the baseline. "
               "Line height = ascender − descender + gap. Browsers use hhea (macOS, Linux), or typo when “Uses typo metrics” is set, or win (Windows); when the three differ the same font gets different line spacing on different systems. "
               "How much line height your text really needs is in C7.")])

@question("F8", "font", "How wide is each font, and does it kern? (advance widths and built-in kerning pairs)", needs_text=False)
def f8(c):
    rows, none_ar = [], []
    for f in sorted(c.fonts, key=lambda f: f["file"].lower()):
        m = font_metrics(c, f); k = kerning_info(c, f); u = m["upem"]; adv = m["adv"]
        mean = sum(adv.values()) / len(adv) / u if adv else None
        lo = min(adv.items(), key=lambda kv: kv[1]) if adv else None; hi = max(adv.items(), key=lambda kv: kv[1]) if adv else None
        total = k["gpos_explicit"] + k["gpos_class"]
        if not k["arab_kern"]: none_ar.append(f["file"])
        rows.append([f["file"], EM(m["xavg"], u) if m["xavg"] else "—", f"{mean:.3f}" if mean else "—", f"{lo[1] / u:.3f} ({lo[0]})" if lo else "—", f"{hi[1] / u:.3f} ({hi[0]})" if hi else "—",
                     EM(m["space"], u) if m["space"] is not None else "—", EM(m["tatweel"], u) if m["tatweel"] is not None else "—",
                     f"{k['kern_table']:,}", f"{total:,}" + (f" ({k['gpos_explicit']:,} + {k['gpos_class']:,})" if total else ""), yesno(k["arab_kern"])])
    return (f"{len(c.fonts) - len(none_ar)} of {len(c.fonts)} fonts have a kern feature for the Arabic script" + (f"; without: {short_list(none_ar, 8)}" if none_ar else "") + ".",
            "info", [T(["Font", "OS/2 average char width", "Mean letter advance", "Narrowest letter", "Widest letter", "Space", "Tatweel", "kern table pairs",
                        "GPOS pairs (explicit + class pairs expanded)", "Kerning for Arabic"], rows),
                     P("Widths are in em. Letter advances are the isolated forms of the 36 basic Arabic letters measured after shaping (HarfBuzz; from the glyph table without it). "
                       "Kerning pairs are counted in the legacy kern table and in GPOS pair-adjustment lookups (class-based pairs are expanded to glyph pairs). "
                       "“Kerning for Arabic” says whether the kern feature is switched on for the Arabic script; most Arabic fonts do their spacing through joining and mark positioning instead, so “no” is common and not an error.")])

# ============================================================================= TEXT TAB (no fonts needed)
def ids_where(c, pred): return [c.ids[i] for i, l in enumerate(c.lines) if pred(l)]

SEV_CLS = {"problem": "gm", "warning": "gw", "note": "gi"}

def nfc_marker(t):
    out = []
    for m in re.finditer("[\u0600-\u06FF][\u064B-\u065F\u0670\u06D6-\u06ED]{2,}", t):
        if ud.normalize("NFC", m.group()) != m.group(): out.append((m.start(), m.end(), "x"))
    return out

@question("T1", "text", "What is wrong with my text? (every issue, with the line IDs)")
def t1(c):
    L, cn = c.lines, c.counter; issues, clean, ctx = [], [], []
    def add(name, sev, uses, ids, why, mark=None):
        ids = list(ids)
        if ids or uses:
            issues.append([name, sev, f"{uses:,}" if uses is not None else "–", f"{len(ids):,}", fmt_ids(ids, 10), why])
            if mark and ids: ctx.append((name, sev, ids, mark))
        else: clean.append(name.split(":")[0])
    has_any = lambda chars: (lambda l: any(ch in l for ch in chars))
    of = lambda pred: (lambda t: spans_by_char(t, lambda ch: "x" if pred(ch) else None))
    inset = lambda cs: of(lambda ch: ch in cs)
    latin = {ch: n for ch, n in cn.items() if ch.isascii() and ch.isalpha()}
    add("Latin letters inside the Arabic text: " + " ".join(sorted(latin)), "problem", sum(latin.values()), ids_where(c, lambda l: re.search("[A-Za-z]", l)),
        "Most Quranic fonts have no Latin glyphs, so the browser silently switches to another font for these characters.", inset(latin))
    punct = {ch: n for ch, n in cn.items() if ch.isascii() and not ch.isalnum() and not ch.isspace() and ch.isprintable()}
    add("ASCII punctuation and symbols: " + " ".join(sorted(punct)), "warning", sum(punct.values()), ids_where(c, has_any(punct)),
        "Many Arabic fonts lack ASCII punctuation. The Arabic equivalents are ، ؛ ؟ ۔", inset(punct))
    dig = {"ASCII 0-9": sum(n for ch, n in cn.items() if "0" <= ch <= "9"), "Arabic-Indic ٠-٩": sum(n for ch, n in cn.items() if "\u0660" <= ch <= "\u0669"),
           "Persian ۰-۹": sum(n for ch, n in cn.items() if "\u06F0" <= ch <= "\u06F9")}
    used = {k: v for k, v in dig.items() if v}
    if len(used) > 1:
        add("Digits in mixed styles: " + ", ".join(f"{k} ({v})" for k, v in used.items()), "warning", sum(used.values()),
            ids_where(c, lambda l: re.search("[0-9\u0660-\u0669\u06F0-\u06F9]", l)), "Use one digit style; fonts often draw the two styles with different glyph sets.",
            of(lambda ch: ch.isdigit()))
    foreign = {ch: n for ch, n in cn.items() if not ch.isascii() and not ARABIC_RE.match(ch) and not PUA_RE.match(ch) and not ignorable(ch)}
    add("Symbols outside the Arabic and ASCII ranges: " + " ".join(f"{ch} {cp(ch)}" for ch in sorted(foreign)), "problem", sum(foreign.values()), ids_where(c, has_any(foreign)),
        "Almost no font maps these; they will not render.", inset(foreign))
    pua = {ch: n for ch, n in cn.items() if PUA_RE.match(ch)}
    add("Private-use characters", "problem", sum(pua.values()), ids_where(c, has_any(pua)), "Their meaning depends on one font's own encoding.", inset(pua))
    pf = {ch: n for ch, n in cn.items() if (0xFB50 <= ord(ch) <= 0xFDFF or 0xFE70 <= ord(ch) <= 0xFEFF) and ord(ch) not in (0xFDFA, 0xFDFD)}
    add("Arabic presentation forms (pre-joined letters)", "warning", sum(pf.values()), ids_where(c, has_any(pf)), "Prefer plain letters and let the font join them.", inset(pf))
    pers = {ch: n for ch, n in cn.items() if ord(ch) in PERSO_ARABIC}
    per_p = " ".join(ch for ch in sorted(pers) if ord(ch) in PERSIAN_DISTINCTIVE); per_u = " ".join(ch for ch in sorted(pers) if ord(ch) in URDU_DISTINCTIVE)
    add("Persian/Urdu letters: " + (f"Persian-associated {per_p}" if per_p else "") + ("; " if per_p and per_u else "") + (f"Urdu-associated {per_u}" if per_u else ""),
        "warning", sum(pers.values()), ids_where(c, has_any(pers)),
        "Look-alikes of Arabic letters (ك/ک, ي/ی, ه/ہ, ة/ۃ); searches and fonts treat them as different characters. Expected only in IndoPak-style text.", inset(pers))
    orphan_re = re.compile("(^|[^\u0600-\u06FF])[\u064B-\u065F\u0670\u06DF-\u06E8\u06EA-\u06ED]")
    add("A mark with no letter before it", "problem", None, ids_where(c, lambda l: orphan_re.search(l)), "The mark has nothing to attach to; it will float or collide with the previous character.",
        lambda t: [(m.start(), m.end(), "x") for m in orphan_re.finditer(t)])
    zw = {ch: n for ch, n in cn.items() if ud.category(ch) == "Cf" and ord(ch) not in ARABIC_CF}
    add("Zero-width / bidi characters kept in the text: " + " ".join(cp(z) for z in zw), "warning", sum(zw.values()), ids_where(c, has_any(zw)), "Invisible, but they change joining and ordering.", inset(zw))
    add("Marks not in canonical (NFC) order", "note", None, ids_where(c, lambda l: ud.normalize("NFC", l) != l),
        "Most fonts handle both orders, but some position marks differently, and search or comparison treats the two orders as different text.", nfc_marker)
    add("Tatweel U+0640 (stretching character)", "note", cn["\u0640"], ids_where(c, lambda l: "\u0640" in l), "Common in Uthmani text; fonts treat it differently.", inset({"\u0640"}))
    seen = collections.defaultdict(list)
    for i, l in enumerate(L): seen[" ".join(l.split())].append(c.ids[i])
    rep_ = [v for v in seen.values() if len(v) > 1]
    add("Repeated lines: " + "; ".join(" = ".join(v[:3]) for v in rep_[:6]) + (" …" if len(rep_) > 6 else ""), "note", None, [i for v in rep_ for i in v], "The same text appears under different IDs.")
    if c.has_refs():
        rm = c.ref_matches(); by_text = {c.lines[m["idx"]]: m["spans"] for m in rm if m["spans"]}
        dev_marker = lambda t: [(a, b, "x") for a, b, _ in by_text.get(t, [])]
        add("Qur'an lines that differ from the reference verse in marks or spelling", "note", None, [m["id"] for m in rm if m["tier"] == 1],
            "Same consonants as a reference verse but not identical to it. Expected if your text uses another script than the reference; details in T2.", dev_marker)
        add("Lines that look like a Qur'an verse but with different letters (possible typo)", "warning", None, [m["id"] for m in rm if m["tier"] == 4],
            "Nearly identical to a reference verse, but some letters differ. Check the highlighted words against the verse (details in T2).", dev_marker)
    marked = sum(t != "unmarked" for t in c.ltypes())
    if marked / (len(L) or 1) >= 0.5: add("Lines with no diacritics while most lines have them", "note", None, [c.ids[i] for i, t in enumerate(c.ltypes()) if t == "unmarked"], "Inconsistent vocalisation; unmarked lines cannot show how a font places marks.")
    add("Double spaces", "note", None, ids_where(c, lambda l: "  " in l), "Collapsed by browsers; harmless but untidy.")
    add("Direction marks / BOM removed before analysis", "note", None, [r["id"] for r in c.rows if r["had_invisible"]], "U+200E, U+200F and U+FEFF were removed from the analysed text (your file is not changed).")
    add("Leading or trailing spaces trimmed before analysis", "note", None, [r["id"] for r in c.rows if r["trimmed"]], "Trimmed for analysis only (your file is not changed).")
    add("Empty lines skipped", "note", None, [r["id"] for r in c.all_rows if not r["text"]], "Not counted as lines.")
    order = {"problem": 0, "warning": 1, "note": 2}
    issues.sort(key=lambda r: order[r[1]]); ctx.sort(key=lambda x: order[x[1]])
    n = collections.Counter(r[1] for r in issues)
    groups = []
    for name, sev, ids, mark in ctx:
        shown, items = ids[:3], ""
        for i in shown:
            t = L[pos_of(c)[i]]; sp = [(a, b, SEV_CLS[sev]) for a, b, _ in mark(t)]
            items += f"<div class='ex'><span class='lid'>{html.escape(i)}</span><span class='ar xt'>{ctx_html(t, sp)}</span></div>"
        more = f" <span class='muted'>(first {len(shown)} of {len(ids):,} lines)</span>" if len(ids) > len(shown) else ""
        groups.append(f"<div class='exg'><div class='exh'><span class='badge {BADGE[sev]}'>{sev}</span> {html.escape(name)}{more}</div>{items}</div>")
    ans = (f"{n['problem']} problem(s), {n['warning']} warning(s) and {n['note']} note(s) found." if issues else "Nothing wrong found.")
    blocks = [T(["Issue", "Severity", "Uses", "Lines", "Line IDs", "Why it matters"], issues)]
    if groups:
        blocks.append(RAW("<h4 class='exsub'>The problems in context <span class='muted'>(red = problem, yellow = warning, blue = note)</span></h4>" + "".join(groups),
                          "Highlighted examples of each issue are in report.html."))
    blocks += [P("Checked and found nothing: " + ", ".join(clean) + "." if clean else "Every check found something."), P("This report only lists problems. Your text is never changed.")]
    return ans, "attention" if n["problem"] or n["warning"] else "ok", blocks

@question("T2", "text", "Which script is my text: Uthmani, Imlaei or IndoPak, line by line?")
def t2(c):
    v, cnt, dec = c.ident(); n = len(c.lines)
    names = {"uthmani": "Uthmani", "imlaei": "Imlaei-style / standard Arabic", "indopak": "IndoPak", "mixed": "Mixed scripts", None: "cannot tell (no diacritics or script signs)"}
    conf = "strong" if dec >= 10 or (v == "imlaei" and cnt["imlaei-like"] > 10) else "weak: only a few lines"
    by = collections.defaultdict(list)
    for i, t in enumerate(c.ltypes()): by[t].append(c.ids[i])
    dom = max(by, key=lambda t: len(by[t]))
    UTH, IND = "\u0671\u0640\u06E5\u06E6\u06DF", "\u06E1\u0615\u0656\u0657\u06E4کیہھے"
    cls_of = lambda ch: "hu" if ch in UTH else "hp" if (ch in IND or PUA_RE.match(ch)) else None
    def example(i):
        t = c.lines[pos_of(c)[i]]; sp = spans_by_char(t, cls_of)
        if not sp:
            cut = t[:70] + ("…" if len(t) > 70 else "")
            return Html(f"{i}: {cut}", f"<span class='lid'>{html.escape(i)}</span> <span class='ar'>{html.escape(cut)}</span>")
        return Html(f"{i}: {excerpt(t, sp)[0]}", f"<span class='lid'>{html.escape(i)}</span> <span class='ar'>{ctx_html(t, sp)}</span>")
    rows = [[LINE_LABEL[t], f"{len(ids):,}", "(the majority)" if t == dom and len(by) > 1 else fmt_ids(ids, 12), example(ids[0])]
            for t, ids in sorted(by.items(), key=lambda x: -len(x[1]))]
    minor = [LINE_LABEL[t] + f" ({len(ids)})" for t, ids in by.items() if t != dom and t in ("uthmani", "indopak", "mixed")]
    ans = f"{names[v]} ({conf})." + (f" Lines that differ from the rest: {', '.join(minor)}; check them in C1." if minor else "")
    blocks = [T(["Line type", "Lines", "Line IDs", "First example (Uthmani signs violet, IndoPak signs magenta)"], rows),
              P("Many verses are spelled identically in Uthmani and Imlaei, so a single short line cannot be told apart; longer passages and reference matching are more reliable. Which signs point to which script is listed per character in T3.")]
    if c.corpora:
        rm = c.ref_matches(); tiers = collections.Counter(m["tier"] for m in rm); rows_m = []
        for m in rm:
            l = c.lines[m["idx"]]; x = m["corpus"]
            if m["spans"]:
                pairs = "; ".join(f"{u} → {r}" for _, u, r in m["diffs"][:3] if u and r)
                cell = Html(pairs or "differs", f"<span class='ar'>{ctx_html(l, m['spans'])}</span>" + (f"<div class='muted ar'>{html.escape(pairs)}</div>" if pairs else ""))
            else: cell = "identical" if m["tier"] == 0 else "—"
            rows_m.append([m["id"], ", ".join(m["keys"]) + (" …" if len(m["keys"]) >= 4 else ""), MATCH_LABEL[m["tier"]],
                           x.label + (" · also " + ", ".join(m["also"]) if m["also"] else ""), cell])
        by_script = collections.Counter(m["corpus"].short for m in rm if m["tier"] == 0)
        ans += (f" {len(rm):,} of {n:,} lines are Qur'anic verses or parts of them (" + ", ".join(f"{tiers[t]} {MATCH_LABEL[t]}" for t in sorted(tiers)) + ")"
                + (f"; exact matches by reference script: " + ", ".join(f"{k} {v}" for k, v in by_script.items()) if by_script else "") + "." if rm
                else " None of your lines matched a reference verse.")
        if rows_m:
            blocks.append(P("Lines identified as Qur'anic, matched against " + ", ".join(x.label for x in c.corpora) + ". In the last column your words are highlighted: red = different letters, blue = only marks or spelling differ."))
            blocks.append(T(["Line ID", "Verse key(s)", "How it matches", "Reference", "Difference"], rows_m))
    else: blocks.append(P("Pass --refs FILE_OR_FOLDER (Quran JSON files), or put them in the references/ folder, to find which lines are Qur'anic verses and how they differ from the reference text."))
    return ans, "info", blocks

def verify(ch):
    o = ord(ch)
    if PUA_RE.match(ch): return "private-use: meaning depends on the font's own encoding"
    notes = []
    if o in PERSO_ARABIC: notes.append("Perso-Arabic letter, not in the standard Arabic alphabet")
    if 0x06F0 <= o <= 0x06F9: notes.append("Persian digit")
    if ch.isascii() and not ch.isalnum(): notes.append("ASCII punctuation; Arabic text normally uses ، ؛ ؟")
    elif ch.isascii(): notes.append("ASCII, not Arabic")
    elif not ARABIC_RE.match(ch) and o not in CONVENTIONS: notes.append("outside the Arabic and ASCII blocks")
    if not ud.name(ch, ""): notes.append("no official Unicode name")
    return "; ".join(notes) or "✓ standard Arabic code point"

def role_of(ch):
    o = ord(ch)
    if o in CONVENTIONS: return CONVENTIONS[o]
    if o in PERSO_ARABIC: return PERSO_ARABIC[o][1]
    return "—"

@question("T3", "text", "Which Unicode points does my text use, and is each one what it looks like?")
def t3(c):
    rows, flagged = [], 0; cnt = collections.Counter()
    short = {"letters": "Arabic letter", "marks": "Arabic mark/sign", "other": "non-Arabic"}
    for ch, n in sorted(c.needed.items(), key=lambda x: ord(x[0])):
        v = verify(ch); good = v.startswith("✓"); flagged += not good; cnt[bucket(ch)] += 1
        ids = c.char_ids[ch]; sc = show_ch(ch)
        rtl = "ar " if ARABIC_RE.match(ch) else ""
        chcell = Html(sc, f"<span class='{rtl}'>{html.escape(sc)}</span>" if good else
                      f"<span class='{rtl}{'gm' if PUA_RE.match(ch) else 'gw' if bucket(ch) == 'other' else 'gi'}'>{html.escape(sc)}</span>")
        chk = Html(v, f"<span class='{'okt' if good else 'wt'}'>{html.escape(v)}</span>")
        rows.append([chcell, cp(ch), cname(ch).title(), block(ch), kind(ch), short[bucket(ch)], f"{n:,}", f"{len(ids):,}", fmt_ids(ids, 6), role_of(ch), chk])
    ans = (f"The text uses {len(c.needed)} distinct code points: {cnt['letters']} Arabic letters, {cnt['marks']} Arabic marks & signs, {cnt['other']} non-Arabic. "
           f"{flagged} need a look (see the last column).")
    return (ans, "attention" if cnt["other"] or any(r[9].startswith("private") for r in rows) else "info",
            [T(["Char", "Unicode point", "Unicode name", "Block", "Kind", "Counts as", "Uses", "Lines", "First line IDs", "What it is used for", "Check"], rows),
             P("Each character is identified by its exact code point, official name and block. “What it is used for” explains the sign in the Qur'an scripts (for example alef wasla U+0671 is Uthmani only, IndoPak writes sukun as U+06E1); "
               "the check column flags private-use codes, Perso-Arabic letters (Persian/Urdu look-alikes of Arabic letters), ASCII characters and anything outside the Arabic block. "
               "Combining marks are drawn on a dotted circle. Whether each font supports these points is in C2.")])

# ============================================================================= FONTS x TEXT TAB
def pos_of(c):
    if "pos" not in c.cache: c.cache["pos"] = {}; [c.cache["pos"].setdefault(i, n) for n, i in enumerate(c.ids)]
    return c.cache["pos"]

def ids_sorted(c, ids): p = pos_of(c); return sorted(set(ids), key=lambda i: p.get(i, 0))

def reason_key(s):
    return ("empty glyph" if "empty" in s else "different encoding" if "different encoding" in s else
            "private-use code" if "private-use" in s else "no glyph")

def mark_failing(text, fail):
    out, run = [], []
    for ch in text:
        if ch in fail: run.append(ch)
        else:
            if run: out.append("<span class='gm'>" + html.escape("".join(run)) + "</span>"); run = []
            out.append(html.escape(ch))
    if run: out.append("<span class='gm'>" + html.escape("".join(run)) + "</span>")
    return "".join(out)

def font_qa(c, f, a):
    """The questions every font card answers (status: ok / warn / bad)."""
    n, qa = len(c.lines), []
    bad_ids = [c.ids[i] for i in a["bad_idx"]]
    blocking = any(severity(ch) == "blocking" for ch in a["fail"])
    qa.append(("Does it render all my lines?", "ok" if not bad_ids else "bad" if blocking else "warn",
               [f"Yes. All {n:,} lines render completely." if not bad_ids else f"No. {len(bad_ids)} of {n:,} lines do not render completely: {fmt_ids(bad_ids, 12)}."]))
    sent = []
    arab = sorted((ch for ch in a["fail"] if bucket(ch) != "other"), key=ord)
    for ch in arab:
        sent.append(f"{show_ch(ch)} {cp(ch)} {cname(ch).title()} is not rendered because {a['fail'][ch]}. Used {c.needed[ch]}× in {fmt_ids(c.char_ids[ch], 6)}.")
    byr = collections.defaultdict(list)
    for ch in a["fail"]:
        if bucket(ch) == "other": byr[a["fail"][ch]].append(ch)
    for why, chs in byr.items():
        ids = ids_sorted(c, [i for ch in chs for i in c.char_ids[ch]])
        sent.append(f"Non-Arabic characters not rendered because {why}: {' '.join(sorted(chs))} (lines {fmt_ids(ids, 8)}). The browser will draw them with another font.")
    dsent = [f"{show_ch(ch)} {cp(ch)} {cname(ch).title()} has no glyph of its own, but this font draws it from {via}, so it is not counted as a failure."
             for ch, via in sorted(a["decomp"].items(), key=lambda x: ord(x[0]))]
    qa.append(("Which characters are not rendered, and why?", "ok" if not sent else "bad" if arab else "warn",
               (sent or ["None. Every character of your text is drawn by this font." + ("" if not dsent else " Notes:")]) + dsent))
    det = "; ".join(f"{LINE_LABEL[t]} lines ({k}): {int(sc * 100 + 1e-9)}%" for t, (k, sc) in sorted(a["fit_detail"].items(), key=lambda x: -x[1][0]))
    qa.append(("Does it fit the script of my lines?", "ok" if a["fit"] >= 0.95 else "warn" if a["fit"] >= 0.8 else "bad",
               [f"Script fit {int(a['fit'] * 100 + 1e-9)}% (character support, not visual style). {det}."]))
    sh = a["shaping"]
    qa.append(("Will joining and mark positioning work?", "ok" if sh["verdict"] == "good" else "warn",
               [f"{sh['verdict'].capitalize()}. Joining: {' '.join(sh['join']) or 'none'}; mark positioning: {' '.join(sh['mark']) or 'none'}; mark-to-mark: {'yes' if sh['mkmk'] else 'no'}."
                + ("" if sh["mkmk"] else " Stacked marks may collide.")]))
    prob = []
    if a["zero"]: prob.append("letters with zero width: " + " ".join(a["zero"]))
    if not a["space"]: prob.append("no space glyph")
    if not a["nbsp"]: prob.append("no no-break space (U+00A0)")
    note = []
    if a["fixed"]: note.append(f"{len(a['fixed'])} character(s) have an empty nominal glyph but are drawn correctly by OpenType shaping (checked with HarfBuzz), so they are not counted as failures: " + " ".join(show_ch(x) for x in a["fixed"]))
    if a["unverified"]: note.append(f"{len(a['unverified'])} letter(s) have an empty nominal glyph and are probably built by OpenType shaping; install uharfbuzz to verify: " + " ".join(a["unverified"]))
    qa.append(("Any glyph or spacing problems?", "ok" if not prob else "warn", ["No." if not prob else "Yes: " + "; ".join(prob) + "."] + note))
    qa.append(("Does my text need a different encoding for this font?", "ok" if not a["enc"] else "bad",
               ["No." if not a["enc"] else "Yes: " + "; ".join(a["enc"]) + "."]))
    return qa

@question("C1", "both", "Which fonts fit my text best? (all fonts, best first)")
def c1(c):
    ranked, an, dups = c.ranked(), c.analyses(), c.same_font(); N = len(c.fonts)
    rank_of = {f["file"]: i for i, f in enumerate(ranked, 1)}
    common = c.common_samples() if c.a.samples > 0 else []
    cards, md, data, lb = [], [], [], []
    for rank, f in enumerate(ranked, 1):
        a = an[f["file"]]; score = a["score"]; cls = "good" if score >= 90 else "mid" if score >= 70 else "low"
        extra = []
        if c.a.samples > 0:
            used = {i for i, _ in common}
            extra = [(i, "a line this font cannot render completely") for i in sorted(
                a["bad_idx"], key=lambda i: (not any(bucket(ch) != "other" for ch in set(c.lines[i]) if ch in a["fail"]), i)) if i not in used][:c.a.fail_samples]
        picks = common + extra
        fam = embed_face(c, f, "".join(c.lines[i] for i, _ in picks)) if picks else None
        sam = "".join(
            f"<div class='sample'><div class='smeta'><span class='lid'>{html.escape(c.ids[i])}</span>"
            + (f" <span class='grp'>{html.escape(str(c.groups[i]))}</span>" if c.groups[i] else "") + f" <span class='why'>{why}</span></div>"
            f"<div class='ar spec' style=\"font-family:'{fam}','Noto Naskh Arabic',serif\">{mark_failing(c.lines[i], a['fail'])}</div></div>" for i, why in picks)
        p = a["parts"]
        chip = lambda label, v: f"<span class='chip {'good' if v >= .95 else 'mid' if v >= .7 else 'low'}'>{label} {int(v * 100 + 1e-9)}%</span>"
        chips = "".join(chip(lab, p[b]) for b, lab in (("letters", "Arabic letters"), ("marks", "Arabic marks"), ("other", "non-Arabic")) if p[b] is not None)
        for cc in (c.corpus_cov() if c.has_refs() else []):
            rr = cc["rows"][f["file"]]["rating"]
            chips += f"<span class='chip {'good' if rr.startswith('Full') else 'low' if rr == 'Poor' else 'mid'}' title='Whole reference text: {html.escape(cc['corpus'].label)}'>Qur'an {html.escape(cc['corpus'].short)}: {html.escape(rr)}</span>"
        chips += f"<span class='chip {'good' if not a['bad_idx'] else 'low'}'>lines {len(c.lines) - len(a['bad_idx']):,}/{len(c.lines):,}</span>" + chip("script fit", a["fit"])
        chips += f"<span class='chip {'good' if a['shaping']['verdict'] == 'good' else 'mid'}'>shaping: {a['shaping']['verdict']}</span>"
        same = dups.get(f["file"])
        sm = (f"<div class='same'>Same font as {', '.join(html.escape(x) + ' (#' + str(rank_of[x]) + ')' for x in same)}: these ranks are not independent evidence.</div>" if same else "")
        bad_set = set(a["bad_idx"])
        strip = ("<div class='striplab'>Where it fails in your text: one tick per line in file order, red = the font cannot render that line completely</div><div class='strip'>"
                 + "".join(f"<i class='f' title='{html.escape(c.ids[i])}'></i>" if i in bad_set else "<i></i>" for i in range(len(c.lines))) + "</div>")
        lb.append((rank, f["file"], score, cls, len(c.lines) - len(bad_set), len(a["fail"])))
        qa = font_qa(c, f, a)
        dl = "".join(f"<dt>{html.escape(q)}</dt><dd class='{st}'>" + ("<ul>" + "".join(f"<li>{ar_html(x)}</li>" for x in ans) + "</ul>" if len(ans) > 1 else ar_html(ans[0])) + "</dd>" for q, st, ans in qa)
        cards.append(f"<article class='fcard {cls}' id='fc-{rank}'><header><span class='rank'>#{rank}</span><span class='fname'>{html.escape(f['file'])}</span>"
                     f"<span class='score {cls}'>{score:.1f}</span></header><div class='bar'><i class='{cls}' style='width:{score:.1f}%'></i></div>"
                     f"<div class='chips'>{chips}</div>{strip}{sm}<div class='samples'>{sam}</div><dl class='qa'>{dl}</dl></article>")
        md.append(f"### #{rank} {f['file']} — {score:.1f}/100\n" + (f"_Same font as {', '.join(same)}._\n" if same else "")
                  + (f"Sample lines: {', '.join(c.ids[i] for i, _ in picks)}\n\n" if picks else "\n")
                  + "\n".join(f"- **{q}** " + (" ".join(ans) if len(ans) == 1 else "\n  - " + "\n  - ".join(ans)) for q, _, ans in qa) + "\n")
        data.append({"rank": rank, "file": f["file"], "score": round(score, 2), "parts": {k: (None if v is None else round(v, 4)) for k, v in p.items()},
                     "drawn_via_decomposition": a["decomp"], "lines_ok": len(c.lines) - len(a["bad_idx"]), "lines_failing": [c.ids[i] for i in a["bad_idx"]], "same_font_as": same or [],
                     "not_rendered": [{"char": ch, "code": cp(ch), "name": cname(ch), "severity": severity(ch), "reason": why, "uses": c.needed[ch], "lines": c.char_ids[ch]} for ch, why in sorted(a["fail"].items(), key=lambda x: ord(x[0]))],
                     "encoding_issues": a["enc"], "answers": [{"question": q, "status": st, "answer": ans} for q, st, ans in qa]})
    wrows = [[WLABEL[k], str(v)] for k, v in c.weights.items()]
    board = ("<div class='lb'>" + "".join(
        f"<a class='lbrow' href='#fc-{r}'><span class='rank'>#{r}</span><span class='lbn'>{html.escape(n)}</span>"
        f"<span class='lbbar'><i class='{k}' style='width:{sc:.1f}%'></i></span><span class='lbs {k}'>{sc:.1f}</span>"
        f"<span class='lbi'>{lo:,}/{len(c.lines):,} lines · {nf} character(s) not rendered</span></a>" for r, n, sc, k, lo, nf in lb) + "</div>")
    board_md = "| # | Font | Score | Lines rendered | Characters not rendered |\n|---|---|---|---|---|\n" + "\n".join(
        f"| {r} | {n} | {sc:.1f} | {lo}/{len(c.lines)} | {nf} |" for r, n, sc, k, lo, nf in lb)
    full = sum(1 for f in c.fonts if not an[f["file"]]["fail"]); noblock = sum(1 for f in c.fonts if not any(severity(ch) == "blocking" for ch in an[f["file"]]["fail"]))
    top = ranked[:3]
    ans = (f"Best fit: {top[0]['file']} ({an[top[0]['file']]['score']:.1f}/100)" + (f", then {top[1]['file']} ({an[top[1]['file']]['score']:.1f})" if len(top) > 1 else "")
           + (f" and {top[2]['file']} ({an[top[2]['file']]['score']:.1f})" if len(top) > 2 else "") + f". {noblock} of {N} fonts render every Arabic letter and mark of your text; "
           f"{full} render every character, including the non-Arabic ones.")
    intro = ("<p class='muted'>All fonts are listed, best first. Nothing is dropped before scoring: Arabic letters, Arabic marks and non-Arabic characters all count, each as its own sub-score. "
             "Each card shows lines of your text in that font (red = a character the font cannot render) and the answers below them. "
             "Duplicate files are marked, because identical files score identically.</p>")
    return (ans, "info" if noblock else "attention",
            [RAW(intro, "All fonts are listed, best first. Every character counts toward the score; nothing is dropped before scoring."),
             RAW(board, board_md), T(["Part of the score", "Weight (sums to 100)"], wrows),
             RAW("<div class='fcards'>" + "".join(cards) + "</div>", "\n".join(md))], data)

REASON_TEXT = {"no glyph": "the font has no glyph for it", "empty glyph": "the glyph is empty (draws nothing)",
               "different encoding": "the font encodes this sign differently", "private-use code": "it is a private-use code the font does not map"}

def plain_why(ch, bad, N, an):
    keys = collections.Counter(reason_key(an[f]["fail"][ch]) for f in bad)
    if len(bad) == N:
        return (f"Not rendered by any of the {N} fonts: none has a glyph for it. Replace or remove it in the text, or add a font that has it." if "no glyph" in keys else
                "Not rendered by any font (" + ", ".join(keys) + ").")
    why = "; ".join(f"{REASON_TEXT[k]} ({v} font{'s' if v > 1 else ''})" for k, v in keys.items())
    return f"Not rendered because {why}. " + ("Use a font that has it (see C1)." if bucket(ch) != "other" else "The browser falls back to another font; add a fallback font (see C4).")

@question("C2", "both", "Which characters are not rendered, by which fonts, and why?")
def c2(c):
    an, N = c.analyses(), len(c.fonts); rows, data, none_ok = [], [], []
    order = {"blocking": 0, "fallback": 1}; items = []
    for ch, n in c.needed.items():
        bad = [f["file"] for f in c.fonts if ch in an[f["file"]]["fail"]]
        if bad: items.append((order[severity(ch)], -len(bad), ord(ch), ch, n, bad))
    items.sort()
    for _, _, _, ch, n, bad in items:
        none_ok += [ch] if len(bad) == N else []
        sc = show_ch(ch); k = "gm" if severity(ch) == "blocking" else "gw"
        rows.append([Html(sc, f"<span class='{'ar ' if ARABIC_RE.match(ch) else ''}{k}'>{html.escape(sc)}</span>"), cp(ch), cname(ch).title(), severity(ch), f"{n:,}", fmt_ids(c.char_ids[ch], 6),
                     f"{len(bad)} of {N}", plain_why(ch, bad, N, an)])
        data.append({"char": ch, "code": cp(ch), "name": cname(ch), "severity": severity(ch), "uses": n, "lines": c.char_ids[ch], "not_rendered_by": bad, "of_fonts": N})
    nb = sum(1 for r in rows if r[3] == "blocking")
    dec = collections.defaultdict(lambda: [None, []])
    for f in c.fonts:
        for ch, via in an[f["file"]]["decomp"].items(): dec[ch][0] = via; dec[ch][1].append(f["file"])
    dec_block = ([T(["Char", "Unicode point", "Unicode name", "Drawn from", "Fonts that do this"],
                    [[show_ch(ch), cp(ch), cname(ch).title(), v[0], short_list(v[1], 5)] for ch, v in sorted(dec.items(), key=lambda x: ord(x[0]))]),
                  P("These characters have no glyph of their own in those fonts, but the font draws them from a base letter plus a mark (as browsers and HarfBuzz do), so they are not counted as failures.")]
                 if dec else [])
    if not rows: return f"All {len(c.needed)} code points of your text are rendered by every font.", "ok", dec_block, data
    ans = (f"{len(c.needed) - len(rows)} of {len(c.needed)} code points are rendered by every font. {len(rows)} are not rendered by at least one font "
           f"({nb} Arabic = blocking, {len(rows) - nb} non-Arabic = fallback)."
           + (f" Rendered by no font at all: {' '.join(f'{ch} {cp(ch)}' for ch in none_ok)}." if none_ok else "")
           + (f" {len(dec)} character(s) are drawn by some fonts from base + mark and are not counted as failures." if dec else ""))
    ranked = c.ranked()
    grid = matrix("Character", [Html(f"{show_ch(it[3])} {cp(it[3])}", f"<span class='{'ar ' if ARABIC_RE.match(it[3]) else ''}{'gm' if severity(it[3]) == 'blocking' else 'gw'}'>{html.escape(show_ch(it[3]))}</span> <span class='muted'>{cp(it[3])}</span>") for it in items],
                  [f"#{i}" for i in range(1, len(ranked) + 1)], [[it[3] in an[f["file"]]["fail"] for f in ranked] for it in items],
                  [f["file"] for f in ranked])
    legend = "Columns are the font ranks of C1: " + " · ".join(f"#{i} {f['file']}" for i, f in enumerate(ranked, 1)) + "."
    return (ans, "attention" if nb or none_ok else "info",
            [T(["Char", "Unicode point", "Unicode name", "Severity", "Uses", "Line IDs", "Fonts that fail", "Why, and what to do"], rows),
             P("Which font fails on which character (red × = not rendered, green ✓ = rendered). Hover a column head for the font name."), grid, P(legend),
             P("Blocking = an Arabic letter, mark or sign: the text cannot be shown correctly in that font. Fallback = a Latin letter, digit, punctuation or symbol: the browser draws it with a different font, "
               "so the text is readable but the look changes. Support is judged from each font's character map (no decomposition or look-alike substitution); a mapped glyph that is empty counts as not rendered. "
               "The same facts per font, with the affected lines, are on each card in C1.")] + dec_block, data)

@question("C3", "both", "Which lines fail, and how many fonts fail on each?")
def c3(c):
    an, N = c.analyses(), len(c.fonts)
    sets = {f["file"]: set(an[f["file"]]["bad_idx"]) for f in c.fonts}; rows, data = [], []
    for i, l in enumerate(c.lines):
        bad = [f["file"] for f in c.fonts if i in sets[f["file"]]]
        if not bad: continue
        chars = sorted({ch for ch in set(l) if any(ch in an[f]["fail"] for f in bad)}, key=ord)
        fs = set(chars); sp = spans_by_char(l, lambda ch: "gm" if ch in fs and bucket(ch) != "other" else "gw" if ch in fs else None)
        row = [c.ids[i]] + ([str(c.groups[i])] if c.gkey else []) + [Html(l, f"<span class='ar'>{hl_html(l, sp)}</span>"),
               " ".join(f"{show_ch(ch)} {cp(ch)}" for ch in chars), f"{len(bad)} of {N}", f"{N - len(bad)} of {N}"]
        rows.append((-len(bad), i, row)); data.append({"id": c.ids[i], "group": c.groups[i], "chars_at_fault": chars, "fonts_failing": len(bad), "of_fonts": N})
    rows = [r for _, _, r in sorted(rows, key=lambda x: (x[0], x[1]))]
    n = len(c.lines)
    if not rows: return f"All {n:,} lines render completely in every font.", "ok", [], data
    all_fail = sum(1 for d in data if d["fonts_failing"] == N)
    ans = f"{len(rows)} of {n:,} lines fail in at least one font" + (f" ({all_fail} fail in all {N})" if all_fail else "") + f"; the other {n - len(rows):,} render completely in every font."
    head = ["Line ID"] + ([c.gkey.capitalize()] if c.gkey else []) + ["Text (red = Arabic character some font cannot render, yellow = non-Arabic)", "Characters at fault", "Fonts that fail", "Fonts that render it"]
    blocks = [T(head, rows)]
    if c.gkey:
        byg = collections.defaultdict(lambda: [0, 0, 0])
        for i in range(len(c.lines)):
            g = str(c.groups[i]); byg[g][0] += 1
            nbad = sum(1 for f in c.fonts if i in sets[f["file"]]); byg[g][1] += nbad > 0; byg[g][2] = max(byg[g][2], nbad)
        grows = [[g, f"{v[0]}", f"{v[1]}", f"{v[2]} of {N}"] for g, v in sorted(byg.items(), key=lambda x: (-x[1][1], x[0])) if v[1]]
        if grows and len(rows) >= 2 * len(grows):     # worthwhile only if groups hold several failing lines (surahs, not one-line duas)
            blocks.append(T([c.gkey.capitalize(), "Lines", "Lines that fail somewhere", "Most fonts failing on one line"], grows))
    return ans, "attention", blocks, data

@question("C4", "both", "Which fonts should I combine to cover all of my text?")
def c4(c):
    chain, left = c.stack(); rows = []
    for i, (f, got) in enumerate(chain):
        rows.append(["primary" if i == 0 else "fallback", f["file"], "everything it has" if got is None else " ".join(sorted(got)) + f"  ({ranges(got)})"])
    ans = (f"Use {chain[0][0]['file']} alone." if len(chain) == 1 else f"Use {chain[0][0]['file']} as primary plus " + ", ".join(f['file'] for f, _ in chain[1:]) + ".")
    if left: ans += " No font you have covers: " + " ".join(f"{ch} {cp(ch)} (lines {fmt_ids(c.char_ids[ch], 4)})" for ch in left) + "."
    return ans, "attention" if left else "ok", [T(["Role", "Font", "Characters it supplies"], rows)] + \
        ([P("Fix the uncovered characters in the text (see T1) or add a font that has them. The choice is by coverage only; it does not judge whether two fonts look good together.")] if left else
         [P("The choice is by coverage only; it does not judge whether two fonts look good together.")])

def css_font_blocks(c, order, src_prefix, mode, gap, excl):
    """@font-face rules (one per font, best first) with unicode-range limited to your text or covering the whole font."""
    rules = []
    for rank, f in enumerate(order, 1):
        if mode == "text" and c.has_text():
            cps = {ord(ch) for ch in c.needed if ord(ch) in f["cmap"]} | {x for x in (0x20, 0xA0) if x in f["cmap"]}
        else: cps = set(f["cmap"])
        fmt = FONT_EXT[f["path"].suffix.lower()][1]; fam = re.sub(r'["\\]', "", f["path"].stem)
        ax = {t: (lo, hi) for t, lo, _, hi in f.get("axes", [])}; extra = ""
        if "wght" in ax and ax["wght"][0] < ax["wght"][1]: extra += f"  font-weight: {ax['wght'][0]:g} {ax['wght'][1]:g};\n"
        if "wdth" in ax and ax["wdth"][0] < ax["wdth"][1]: extra += f"  font-stretch: {ax['wdth'][0]:g}% {ax['wdth'][1]:g}%;\n"
        rules.append((f, ranges(cps, gap, excl), len(cps),
                      f'/* #{rank} {f["file"]}{" (variable font)" if ax else ""} */\n@font-face {{\n  font-family: "{fam}";\n  src: url("{src_prefix}{f["file"]}") format("{fmt}");\n{extra}  unicode-range: {ranges(cps, gap, excl)};\n}}'))
    return rules

@question("C5", "both", "What is the @font-face / unicode-range for each font?")
def c5(c):
    order = c.ranked(); a = c.a
    rules = css_font_blocks(c, order, a.css_src, a.css_range, a.merge_gap, a.exclude_pua)
    c.cache["css"] = "\n\n".join(r[3] for r in rules)
    what = "your text only (plus space and no-break space)" if a.css_range == "text" and c.has_text() else "the whole font"
    return (f"Ready-to-paste @font-face rules for all {len(rules)} fonts, best first, are in fonts.css (unicode-range limited to {what}); the rule for the best font is shown below.", "info",
            [CODE(rules[0][3]),
             P(f"Options: --css-range text|font (what the range covers), --merge-gap N (merge ranges separated by at most N code points, fewer but coarser ranges), --exclude-pua (drop private-use code points), "
               f"--css-src PREFIX (url prefix, now “{a.css_src}”). The same rules for every font are in fonts.css.")])

@question("T4", "text", "What do the reference Qur'an texts contain, and how do their scripts differ?", needs_text=False, needs_refs=True)
def t4(c):
    cs = c.corpora; rows = []
    for x in cs:
        cnt = collections.Counter(ch for t in x.texts for ch in t)
        rows.append([x.label, LABEL.get(x.script, x.script), x.path.name, f"{len(x.rows):,}", f"{sum(len(t.split()) for t in x.texts):,}", f"{sum(cnt.values()):,}",
                     f"{len([ch for ch in cnt if not ignorable(ch)]):,}", f"{sum(n for ch, n in cnt.items() if PUA_RE.match(ch)):,}",
                     f"{sum(ud.normalize('NFC', t) != t for t in x.texts):,}", f"{sum(n for ch, n in cnt.items() if bucket(ch) == 'other' and not ignorable(ch)):,}"])
    blocks = [T(["Reference", "Script", "File", "Verses", "Words", "Characters", "Distinct characters", "Private-use", "Verses not in NFC order", "Non-Arabic characters"], rows)]
    diffs, prow = [], []
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            a_, b_ = cs[i], cs[j]; other = dict(b_.rows); ident = same = diff = words = 0
            for k, t in a_.rows:
                u = other.get(k)
                if u is None: continue
                if norm_text(t) == norm_text(u): ident += 1; continue
                sp, df = word_diff(t, u); words += len(df); cls = "marks/spelling only" if skel_heavy(t) == skel_heavy(u) else "different words"
                same += cls.startswith("marks"); diff += cls.startswith("different")
                diffs.append({"verse": k, "a": a_.name, "b": b_.name, "class": cls, "text_a": t, "text_b": u, "words": " | ".join(f"{x1} → {x2}" for _, x1, x2 in df)})
            prow.append([f"{a_.short} vs {b_.short}", f"{ident + same + diff:,}", f"{ident:,}", f"{same:,}", f"{diff:,}", f"{words:,}"])
    c.cache["verse_diffs"] = diffs
    if prow:
        blocks.append(T(["Compared scripts", "Verses compared", "Identical", "Same consonants (marks or spelling differ)", "Different words", "Word differences in total"], prow))
        ex = []
        for cls in ("different words", "marks/spelling only"):
            for d in [d for d in diffs if d["class"] == cls][:5]:
                sp, _ = word_diff(d["text_a"], d["text_b"])
                ex.append([d["verse"], cls, Html(d["text_a"], f"<span class='ar'>{ctx_html(d['text_a'], sp)}</span>"), Html(d["text_b"], f"<span class='ar'>{html.escape(d['text_b'][:200])}</span>"), d["words"][:90]])
        blocks.append(T(["Verse", "Kind", "First text (differences highlighted)", "Second text", "Differing words"], ex))
    chars = sorted({ch for x in cs for t in x.texts for ch in t if not ignorable(ch)}, key=ord)
    counts = [collections.Counter(ch for t in x.texts for ch in t) for x in cs]; inv = []
    for ch in chars:
        sc = show_ch(ch); odd = bucket(ch) == "other" or PUA_RE.match(ch)
        inv.append([Html(sc, f"<span class='{'ar ' if ARABIC_RE.match(ch) else ''}{'gw' if odd else ''}'>{html.escape(sc)}</span>"), cp(ch), cname(ch).title(), kind(ch), role_of(ch)] + [f"{cn[ch]:,}" if cn[ch] else "–" for cn in counts])
    blocks.append(T(["Char", "Unicode point", "Unicode name", "Kind", "What it is used for"] + [x.short + " uses" for x in cs], inv))
    ans = ("; ".join(f"{x.label}: {len(x.rows):,} verses, {len({ch for t in x.texts for ch in t if not ignorable(ch)})} distinct characters" for x in cs) + "."
           + (" " + "; ".join(f"{r[0]}: {r[2]} of {r[1]} verses identical, {r[3]} differ in marks or spelling only, {r[4]} in words" for r in prow) + "." if prow
              else " Give a second reference (another script) to compare scripts verse by verse."))
    blocks.append(P("The tables describe the reference texts themselves (not your text): size, the characters each script uses, and, when two or more references are given, how many verses are identical or differ. "
                    "The full list of differing verses is written to verse_differences.csv."))
    return ans, "info", blocks

@question("C6", "both", "Can each font render the whole Qur'an in each script?", needs_text=False, needs_refs=True)
def c6(c):
    blocks, data, heads = [], [], []
    for cc in c.corpus_cov():
        x = cc["corpus"]; R = cc["rows"]; rows = []
        for f in sorted(c.fonts, key=lambda f: (-R[f["file"]]["verses_ok"], len(R[f["file"]]["fail"]), f["file"].lower())):
            r = R[f["file"]]; plain = " ".join(f"{ch} {cp(ch)}" for ch in r["fail"])
            bad = Html(plain or "—", " ".join(f"<span class='{'ar ' if ARABIC_RE.match(ch) else ''}gm'>{html.escape(show_ch(ch))}</span> <span class='muted'>{cp(ch)}</span>" for ch in r["fail"]) or "—")
            rows.append([f["file"], r["rating"], f"{r['verses_ok']:,} / {r['verses']:,}", f"{r['uses_ok_pct']:.2f}%", bad, " ".join(show_ch(ch) for ch in r["decomp"]) or "—"])
            data.append({"reference": x.label, "script": x.script, "font": f["file"], "rating": r["rating"], "verses_ok": r["verses_ok"], "verses": r["verses"],
                         "uses_rendered_pct": round(r["uses_ok_pct"], 3), "not_rendered": [cp(ch) for ch in r["fail"]], "via_decomposition": list(r["decomp"])})
        full = [f["file"] for f in c.fonts if R[f["file"]]["rating"].startswith("Full")]
        heads.append(f"{x.label}: {len(full)} of {len(c.fonts)} fonts render every verse" + (f" (e.g. {', '.join(full[:3])})" if full else ""))
        blocks += [P(f"{x.label}: {len(x.rows):,} verses, {sum(cc['chars'].values()):,} characters."),
                   T(["Font", "Rating", "Verses fully rendered", "Characters rendered", "Characters not rendered", "Drawn via decomposition"], rows)]
    blocks.append(P("Rating: Full = every character is drawn; Full (via decomposition) = some are built from base + mark; Near-full = at least 99% of verses complete; Partial = at least half; Poor = fewer. "
                    "Same per-character decision as C1/C2, applied to the whole reference text instead of your lines."))
    nofull = any(not any(R["rating"].startswith("Full") for R in cc["rows"].values()) for cc in c.corpus_cov())
    return "; ".join(heads) + ".", "attention" if nofull else "info", blocks, data

@question("C7", "both", "How much space does each font need for my text? (line width and the line height its marks require)")
def c7(c):
    if hb is None: return "Skipped: measuring shaped text needs uharfbuzz (pip install uharfbuzz).", "skipped", []
    rows, data, tight = [], [], []
    for f in c.ranked():
        m = font_metrics(c, f); u = m["upem"]; widths, chars, top, low = [], 0, (None, None), (None, None)
        for i, l in enumerate(c.lines):
            r = _hb_run(c, f, l)
            if not r: continue
            widths.append((r["adv"] / u, c.ids[i])); chars += sum(1 for ch in l if ud.category(ch)[0] not in "MC")
            if r["top"] is not None and (top[0] is None or r["top"] > top[0]): top = (r["top"], c.ids[i])
            if r["low"] is not None and (low[0] is None or r["low"] < low[0]): low = (r["low"], c.ids[i])
        if not widths: continue
        total = sum(w for w, _ in widths); widest = max(widths); ha, hd, hg = m["hhea"]; nat = (ha - hd + hg) / u
        need = ((top[0] - low[0]) / u) if top[0] is not None and low[0] is not None else None
        fits = need is None or nat >= need
        if not fits: tight.append(f["file"])
        rows.append([f["file"], f"{total / chars:.3f}", f"{total / len(widths):.1f}", f"{widest[0]:.1f} ({widest[1]})",
                     "—" if top[0] is None else f"{top[0] / u:.3f} ({top[1]})", "—" if low[0] is None else f"{low[0] / u:.3f} ({low[1]})",
                     "—" if need is None else f"{need:.2f}", f"{nat:.2f}", badge("fits", "ok") if fits else badge("too tight", "bad")])
        data.append({"font": f["file"], "em_per_letter": round(total / chars, 4), "avg_line_em": round(total / len(widths), 2), "widest_line": widest[1],
                     "tallest_ink_em": None if top[0] is None else round(top[0] / u, 3), "lowest_ink_em": None if low[0] is None else round(low[0] / u, 3),
                     "safe_line_height_em": None if need is None else round(need, 3), "natural_line_height_em": round(nat, 3), "fits": fits})
    by_w = sorted(data, key=lambda d: d["em_per_letter"])
    ans = (f"Narrowest for your text: {by_w[0]['font']} ({by_w[0]['em_per_letter']:.2f} em per letter); widest: {by_w[-1]['font']} ({by_w[-1]['em_per_letter']:.2f})."
           + (f" The font's natural line height is smaller than your text needs in {len(tight)} font(s) ({short_list(tight, 5)}): marks of neighbouring lines can overlap unless you set a larger line-height." if tight else " Every font's natural line height is enough for your text."))
    return (ans, "attention" if tight else "info",
            [T(["Font", "Width per letter (em, marks not counted)", "Average line width (em)", "Longest line (em, ID)", "Tallest ink above baseline (em, line)", "Lowest ink below baseline (em, line)",
                "Line height your text needs (em)", "Natural line height (hhea, em)", "Natural line height enough?"], rows),
             P("Every line of your text is shaped with each font (HarfBuzz, right-to-left Arabic), so joining, kerning and mark positioning are included. Widths are the total advance in em. "
               "“Line height your text needs” = highest ink above the baseline − lowest ink below it, over all lines: with a smaller line-height, marks of one line can touch the next. "
               "The natural line height is what browsers use for line-height: normal (hhea; see F7 for the other metric sets).")], data)

# ============================================================================= VARIABLE FONTS TAB
AXIS_FALLBACK = {"wght": "Weight", "wdth": "Width", "ital": "Italic", "slnt": "Slant", "opsz": "Optical size"}
def axis_step(lo, hi):
    span = hi - lo
    return 1 if span >= 50 else 0.5 if span >= 20 else 0.1 if span >= 2 else 0.01

def embed_variable(c, f):
    """Embed the whole variable font (woff2) so the sliders work on any text; very large fonts are cut to Arabic, ASCII and your text."""
    if f["file"] in c.vfam: return c.vfam[f["file"]]
    fam = f"V{len(c.vfam)}"; c.vfam[f["file"]] = fam
    try:
        if f["size"] > 2_000_000:
            o = ftsubset.Options(); o.layout_features = ["*"]; o.flavor = "woff2"; o.notdef_outline = True; o.name_IDs = [1, 2]
            font = ftsubset.load_font(str(f["path"]), o); ss = ftsubset.Subsetter(o)
            ss.populate(unicodes=set(range(0x20, 0x7F)) | {x for lo, hi in ARABIC_BLOCKS_RANGES for x in range(lo, hi + 1)} | {ord(ch) for ch in c.needed})
            ss.subset(font); buf = io.BytesIO(); ftsubset.save_font(font, buf, o)
        else:
            tt = TTFont(f["path"], recalcTimestamp=False); tt.flavor = "woff2"; buf = io.BytesIO(); tt.save(buf)     # keep the font's own modified date: reproducible reports
        data, mime, fmt = buf.getvalue(), "font/woff2", "woff2"
    except Exception:
        data = f["path"].read_bytes(); mime, fmt = FONT_EXT[f["path"].suffix.lower()]
    ax = {t: (lo, hi) for t, lo, _, hi in f["axes"]}; desc = ""
    if "wght" in ax and ax["wght"][0] < ax["wght"][1]: desc += f"font-weight:{ax['wght'][0]:g} {ax['wght'][1]:g};"
    if "wdth" in ax and ax["wdth"][0] < ax["wdth"][1]: desc += f"font-stretch:{ax['wdth'][0]:g}% {ax['wdth'][1]:g}%;"
    c.face_css.append(f"@font-face{{font-family:'{fam}';src:url(data:{mime};base64,{base64.b64encode(data).decode()}) format('{fmt}');{desc}}}")
    return fam

VF_JS = r"""
(function(){
const D=JSON.parse(document.getElementById('vfdata').textContent), root=document.getElementById('vfroot');
const fmt=v=>String(Math.round(v*100)/100), esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const PROP={wght:'font-weight',wdth:'font-stretch'};
const settings=(f,v)=>f.axes.map(a=>'"'+a.tag+'" '+fmt(v[a.tag])).join(', ');
function cssText(f,v,low){
  const ax={}; f.axes.forEach(a=>ax[a.tag]=a);
  const face=['  font-family: "'+f.family+'";','  src: url("'+f.src+'") format("'+f.fmt+'");'];
  if(ax.wght&&ax.wght.min<ax.wght.max) face.push('  font-weight: '+fmt(ax.wght.min)+' '+fmt(ax.wght.max)+';');
  if(ax.wdth&&ax.wdth.min<ax.wdth.max) face.push('  font-stretch: '+fmt(ax.wdth.min)+'% '+fmt(ax.wdth.max)+'%;');
  const rule=['  font-family: "'+f.family+'";'], rest=[];
  f.axes.forEach(a=>{
    if(!low&&a.tag==='wght'&&a.min<a.max) rule.push('  font-weight: '+fmt(v.wght)+';');
    else if(!low&&a.tag==='wdth'&&a.min<a.max) rule.push('  font-stretch: '+fmt(v.wdth)+'%;');
    else rest.push('"'+a.tag+'" '+fmt(v[a.tag]));
  });
  if(rest.length) rule.push('  font-variation-settings: '+rest.join(', ')+';');
  return '/* '+f.file+' (variable font) */\n@font-face {\n'+face.join('\n')+'\n}\n\n.sample {\n'+rule.join('\n')+'\n}';
}
async function copyText(t,btn){
  try{ await navigator.clipboard.writeText(t); }
  catch(e){ const x=document.createElement('textarea'); x.value=t; document.body.appendChild(x); x.select(); document.execCommand('copy'); x.remove(); }
  const old=btn.textContent; btn.textContent='Copied ✓'; setTimeout(()=>btn.textContent=old,1500);
}
D.fonts.forEach(f=>{
  const vals={}; f.axes.forEach(a=>vals[a.tag]=a.def); const low={v:false};
  const el=document.createElement('article'); el.className='vf';
  const rows=f.axes.map(a=>'<tr><td><b>'+esc(a.name)+'</b> <span class="muted">'+a.tag+'</span></td><td>'+fmt(a.min)+'</td><td>'+fmt(a.def)+'</td><td>'+fmt(a.max)+'</td>'+
    '<td class="muted">'+(PROP[a.tag]||'font-variation-settings')+'</td><td class="vfctl"><input type="range" data-t="'+a.tag+'" min="'+a.min+'" max="'+a.max+'" step="'+a.step+'" value="'+a.def+'">'+
    '<input type="number" data-n="'+a.tag+'" min="'+a.min+'" max="'+a.max+'" step="'+a.step+'" value="'+a.def+'"><button class="mini" data-r="'+a.tag+'">reset</button></td></tr>').join('');
  el.innerHTML='<header><span class="fname">'+esc(f.file)+'</span><span class="muted">'+esc(f.meta)+'</span></header>'+
    '<div class="scroll"><table><thead><tr><th>Axis</th><th>Min</th><th>Default</th><th>Max</th><th>CSS property</th><th>Move it</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<div class="vfbar"><label>Sample <select class="vsel">'+D.lines.map((l,i)=>'<option value="'+i+'">'+esc(l.id)+'</option>').join('')+'</select></label>'+
    '<label>Size <input class="vsize" type="range" min="16" max="120" value="44"></label><label>Line height <input class="vlh" type="range" min="1" max="3" step="0.05" value="'+f.natural+'"><span class="vlhv"></span></label>'+
    '<button class="mini" data-nat="1" title="line-height: normal (hhea)">natural</button><label><input class="vlow" type="checkbox"> font-variation-settings for every axis</label>'+
    '<button class="mini" data-all="1">reset all</button></div>'+
    '<div class="vfprev ar" contenteditable="true" spellcheck="false" dir="rtl" style="font-family:\''+f.face+'\',serif"></div>'+
    '<div class="vfcss"><pre></pre><button class="copy">Copy CSS</button></div>'+
    (f.instances.length?'<div class="vfinh">Named instances (click one to set the sliders)</div><div class="vfstrip"></div>':'');
  const prev=el.querySelector('.vfprev'), pre=el.querySelector('pre'), sel=el.querySelector('.vsel'), lhv=el.querySelector('.vlhv');
  prev.textContent=D.lines[0].text;
  function apply(){
    prev.style.fontVariationSettings=settings(f,vals); prev.style.fontSize=el.querySelector('.vsize').value+'px'; prev.style.lineHeight=el.querySelector('.vlh').value;
    lhv.textContent=el.querySelector('.vlh').value; pre.textContent=cssText(f,vals,low.v);
    f.axes.forEach(a=>{el.querySelector('[data-t="'+a.tag+'"]').value=vals[a.tag]; el.querySelector('[data-n="'+a.tag+'"]').value=vals[a.tag];});
  }
  function setv(tag,v){const a=f.axes.find(x=>x.tag===tag); v=parseFloat(v); if(isNaN(v)) return; vals[tag]=Math.min(a.max,Math.max(a.min,v)); apply();}
  el.querySelectorAll('input[data-t]').forEach(i=>i.addEventListener('input',()=>setv(i.dataset.t,i.value)));
  el.querySelectorAll('input[data-n]').forEach(i=>i.addEventListener('change',()=>setv(i.dataset.n,i.value)));
  el.querySelectorAll('button[data-r]').forEach(b=>b.addEventListener('click',()=>setv(b.dataset.r,f.axes.find(x=>x.tag===b.dataset.r).def)));
  el.querySelector('[data-all]').addEventListener('click',()=>{f.axes.forEach(a=>vals[a.tag]=a.def);apply();});
  el.querySelector('[data-nat]').addEventListener('click',()=>{el.querySelector('.vlh').value=f.natural;apply();});
  el.querySelector('.vsize').addEventListener('input',apply); el.querySelector('.vlh').addEventListener('input',apply);
  el.querySelector('.vlow').addEventListener('change',e=>{low.v=e.target.checked;apply();});
  sel.addEventListener('change',()=>{prev.textContent=D.lines[sel.value].text;});
  el.querySelector('.copy').addEventListener('click',e=>copyText(pre.textContent,e.target));
  const strip=el.querySelector('.vfstrip');
  if(strip) f.instances.forEach(inst=>{
    const row=document.createElement('div'); row.className='vfi';
    const label=inst.name+' · '+f.axes.map(a=>a.tag+' '+fmt(inst.coords[a.tag]!==undefined?inst.coords[a.tag]:a.def)).join(', ');
    const iv={}; f.axes.forEach(a=>iv[a.tag]=inst.coords[a.tag]!==undefined?inst.coords[a.tag]:a.def);
    row.innerHTML='<span class="vil">'+esc(label)+'</span><span class="ar vis" style="font-family:\''+f.face+'\',serif">'+esc(D.lines[0].text.slice(0,70))+'</span>';
    row.querySelector('.vis').style.fontVariationSettings=settings(f,iv);
    row.addEventListener('click',()=>{f.axes.forEach(a=>vals[a.tag]=iv[a.tag]);apply();}); strip.appendChild(row);
  });
  root.appendChild(el); apply();
});
})();
"""

@question("V1", "variable", "What axes does each variable font have, and how does it look when I change them?", needs_text=False)
def v1(c):
    vfs = [f for f in sorted(c.fonts, key=lambda f: f["file"].lower()) if f["axes"]]
    if not vfs: return None
    picks = [i for i, _ in c.common_samples()] if c.has_text() and c.a.samples > 0 else list(range(min(6, len(c.lines))))
    lines = [{"id": c.ids[i], "text": c.lines[i]} for i in (picks or range(min(6, len(c.lines))))] or [{"id": "sample", "text": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"}]
    payload, md, data = [], [], []
    for f in vfs:
        fam = embed_variable(c, f); m = font_metrics(c, f); u = m["upem"]; ha, hd, hg = m["hhea"]; fmt = FONT_EXT[f["path"].suffix.lower()][1]
        axes = [{"tag": t, "name": f["axis_names"].get(t) or AXIS_FALLBACK.get(t, t), "min": lo, "def": d, "max": hi, "step": axis_step(lo, hi)} for t, lo, d, hi in f["axes"]]
        payload.append({"face": fam, "family": re.sub(r'["\\\\]', "", f["path"].stem), "file": f["file"], "src": c.a.css_src + f["file"], "fmt": fmt, "axes": axes, "instances": f["instances"],
                        "natural": round((ha - hd + hg) / u, 2), "meta": f"{f['family'] or f['full']} · {f['version'] or 'version unknown'} · {f['glyphs']:,} glyphs · {f['size'] / 1024:.0f} KB"})
        md.append(f"### {f['file']}\n\n| Axis | Tag | Min | Default | Max |\n|---|---|---|---|---|\n" + "\n".join(f"| {a['name']} | {a['tag']} | {a['min']:g} | {a['def']:g} | {a['max']:g} |" for a in axes)
                  + ("\n\nNamed instances: " + ", ".join(i["name"] for i in f["instances"]) if f["instances"] else "") + "\n")
        data.append({"font": f["file"], "axes": axes, "named_instances": f["instances"]})
    blob = json.dumps({"fonts": payload, "lines": lines}, ensure_ascii=False).replace("<", "\\u003c")
    html_ = ("<p class='muted'>Move an axis to see the font change; click a named instance to jump to it; edit the sample text directly. “Copy CSS” copies the @font-face and the rule for the current values "
             "(weight and width become font-weight and font-stretch, other axes font-variation-settings; tick the box to use font-variation-settings for every axis). "
             "The font is embedded here, the copied CSS points to <code>" + html.escape(c.a.css_src) + "&lt;file&gt;</code> (change it with --css-src).</p>"
             "<div id='vfroot'></div><script type='application/json' id='vfdata'>" + blob + "</script><script>" + VF_JS + "</script>")
    return (f"{len(vfs)} variable font(s): " + "; ".join(f"{f['file']} ({', '.join(f'{t} {lo:g}–{hi:g}' for t, lo, _, hi in f['axes'])})" for f in vfs) + ".", "info",
            [RAW(html_, "\n".join(md) + "\nThe interactive view (sliders, live preview, copy CSS) is in report.html.\n"),
             P("Everything else in this report is measured on a variable font's default instance: which characters it covers does not change along its axes, but outline checks and the sample lines use the default weight and width.")], data)


def run(ctx, ids):
    results = []
    for qid in ids:
        tab, text, needs_text, fn, needs_refs = Q[qid]; base = {"id": qid, "tab": tab, "question": text}
        if needs_refs and not ctx.has_refs():
            results.append({**base, "answer": "Skipped: this question needs reference Qur'an texts (--refs FILE_OR_FOLDER, or JSON files in the references/ folder).", "status": "skipped", "blocks": [], "data": None}); continue
        if needs_text and not ctx.has_text():
            results.append({**base, "answer": "Skipped: this question needs text (--json, --text-file, --text, stdin or input/).", "status": "skipped", "blocks": [], "data": None}); continue
        try:
            out = fn(ctx)
            if out is None: continue                      # the question does not apply (for example no variable fonts)
            ans, status, blocks = out[:3]; data = out[3] if len(out) > 3 else None
        except Exception as e:
            if __import__("os").environ.get("QTOOL_DEBUG"): raise
            ans, status, blocks, data = f"Failed: {e}", "error", [], None
        results.append({**base, "answer": ans, "status": status, "blocks": blocks, "data": data})
    return results

CSS = """:root{--base03:#002b36;--base02:#073642;--base01:#586e75;--base00:#657b83;--base0:#839496;--base1:#93a1a1;--base2:#eee8d5;
--yellow:#b58900;--orange:#cb4b16;--red:#dc322f;--magenta:#d33682;--violet:#6c71c4;--blue:#268bd2;--cyan:#2aa198;--green:#859900;--fs:30px;color-scheme:dark}
*{box-sizing:border-box}html{background:var(--base03);scroll-behavior:smooth;scroll-padding-top:70px}
body{margin:0;background:var(--base03);color:var(--base0);font:15px/1.6 -apple-system,"Segoe UI",system-ui,sans-serif}
main{max-width:1200px;margin:0 auto;padding:30px 22px 100px}a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
h1{color:var(--base2);font-size:30px;margin:0 0 6px;letter-spacing:-.015em}h1 small{color:var(--cyan);font-size:14px;font-weight:500;margin-left:10px}
h2{color:var(--base2);font-size:20px;margin:26px 0 4px}h3{margin:0 0 8px;color:var(--base2);font-size:17px;line-height:1.35}
.muted{color:var(--base00)}.lead{color:var(--base0);margin:0 0 12px}
.inote{background:var(--base02);border-left:3px solid var(--cyan);border-radius:6px;padding:9px 14px;font-size:13px;margin:10px 0 0}
.tabs{position:sticky;top:0;z-index:20;background:var(--base03);display:flex;gap:6px;align-items:flex-end;padding:14px 0 0;margin-top:22px;border-bottom:2px solid var(--base02)}
.tabs button{font:inherit;font-weight:600;padding:10px 22px;border:1px solid transparent;border-bottom:none;background:transparent;color:var(--base01);
border-radius:9px 9px 0 0;cursor:pointer;margin-bottom:-2px}.tabs button:hover{color:var(--base1)}
.tabs button.on{background:var(--base02);color:var(--base2);border-color:var(--base02);box-shadow:inset 0 3px 0 var(--blue)}
.tabs button span{display:inline-block;min-width:22px;text-align:center;margin-left:8px;padding:0 6px;border-radius:99px;background:var(--base03);color:var(--cyan);font-size:12px}
.tabs label{margin-left:auto;font-size:12px;color:var(--base01);padding:0 4px 10px}.tabs input{vertical-align:middle;accent-color:var(--blue)}
.tab{display:none}ul.toc{list-style:none;padding:0;margin:14px 0 0;display:grid;gap:1px;background:var(--base02);border-radius:10px;overflow:hidden}
ul.toc li{background:var(--base03);padding:9px 14px;border-left:3px solid var(--base01)}ul.toc li.ok{border-left-color:var(--green)}ul.toc li.attention{border-left-color:var(--yellow)}
ul.toc li.error{border-left-color:var(--red)}ul.toc li.info{border-left-color:var(--blue)}ul.toc li.skipped{border-left-color:var(--base01);opacity:.7}
ul.toc b{color:var(--cyan);margin-right:6px}ul.toc a{color:var(--base1)}ul.toc .muted{font-size:13px;display:block;margin-top:2px;color:var(--base0)}
section.q{background:var(--base02);border:1px solid #0b4452;border-left:5px solid var(--base01);border-radius:12px;padding:18px 22px;margin:22px 0}
section.ok{border-left-color:var(--green)}section.attention{border-left-color:var(--yellow)}section.error{border-left-color:var(--red)}section.info{border-left-color:var(--blue)}
.qid{background:var(--base03);color:var(--cyan);border-radius:6px;padding:1px 9px;margin-right:10px;font-size:13px;font-weight:700}
.a{margin:2px 0 14px;color:var(--base1)}.a b{color:var(--base2)}.scroll{overflow-x:auto;border-radius:8px;margin:10px 0}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:7px 11px;border-bottom:1px solid var(--base03);text-align:left;vertical-align:top}
th{color:var(--base1);font-size:11.5px;text-transform:uppercase;letter-spacing:.04em;background:#06323e;position:sticky;top:0;white-space:nowrap}
tbody tr:hover td{background:#0a3f4d}td{color:var(--base0)}td:first-child{color:var(--base2)}
.ar{font-family:'Noto Naskh Arabic','Amiri','Scheherazade New',serif;direction:rtl;unicode-bidi:isolate}td .ar{font-size:1.25em;color:var(--base2)}
pre{background:var(--base03);color:var(--base1);border:1px solid var(--base02);padding:12px;border-radius:8px;overflow:auto;max-height:380px;font-size:12px}
p{margin:8px 0}.fcards{display:grid;gap:18px;margin-top:14px}
.fcard{background:var(--base03);border:1px solid #0b4452;border-top:4px solid var(--base01);border-radius:12px;padding:16px 18px}
.fcard.good{border-top-color:var(--green)}.fcard.mid{border-top-color:var(--yellow)}.fcard.low{border-top-color:var(--red)}
.fcard header{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.rank{background:var(--base02);color:var(--cyan);font-weight:800;border-radius:8px;padding:2px 10px}
.fname{color:var(--base2);font-weight:700;font-size:16px;word-break:break-all}.score{margin-left:auto;font-size:24px;font-weight:800;font-variant-numeric:tabular-nums}
.score.good,.bar i.good{color:var(--green)}.score.mid{color:var(--yellow)}.score.low{color:var(--red)}
.bar{height:7px;background:var(--base02);border-radius:99px;margin:8px 0 10px;overflow:hidden}.bar i{display:block;height:100%;border-radius:99px;background:var(--base01)}
.bar i.good{background:var(--green)}.bar i.mid{background:var(--yellow)}.bar i.low{background:var(--red)}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chip{font-size:12px;padding:1px 10px;border-radius:99px;border:1px solid var(--base01);color:var(--base0)}
.chip.good{border-color:var(--green);color:var(--green)}.chip.mid{border-color:var(--yellow);color:var(--yellow)}.chip.low{border-color:var(--red);color:var(--red)}
.same{margin-top:10px;font-size:13px;color:var(--orange);background:rgba(203,75,22,.12);border-radius:6px;padding:5px 10px}
.samples{margin:12px 0 4px;display:grid;gap:6px}.sample{background:var(--base02);border-radius:8px;padding:8px 14px 4px;overflow:hidden}
.smeta{font-size:11.5px;color:var(--base01);display:flex;gap:8px;flex-wrap:wrap}.lid{color:var(--cyan);font-weight:700}.grp{color:var(--violet)}.why{font-style:italic}
.spec{font-size:var(--fs);line-height:2.15;color:var(--base2);text-rendering:optimizeLegibility;padding-top:14px}
.gm{background:rgba(220,50,47,.3);border-bottom:2px dotted var(--red);border-radius:3px}
.gw{background:rgba(181,137,0,.3);border-bottom:2px dotted var(--yellow);border-radius:3px}
.gi{background:rgba(38,139,210,.25);border-bottom:2px dotted var(--blue);border-radius:3px}
.hu{color:var(--violet);background:rgba(108,113,196,.22);border-radius:3px}.hp{color:var(--magenta);background:rgba(211,54,130,.22);border-radius:3px}
.badge{display:inline-block;padding:0 9px;border-radius:99px;font-size:11.5px;font-weight:700;border:1px solid var(--base01);white-space:nowrap;line-height:1.6}
.badge.bad{color:var(--red);border-color:var(--red);background:rgba(220,50,47,.12)}.badge.warn{color:var(--yellow);border-color:var(--yellow);background:rgba(181,137,0,.12)}
.badge.ok{color:var(--green);border-color:var(--green);background:rgba(133,153,0,.12)}.badge.info{color:var(--blue);border-color:var(--blue);background:rgba(38,139,210,.12)}
.okt{color:var(--green)}.wt{color:var(--yellow)}.dupe{color:var(--orange);font-weight:600}
.skipnote{border-left:3px solid var(--red);background:rgba(220,50,47,.1);padding:8px 12px;border-radius:6px}
.exsub{color:var(--base1);margin:20px 0 6px;font-size:15px}.exg{margin:12px 0}.exh{font-size:13px;color:var(--base1);margin-bottom:4px}
.ex{display:flex;gap:14px;align-items:baseline;background:var(--base03);border-radius:8px;padding:2px 14px;margin:3px 0}
.ex .xt{font-size:24px;line-height:2.1;color:var(--base2);flex:1}
table.hm{width:auto}table.hm th,table.hm td{padding:3px 6px;text-align:center;font-size:12px;border:1px solid var(--base03)}
table.hm thead th{font-size:14px;color:var(--base2);text-transform:none;letter-spacing:0;font-weight:600}
table.hm th.rl{text-align:left;position:sticky;left:0;background:#06323e;white-space:nowrap;text-transform:none;letter-spacing:0;font-size:12.5px;color:var(--base1);z-index:1}
table.hm td.x{background:rgba(220,50,47,.5);color:var(--base2);font-weight:800}table.hm td.o{color:var(--green);background:rgba(133,153,0,.1)}
.lb{display:grid;gap:3px;margin:12px 0}.lbrow{display:grid;grid-template-columns:54px minmax(150px,1.3fr) minmax(110px,2fr) 50px minmax(190px,1.6fr);gap:12px;align-items:center;
background:var(--base03);padding:6px 12px;border-radius:8px;color:var(--base0)}.lbrow:hover{background:#0a3f4d;text-decoration:none}
.lbn{color:var(--base2);font-weight:600;word-break:break-all}.lbbar{height:8px;background:var(--base02);border-radius:99px;overflow:hidden}.lbbar i{display:block;height:100%;background:var(--base01)}
.lbbar i.good{background:var(--green)}.lbbar i.mid{background:var(--yellow)}.lbbar i.low{background:var(--red)}.lbs{font-weight:800;font-variant-numeric:tabular-nums}
.lbs.good{color:var(--green)}.lbs.mid{color:var(--yellow)}.lbs.low{color:var(--red)}.lbi{font-size:12px;color:var(--base00)}
.striplab{font-size:11.5px;color:var(--base00);margin-top:12px}.strip{display:flex;gap:1px;height:12px;margin-top:3px}
.strip i{flex:1;background:var(--green);opacity:.35;border-radius:1px}.strip i.f{background:var(--red);opacity:1}
.vf{background:var(--base03);border:1px solid #0b4452;border-top:4px solid var(--blue);border-radius:12px;padding:16px 18px;margin:18px 0}
.vf header{display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}.vfctl{white-space:nowrap}.vfctl input[type=range]{width:min(34vw,320px);vertical-align:middle;accent-color:var(--blue)}
.vfctl input[type=number]{width:78px;background:var(--base02);color:var(--base2);border:1px solid var(--base01);border-radius:6px;padding:2px 6px;margin:0 6px}
.mini,.copy{font:inherit;font-size:12px;background:var(--base02);color:var(--base1);border:1px solid var(--base01);border-radius:6px;padding:2px 10px;cursor:pointer}
.mini:hover,.copy:hover{border-color:var(--cyan);color:var(--base2)}.copy{position:absolute;top:8px;right:8px;background:var(--blue);color:var(--base03);border:0;font-weight:700;padding:4px 14px}
.vfbar{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin:12px 0;font-size:13px;color:var(--base0)}.vfbar select{background:var(--base02);color:var(--base2);border:1px solid var(--base01);border-radius:6px;padding:2px 6px}
.vfbar input[type=range]{accent-color:var(--blue);vertical-align:middle}.vfprev{background:var(--base02);border-radius:10px;padding:14px 20px;min-height:90px;color:var(--base2);outline:none;overflow-wrap:anywhere}
.vfprev:focus{box-shadow:0 0 0 2px var(--blue)}.vfcss{position:relative;margin-top:12px}.vfcss pre{margin:0;padding-right:110px;max-height:300px}
.vfinh{margin:14px 0 4px;color:var(--base1);font-size:13px;font-weight:700}.vfstrip{display:grid;gap:3px}.vfi{display:grid;grid-template-columns:minmax(150px,230px) 1fr;gap:12px;align-items:center;background:var(--base02);border-radius:8px;padding:2px 12px;cursor:pointer}
.vfi:hover{background:#0a3f4d}.vil{font-size:12px;color:var(--base0)}.vis{font-size:26px;color:var(--base2);line-height:1.9;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.key{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;font-size:12.5px;margin-top:10px;color:var(--base00)}.key .ar{font-size:15px;padding:0 6px}
.tabs button .att{background:rgba(181,137,0,.22);color:var(--yellow);margin-left:4px}
dl.qa{margin:12px 0 0;display:grid;gap:2px}dl.qa dt{color:var(--base1);font-weight:700;font-size:13px;margin-top:10px}
dl.qa dd{margin:2px 0 0;padding-left:12px;border-left:3px solid var(--base01);font-size:13.5px}dl.qa dd.ok{border-left-color:var(--green)}
dl.qa dd.warn{border-left-color:var(--yellow)}dl.qa dd.bad{border-left-color:var(--red)}dl.qa ul{margin:0;padding-left:18px}
@media(max-width:700px){.lbrow{grid-template-columns:44px 1fr 46px}.lbrow .lbbar,.lbrow .lbi{display:none}main{padding:18px 12px}.tabs button{padding:8px 12px}.tabs label{display:none}}"""

def write_reports(results, ctx, out, fmts, meta):
    out.mkdir(parents=True, exist_ok=True)
    def qa(sub):
        return [{"id": r["id"], "question": r["question"], "answer": r["answer"], "status": r["status"],
                 "details": [b for b in r["blocks"] if b[0] == "table"], **({"data": r["data"]} if r.get("data") is not None else {})} for r in sub]
    tabs = {}
    for name, label, desc in TABS:
        sub = [r for r in results if r["tab"] == name]; tabs[name] = sub
        if not sub: continue
        if "json" in fmts:
            (out / f"report-{name}.json").write_text(json.dumps({"meta": meta, "section": label, "questions": qa(sub)}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        if "md" in fmts:
            md = [f"# {label}\n\n{desc}\n\n{meta['summary']}\n"]
            for r in sub: md.append(f"## {r['id']}. {r['question']}\n\n**Answer:** {r['answer']}\n\n{blocks_md(r['blocks'])}")
            (out / f"report-{name}.md").write_text("\n".join(md), encoding="utf-8")
    if "html" not in fmts: return
    inp = meta["input"]
    inote = "<b>Input text:</b> " + html.escape(", ".join(inp["sources"]) or "none") + \
            (" &mdash; you gave no text, so the package default (every input/*.json and input/*.txt) was used. Override with --json, --text-file, --text, or by piping text in."
             if inp["used_package_default"] else "")
    parts, buttons = [], []
    shown = [t for t in TABS if tabs.get(t[0])]
    for name, label, desc in shown:
        sub = tabs[name]
        toc = "".join(f"<li class='{r['status']}'><a href='#{r['id']}'><b>{r['id']}</b>{html.escape(r['question'])}</a><span class='muted'>{ar_html(r['answer'][:260] + ('…' if len(r['answer']) > 260 else ''))}</span></li>" for r in sub)
        secs = "".join(f"<section class='q {r['status']}' id='{r['id']}'><h3><span class='qid'>{r['id']}</span>{html.escape(r['question'])}</h3>"
                       f"<p class='a'><b>Answer.</b> {ar_html(r['answer'])}</p>{blocks_html(r['blocks'])}</section>" for r in sub)
        parts.append(f"<div id='tab-{name}' class='tab'><h2>{html.escape(label)}</h2><p class='lead'>{html.escape(desc)}</p><ul class='toc'>{toc}</ul>{secs}</div>")
        att = sum(1 for r in sub if r["status"] in ("attention", "error"))
        buttons.append(f"<button id='b-{name}' onclick=\"tab('{name}')\">{html.escape(label)}<span>{len(sub)}</span>"
                       + (f"<span class='att' title='sections that need attention'>{att} to check</span>" if att else "") + "</button>")
    script = ("const names=" + json.dumps([t[0] for t in shown]) + ";function tab(n,keep){for(const t of names){document.getElementById('tab-'+t).style.display=t===n?'block':'none';"
              "document.getElementById('b-'+t).className=t===n?'on':'';}if(!keep)history.replaceState(null,'','#'+n);window.scrollTo({top:0})}"
              "function init(){const h=location.hash.slice(1);let n=names[0];if(names.includes(h))n=h;else if(h){const el=document.getElementById(h);"
              "const p=el&&el.closest('.tab');if(p)n=p.id.slice(4)}tab(n,true);if(h&&!names.includes(h)){const el=document.getElementById(h);if(el)el.scrollIntoView()}}"
              "addEventListener('hashchange',init);init()")
    bar = (f"<nav class='tabs'>{''.join(buttons)}<label>Sample size <input type='range' min='20' max='64' value='30' "
           "oninput=\"document.documentElement.style.setProperty('--fs',this.value+'px')\"></label></nav>")
    (out / "report.html").write_text(
        f"<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Font and text report</title>"
        f"<style>{chr(10).join(ctx.face_css)}\n{CSS}</style><main><h1>Font and text report<small>qtool {__version__}</small></h1><p class='muted'>{html.escape(meta['summary'])}</p>"
        f"<p class='inote'>{inote}</p>"
        "<div class='key'><b>Colour key:</b> <span class='ar gm'>red</span> not rendered / problem <span class='ar gw'>yellow</span> warning / non-Arabic fallback "
        "<span class='ar gi'>blue</span> note <span class='ar hu'>violet</span> Uthmani sign <span class='ar hp'>magenta</span> IndoPak sign "
        "<span class='badge ok'>green</span> fine</div>" f"{bar}{''.join(parts)}</main><script>{script}</script></html>", encoding="utf-8")

def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)

def write_extras(results, ctx, out):
    """CSV files for spreadsheets and the CSS file; all derived from the same analysis as the report."""
    dups = ctx.same_font(); has = ctx.has_text(); an = ctx.analyses() if has else {}; ranked = ctx.ranked(); cc = ctx.corpus_cov() if ctx.has_refs() else []
    head = ["rank", "font", "score", "lines_rendered", "lines_total", "arabic_letters_pct", "arabic_marks_pct", "non_arabic_pct", "arabic_chars_not_rendered",
            "non_arabic_chars_not_rendered", "script_fit_pct", "shaping", "encoding_model", "name_hints", "licence_signal", "embedding_flags", "designer", "manufacturer",
            "created", "modified", "revision", "size_kb", "glyphs", "shaping_only_glyph_pct", "colour_tables", "variable_axes", "units_per_em", "x_height_em", "cap_height_em", "line_height_hhea_em", "alef_height_em", "gpos_kerning_pairs", "same_font_as", "sha256_12"] + [f"qur'an_{x.short.lower()}_rating" for x in (k["corpus"] for k in cc)]
    pct = lambda v: "" if v is None else f"{v * 100:.1f}"
    rows = []
    for i, f in enumerate(ranked, 1):
        a = an.get(f["file"]); sh = shaping(f); met = font_metrics(ctx, f)
        rows.append([i if has else "", f["file"], f"{a['score']:.2f}" if a else "", (len(ctx.lines) - len(a["bad_idx"])) if a else "", len(ctx.lines) if a else "",
                     pct(a["parts"]["letters"]) if a else "", pct(a["parts"]["marks"]) if a else "", pct(a["parts"]["other"]) if a else "",
                     " ".join(f"{cp(ch)}" for ch in a["fail"] if bucket(ch) != "other") if a else "", " ".join(f"{cp(ch)}" for ch in a["fail"] if bucket(ch) == "other") if a else "",
                     f"{a['fit'] * 100:.1f}" if a else "", sh["verdict"], encoding_model(f), " · ".join(name_hints(f)), licence_signal(f)[0], embed_label(f["fstype"]), f["designer"],
                     f["manufacturer"], f["created"], f["modified"], f["revision"], f"{f['size'] / 1024:.0f}", f["glyphs"], 100 * (f["glyphs"] - f["mapped_glyphs"]) // max(f["glyphs"], 1),
                     " ".join(f["colour"]), "; ".join(f"{t} {lo:g}-{hi:g}" for t, lo, _, hi in f["axes"]),
                     met["upem"], f"{met['xh'] / met['upem']:.3f}" if met["xh"] else "", f"{met['cap'] / met['upem']:.3f}" if met["cap"] else "",
                     f"{(met['hhea'][0] - met['hhea'][1] + met['hhea'][2]) / met['upem']:.3f}", f"{met['alef_top'] / met['upem']:.3f}" if met["alef_top"] else "",
                     kerning_info(ctx, f)["gpos_explicit"] + kerning_info(ctx, f)["gpos_class"], "; ".join(dups.get(f["file"], [])), f["sha"]] + [k["rows"][f["file"]]["rating"] for k in cc])
    write_csv(out / "fonts.csv", head, rows)
    if has:
        rows = []
        for ch, n in sorted(ctx.needed.items(), key=lambda x: ord(x[0])):
            ids = ctx.char_ids[ch]
            rows.append([ch, cp(ch), cname(ch), block(ch), kind(ch), BLABEL[bucket(ch)], severity(ch), n, len(ids), " ".join(ids), role_of(ch), verify(ch),
                         sum(ch in a["fail"] for a in an.values()), sum(ch in a["decomp"] for a in an.values())])
        write_csv(out / "characters.csv", ["char", "code_point", "name", "block", "kind", "counts_as", "severity_if_missing", "uses", "lines", "line_ids", "used_for", "check",
                                            "fonts_not_rendering", "fonts_via_decomposition"], rows)
    if ctx.has_refs() and has:
        rows = [[m["id"], MATCH_LABEL[m["tier"]], m["corpus"].label, " ".join(m["keys"]), " | ".join(f"{k}: {u} → {r}" for k, u, r in m["diffs"])] for m in ctx.ref_matches()]
        write_csv(out / "line_matches.csv", ["line_id", "match", "reference", "verse_keys", "differences"], rows)
    c6 = next((r["data"] for r in results if r["id"] == "C6" and r.get("data")), None)
    if c6:
        write_csv(out / "quran_coverage.csv", ["reference", "script", "font", "rating", "verses_rendered", "verses", "characters_rendered_pct", "not_rendered", "via_decomposition"],
                  [[d["reference"], d["script"], d["font"], d["rating"], d["verses_ok"], d["verses"], d["uses_rendered_pct"], " ".join(d["not_rendered"]), " ".join(d["via_decomposition"])] for d in c6])
    diffs = ctx.cache.get("verse_diffs")
    if diffs:
        write_csv(out / "verse_differences.csv", ["verse", "first_text", "second_text", "kind", "first", "second", "differing_words"],
                  [[d["verse"], d["a"], d["b"], d["class"], d["text_a"], d["text_b"], d["words"]] for d in diffs])
    css = ctx.cache.get("css")
    if css is None and any(r["id"] == "C5" for r in results) is False:
        css = "\n\n".join(r[3] for r in css_font_blocks(ctx, ranked, ctx.a.css_src, ctx.a.css_range, ctx.a.merge_gap, ctx.a.exclude_pua))
    if css: (out / "fonts.css").write_text("/* Generated by qtool: one @font-face per font, best first. */\n\n" + css + "\n", encoding="utf-8")

def write_subsets(ctx, folder, force):
    """Write real subset fonts (woff2) holding only the characters of your text, for the primary font and the fallbacks C4 recommends."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); written, skipped = [], []
    chain, _ = ctx.stack(); text = "".join(ctx.needed) + " \u00A0"
    for f, _got in chain:
        sig, cls = licence_signal(f)
        if cls == "bad" and not force: skipped.append(f"{f['file']} ({sig}; use --subset-force only if your licence allows it)"); continue
        o = ftsubset.Options(); o.layout_features = ["*"]; o.flavor = "woff2"; o.notdef_outline = True; o.name_IDs = ["*"]; o.name_legacy = True; o.name_languages = ["*"]
        font = ftsubset.load_font(str(f["path"]), o); ss = ftsubset.Subsetter(o); ss.populate(text=text); ss.subset(font)
        dest = folder / (f["path"].stem + ".subset.woff2"); ftsubset.save_font(font, str(dest), o); written.append((dest, f))
    return written, skipped

def fail_check(ctx):
    """For --fail: the primary font must render every Arabic letter/mark of your text and be Full on every reference text."""
    prim = ctx.stack()[0][0][0]; a = ctx.analyses()[prim["file"]]; problems = []
    bad = [ch for ch in a["fail"] if bucket(ch) != "other"]
    if bad: problems.append(f"{prim['file']} does not render these Arabic characters of your text: " + " ".join(f"{ch} {cp(ch)}" for ch in bad))
    for cc in (ctx.corpus_cov() if ctx.has_refs() else []):
        r = cc["rows"][prim["file"]]
        if not r["rating"].startswith("Full"): problems.append(f"{prim['file']} is {r['rating']} on {cc['corpus'].label}: not rendered {' '.join(cp(ch) for ch in r['fail'])}")
    return prim, problems

def print_fonts(fonts, skipped, folders):
    print("Font folder(s): " + ", ".join(str(Path(x).resolve()) for x in folders))
    print(f"{len(fonts)} Arabic font(s) found:")
    for f in fonts: print(f"  {f['file']:<52} {f['glyphs']:>6,} glyphs {f['size'] / 1024:>6.0f} KB  {embed_label(f['fstype'])}")
    for x in skipped: print(f"  skipped: {x}")

def read_stdin_lines():
    try:
        import select, os, time
        # Read piped text, but never hang: stop at EOF, after 0.2s of silence, or after 3s / 8 MB in total.
        fd = sys.stdin.buffer.fileno(); data = b""; start = time.monotonic()
        while select.select([fd], [], [], 0.2)[0]:
            chunk = os.read(fd, 1 << 16)
            if not chunk: break
            data += chunk
            if len(data) > (8 << 20) or time.monotonic() - start > 3.0: break
        return data.decode("utf-8-sig", errors="replace").splitlines()
    except Exception: return []

def parse_weights(s):
    w = dict(WEIGHTS)
    for part in (s or "").split(","):
        if not part.strip(): continue
        k, _, v = part.partition("=")
        if k.strip() not in w or not v.strip().replace(".", "", 1).isdigit(): sys.exit(f"--weights: use names from {', '.join(WEIGHTS)}, e.g. letters=30,marks=22")
        w[k.strip()] = float(v)
    return w

def main():
    ap = argparse.ArgumentParser(prog="qtool", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="report", choices=["report", "list", *GROUPS])
    ap.add_argument("--version", action="version", version=f"qtool {__version__}")
    ap.add_argument("--fonts", action="append", default=[], help="folder or file (repeatable; default: fonts/ next to qtool.py)")
    ap.add_argument("--json", action="append", default=[], help="JSON file with the text (object of objects, or a list)")
    ap.add_argument("--text-key", default="text"); ap.add_argument("--id-key", default=None, help="JSON key holding the line ID (default: the entry's own key, e.g. d001:1 or 1:1)")
    ap.add_argument("--group-key", help="JSON key that groups lines (auto-detected: group, dua, surah, chapter, category)")
    ap.add_argument("--text"); ap.add_argument("--text-file", action="append", default=[]); ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--no-input", action="store_true", help="do not fall back to input/ when no text is given")
    ap.add_argument("--only", help="comma-separated question ids, e.g. F1,T1,C1")
    ap.add_argument("--out", default=str(SCRIPT_DIR / "output"), help="output folder (default: output/ next to qtool.py)")
    ap.add_argument("--format", default="html,md,json")
    ap.add_argument("--primary", help="force this font file as primary (C4)")
    ap.add_argument("--refs", action="append", default=[], help="Quran JSON file or folder of them (repeatable; default: references/ next to qtool.py)")
    ap.add_argument("--no-refs", action="store_true", help="ignore reference Qur'an texts even if references/ exists")
    ap.add_argument("--samples", type=int, default=4, help="lines of your text shown on every font card (0 = none; default 4)")
    ap.add_argument("--fail-samples", type=int, default=2, help="extra lines a font cannot render, shown on its own card (default 2)")
    ap.add_argument("--weights", help="score weights, e.g. letters=30,marks=22,other=12,lines=16,health=5,shaping=10,script=5")
    ap.add_argument("--css-src", default="../fonts/", help="url prefix for the font files in fonts.css (default ../fonts/)")
    ap.add_argument("--css-range", choices=["text", "font"], default="text", help="unicode-range limited to your text or covering the whole font")
    ap.add_argument("--merge-gap", type=int, default=0, help="merge unicode-range ranges separated by at most N code points")
    ap.add_argument("--exclude-pua", action="store_true", help="leave private-use code points out of unicode-range")
    ap.add_argument("--subset", metavar="DIR", help="write subset fonts (woff2) of the primary font and its fallbacks for your text into DIR")
    ap.add_argument("--subset-force", action="store_true", help="also subset fonts whose licence says it restricts modification (only if your licence allows it)")
    ap.add_argument("--fail", action="store_true", help="exit with status 1 if the primary font cannot render every Arabic letter/mark of your text or every reference text")
    ap.add_argument("-q", "--quiet", action="store_true")
    a = ap.parse_args()
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    folders = a.fonts or ([str(SCRIPT_DIR / "fonts")] if (SCRIPT_DIR / "fonts").is_dir() else ["."])
    fonts, skipped = load_fonts(folders)
    if a.command == "list": print_fonts(fonts, skipped, folders); return
    rows, sources, gkey, default_input = [], [], a.group_key, False
    for jf in a.json:
        items, gk = read_json_rows(jf, a.text_key, a.id_key, a.group_key); gkey = gkey or gk
        rows += make_rows(Path(jf).stem, items); sources.append(f"{jf} ({len(items):,} entries; text key '{a.text_key}', id " + (f"key '{a.id_key}'" if a.id_key else "= entry key") + (f", group key '{gk}'" if gk else "") + ")")
    if a.text: rows += make_rows("text", read_text_items("text", a.text.splitlines())); sources.append("--text")
    for tf in a.text_file:
        rows += make_rows(Path(tf).stem, read_text_items(Path(tf).stem, Path(tf).read_text(encoding="utf-8-sig").splitlines())); sources.append(tf)
    if not rows and sys.stdin is not None and (a.stdin or not sys.stdin.isatty()):
        got = read_stdin_lines()
        if got: rows += make_rows("stdin", read_text_items("stdin", got)); sources.append("stdin")
    if not rows and not a.no_input:
        folder = SCRIPT_DIR / "input"
        for p in sorted(folder.glob("*.json"), key=lambda p: p.name.lower()):
            try: items, gk = read_json_rows(p, a.text_key, a.id_key, a.group_key)
            except Exception: continue
            gkey = gkey or gk; rows += make_rows(p.stem, items); sources.append(f"input/{p.name} ({len(items):,} entries" + (f", group key '{gk}'" if gk else "") + ")")
        for p in sorted(folder.glob("*.txt"), key=lambda p: p.name.lower()):
            rows += make_rows(p.stem, read_text_items(p.stem, p.read_text(encoding="utf-8-sig").splitlines())); sources.append(f"input/{p.name}")
        default_input = bool(sources)
    if len({r["src"] for r in rows}) > 1:
        for r in rows: r["id"] = f"{r['src']}/{r['id']}"
    if not fonts and a.command != "text":
        sys.exit(f"No Arabic fonts found in: {', '.join(folders)}\nPut .ttf/.otf/.woff/.woff2 files in the fonts/ folder, or pass --fonts DIR.")
    ref_paths = [] if a.no_refs else (a.refs or ([str(SCRIPT_DIR / "references")] if (SCRIPT_DIR / "references").is_dir() else []))
    corpora = collect_corpora(ref_paths)
    ctx = Ctx(a, fonts, skipped, rows, parse_weights(a.weights), gkey, corpora)
    ids = list(Q) if a.command == "report" else [i for i, v in Q.items() if v[0] == GROUPS[a.command]]
    if a.only: ids = [i for i in (x.strip().upper() for x in a.only.split(",")) if i in Q]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    results = run(ctx, ids)
    def rel(x):
        try: return str(Path(x).resolve().relative_to(SCRIPT_DIR)) + "/"
        except ValueError: return str(x)
    summary = (f"{len(ctx.lines):,} text line(s)" + (f" from {', '.join(sources)}" if sources else "") + f"; {len(fonts)} Arabic font(s) from {', '.join(rel(x) for x in folders)}" +
               (f". Skipped: {'; '.join(skipped)}" if skipped else "")
               + (f". Reference Qur'an texts: {', '.join(f'{x.label} ({len(x.rows):,} verses)' for x in corpora)}" if corpora else "") + ".")
    write_reports(results, ctx, out, set(a.format.split(",")),
                  {"summary": summary, "fonts": [f["file"] for f in fonts], "version": __version__, "weights": ctx.weights,
                   "input": {"sources": sources, "used_package_default": default_input, "lines": len(ctx.lines), "group_key": gkey,
                            "references": [{"label": x.label, "script": x.script, "file": str(x.path), "verses": len(x.rows)} for x in corpora]}})
    write_extras(results, ctx, out)
    if a.subset:
        if not ctx.has_text(): sys.exit("--subset needs text: the subset holds only the characters of your text.")
        written, skipped_sub = write_subsets(ctx, a.subset, a.subset_force)
        for d, f in written: print(f"subset written: {d}  ({d.stat().st_size / 1024:.1f} KB, from {f['file']})")
        for x in skipped_sub: print(f"subset NOT written: {x}")
        if written: print("Check the licence of each font before you ship a subset: subsetting is a modification.")
    failure = None
    if a.fail:
        if not ctx.has_text(): sys.exit("--fail needs text.")
        prim, problems = fail_check(ctx); failure = (prim, problems)
    if not a.quiet:
        print(summary)
        for r in results: print(f"\n{r['id']}. {r['question']}\n    → {r['answer']}")
        print(f"\nReport written to {out.resolve()}  (report.html; report-font / report-text / report-both .md + .json; fonts.csv, characters.csv, fonts.css and more)")
    if failure:
        prim, problems = failure
        print(f"--fail: primary font {prim['file']}: " + ("OK" if not problems else "FAILED\n  " + "\n  ".join(problems)))
        if problems: sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:      # e.g. `python qtool.py list | head`
        sys.stderr.close()
