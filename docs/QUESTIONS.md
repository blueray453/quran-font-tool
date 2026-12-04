# The questions `qtool` answers

Each entry says what the question is for, how the answer is computed, how to read it, and its limits. Numbers are stable: `--only 1,4,23` always means these questions. Questions marked *needs text* are skipped when no Arabic text is given.

| I want to know… | Question |
|---|---|
| Can the font show my text? | 1, 2, 3, 4, 5 |
| Will it render correctly? | 7, 8, 10 |
| What does it look like? | 11, 12 |
| Can I use/ship the font? | 16, 17, 18, 20, 21 |
| What is in my text? | 22, 23, 24 |

Whitespace and invisible format characters (spaces, zero-width and direction marks) are never counted as required glyphs.

## Coverage

**Q1. Does each font cover my text, and which characters or lines break?** *(needs text)*
Compares every character of your text with the font's character map. Shows per font: share of character uses covered, lines fully covered, and the most-used missing characters. Rating: *Full* (nothing missing), *Full (via decomposition)* (missing characters can be built from parts, see Q3), *Near-full* (at least 99% of lines OK), *Partial* (at least 50%), *Poor*. Limit: a character in the map can still be drawn badly (see Q8, Q11).

**Q2. Which fonts are best for my text, in order?** *(needs text)*
Ranks fonts by: lines fully covered, fewest missing character uses, fewest glyph problems (Q8), fit with the script detected in Q23, then fewest private-use glyphs. Many fonts often tie on coverage; the answer says so. Use Q11 to choose by look.

**Q3. Which missing characters can a font still build from parts?** *(needs text)*
For a missing character, checks whether its Unicode decomposition is available (for example آ = ا + ٓ). It then renders only if the font positions the combining mark correctly, so check Q11.

**Q4. Which fonts should I combine to cover all of my text?** *(needs text)*
Takes the top-ranked font (or `--primary`) and adds fallback fonts, one at a time, choosing the font that supplies the most still-missing character uses. Lists what each font supplies and which characters **no** font has. Limit: it picks by coverage only; it does not judge whether two fonts look good together.

**Q5. Does each font have the Qur'anic marks?**
A fixed checklist of 29 marks (waqf signs U+06D6–06DC, ۞, ۩, ﷺ, ﷽, alef wasla, superscript alef, small waw/yeh, both sukun forms, small meems, IndoPak marks …). Shows what each font lacks, and which missing marks your text actually uses.

## Rendering quality

**Q7. Will Arabic shaping and mark positioning work?**
Reads the font's OpenType tables: an `arab` script entry, joining features (`init`, `medi`, `fina`, `calt`, `rclt`, `rlig`), mark positioning (`mark`, `abvm`, `blwm`) and mark-to-mark (`mkmk`). Verdict: *good*, *no mark-to-mark (stacked marks may collide)*, or *limited*. Limit: features present do not guarantee good output.

**Q8. Do the glyphs work?** *(needs text)*
For the characters in your text: glyphs that are mapped but empty, letters with zero width. For every font: whether space (U+0020) and no-break space (U+00A0) exist. A missing no-break space matters when verse numbers are separated with it.

**Q10. Does my text use private-use codes or a different encoding?** *(needs text)*
Some IndoPak fonts draw words or signs from private-use code points (U+E000–F8FF) that only those fonts know. Also detects fonts that use a *different code* for the same sign: for example your text has the IndoPak sukun U+06E1 but the font only has the standard sukun U+0652, or your text has alef wasla ٱ but the font only has plain alef.

## Appearance

**Q11. How does my text actually look in each font?** *(needs text; HTML only)*
Renders sample lines (the first line, the longest, the one with most diacritics, then more up to `--sample-lines`) in the best-ranked fonts (`--embed all` for every font). A size slider is included. Limit: the browser may silently substitute a fallback font for a missing glyph; missing characters are listed under each font, trust those.

**Q12. How do the pause (waqf) signs look in each font?** *(HTML only)*
Draws the seven signs U+06D6–06DC on the same word; a red cell means the font has no glyph for that sign.

## Using and shipping fonts

**Q16. Who made each font, and what do its licence and embedding flags allow?**
Family, version, glyph count and the licence text stored inside the font, plus the OS/2 embedding flags (restricted, preview & print, editable, no subsetting). These flags are hints, not legal advice. Read the real licence.

**Q17. Which fonts have the characters typical of Uthmani, Imlaei and IndoPak text?**
Scores each font by the share of that script's typical characters it maps. It says nothing about visual style. Many fonts tie at 100%. A large private-use count means the font may need text in its own encoding.

**Q18. Are any of my font files duplicates?**
Finds identical files (same checksum) and the same font stored twice (same name, version, glyph count and character count).

**Q20. What CSS do I put on my page?** *(needs text)*
Writes `output/fonts.css`: an `@font-face` for the primary font and one per fallback limited with `unicode-range` to the characters it supplies, plus a `.quran` class. File names with spaces are URL-encoded; change the prefix with `--css-path`.

**Q21. Can I make the font files smaller?** *(needs text; runs only with `--subset`)*
Creates `.woff2` files that keep only the characters of your text, space, no-break space, the parts of decomposable characters and anything in `--keep`, with all OpenType features. Skips fonts whose flags forbid subsetting. Some licences require renaming a modified font.

## Understanding the text

**Q22. Which characters does my text use, and how often?** *(needs text)*
Every character with code point, Unicode name, kind (letter, mark, digit, private-use …) and count.

**Q23. Which script is my text: Uthmani, Imlaei or IndoPak?** *(needs text)*
Looks for characters typical of each script line by line (alef wasla ٱ, tatweel, small waw/yeh for Uthmani; U+06E1, private-use glyphs, Persian letters, special IndoPak marks for IndoPak). If no line has such signs it says "Imlaei-style / standard Arabic". Confidence is *weak* when only a few lines decide it. With `--refs DIR` (a folder of Quran JSON files such as `uthmani.json`; `*wbw*` files are ignored) it also counts lines that match a reference verse exactly. Limit: many verses are spelled identically in Uthmani and Imlaei, so one short line cannot be told apart.

**Q24. Are there unusual characters or encoding problems?** *(needs text)*
Counts: lines that change under Unicode NFC (marks in a different order), tatweel, zero-width/direction characters, private-use characters, Arabic presentation forms, Persian/Urdu letters, mixed digit styles, Latin letters, marks with no letter before them (separate waqf signs are not counted) and double spaces. It reports "needs attention" for private-use characters, presentation forms, orphan marks or invisible characters.
