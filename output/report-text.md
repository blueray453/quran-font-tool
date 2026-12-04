# Text

About your text only. No fonts needed.

302 text line(s) from input/arabic-lines.json (302 entries, group key 'dua'); 23 Arabic font(s) from fonts/. Skipped: fontawesome-webfont.woff2 (no Arabic letters).

## T1. What is wrong with my text? (every issue, with the line IDs)

**Answer:** 3 problem(s), 2 warning(s) and 3 note(s) found.

| Issue | Severity | Uses | Lines | Line IDs | Why it matters |
|---|---|---|---|---|---|
| Latin letters inside the Arabic text: T e i m s | problem | 15 | 3 | d059:1, d059:2, d059:3 | Most Quranic fonts have no Latin glyphs, so the browser silently switches to another font for these characters. |
| Symbols outside the Arabic and ASCII ranges: ⦗ U+2997 ⦘ U+2998 | problem | 2 | 1 | d020:1 | Almost no font maps these; they will not render. |
| A mark with no letter before it | problem | – | 1 | d092:2 | The mark has nothing to attach to; it will float or collide with the previous character. |
| ASCII punctuation and symbols: ( ) * , . | warning | 24 | 12 | d012:1, d059:1, d059:2, d059:3, d155:1, d179:1, d193:1, d260:2, d260:3, d263:1 … +2 | Many Arabic fonts lack ASCII punctuation. The Arabic equivalents are ، ؛ ؟ ۔ |
| Digits in mixed styles: ASCII 0-9 (3), Arabic-Indic ٠-٩ (2) | warning | 5 | 4 | d020:1, d059:1, d059:2, d059:3 | Use one digit style; fonts often draw the two styles with different glyph sets. |
| Marks not in canonical (NFC) order | note | – | 268 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1, d004:1, d005:1, d006:1, d007:1 … +258 | Most fonts handle both orders, but some position marks differently, and search or comparison treats the two orders as different text. |
| Tatweel U+0640 (stretching character) | note | 11 | 10 | d001:2, d004:1, d010:1, d011:1, d011:2, d030:1, d031:1, d045:1, d203:2, d240:1 | Common in Uthmani text; fonts treat it differently. |
| Repeated lines: d093:1 = d138:1; d115:1 = d172:2; d205:1 = d206:1 | note | – | 6 | d093:1, d138:1, d115:1, d172:2, d205:1, d206:1 | The same text appears under different IDs. |

Highlighted examples of each issue are in report.html.

Checked and found nothing: Private-use characters, Arabic presentation forms (pre-joined letters), Persian/Urdu letters, Zero-width / bidi characters kept in the text, Lines with no diacritics while most lines have them, Double spaces, Direction marks / BOM removed before analysis, Leading or trailing spaces trimmed before analysis, Empty lines skipped.

This report only lists problems. Your text is never changed.

## T2. Which script is my text: Uthmani, Imlaei or IndoPak, line by line?

**Answer:** Imlaei-style / standard Arabic (strong). Lines that differ from the rest: Uthmani-sign (10), IndoPak-style (1), mixed Uthmani/IndoPak signs (1); check them in C1.

| Line type | Lines | Line IDs | First example (Uthmani signs violet, IndoPak signs magenta) |
|---|---|---|---|
| Imlaei-like (standard Arabic with diacritics) | 290 | (the majority) | d001:1: الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ |
| Uthmani-sign | 10 | d001:2, d004:1, d010:1, d011:1, d011:2, d030:1, d031:1, d045:1, d203:2, d240:1 | d001:2: الرَّحْمَـٰنِ الرَّحِيمِ |
| IndoPak-style | 1 | d134:1 | d134:1:  حَقًّا وَّ ارْزُقْنَا اتِّبَاعَهٗ وَ اَرِنَا الْبَاطِلَ بَاطِلًا وَّ |
| mixed Uthmani/IndoPak signs | 1 | d252:1 | d252:1: لِوَجۡهِ ٱللَّهِ |

