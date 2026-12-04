# Text

About your text only. No fonts needed.

302 text line(s) from input/arabic-lines.json (302 entries, group key 'dua'); 110 Arabic font(s) from fonts/. Skipped: fontawesome-webfont.woff2 (no Arabic letters). Reference Qur'an texts: imlaei-script-ayah-by-ayah (Imlaei) (6,236 verses).

## T1. What is wrong with my text? (every issue, with the line IDs)

**Answer:** 3 problem(s), 2 warning(s) and 4 note(s) found.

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
| Qur'an lines that differ from the reference verse in marks or spelling | note | – | 12 | d002:1, d002:2, d006:1, d023:1, d027:1, d030:2, d030:3, d030:4, d038:1, d039:1 … +2 | Same consonants as a reference verse but not identical to it. Expected if your text uses another script than the reference; details in T2. |

Highlighted examples of each issue are in report.html.

Checked and found nothing: Private-use characters, Arabic presentation forms (pre-joined letters), Persian/Urdu letters, Zero-width / bidi characters kept in the text, Lines that look like a Qur'an verse but with different letters (possible typo), Lines with no diacritics while most lines have them, Double spaces, Direction marks / BOM removed before analysis, Leading or trailing spaces trimmed before analysis, Empty lines skipped.

This report only lists problems. Your text is never changed.

## T2. Which script is my text: Uthmani, Imlaei or IndoPak, line by line?

**Answer:** Imlaei-style / standard Arabic (strong). Lines that differ from the rest: Uthmani-sign (10), IndoPak-style (1), mixed Uthmani/IndoPak signs (1); check them in C1. 79 of 302 lines are Qur'anic verses or parts of them (14 exact, 12 same consonants (marks or spelling differ), 40 your line is part of a verse, 13 your line quotes verse(s)); exact matches by reference script: Imlaei 14.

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

Lines identified as Qur'anic, matched against imlaei-script-ayah-by-ayah (Imlaei). In the last column your words are highlighted: red = different letters, blue = only marks or spelling differ.

| Line ID | Verse key(s) | How it matches | Reference | Difference |
|---|---|---|---|---|
| d001:1 | 1:2 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d001:2 | 1:3 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d001:3 | 1:4 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d002:1 | 3:26 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | مَنْ → مَن; وَتَنْزِعُ → وَتَنزِعُ; مِمَّنْ → مِمَّن |
| d002:2 | 3:27 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | مَنْ → مَن |
| d003:1 | 6:1 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d004:1 | 7:43 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d005:1 | 17:111 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d006:1 | 18:1 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | أَنْزَلَ → أَنزَلَ; يَجْعَلْ → يَجْعَل; لَهُ → لَّهُ |
| d007:1 | 18:39 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d008:1 | 27:59 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d009:1 | 34:1 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d010:1 | 1:1, 35:1 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d011:1 | 59:22 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d011:2 | 59:23 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d011:3 | 59:24 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d021:1 | 2:32 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d022:1 | 2:127 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d023:1 | 2:128 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | وَمِنْ → وَمِن; مُسْلِمَةً → مُّسْلِمَةً; لَكَ → لَّكَ |
| d024:1 | 2:201 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d025:1 | 2:250 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d026:1 | 2:286 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d027:1 | 3:8 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | مِنْ → مِن; لَدُنْكَ → لَّدُنكَ; أَنْتَ → أَنتَ |
| d028:1 | 3:16 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d029:1 | 3:147 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d030:1 | 3:191 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d030:2 | 3:192 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | مَنْ → مَن; أَنْصَارٍ → أَنصَارٍ |
| d030:3 | 3:193 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | رَبَّنَا → رَّبَّنَا |
| d030:4 | 3:194 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | وَعَدْتَنَا → وَعَدتَّنَا |
| d031:1 | 4:75 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d032:1 | 5:83 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d033:1 | 7:23 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d034:1 | 7:47 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d035:1 | 7:89 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d036:1 | 7:126 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d037:1 | 10:85 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d037:2 | 10:86 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d038:1 | 14:38 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | مِنْ → مِن |
| d039:1 | 14:40 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | وَمِنْ → وَمِن |
| d040:1 | 14:41 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d041:1 | 17:24 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d042:1 | 18:10 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d043:1 | 20:114 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d044:1 | 21:83 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d045:1 | 21:87 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d046:1 | 23:109 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d047:1 | 23:118 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d048:1 | 25:65 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d048:2 | 25:66 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d049:1 | 25:74 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d050:1 | 28:24 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d051:1 | 35:34 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d052:1 | 46:15 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d053:1 | 59:10 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d054:1 | 60:4 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d054:2 | 60:5 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | لِلَّذِينَ → لِّلَّذِينَ; أَنْتَ → أَنتَ |
| d055:1 | 66:8 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d084:1 | 112:3, 112:4 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d098:3 | 1:2, 37:180, 37:181, 37:182 … | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d108:1 | 113:2 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d115:1 | 55:27, 55:78 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d143:1 | 112:3, 112:4 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d145:1 | 112:3, 112:4 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d172:2 | 55:27, 55:78 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d174:1 | 21:87 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d179:1 | 113:2 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d180:1 | 113:2 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d182:1 | 113:2 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d207:1 | 1:2, 37:182 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d208:1 | 1:2, 37:182 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d228:1 | 38:66 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d231:2 | 7:151, 38:35, 71:28 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d240:1 | 43:13 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d240:2 | 43:14 | same consonants (marks or spelling differ) | imlaei-script-ayah-by-ayah (Imlaei) | لَمُنْقَلِبُونَ → لَمُنقَلِبُونَ |
| d247:1 | 37:180 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d247:2 | 37:181 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d247:3 | 37:182 | exact | imlaei-script-ayah-by-ayah (Imlaei) | identical |
| d267:1 | 2:250 | your line is part of a verse | imlaei-script-ayah-by-ayah (Imlaei) | — |
| d268:1 | 1:2, 1:4, 37:182 | your line quotes verse(s) | imlaei-script-ayah-by-ayah (Imlaei) | — |

