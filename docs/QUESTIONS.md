# Questions: what each one asks and how it is answered

The report has three tabs. A check appears in exactly one of them; where two tabs need the same fact, one refers to the other instead of repeating it.

## Fonts tab (needs no text)

| Id | Question | How it is answered |
|---|---|---|
| **F1** | Is each font file really the font its name suggests, and is any font stored twice? | Files in the font folder that were **skipped** (no Arabic letters, e.g. an icon font) are listed under the table. Reads the `name` table (family ID 1, full name ID 4, PostScript ID 6, version ID 5), compares it with the file name (**same / DIFFERENT**), lists file size, glyph and mapped-character counts, table count, the six largest tables with sizes, a SHA-256 prefix, and **Same font as** (identical checksum, or same name + version + glyph count + character count). The table directory is the fingerprint: same internal name with different sizes or tables is not the same font. |
| **F2** | Who made each font, and what do its licence and embedding flags allow? | `OS/2 fsType` decoded (restricted, preview & print, editable, no subsetting) plus the licence text and URL stored in the font. A hint, not legal advice. |
| **F3** | Which Quranic scripts is each font compatible with? | Share of each script's *signature characters* (Uthmani, Imlaei, IndoPak) the font maps; 95–100% compatible, 80–94% mostly, 50–79% partial, below 50% not. Also lists the exact signature code points a font lacks and its private-use glyph count. **Character support, not visual style.** |
| **F4** | Does each font have the Qur'anic marks? | 29 marks (waqf signs, saktah, ۞ ۩ ﷺ ﷽, small letters, IndoPak/standard sukun, inverted damma …) checked in the character map and shown as a **font × mark grid** (green ✓ = present, red × = missing). |
| **F5** | Will shaping and mark positioning work, and how tall is a line? | Also checks that the font has a space and a no-break space glyph (font-only facts). Looks for the `arab` script table and the features `init medi fina calt rclt rlig` (joining), `mark abvm blwm` (positioning) and `mkmk` (stacked marks); natural line height from `hhea`. |

## Text tab (needs no fonts)

| Id | Question | How it is answered |
|---|---|---|
| **T1** | What is wrong with my text? | A table of issues with severity (**problem / warning / note**), uses, number of lines and the **line IDs**: Latin letters, ASCII punctuation, mixed digit styles, symbols outside Arabic/ASCII, private-use codes, presentation forms, Persian/Urdu look-alikes, a mark with no letter before it, zero-width characters, marks not in NFC order, tatweel, repeated lines, lines without diacritics, double spaces, and what was cleaned before analysis (direction marks, BOM, trimming, empty lines). Checks that found nothing are named. Below the table, **The problems in context** shows up to three real lines per issue with the offending characters highlighted (red = problem, yellow = warning, blue = note). The text is never changed. |
| **T2** | Which script is my text, line by line? | Per-line classification (Imlaei-like, Uthmani-sign, IndoPak-style, mixed, no diacritics) from signature characters; minority lines are listed by ID with an example line in which Uthmani signs are violet and IndoPak signs magenta; optional `--refs` matches lines to verse files. |
| **T3** | Which Unicode points does my text use, and is each one what it looks like? | Every distinct code point with official name, block, kind, what it counts as in the score, uses, line count, first line IDs and a **Check**: private-use, outside the Arabic block, look-alike or encoding variants (alef U+0627 vs wasla U+0671, sukun U+0652 vs IndoPak U+06E1, Persian vs Arabic yeh/kaf). |

## Fonts × Text tab

| Id | Question | How it is answered |
|---|---|---|
| **C1** | Which fonts fit my text best? | **All** fonts, best first. Score 0–100 (weights in README). Each card: sample lines in that font (hardest = most marks, longest, with waqf signs, with non-Arabic characters, plus lines this font cannot render, failing characters in red), sub-score chips, and six answers: lines rendered, characters not rendered and why, script fit, shaping, glyph/spacing problems, encoding. Duplicate files are flagged. A leaderboard at the top links to every card, and each card has a strip of one tick per line (red = this font cannot render that line). |
| **C2** | Which characters are not rendered, by which fonts, and why? | Per character: severity (**blocking** = Arabic letter/mark/sign, **fallback** = Latin, digit, punctuation, symbol), uses, line IDs, how many and which fonts fail, and a plain-language reason (no glyph / empty glyph / different encoding / private-use code) with what to do. A **character × font grid** (columns = the font ranks of C1) shows at a glance which font fails on which character. |
| **C3** | Which lines fail, and how many fonts fail on each? | Only lines that fail somewhere: line ID, group, text, characters at fault, fonts that fail / render it. |
| **C4** | Which fonts should I combine? | Greedy cover: the top-ranked font as primary, then the font that supplies most of what is still missing. Coverage only; it does not judge looks. |
| **C5** | What is the `unicode-range` for each font? | Ready-to-paste values: limited to your text (plus space and no-break space) and for the whole font. |

## "Not rendered": how it is decided

1. The character must be in the font's own character map (no decomposition, no look-alike substitution).
2. If the mapped glyph draws nothing, it is shaped with HarfBuzz (if `uharfbuzz` is installed). If shaping draws it, it is fine (the font builds it in OpenType, as DigitalKhatt does). If not, it counts as "empty glyph". Without HarfBuzz, empty glyphs of joining letters are "unverified" and not counted; other empty glyphs are counted.
3. Spaces and invisible format characters are not counted as text; space and no-break space are checked under glyph health.

## Old question numbers (1.x) → 2.0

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