| Signature character | Script it points to | Uses | Line IDs |
|---|---|---|---|
| ◌ـ U+0640 | Uthmani sign | 11 | d001:2, d004:1, d010:1, d011:1, d011:2, d030:1, d031:1, d045:1 … +2 |
| ◌ٗ U+0657 | IndoPak sign | 2 | d134:1 |
| ◌ۡ U+06E1 | IndoPak sign | 1 | d252:1 |
| ٱ U+0671 | Uthmani sign | 1 | d252:1 |

Many verses are spelled identically in Uthmani and Imlaei, so a single short line cannot be told apart; longer passages and reference matching are more reliable.

Pass --refs DIR (a folder of Quran JSON files) to also match lines to verse keys.

## T3. Which Unicode points does my text use, and is each one what it looks like?

**Answer:** The text uses 69 distinct code points: 37 Arabic letters, 19 Arabic marks & signs, 13 non-Arabic. 18 need a look (see the last column).

| Char | Unicode point | Unicode name | Block | Kind | Counts as | Uses | Lines | First line IDs | Check |
|---|---|---|---|---|---|---|---|---|---|
| ( | U+0028 | Left Parenthesis | Basic Latin | symbol/punctuation | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| ) | U+0029 | Right Parenthesis | Basic Latin | symbol/punctuation | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| * | U+002A | Asterisk | Basic Latin | symbol/punctuation | non-Arabic | 2 | 1 | d268:1 | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| , | U+002C | Comma | Basic Latin | symbol/punctuation | non-Arabic | 4 | 1 | d179:1 | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| . | U+002E | Full Stop | Basic Latin | symbol/punctuation | non-Arabic | 12 | 7 | d012:1, d155:1, d193:1, d260:2, d260:3, d263:1 … +1 | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| 3 | U+0033 | Digit Three | Basic Latin | digit | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII, not Arabic |
| T | U+0054 | Latin Capital Letter T | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII, not Arabic |
| e | U+0065 | Latin Small Letter E | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII, not Arabic |
| i | U+0069 | Latin Small Letter I | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII, not Arabic |
| m | U+006D | Latin Small Letter M | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII, not Arabic |
| s | U+0073 | Latin Small Letter S | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | ASCII, not Arabic |
| ، | U+060C | Arabic Comma | Arabic | symbol/punctuation | Arabic mark/sign | 249 | 52 | d013:1, d014:1, d018:1, d019:1, d020:1, d056:1 … +46 | ✓ standard Arabic code point |
| ؟ | U+061F | Arabic Question Mark | Arabic | symbol/punctuation | Arabic mark/sign | 2 | 1 | d159:1 | ✓ standard Arabic code point |
| ء | U+0621 | Arabic Letter Hamza | Arabic | letter | Arabic letter | 155 | 73 | d002:1, d002:2, d004:1, d007:1, d010:1, d011:3 … +67 | ✓ standard Arabic code point |
| آ | U+0622 | Arabic Letter Alef With Madda Above | Arabic | letter | Arabic letter | 62 | 45 | d009:1, d013:1, d024:1, d028:1, d030:3, d030:4 … +39 | ✓ standard Arabic code point |
| أ | U+0623 | Arabic Letter Alef With Hamza Above | Arabic | letter | Arabic letter | 739 | 214 | d003:1, d004:1, d006:1, d009:1, d010:1, d011:3 … +208 | ✓ standard Arabic code point |
| ؤ | U+0624 | Arabic Letter Waw With Hamza Above | Arabic | letter | Arabic letter | 22 | 20 | d002:1, d011:2, d020:1, d026:1, d040:1, d058:1 … +14 | ✓ standard Arabic code point |
| إ | U+0625 | Arabic Letter Alef With Hamza Below | Arabic | letter | Arabic letter | 380 | 169 | d002:1, d007:1, d010:1, d011:1, d011:2, d012:1 … +163 | ✓ standard Arabic code point |
| ئ | U+0626 | Arabic Letter Yeh With Hamza Above | Arabic | letter | Arabic letter | 40 | 31 | d010:1, d011:3, d012:1, d013:1, d015:1, d030:3 … +25 | ✓ standard Arabic code point |
| ا | U+0627 | Arabic Letter Alef | Arabic | letter | Arabic letter | 3,140 | 300 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +294 | ✓ standard Arabic code point |
| ب | U+0628 | Arabic Letter Beh | Arabic | letter | Arabic letter | 879 | 264 | d001:1, d002:1, d002:2, d003:1, d004:1, d006:1 … +258 | ✓ standard Arabic code point |
| ة | U+0629 | Arabic Letter Teh Marbuta | Arabic | letter | Arabic letter | 143 | 90 | d007:1, d009:1, d010:1, d011:1, d015:1, d020:1 … +84 | ✓ standard Arabic code point |
| ت | U+062A | Arabic Letter Teh | Arabic | letter | Arabic letter | 714 | 216 | d002:1, d002:2, d003:1, d004:1, d005:1, d006:1 … +210 | ✓ standard Arabic code point |
| ث | U+062B | Arabic Letter Theh | Arabic | letter | Arabic letter | 59 | 45 | d003:1, d010:1, d013:1, d017:1, d020:1, d025:1 … +39 | ✓ standard Arabic code point |
| ج | U+062C | Arabic Letter Jeem | Arabic | letter | Arabic letter | 212 | 112 | d002:2, d003:1, d004:1, d006:1, d010:1, d011:2 … +106 | ✓ standard Arabic code point |
| ح | U+062D | Arabic Letter Hah | Arabic | letter | Arabic letter | 455 | 190 | d001:1, d001:2, d002:2, d003:1, d004:1, d005:1 … +184 | ✓ standard Arabic code point |
| خ | U+062E | Arabic Letter Khah | Arabic | letter | Arabic letter | 169 | 102 | d002:1, d002:2, d003:1, d005:1, d009:1, d010:1 … +96 | ✓ standard Arabic code point |
| د | U+062F | Arabic Letter Dal | Arabic | letter | Arabic letter | 525 | 186 | d001:1, d001:3, d002:1, d003:1, d004:1, d005:1 … +180 | ✓ standard Arabic code point |
| ذ | U+0630 | Arabic Letter Thal | Arabic | letter | Arabic letter | 265 | 151 | d002:1, d003:1, d004:1, d005:1, d006:1, d008:1 … +145 | ✓ standard Arabic code point |
| ر | U+0631 | Arabic Letter Reh | Arabic | letter | Arabic letter | 996 | 262 | d001:1, d001:2, d002:1, d002:2, d003:1, d004:1 … +256 | ✓ standard Arabic code point |
| ز | U+0632 | Arabic Letter Zain | Arabic | letter | Arabic letter | 113 | 76 | d002:1, d002:2, d006:1, d010:1, d011:2, d011:3 … +70 | ✓ standard Arabic code point |
| س | U+0633 | Arabic Letter Seen | Arabic | letter | Arabic letter | 463 | 202 | d002:2, d003:1, d004:1, d008:1, d009:1, d010:1 … +196 | ✓ standard Arabic code point |
| ش | U+0634 | Arabic Letter Sheen | Arabic | letter | Arabic letter | 243 | 117 | d002:1, d002:2, d005:1, d007:1, d010:1, d011:1 … +111 | ✓ standard Arabic code point |
| ص | U+0635 | Arabic Letter Sad | Arabic | letter | Arabic letter | 120 | 86 | d008:1, d011:3, d013:1, d018:1, d020:1, d025:1 … +80 | ✓ standard Arabic code point |
| ض | U+0636 | Arabic Letter Dad | Arabic | letter | Arabic letter | 125 | 85 | d003:1, d009:1, d010:1, d011:3, d012:1, d013:1 … +79 | ✓ standard Arabic code point |
| ط | U+0637 | Arabic Letter Tah | Arabic | letter | Arabic letter | 94 | 63 | d008:1, d010:1, d013:1, d016:1, d017:1, d020:1 … +57 | ✓ standard Arabic code point |
| ظ | U+0638 | Arabic Letter Zah | Arabic | letter | Arabic letter | 66 | 47 | d003:1, d013:1, d014:1, d016:1, d020:1, d030:2 … +41 | ✓ standard Arabic code point |
| ع | U+0639 | Arabic Letter Ain | Arabic | letter | Arabic letter | 773 | 233 | d001:1, d002:1, d003:1, d006:1, d008:1, d010:1 … +227 | ✓ standard Arabic code point |
| غ | U+063A | Arabic Letter Ghain | Arabic | letter | Arabic letter | 133 | 99 | d002:2, d011:1, d013:1, d016:1, d018:1, d020:1 … +93 | ✓ standard Arabic code point |
| ◌ـ | U+0640 | Arabic Tatweel | Arabic | mark | Arabic mark/sign | 11 | 10 | d001:2, d004:1, d010:1, d011:1, d011:2, d030:1 … +4 | tatweel: a stretching character, not a letter |
| ف | U+0641 | Arabic Letter Feh | Arabic | letter | Arabic letter | 493 | 180 | d002:2, d003:1, d005:1, d008:1, d009:1, d010:1 … +174 | ✓ standard Arabic code point |
| ق | U+0642 | Arabic Letter Qaf | Arabic | letter | Arabic letter | 347 | 158 | d002:1, d002:2, d003:1, d004:1, d007:1, d010:1 … +152 | ✓ standard Arabic code point |
| ك | U+0643 | Arabic Letter Kaf | Arabic | letter | Arabic letter | 874 | 234 | d001:3, d002:1, d003:1, d004:1, d005:1, d006:1 … +228 | ✓ standard Arabic code point |
| ل | U+0644 | Arabic Letter Lam | Arabic | letter | Arabic letter | 3,278 | 297 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +291 | ✓ standard Arabic code point |
| م | U+0645 | Arabic Letter Meem | Arabic | letter | Arabic letter | 1,639 | 291 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +285 | ✓ standard Arabic code point |
| ن | U+0646 | Arabic Letter Noon | Arabic | letter | Arabic letter | 1,662 | 268 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +262 | ✓ standard Arabic code point |
| ه | U+0647 | Arabic Letter Heh | Arabic | letter | Arabic letter | 989 | 255 | d001:1, d002:1, d002:2, d003:1, d004:1, d005:1 … +249 | ✓ standard Arabic code point |
| و | U+0648 | Arabic Letter Waw | Arabic | letter | Arabic letter | 1,561 | 273 | d001:3, d002:1, d002:2, d003:1, d004:1, d005:1 … +267 | ✓ standard Arabic code point |
| ى | U+0649 | Arabic Letter Alef Maksura | Arabic | letter | Arabic letter | 176 | 100 | d002:1, d006:1, d008:1, d010:1, d011:3, d013:1 … +94 | ✓ standard Arabic code point |
| ي | U+064A | Arabic Letter Yeh | Arabic | letter | Arabic letter | 1,433 | 276 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +270 | ✓ standard Arabic code point |
| ◌ً | U+064B | Arabic Fathatan | Arabic | mark | Arabic mark/sign | 169 | 83 | d005:1, d006:1, d010:1, d012:1, d013:1, d015:1 … +77 | ✓ standard Arabic code point |
| ◌ٌ | U+064C | Arabic Dammatan | Arabic | mark | Arabic mark/sign | 97 | 49 | d002:1, d005:1, d008:1, d010:1, d013:1, d018:1 … +43 | ✓ standard Arabic code point |
| ◌ٍ | U+064D | Arabic Kasratan | Arabic | mark | Arabic mark/sign | 121 | 63 | d002:1, d002:2, d010:1, d014:1, d018:1, d030:2 … +57 | ✓ standard Arabic code point |
| ◌َ | U+064E | Arabic Fatha | Arabic | mark | Arabic mark/sign | 9,189 | 302 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +296 | ✓ standard Arabic code point |
| ◌ُ | U+064F | Arabic Damma | Arabic | mark | Arabic mark/sign | 2,055 | 286 | d001:1, d002:1, d002:2, d003:1, d004:1, d005:1 … +280 | ✓ standard Arabic code point |
| ◌ِ | U+0650 | Arabic Kasra | Arabic | mark | Arabic mark/sign | 3,685 | 300 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +294 | ✓ standard Arabic code point |
| ◌ّ | U+0651 | Arabic Shadda | Arabic | mark | Arabic mark/sign | 1,805 | 295 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +289 | ✓ standard Arabic code point |
| ◌ْ | U+0652 | Arabic Sukun | Arabic | mark | Arabic mark/sign | 3,084 | 297 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +291 | standard sukun; IndoPak fonts may expect U+06E1 |
| ◌ٗ | U+0657 | Arabic Inverted Damma | Arabic | mark | Arabic mark/sign | 2 | 1 | d134:1 | inverted damma: IndoPak/Urdu sign, absent from many Uthmani fonts |
| ٦ | U+0666 | Arabic-Indic Digit Six | Arabic | digit | Arabic mark/sign | 1 | 1 | d020:1 | ✓ standard Arabic code point |
| ٧ | U+0667 | Arabic-Indic Digit Seven | Arabic | digit | Arabic mark/sign | 1 | 1 | d020:1 | ✓ standard Arabic code point |
| ◌ٰ | U+0670 | Arabic Letter Superscript Alef | Arabic | mark | Arabic mark/sign | 30 | 22 | d001:2, d002:1, d004:1, d006:1, d008:1, d010:1 … +16 | ✓ standard Arabic code point |
| ٱ | U+0671 | Arabic Letter Alef Wasla | Arabic | letter | Arabic letter | 1 | 1 | d252:1 | alef wasla; plain alef is U+0627 |
| ◌ۖ | U+06D6 | Arabic Small High Ligature Sad With Lam With Alef Maksura | Arabic | mark | Arabic mark/sign | 22 | 17 | d002:1, d002:2, d003:1, d004:1, d005:1, d011:1 … +11 | ✓ standard Arabic code point |
| ◌ۗ | U+06D7 | Arabic Small High Ligature Qaf With Lam With Alef Maksura | Arabic | mark | Arabic mark/sign | 3 | 3 | d008:1, d030:4, d038:1 | ✓ standard Arabic code point |
| ◌ۚ | U+06DA | Arabic Small High Jeem | Arabic | mark | Arabic mark/sign | 12 | 9 | d007:1, d009:1, d010:1, d011:2, d011:3, d026:1 … +3 | ✓ standard Arabic code point |
| ◌ۡ | U+06E1 | Arabic Small High Dotless Head Of Khah | Arabic | mark | Arabic mark/sign | 1 | 1 | d252:1 | IndoPak sukun; standard Arabic text uses U+0652 |
| ⦗ | U+2997 | Left Black Tortoise Shell Bracket | Misc. Mathematical Symbols-B | symbol/punctuation | non-Arabic | 1 | 1 | d020:1 | outside the Arabic and ASCII blocks |
| ⦘ | U+2998 | Right Black Tortoise Shell Bracket | Misc. Mathematical Symbols-B | symbol/punctuation | non-Arabic | 1 | 1 | d020:1 | outside the Arabic and ASCII blocks |

Each character is identified by its exact code point, official name and block. The check column flags private-use codes, characters outside the Arabic block, and look-alike or encoding variants (plain alef U+0627 vs alef wasla U+0671, standard sukun U+0652 vs IndoPak sukun U+06E1, Persian vs Arabic yeh and kaf). Combining marks are drawn on a dotted circle. Whether each font supports these points is in C2.