## T3. Which Unicode points does my text use, and is each one what it looks like?

**Answer:** The text uses 69 distinct code points: 37 Arabic letters, 19 Arabic marks & signs, 13 non-Arabic. 13 need a look (see the last column).

| Char | Unicode point | Unicode name | Block | Kind | Counts as | Uses | Lines | First line IDs | What it is used for | Check |
|---|---|---|---|---|---|---|---|---|---|---|
| ( | U+0028 | Left Parenthesis | Basic Latin | symbol/punctuation | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| ) | U+0029 | Right Parenthesis | Basic Latin | symbol/punctuation | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| * | U+002A | Asterisk | Basic Latin | symbol/punctuation | non-Arabic | 2 | 1 | d268:1 | — | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| , | U+002C | Comma | Basic Latin | symbol/punctuation | non-Arabic | 4 | 1 | d179:1 | — | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| . | U+002E | Full Stop | Basic Latin | symbol/punctuation | non-Arabic | 12 | 7 | d012:1, d155:1, d193:1, d260:2, d260:3, d263:1 … +1 | — | ASCII punctuation; Arabic text normally uses ، ؛ ؟ |
| 3 | U+0033 | Digit Three | Basic Latin | digit | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII, not Arabic |
| T | U+0054 | Latin Capital Letter T | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII, not Arabic |
| e | U+0065 | Latin Small Letter E | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII, not Arabic |
| i | U+0069 | Latin Small Letter I | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII, not Arabic |
| m | U+006D | Latin Small Letter M | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII, not Arabic |
| s | U+0073 | Latin Small Letter S | Basic Latin | letter | non-Arabic | 3 | 3 | d059:1, d059:2, d059:3 | — | ASCII, not Arabic |
| ، | U+060C | Arabic Comma | Arabic | symbol/punctuation | Arabic mark/sign | 249 | 52 | d013:1, d014:1, d018:1, d019:1, d020:1, d056:1 … +46 | — | ✓ standard Arabic code point |
| ؟ | U+061F | Arabic Question Mark | Arabic | symbol/punctuation | Arabic mark/sign | 2 | 1 | d159:1 | — | ✓ standard Arabic code point |
| ء | U+0621 | Arabic Letter Hamza | Arabic | letter | Arabic letter | 155 | 73 | d002:1, d002:2, d004:1, d007:1, d010:1, d011:3 … +67 | — | ✓ standard Arabic code point |
| آ | U+0622 | Arabic Letter Alef With Madda Above | Arabic | letter | Arabic letter | 62 | 45 | d009:1, d013:1, d024:1, d028:1, d030:3, d030:4 … +39 | Alef with madda: Imlaei/IndoPak; Uthmani writes ا + maddah | ✓ standard Arabic code point |
| أ | U+0623 | Arabic Letter Alef With Hamza Above | Arabic | letter | Arabic letter | 739 | 214 | d003:1, d004:1, d006:1, d009:1, d010:1, d011:3 … +208 | — | ✓ standard Arabic code point |
| ؤ | U+0624 | Arabic Letter Waw With Hamza Above | Arabic | letter | Arabic letter | 22 | 20 | d002:1, d011:2, d020:1, d026:1, d040:1, d058:1 … +14 | — | ✓ standard Arabic code point |
| إ | U+0625 | Arabic Letter Alef With Hamza Below | Arabic | letter | Arabic letter | 380 | 169 | d002:1, d007:1, d010:1, d011:1, d011:2, d012:1 … +163 | — | ✓ standard Arabic code point |
| ئ | U+0626 | Arabic Letter Yeh With Hamza Above | Arabic | letter | Arabic letter | 40 | 31 | d010:1, d011:3, d012:1, d013:1, d015:1, d030:3 … +25 | — | ✓ standard Arabic code point |
| ا | U+0627 | Arabic Letter Alef | Arabic | letter | Arabic letter | 3,140 | 300 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +294 | — | ✓ standard Arabic code point |
| ب | U+0628 | Arabic Letter Beh | Arabic | letter | Arabic letter | 879 | 264 | d001:1, d002:1, d002:2, d003:1, d004:1, d006:1 … +258 | — | ✓ standard Arabic code point |
| ة | U+0629 | Arabic Letter Teh Marbuta | Arabic | letter | Arabic letter | 143 | 90 | d007:1, d009:1, d010:1, d011:1, d015:1, d020:1 … +84 | — | ✓ standard Arabic code point |
| ت | U+062A | Arabic Letter Teh | Arabic | letter | Arabic letter | 714 | 216 | d002:1, d002:2, d003:1, d004:1, d005:1, d006:1 … +210 | — | ✓ standard Arabic code point |
| ث | U+062B | Arabic Letter Theh | Arabic | letter | Arabic letter | 59 | 45 | d003:1, d010:1, d013:1, d017:1, d020:1, d025:1 … +39 | — | ✓ standard Arabic code point |
| ج | U+062C | Arabic Letter Jeem | Arabic | letter | Arabic letter | 212 | 112 | d002:2, d003:1, d004:1, d006:1, d010:1, d011:2 … +106 | — | ✓ standard Arabic code point |
| ح | U+062D | Arabic Letter Hah | Arabic | letter | Arabic letter | 455 | 190 | d001:1, d001:2, d002:2, d003:1, d004:1, d005:1 … +184 | — | ✓ standard Arabic code point |
| خ | U+062E | Arabic Letter Khah | Arabic | letter | Arabic letter | 169 | 102 | d002:1, d002:2, d003:1, d005:1, d009:1, d010:1 … +96 | — | ✓ standard Arabic code point |
| د | U+062F | Arabic Letter Dal | Arabic | letter | Arabic letter | 525 | 186 | d001:1, d001:3, d002:1, d003:1, d004:1, d005:1 … +180 | — | ✓ standard Arabic code point |
| ذ | U+0630 | Arabic Letter Thal | Arabic | letter | Arabic letter | 265 | 151 | d002:1, d003:1, d004:1, d005:1, d006:1, d008:1 … +145 | — | ✓ standard Arabic code point |
| ر | U+0631 | Arabic Letter Reh | Arabic | letter | Arabic letter | 996 | 262 | d001:1, d001:2, d002:1, d002:2, d003:1, d004:1 … +256 | — | ✓ standard Arabic code point |
| ز | U+0632 | Arabic Letter Zain | Arabic | letter | Arabic letter | 113 | 76 | d002:1, d002:2, d006:1, d010:1, d011:2, d011:3 … +70 | — | ✓ standard Arabic code point |
| س | U+0633 | Arabic Letter Seen | Arabic | letter | Arabic letter | 463 | 202 | d002:2, d003:1, d004:1, d008:1, d009:1, d010:1 … +196 | — | ✓ standard Arabic code point |
| ش | U+0634 | Arabic Letter Sheen | Arabic | letter | Arabic letter | 243 | 117 | d002:1, d002:2, d005:1, d007:1, d010:1, d011:1 … +111 | — | ✓ standard Arabic code point |
| ص | U+0635 | Arabic Letter Sad | Arabic | letter | Arabic letter | 120 | 86 | d008:1, d011:3, d013:1, d018:1, d020:1, d025:1 … +80 | — | ✓ standard Arabic code point |
| ض | U+0636 | Arabic Letter Dad | Arabic | letter | Arabic letter | 125 | 85 | d003:1, d009:1, d010:1, d011:3, d012:1, d013:1 … +79 | — | ✓ standard Arabic code point |
| ط | U+0637 | Arabic Letter Tah | Arabic | letter | Arabic letter | 94 | 63 | d008:1, d010:1, d013:1, d016:1, d017:1, d020:1 … +57 | — | ✓ standard Arabic code point |
| ظ | U+0638 | Arabic Letter Zah | Arabic | letter | Arabic letter | 66 | 47 | d003:1, d013:1, d014:1, d016:1, d020:1, d030:2 … +41 | — | ✓ standard Arabic code point |
| ع | U+0639 | Arabic Letter Ain | Arabic | letter | Arabic letter | 773 | 233 | d001:1, d002:1, d003:1, d006:1, d008:1, d010:1 … +227 | — | ✓ standard Arabic code point |
| غ | U+063A | Arabic Letter Ghain | Arabic | letter | Arabic letter | 133 | 99 | d002:2, d011:1, d013:1, d016:1, d018:1, d020:1 … +93 | — | ✓ standard Arabic code point |
| ◌ـ | U+0640 | Arabic Tatweel | Arabic | mark | Arabic mark/sign | 11 | 10 | d001:2, d004:1, d010:1, d011:1, d011:2, d030:1 … +4 | Tatweel: carrier for marks in Uthmani and IndoPak | ✓ standard Arabic code point |
| ف | U+0641 | Arabic Letter Feh | Arabic | letter | Arabic letter | 493 | 180 | d002:2, d003:1, d005:1, d008:1, d009:1, d010:1 … +174 | — | ✓ standard Arabic code point |
| ق | U+0642 | Arabic Letter Qaf | Arabic | letter | Arabic letter | 347 | 158 | d002:1, d002:2, d003:1, d004:1, d007:1, d010:1 … +152 | — | ✓ standard Arabic code point |
| ك | U+0643 | Arabic Letter Kaf | Arabic | letter | Arabic letter | 874 | 234 | d001:3, d002:1, d003:1, d004:1, d005:1, d006:1 … +228 | Arabic kaf | ✓ standard Arabic code point |
| ل | U+0644 | Arabic Letter Lam | Arabic | letter | Arabic letter | 3,278 | 297 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +291 | — | ✓ standard Arabic code point |
| م | U+0645 | Arabic Letter Meem | Arabic | letter | Arabic letter | 1,639 | 291 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +285 | — | ✓ standard Arabic code point |
| ن | U+0646 | Arabic Letter Noon | Arabic | letter | Arabic letter | 1,662 | 268 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +262 | — | ✓ standard Arabic code point |
| ه | U+0647 | Arabic Letter Heh | Arabic | letter | Arabic letter | 989 | 255 | d001:1, d002:1, d002:2, d003:1, d004:1, d005:1 … +249 | — | ✓ standard Arabic code point |
| و | U+0648 | Arabic Letter Waw | Arabic | letter | Arabic letter | 1,561 | 273 | d001:3, d002:1, d002:2, d003:1, d004:1, d005:1 … +267 | — | ✓ standard Arabic code point |
| ى | U+0649 | Arabic Letter Alef Maksura | Arabic | letter | Arabic letter | 176 | 100 | d002:1, d006:1, d008:1, d010:1, d011:3, d013:1 … +94 | Alef maksura: word-final ī/ā sometimes written with ى (Uthmani, IndoPak) vs ي (Imlaei) | ✓ standard Arabic code point |
| ي | U+064A | Arabic Letter Yeh | Arabic | letter | Arabic letter | 1,433 | 276 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +270 | Arabic yeh | ✓ standard Arabic code point |
| ◌ً | U+064B | Arabic Fathatan | Arabic | mark | Arabic mark/sign | 169 | 83 | d005:1, d006:1, d010:1, d012:1, d013:1, d015:1 … +77 | — | ✓ standard Arabic code point |
| ◌ٌ | U+064C | Arabic Dammatan | Arabic | mark | Arabic mark/sign | 97 | 49 | d002:1, d005:1, d008:1, d010:1, d013:1, d018:1 … +43 | — | ✓ standard Arabic code point |
| ◌ٍ | U+064D | Arabic Kasratan | Arabic | mark | Arabic mark/sign | 121 | 63 | d002:1, d002:2, d010:1, d014:1, d018:1, d030:2 … +57 | — | ✓ standard Arabic code point |
| ◌َ | U+064E | Arabic Fatha | Arabic | mark | Arabic mark/sign | 9,189 | 302 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +296 | — | ✓ standard Arabic code point |
| ◌ُ | U+064F | Arabic Damma | Arabic | mark | Arabic mark/sign | 2,055 | 286 | d001:1, d002:1, d002:2, d003:1, d004:1, d005:1 … +280 | — | ✓ standard Arabic code point |
| ◌ِ | U+0650 | Arabic Kasra | Arabic | mark | Arabic mark/sign | 3,685 | 300 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +294 | — | ✓ standard Arabic code point |
| ◌ّ | U+0651 | Arabic Shadda | Arabic | mark | Arabic mark/sign | 1,805 | 295 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +289 | — | ✓ standard Arabic code point |
| ◌ْ | U+0652 | Arabic Sukun | Arabic | mark | Arabic mark/sign | 3,084 | 297 | d001:1, d001:2, d001:3, d002:1, d002:2, d003:1 … +291 | Sukun: silent-letter mark in Imlaei/Uthmani; IndoPak mostly uses U+06E1 instead | ✓ standard Arabic code point |
| ◌ٗ | U+0657 | Arabic Inverted Damma | Arabic | mark | Arabic mark/sign | 2 | 1 | d134:1 | Inverted damma: IndoPak vowel mark (absent from many Uthmani fonts) | ✓ standard Arabic code point |
| ٦ | U+0666 | Arabic-Indic Digit Six | Arabic | digit | Arabic mark/sign | 1 | 1 | d020:1 | — | ✓ standard Arabic code point |
| ٧ | U+0667 | Arabic-Indic Digit Seven | Arabic | digit | Arabic mark/sign | 1 | 1 | d020:1 | — | ✓ standard Arabic code point |
| ◌ٰ | U+0670 | Arabic Letter Superscript Alef | Arabic | mark | Arabic mark/sign | 30 | 22 | d001:2, d002:1, d004:1, d006:1, d008:1, d010:1 … +16 | Superscript (dagger) alef: long ā as a small mark (Uthmani/IndoPak) vs a full alef (Imlaei) | ✓ standard Arabic code point |
| ٱ | U+0671 | Arabic Letter Alef Wasla | Arabic | letter | Arabic letter | 1 | 1 | d252:1 | Alef wasla: Uthmani only, the joining alef of ال, ابن … | ✓ standard Arabic code point |
| ◌ۖ | U+06D6 | Arabic Small High Ligature Sad With Lam With Alef Maksura | Arabic | mark | Arabic mark/sign | 22 | 17 | d002:1, d002:2, d003:1, d004:1, d005:1, d011:1 … +11 | Madinah pause sign: continuation preferred | ✓ standard Arabic code point |
| ◌ۗ | U+06D7 | Arabic Small High Ligature Qaf With Lam With Alef Maksura | Arabic | mark | Arabic mark/sign | 3 | 3 | d008:1, d030:4, d038:1 | Madinah pause sign: pause preferred | ✓ standard Arabic code point |
| ◌ۚ | U+06DA | Arabic Small High Jeem | Arabic | mark | Arabic mark/sign | 12 | 9 | d007:1, d009:1, d010:1, d011:2, d011:3, d026:1 … +3 | Madinah pause sign: permissible pause | ✓ standard Arabic code point |
| ◌ۡ | U+06E1 | Arabic Small High Dotless Head Of Khah | Arabic | mark | Arabic mark/sign | 1 | 1 | d252:1 | IndoPak sukun (small high dotless head of khah) | ✓ standard Arabic code point |
| ⦗ | U+2997 | Left Black Tortoise Shell Bracket | Misc. Mathematical Symbols-B | symbol/punctuation | non-Arabic | 1 | 1 | d020:1 | — | outside the Arabic and ASCII blocks |
| ⦘ | U+2998 | Right Black Tortoise Shell Bracket | Misc. Mathematical Symbols-B | symbol/punctuation | non-Arabic | 1 | 1 | d020:1 | — | outside the Arabic and ASCII blocks |

