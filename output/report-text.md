# Text analysis

10 text line(s) from input/sample.txt (package default — no text was given), 23 Arabic font(s) from /home/z/my-project/work/quran-font-tool/fonts. Skipped: fontawesome-webfont.woff2 (no Arabic letters).

## Q10. Does my text use private-use codes or a different encoding of the same script?

**Answer:** 3 font(s) expect a different encoding or lack the private-use codes.

| Font | Problem |
|---|---|
| KacstBook.ttf | expects plain alef U+0627 |
| KFGQPC Uthman Taha Naskh Regular.ttf | expects plain alef U+0627 |
| UthmanTN1.otf | expects plain alef U+0627 |

## Q23. Which script is my text: Uthmani, Imlaei or IndoPak?

**Answer:** Uthmani (weak: only a few lines).

| Line type | Lines |
|---|---|
| uthmani | 6 |
| imlaei-like | 4 |

| Signature character | Uses |
|---|---|
| ٱ U+0671 (Uthmani sign) | 14 |
| ◌ـ U+0640 (Uthmani sign) | 4 |

Many verses are spelled identically in Uthmani and Imlaei, so a single short line cannot be told apart; longer passages and reference matching are more reliable.

Pass --refs DIR (folder of Quran JSON files) to also match lines to verse keys.

## Q24. Are there unusual characters or encoding problems in my text?

**Answer:** Nothing unusual found.

| Check | Occurrences | Lines | Note |
|---|---|---|---|
| Lines that change under Unicode NFC | 0 | 0 | mark order differs; most fonts handle both |
| Tatweel U+0640 | 4 | 4 |  |
| Zero-width / bidi / BOM characters | 0 | 0 |  |
| Private-use characters | 0 | 0 | need a font built for that encoding |
| Arabic presentation forms | 0 | 0 | pre-joined glyphs; prefer plain letters |
| Persian/Urdu letters | 0 | 0 |  |
| Digits (mixed styles if more than one) | 0 | 0 |  |
| Latin letters | 0 | 0 |  |
| Lines with a mark that has no letter before it (waqf signs excluded) | 0 | 0 |  |
| Lines with double spaces | 0 | 0 |  |

## Q26. Which Unicode points does my text use, and does each font support them?

**Answer:** The text uses 45 distinct code points; 39 of them are mapped by every font. Some points are missing in a few fonts — the last column shows which.

