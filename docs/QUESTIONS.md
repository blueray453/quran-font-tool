# The questions `qtool` answers

Each entry says what the question is for, how the answer is computed, how to read it, and its limits. Numbers are stable: `--only 1,4,23` always means these questions. Questions marked *needs text* are skipped when no Arabic text is given.

The report is split into two tabs, and the data files follow the same split: **Font analysis** (report-font.json / report-font.md) and **Text analysis** (report-text.json / report-text.md).

| I want to know… | Question | Tab |
|---|---|---|
| Can the font show my text? | 1, 2, 4, 5 | Font |
| Will it render correctly? | 7, 8 | Font |
| What does it look like? | 11, 12 | Font |
| Can I use/ship the font? | 16, 17, 18, 25, 27 | Font |
| What is in my text? | 10, 23, 24, 26 | Text |

Whitespace and invisible format characters (spaces, zero-width and direction marks) are never counted as required glyphs.

## Coverage (Font tab)

**Q1. Does each font cover my text, and which characters or lines break?** *(needs text)*
Compares every character of your text with the font's character map. Shows per font: share of character uses covered, lines fully covered, and the most-used missing characters. Rating: *Full* (every code point present — nothing missing), *Near-full* (at least 99% of lines OK), *Partial* (at least 50%), *Poor*. Coverage requires the font to map the **actual code point** in its own character map; nothing else counts — no decomposition, no look-alike substitution. The per-character code points and which fonts lack them are tabulated in Q26. Limit: a character in the map can still be drawn badly (see Q8, Q11).

**Q2. Which fonts are best for my text, in order?** *(needs text)*
Ranks fonts by: lines fully covered, fewest missing character uses, fewest glyph problems (Q8), fit with the script detected in Q23, then fewest private-use glyphs. Many fonts often tie on coverage; the answer says so. Use Q11 to choose by look.

**Q4. Which fonts should I combine to cover all of my text?** *(needs text)*
Takes the top-ranked font (or `--primary`) and adds fallback fonts, one at a time, choosing the font that supplies the most still-missing character uses. Lists what each font supplies and which characters **no** font has. Limit: it picks by coverage only; it does not judge whether two fonts look good together.

**Q5. Does each font have the Qur'anic marks?**
A fixed checklist of 29 marks (waqf signs U+06D6–06DC, ۞, ۩, ﷺ, ﷽, alef wasla, superscript alef, small waw/yeh, both sukun forms, small meems, IndoPak marks …). Shows what each font lacks, and which missing marks your text actually uses.

## Rendering quality (Font tab)

**Q7. Will Arabic shaping and mark positioning work?**
Reads the font's OpenType tables: an `arab` script entry, joining features (`init`, `medi`, `fina`, `calt`, `rclt`, `rlig`), mark positioning (`mark`, `abvm`, `blwm`) and mark-to-mark (`mkmk`). Verdict: *good*, *no mark-to-mark (stacked marks may collide)*, or *limited*. Limit: features present do not guarantee good output.

**Q8. Do the glyphs work?** *(needs text)*
For the characters in your text: glyphs that are mapped but empty, letters with zero width. For every font: whether space (U+0020) and no-break space (U+00A0) exist. A missing no-break space matters when verse numbers are separated with it.

## Appearance (Font tab)

**Q11. How does my text actually look in each font?** *(needs text; HTML only)*
Renders **every line of your input** in **every font** (`--sample-lines N` to cap the lines, `--embed top` to embed only the 6 best fonts, `--embed none` for no specimens). A size slider is included. Limit: the browser may silently substitute a fallback font for a missing glyph; missing characters are listed under each font — trust those.

**Q12. How do the pause (waqf) signs look in each font?** *(HTML only)*
Draws the seven signs U+06D6–06DC on the same word; a red cell means the font has no glyph for that sign.

## Using and shipping fonts (Font tab)

**Q16. Who made each font, and what do its licence and embedding flags allow?**
Family, version, glyph count and the licence text stored inside the font, plus the OS/2 embedding flags (restricted, preview & print, editable, no subsetting). These flags are hints, not legal advice. Read the real licence.

**Q17. Which Quranic scripts is each font compatible with (Uthmani, Imlaei, IndoPak)?**
Scores each font by the share of that script's typical characters (its signature code points) it maps, with a verdict per script: 95–100% *compatible*, 80–94% *mostly compatible*, 50–79% *partial*, below 50% *not compatible*. It measures characters, not visual style — judge that in Q11. A large private-use count means the font may need text in its own encoding (Q10).

**Q18. Are any of my font files duplicates?**
Finds identical files (same checksum) and the same font stored twice (same name, version, glyph count and character count).

**Q25. What is the `unicode-range` value to put for each font?**
The ready-to-paste value for every font, two versions each: *your text only* (the short value limiting the font to the characters your text uses, plus space and no-break space) and *whole font* (everything the font maps). Also printed as a copy-paste code block in the report.

**Q27. Is each font file really the font its name suggests? (metadata and table sizes)**
Per font: the file name next to the internal name table (family = name ID 1, full name = ID 4, PostScript name = ID 6, version = ID 5), a *same / DIFFERENT* verdict, the file size, the number of tables and the largest tables with their sizes. The file name proves nothing — vendors rename files, strip spaces or append version numbers — so the name table is the identity and the table directory (which tables, how big) is the fingerprint: two files with the same internal name but different sizes/tables are **not** the same font. Exact duplicate files are reported in Q18.

## Understanding the text (Text tab)

**Q10. Does my text use private-use codes or a different encoding?** *(needs text)*
Some IndoPak fonts draw words or signs from private-use code points (U+E000–F8FF) that only those fonts know. Also detects fonts that use a *different code* for the same sign: for example your text has the IndoPak sukun U+06E1 but the font only has the standard sukun U+0652, or your text has alef wasla ٱ but the font only has plain alef.

**Q23. Which script is my text: Uthmani, Imlaei or IndoPak?** *(needs text)*
Looks for characters typical of each script line by line (alef wasla ٱ, tatweel, small waw/yeh for Uthmani; U+06E1, private-use glyphs, Persian letters, special IndoPak marks for IndoPak). If no line has such signs it says "Imlaei-style / standard Arabic". Confidence is *weak* when only a few lines decide it. With `--refs DIR` (a folder of Quran JSON files such as `uthmani.json`; `*wbw*` files are ignored) it also counts lines that match a reference verse exactly. Limit: many verses are spelled identically in Uthmani and Imlaei, so one short line cannot be told apart.

**Q24. Are there unusual characters or encoding problems?** *(needs text)*
Counts: lines that change under Unicode NFC (marks in a different order), tatweel, zero-width/direction characters, private-use characters, Arabic presentation forms, Persian/Urdu letters, mixed digit styles, Latin letters, marks with no letter before them (separate waqf signs are not counted) and double spaces. It reports "needs attention" for private-use characters, presentation forms, orphan marks or invisible characters.

**Q26. Which Unicode points does my text use, and does each font support them?** *(needs text)*
Identifies and verifies the exact Unicode point behind **every character** of the text: the character, its `U+` code point, its official Unicode name and kind (letter, mark, digit, private-use …), how often it is used, how many fonts map it, and exactly **which fonts are missing it**. This detects missing or unsupported code points per font, and exposes look-alike / encoding confusions (plain alef U+0627 vs alef wasla U+0671, standard sukun U+0652 vs IndoPak sukun U+06E1, presentation forms, private-use codes). Marks are shown on a dotted circle. Support is judged strictly from each font's character map — never via decomposition.