Each character is identified by its exact code point, official name and block. “What it is used for” explains the sign in the Qur'an scripts (for example alef wasla U+0671 is Uthmani only, IndoPak writes sukun as U+06E1); the check column flags private-use codes, Perso-Arabic letters (Persian/Urdu look-alikes of Arabic letters), ASCII characters and anything outside the Arabic block. Combining marks are drawn on a dotted circle. Whether each font supports these points is in C2.

## T4. What do the reference Qur'an texts contain, and how do their scripts differ?

**Answer:** imlaei-script-ayah-by-ayah (Imlaei): 6,236 verses, 52 distinct characters. Give a second reference (another script) to compare scripts verse by verse.

| Reference | Script | File | Verses | Words | Characters | Distinct characters | Private-use | Verses not in NFC order | Non-Arabic characters |
|---|---|---|---|---|---|---|---|---|---|
| imlaei-script-ayah-by-ayah (Imlaei) | Imlaei | imlaei-script-ayah-by-ayah.json | 6,236 | 82,161 | 687,661 | 52 | 0 | 5,620 | 0 |

| Char | Unicode point | Unicode name | Kind | What it is used for | Imlaei uses |
|---|---|---|---|---|---|
| ء | U+0621 | Arabic Letter Hamza | letter | — | 1,578 |
| آ | U+0622 | Arabic Letter Alef With Madda Above | letter | Alef with madda: Imlaei/IndoPak; Uthmani writes ا + maddah | 1,511 |
| أ | U+0623 | Arabic Letter Alef With Hamza Above | letter | — | 9,119 |
| ؤ | U+0624 | Arabic Letter Waw With Hamza Above | letter | — | 673 |
| إ | U+0625 | Arabic Letter Alef With Hamza Below | letter | — | 5,108 |
| ئ | U+0626 | Arabic Letter Yeh With Hamza Above | letter | — | 1,182 |
| ا | U+0627 | Arabic Letter Alef | letter | — | 43,542 |
| ب | U+0628 | Arabic Letter Beh | letter | — | 11,491 |
| ة | U+0629 | Arabic Letter Teh Marbuta | letter | — | 2,344 |
| ت | U+062A | Arabic Letter Teh | letter | — | 10,520 |
| ث | U+062B | Arabic Letter Theh | letter | — | 1,414 |
| ج | U+062C | Arabic Letter Jeem | letter | — | 3,317 |
| ح | U+062D | Arabic Letter Hah | letter | — | 4,140 |
| خ | U+062E | Arabic Letter Khah | letter | — | 2,497 |
| د | U+062F | Arabic Letter Dal | letter | — | 5,991 |
| ذ | U+0630 | Arabic Letter Thal | letter | — | 4,932 |
| ر | U+0631 | Arabic Letter Reh | letter | — | 12,403 |
| ز | U+0632 | Arabic Letter Zain | letter | — | 1,599 |
| س | U+0633 | Arabic Letter Seen | letter | — | 6,012 |
| ش | U+0634 | Arabic Letter Sheen | letter | — | 2,124 |
| ص | U+0635 | Arabic Letter Sad | letter | — | 2,072 |
| ض | U+0636 | Arabic Letter Dad | letter | — | 1,686 |
| ط | U+0637 | Arabic Letter Tah | letter | — | 1,273 |
| ظ | U+0638 | Arabic Letter Zah | letter | — | 853 |
| ع | U+0639 | Arabic Letter Ain | letter | — | 9,405 |
| غ | U+063A | Arabic Letter Ghain | letter | — | 1,221 |
| ف | U+0641 | Arabic Letter Feh | letter | — | 8,747 |
| ق | U+0642 | Arabic Letter Qaf | letter | — | 7,034 |
| ك | U+0643 | Arabic Letter Kaf | letter | Arabic kaf | 10,497 |
| ل | U+0644 | Arabic Letter Lam | letter | — | 38,191 |
| م | U+0645 | Arabic Letter Meem | letter | — | 26,735 |
| ن | U+0646 | Arabic Letter Noon | letter | — | 27,270 |
| ه | U+0647 | Arabic Letter Heh | letter | — | 14,850 |
| و | U+0648 | Arabic Letter Waw | letter | — | 24,813 |
| ى | U+0649 | Arabic Letter Alef Maksura | letter | Alef maksura: word-final ī/ā sometimes written with ى (Uthmani, IndoPak) vs ي (Imlaei) | 2,592 |
| ي | U+064A | Arabic Letter Yeh | letter | Arabic yeh | 21,973 |
| ◌ً | U+064B | Arabic Fathatan | mark | — | 3,742 |
| ◌ٌ | U+064C | Arabic Dammatan | mark | — | 2,519 |
| ◌ٍ | U+064D | Arabic Kasratan | mark | — | 2,633 |
| ◌َ | U+064E | Arabic Fatha | mark | — | 121,438 |
| ◌ُ | U+064F | Arabic Damma | mark | — | 37,320 |
| ◌ِ | U+0650 | Arabic Kasra | mark | — | 45,970 |
| ◌ّ | U+0651 | Arabic Shadda | mark | — | 22,678 |
| ◌ْ | U+0652 | Arabic Sukun | mark | Sukun: silent-letter mark in Imlaei/Uthmani; IndoPak mostly uses U+06E1 instead | 37,148 |
| ◌ٰ | U+0670 | Arabic Letter Superscript Alef | mark | Superscript (dagger) alef: long ā as a small mark (Uthmani/IndoPak) vs a full alef (Imlaei) | 3,215 |
| ◌ۖ | U+06D6 | Arabic Small High Ligature Sad With Lam With Alef Maksura | mark | Madinah pause sign: continuation preferred | 1,682 |
| ◌ۗ | U+06D7 | Arabic Small High Ligature Qaf With Lam With Alef Maksura | mark | Madinah pause sign: pause preferred | 603 |
| ◌ۘ | U+06D8 | Arabic Small High Meem Initial Form | mark | Madinah pause sign: compulsory pause | 22 |
| ◌ۙ | U+06D9 | Arabic Small High Lam Alef | mark | Madinah pause sign: pause forbidden | 68 |
| ◌ۚ | U+06DA | Arabic Small High Jeem | mark | Madinah pause sign: permissible pause | 1,972 |
| ◌ۛ | U+06DB | Arabic Small High Three Dots | mark | Madinah pause sign: pause at either place | 12 |
| ◌ۜ | U+06DC | Arabic Small High Seen | mark | Saktah: a brief stop without breath | 5 |

The tables describe the reference texts themselves (not your text): size, the characters each script uses, and, when two or more references are given, how many verses are identical or differ. The full list of differing verses is written to verse_differences.csv.