| Char | Unicode point | Unicode name | Kind | Uses | Fonts with it | Missing in font(s) |
|---|---|---|---|---|---|---|
| ( | U+0028 | Left Parenthesis | symbol/punctuation | 1 | 16/23 | DigitalKhattIndoPak.otf DigitalKhattV2.otf KFGQPC Uthmanic Script HAFS Regular.otf KFGQPCNastaleeq-Regular.ttf KacstBook.ttf NotoNaskhArabic-Regular.ttf me_quran_volt_newmet.ttf |
| ) | U+0029 | Right Parenthesis | symbol/punctuation | 1 | 16/23 | DigitalKhattIndoPak.otf DigitalKhattV2.otf KFGQPC Uthmanic Script HAFS Regular.otf KFGQPCNastaleeq-Regular.ttf KacstBook.ttf NotoNaskhArabic-Regular.ttf me_quran_volt_newmet.ttf |
| ، | U+060C | Arabic Comma | symbol/punctuation | 11 | 21/23 | DigitalKhattIndoPak.otf DigitalKhattV2.otf |
| ء | U+0621 | Arabic Letter Hamza | letter | 1 | 23/23 | — |
| آ | U+0622 | Arabic Letter Alef With Madda Above | letter | 3 | 22/23 | UthmanicHafs_V22.ttf |
| أ | U+0623 | Arabic Letter Alef With Hamza Above | letter | 10 | 23/23 | — |
| إ | U+0625 | Arabic Letter Alef With Hamza Below | letter | 9 | 23/23 | — |
| ئ | U+0626 | Arabic Letter Yeh With Hamza Above | letter | 2 | 23/23 | — |
| ا | U+0627 | Arabic Letter Alef | letter | 51 | 23/23 | — |
| ب | U+0628 | Arabic Letter Beh | letter | 12 | 23/23 | — |
| ة | U+0629 | Arabic Letter Teh Marbuta | letter | 4 | 23/23 | — |
| ت | U+062A | Arabic Letter Teh | letter | 12 | 23/23 | — |
| ج | U+062C | Arabic Letter Jeem | letter | 4 | 23/23 | — |
| ح | U+062D | Arabic Letter Hah | letter | 12 | 23/23 | — |
| د | U+062F | Arabic Letter Dal | letter | 9 | 23/23 | — |
| ذ | U+0630 | Arabic Letter Thal | letter | 1 | 23/23 | — |
| ر | U+0631 | Arabic Letter Reh | letter | 20 | 23/23 | — |
| ز | U+0632 | Arabic Letter Zain | letter | 1 | 23/23 | — |
| س | U+0633 | Arabic Letter Seen | letter | 10 | 23/23 | — |
| ش | U+0634 | Arabic Letter Sheen | letter | 2 | 23/23 | — |
| ص | U+0635 | Arabic Letter Sad | letter | 6 | 23/23 | — |
| ض | U+0636 | Arabic Letter Dad | letter | 4 | 23/23 | — |
| ط | U+0637 | Arabic Letter Tah | letter | 4 | 23/23 | — |
| ع | U+0639 | Arabic Letter Ain | letter | 11 | 23/23 | — |
| غ | U+063A | Arabic Letter Ghain | letter | 4 | 23/23 | — |
| ◌ـ | U+0640 | Arabic Tatweel | mark | 4 | 23/23 | — |
| ف | U+0641 | Arabic Letter Feh | letter | 7 | 23/23 | — |
| ق | U+0642 | Arabic Letter Qaf | letter | 5 | 23/23 | — |
| ك | U+0643 | Arabic Letter Kaf | letter | 9 | 23/23 | — |
| ل | U+0644 | Arabic Letter Lam | letter | 62 | 23/23 | — |
| م | U+0645 | Arabic Letter Meem | letter | 39 | 23/23 | — |
| ن | U+0646 | Arabic Letter Noon | letter | 35 | 23/23 | — |
| ه | U+0647 | Arabic Letter Heh | letter | 21 | 23/23 | — |
| و | U+0648 | Arabic Letter Waw | letter | 24 | 23/23 | — |
| ى | U+0649 | Arabic Letter Alef Maksura | letter | 4 | 23/23 | — |
| ي | U+064A | Arabic Letter Yeh | letter | 29 | 23/23 | — |
| ◌ٌ | U+064C | Arabic Dammatan | mark | 5 | 23/23 | — |
| ◌ٍ | U+064D | Arabic Kasratan | mark | 2 | 23/23 | — |
| ◌َ | U+064E | Arabic Fatha | mark | 158 | 23/23 | — |
| ◌ُ | U+064F | Arabic Damma | mark | 41 | 23/23 | — |
| ◌ِ | U+0650 | Arabic Kasra | mark | 67 | 23/23 | — |
| ◌ّ | U+0651 | Arabic Shadda | mark | 34 | 23/23 | — |
| ◌ْ | U+0652 | Arabic Sukun | mark | 60 | 23/23 | — |
| ◌ٰ | U+0670 | Arabic Letter Superscript Alef | mark | 6 | 22/23 | KacstBook.ttf |
| ٱ | U+0671 | Arabic Letter Alef Wasla | letter | 14 | 20/23 | KFGQPC Uthman Taha Naskh Regular.ttf KacstBook.ttf UthmanTN1.otf |

This identifies and verifies the exact Unicode point behind every character of the text (look-alike and encoding confusions such as plain alef U+0627 vs alef wasla U+0671, or standard sukun U+0652 vs IndoPak sukun U+06E1, show up here) and flags any point a font does not map. Combining marks are displayed on a dotted circle; support is judged per font character map, not via decomposition.
