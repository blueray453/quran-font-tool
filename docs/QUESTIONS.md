# Questions: what each one asks and how it is answered

The report has three tabs. A check appears in exactly one of them; where two tabs need the same fact, one refers to the other instead of repeating it.

## Fonts tab (needs no text)

| Id | Question | How it is answered |
|---|---|---|
| **F1** | Is each font file really the font its name suggests, and is any font stored twice? | Reads the `name` table (family ID 1, full name ID 4, PostScript ID 6, version ID 5), compares it with the file name (**same / DIFFERENT**), lists file size, glyph and mapped-character counts, table count, the six largest tables with sizes, a SHA-256 prefix, and **Same font as** (identical checksum, or same name + version + glyph count + character count). Files in the font folder that were **skipped** (no Arabic letters, e.g. an icon font) are listed under the table. |
| **F2** | Who made each font, and what do its licence and embedding flags allow? | Designer, manufacturer / vendor ID, created · modified, `OS/2 fsType` decoded, and a **licence signal** read from the licence text stored in the font: open (SIL OFL), restricts modification (words such as prohibits modification, alteration, reverse engineering), no licence text, or read the licence. A hint, not legal advice. |
| **F3** | Which Quranic scripts is each font compatible with, and what kind of text does it expect? | Share of each script's *signature characters* (Uthmani, Imlaei, IndoPak) the font maps (95–100% compatible, 80–94% mostly, 50–79% partial, below 50% not), the exact signature code points it lacks, an **encoding model** (Unicode text; Unicode + private-use glyphs, as IndoPak fonts; Unicode with shaping-built glyphs; page-glyph QCF-style that needs coded text) and **name hints** (style · product · riwayah) read from the file and name table. Character support, not visual style. |
| **F4** | Does each font have the Qur'anic marks? | 65 code points: the 54 Qur'anic annotation signs (U+0615–061A, U+06D6–06ED incl. the six Madinah pause classes and saktah, U+08CC–08D0, U+08D3–08E2, U+08F0–08F3) plus the marks that differ between scripts (alef wasla, tatweel, sukun, maddah, inverted damma, ﷺ, ﷽ …), shown as a **font × mark grid** (green ✓ present, red × missing). |
| **F5** | Will shaping and mark positioning work? | The `arab` script table and the features `init medi fina calt rclt rlig` (joining), `mark abvm blwm` (positioning) and `mkmk` (stacked marks); space and no-break space glyphs. |
| **F6** | How is each font built? | Outline type (glyf / CFF / CFF2), container, weight / width, cmap tables and whether a **Windows Unicode cmap** exists (browsers need one), **colour tables** (COLR/CPAL, SVG, bitmaps), **variable** (axes are in the Variable fonts tab), **shaping-only** glyphs (glyphs with no character in the cmap), whether OS/2 declares Arabic, and Unicode-range bits that claim a range with no mapped character (a bit counts as empty only if none of its ranges has a character). |
| **F7** | How tall is each font? | Units per em; **x-height** and **cap height** from OS/2 (`sxHeight`, `sCapHeight`) or, when missing, measured from the glyphs x and H (marked “measured”; “—” = no Latin letters); **ascender / descender / line gap** in the three metric sets (hhea, typo, win) and the “uses typo metrics” flag; **line height** by each set and whether they agree (within 0.05 em); the **alef height** (Arabic's cap-height analogue) and the **deepest letter** below the baseline, measured after shaping. When the three sets disagree, different systems space lines differently. |
| **F8** | How wide is each font, and does it kern? | OS/2 average character width; mean, narrowest and widest advance of the 36 basic Arabic letters (isolated forms, shaped); space and tatweel advances; **built-in kerning pairs**: pairs in the legacy `kern` table, GPOS pair adjustments (explicit pairs plus class pairs expanded to glyph pairs) and whether the `kern` feature is on for the Arabic script. |

## Text tab

| Id | Question | How it is answered |
|---|---|---|
| **T1** | What is wrong with my text? | A table of issues with severity (**problem / warning / note**), uses, number of lines and the **line IDs**: Latin letters, ASCII punctuation, mixed digit styles, symbols outside Arabic/ASCII, private-use codes, presentation forms, Persian/Urdu letters (explicit lists with Persian- and Urdu-associated letters), a mark with no letter before it, zero-width characters, marks not in NFC order, tatweel, repeated lines, lines without diacritics, double spaces, and what was cleaned before analysis. With references: Qur'an lines that differ from the reference verse (marks/spelling = note) and lines that look like a verse but with different letters (possible typo = warning). Below the table, **The problems in context** shows up to three real lines per issue with the offending characters highlighted. The text is never changed. |
| **T2** | Which script is my text, and which lines are Qur'anic verses? | Per-line script (Imlaei-like, Uthmani-sign, IndoPak-style, mixed, no diacritics) from signature characters, with an example line (Uthmani signs violet, IndoPak magenta). With references, a table of **verse matches** (see the match tiers below) with your differing words highlighted. |
| **T3** | Which Unicode points does my text use, and is each one what it looks like? | Every distinct code point with official name, block, kind, what it counts as in the score, uses, line count, first line IDs, **what it is used for** (26 sign conventions per script, Persian/Urdu letters) and a **Check**: private-use, outside the Arabic block, Perso-Arabic letter, ASCII, no official name. |
| **T4** | What do the reference Qur'an texts contain, and how do their scripts differ? | Per reference: verses, words, characters, distinct characters, private-use, verses not in NFC order, non-Arabic characters. With two or more references: verses compared / identical / same consonants but different marks or spelling / different words, examples with the differences highlighted, and the full list in `verse_differences.csv`. A character inventory across all references with what each sign is used for. Needs references. |

## Fonts × Text tab

| Id | Question | How it is answered |
|---|---|---|
| **C1** | Which fonts fit my text best? | **All** fonts, best first. Score 0–100 (weights in README). Each card: sample lines in that font (hardest = most marks, longest, with waqf signs, with non-Arabic characters, plus lines this font cannot render; failing characters in red), a failure strip, sub-score chips, a **chip per reference script** (e.g. Qur'an Imlaei: Full) and six answers: lines rendered, characters not rendered and why, script fit, shaping, glyph/spacing problems, encoding. A leaderboard links to every card; duplicate files are flagged. |
| **C2** | Which characters are not rendered, by which fonts, and why? | Per character: severity (**blocking** = Arabic letter/mark/sign, **fallback** = Latin, digit, punctuation, symbol), uses, line IDs, how many fonts fail, and a plain reason (no glyph / empty glyph / different encoding / private-use code) with what to do. A **character × font grid** shows which font fails on which character. Characters drawn **via decomposition** are listed separately and are not failures. |
| **C3** | Which lines fail, and how many fonts fail on each? | Only lines that fail somewhere: line ID, group, the text with the failing characters highlighted, characters at fault, fonts that fail / render it; a per-group summary when your file has a group key and its groups hold several failing lines (surahs, not one-line duas). |
| **C4** | Which fonts should I combine? | Greedy cover: the top-ranked font as primary, then the font that supplies most of what is still missing. Coverage only; it does not judge looks. |
| **C5** | What is the `@font-face` / `unicode-range` for each font? | A rule per font, best first, in `fonts.css`; the best font's rule is shown. `--css-range`, `--merge-gap`, `--exclude-pua`, `--css-src` control it. |
| **C6** | Can each font render the whole Qur'an in each script? | For each reference text: per font a rating, verses fully rendered, share of characters rendered, the characters not rendered and those drawn via decomposition. Needs references; written to `quran_coverage.csv`. |
| **C7** | How much space does each font need for my text? | Every line is shaped with each font (HarfBuzz, right-to-left): **width per letter** (marks not counted), **average and longest line** in em, the **tallest ink above and lowest ink below the baseline** (mark positioning included) with the line where it happens, the **line height your text needs** (highest − lowest ink) against the font's **natural line height** (hhea) and whether that is enough. Needs HarfBuzz. |

## Variable fonts tab

| Id | Question | How it is answered |
|---|---|---|
| **V1** | What axes does each variable font have, and how does it look when I change them? | For each variable font: axis name, tag, **min / default / max**, the CSS property it maps to, a **slider** and number box per axis, the **named instances** (click to jump; each is also drawn in a strip), a **live preview** of your sample lines that you can edit, size and line-height controls, and the **CSS for the current values** with a **Copy CSS** button (`@font-face` with `font-weight` / `font-stretch` ranges plus a `.sample` rule; `wght` → `font-weight`, `wdth` → `font-stretch`, other axes → `font-variation-settings`, or tick the box to use `font-variation-settings` for every axis). The copied CSS points to `--css-src` + the file name. The tab appears only when a variable font exists. |

## "Not rendered": how it is decided (one rule for text, cards and references)

1. The character must be in the font's own character map, **or** have no glyph of its own but decompose (NFD) into a base letter and marks that are all present (for example آ = ا + ◌ٓ). That is shown as **drawn via decomposition** and is not a failure. With HarfBuzz installed it is confirmed by shaping (no `.notdef`, something drawn).
2. If the mapped glyph draws nothing, it is shaped with HarfBuzz. If shaping draws it, it is fine (the font builds it in OpenType, as DigitalKhatt does); otherwise it is an **empty glyph** failure. Without HarfBuzz, empty joining letters are "unverified" and not counted; other empty glyphs are.
3. Spaces and invisible format characters are not counted as text (the end-of-ayah sign U+06DD and the Arabic number signs are); space and no-break space are checked under glyph health.

## Reference matching tiers (T2, T1, `line_matches.csv`)

| Tier | Meaning | How it is found |
|---|---|---|
| exact | identical to a reference verse | same text after NFC, tatweel removed, spaces collapsed |
| same consonants | marks or spelling differ | same consonant skeleton (marks, tatweel, signs and digits removed; alef/hamza/yeh/waw forms folded) |
| part of a verse | your line is inside a verse | skeleton contained in a verse, at least 3 words |
| quotes verse(s) | your line contains whole verses | verse skeleton (3+ words) contained in your line |
| near | letters differ (possible typo) | at least 70% shared words and a word-sequence similarity of 0.85 or more |

The differing words are found by aligning your words with the verse's words on their letters: red = different letters or a missing/extra word, blue = only marks or spelling differ.

## Coverage rating (whole reference texts: C6 and the per-script chips on the cards)

| Rating | Meaning |
|---|---|
| Full | every character is drawn |
| Full (via decomposition) | every character is drawn, some of them built from base + mark |
| Near-full | at least 99% of lines/verses are complete |
| Partial | at least half are complete |
| Poor | fewer than half |

## Old question numbers (1.x) → 2.x

| 1.x | now | 1.x | now |
|---|---|---|---|
| Q1 coverage | C1 (score, lines) + C2 (characters) | Q16 licence | F2 |
| Q2 best fonts | C1 (all fonts) | Q17 script fit | F3 (font side) + C1 (your lines) |
| Q4 combination | C4 | Q18 duplicates | F1 (**Same font as**) |
| Q5 marks | F4 (+ C1/C2 for your text) | Q23 script | T2 |
| Q7 shaping | F5 | Q24 unusual characters | T1 |
| Q8 glyph health | C1 cards | Q25 unicode-range | C5 |
| Q10 encoding | C1 cards | Q26 Unicode points | T3 (text side) + C2 (font side) |
| Q11 / Q12 specimens | removed; sample lines are on the C1 cards | Q27 names + table sizes | F1 |

## Colour key (used everywhere)

| Colour | Meaning |
|---|---|
| red | not rendered / problem / blocking |
| yellow | warning / non-Arabic character that falls back to another font |
| blue | note |
| green | fine |
| violet / magenta | Uthmani sign / IndoPak sign (T2) |

## What changed in 2.1

| Added or changed | Where |
|---|---|
| Characters drawn via decomposition are no longer counted as failures (one such case in the first test data) | C1, C2, C3 |
| Rating (Full … Poor) of each font on each reference script | C1 chips, C6 |
| 54-sign annotation checklist (was 29), Madinah pause classes named | F4 |
| Provenance, licence signal, dates | F2 |
| Encoding model, name hints | F3 |
| Colour tables, variable axes, cmap tables, shaping-only glyphs, claimed vs actual Unicode ranges | F6 (new) |
| Sign conventions and Persian/Urdu letter lists | T3, T1 |
| Qur'an reference texts: verse identification, deviations, script comparison | T1, T2, T4 (new) |
| Whole-Qur'an coverage per font and script | C6 (new) |
| CSV exports, `fonts.css`, `--merge-gap`, `--exclude-pua`, `--subset`, `--fail` | outputs, C5 |
| Automated tests | `tests/` |

## What changed in 2.2

| Added or changed | Where |
|---|---|
| Vertical metrics (x-height, cap height, ascender / descender / gap in three sets, line height, alef height, deepest letter) | F7 (new); the line-height column moved out of F5 |
| Advance widths and built-in kerning pairs | F8 (new) |
| Width and line height each font needs for your text, from shaped text | C7 (new) |
| Variable fonts: axes, sliders, named instances, live preview, Copy CSS | Variable fonts tab (new); F6 now only flags a font as variable |
| `fonts.css` carries `font-weight` / `font-stretch` ranges of variable fonts; `fonts.csv` has metric columns | outputs |
| HarfBuzz now reads WOFF/WOFF2 fonts (converted to plain font data in memory) | all HarfBuzz-based checks |
