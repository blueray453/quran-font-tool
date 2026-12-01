# Font and text report

10 text line(s) from input/sample.txt, 23 Arabic font(s) from /home/z/my-project/work/quran-font-tool/fonts. Skipped: fontawesome-webfont.woff2 (no Arabic letters).

## Q1. Does each font cover my text, and which characters or lines break?

**Answer:** 13 of 23 fonts cover every line. Fully covering: _PDMS_Saleem_QuranFont Regular.ttf, Al Qalam Quran Majeed Web Regular.ttf, AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf, Amiri-Regular.ttf, AmiriQuran.ttf, AmiriQuranColored.ttf …. Coverage requires the actual code point: a character that could only be assembled from parts still counts as missing (†, Q3).

| Font | Rating | Characters covered | Lines fully covered | Missing characters (× uses, † = only its parts are in the font) |
|---|---|---|---|---|
| Amiri-Regular.ttf | Full | 100.00% | 10/10 | — |
| AmiriQuran.ttf | Full | 100.00% | 10/10 | — |
| AmiriQuranColored.ttf | Full | 100.00% | 10/10 | — |
| MUHAMMADI QURANIC FONT.ttf | Full | 100.00% | 10/10 | — |
| Scheherazade-Bold.ttf | Full | 100.00% | 10/10 | — |
| Scheherazade-Regular.ttf | Full | 100.00% | 10/10 | — |
| _PDMS_Saleem_QuranFont Regular.ttf | Full | 100.00% | 10/10 | — |
| Katibeh-Regular.ttf | Full | 100.00% | 10/10 | — |
| Al Qalam Quran Majeed Web Regular.ttf | Full | 100.00% | 10/10 | — |
| font-arabic2.woff2 | Full | 100.00% | 10/10 | — |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | Full | 100.00% | 10/10 | — |
| font.ttf | Full | 100.00% | 10/10 | — |
| Indopak Nastaleeq.ttf | Full | 100.00% | 10/10 | — |
| NotoNaskhArabic-Regular.ttf | Partial | 99.76% | 9/10 | ( U+0028×1  ) U+0029×1 |
| KFGQPC Uthmanic Script HAFS Regular.otf | Partial | 99.76% | 9/10 | ( U+0028×1  ) U+0029×1 |
| KFGQPCNastaleeq-Regular.ttf | Partial | 99.76% | 9/10 | ( U+0028×1  ) U+0029×1 |
| me_quran_volt_newmet.ttf | Partial | 99.76% | 9/10 | ( U+0028×1  ) U+0029×1 |
| UthmanicHafs_V22.ttf | Partial | 99.64% | 8/10 | آ U+0622×3† |
| DigitalKhattV2.otf | Partial | 98.44% | 8/10 | ، U+060C×11  ( U+0028×1  ) U+0029×1 |
| DigitalKhattIndoPak.otf | Partial | 98.44% | 8/10 | ، U+060C×11  ( U+0028×1  ) U+0029×1 |
| KFGQPC Uthman Taha Naskh Regular.ttf | Poor | 98.32% | 4/10 | ٱ U+0671×14 |
| UthmanTN1.otf | Poor | 98.32% | 4/10 | ٱ U+0671×14 |
| KacstBook.ttf | Poor | 97.35% | 3/10 | ٱ U+0671×14  ٰ U+0670×6  ( U+0028×1  ) U+0029×1 |

† = the font lacks this character; a shaping engine could build it from parts the font has (Q3), but the font does not work for it by itself.

## Q2. Which fonts are best for my text, in order?

**Answer:** Top: Amiri-Regular.ttf, then AmiriQuran.ttf, AmiriQuranColored.ttf. (13 fonts tie on coverage.)

| # | Font | Rating | Lines covered | Script fit |
|---|---|---|---|---|
| 1 | Amiri-Regular.ttf | Full | 10/10 | 100% |
| 2 | AmiriQuran.ttf | Full | 10/10 | 100% |
| 3 | AmiriQuranColored.ttf | Full | 10/10 | 100% |
| 4 | MUHAMMADI QURANIC FONT.ttf | Full | 10/10 | 100% |
| 5 | Scheherazade-Bold.ttf | Full | 10/10 | 100% |

13 fonts tie on coverage; the order among them follows the tie-breaks below, so judge the look in Q11. Ranking: lines fully covered, fewest missing characters, fewest glyph problems (Q8), fit with the detected script (Uthmani), then fewest private-use glyphs.

## Q3. Which missing characters can a font still build from parts (decomposition)?

**Answer:** 1 font(s) lack a character but have its parts. These characters are MISSING (they count against coverage in Q1): the font does not work for them by itself. Relying on decomposition means the engine must substitute parts and position the combining mark itself — which Qur'anic fonts are not designed for. Replace the character in the text or pick a font that maps the real code point.

| Font | Missing (counts as missing) | Could be built from | Uses |
|---|---|---|---|
| UthmanicHafs_V22.ttf | آ U+0622 | ا U+0627 + ٓ U+0653 | 3 |

The font should work without decomposition: these parts are listed only to explain why the character fails and what a substitute would need.

## Q4. Which fonts should I combine to cover all of my text?

**Answer:** Use Amiri-Regular.ttf alone.

| Role | Font | Characters it supplies |
|---|---|---|
| primary | Amiri-Regular.ttf | everything it has |

## Q5. Does each font have the Qur'anic marks (waqf signs, saktah, ﷺ, ۞, ۩ …)?

**Answer:** 6 font(s) have all 29 checklist marks; 20 have every mark your text uses.

| Font | Marks present | Missing (checklist) | Missing and used in your text |
|---|---|---|---|
| _PDMS_Saleem_QuranFont Regular.ttf | 29/29 | — | — |
| Al Qalam Quran Majeed Web Regular.ttf | 28/29 | U+06E5 | — |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | 29/29 | — | — |
| Amiri-Regular.ttf | 29/29 | — | — |
| AmiriQuran.ttf | 28/29 | U+0674 | — |
| AmiriQuranColored.ttf | 28/29 | U+0674 | — |
| DigitalKhattIndoPak.otf | 21/29 | U+06D7 U+FDFA U+FDFD U+06E0 U+06E1 U+06E5 U+06E4 U+0674 | — |
| DigitalKhattV2.otf | 22/29 | U+FDFA U+FDFD U+06E4 U+0656 U+0657 U+0615 U+0674 | — |
| font-arabic2.woff2 | 11/29 | U+06D6 U+06D7 U+06D8 U+06D9 U+06DA U+06DB U+06DC U+06DE U+06E9 U+FDFD U+06DF U+06E0 U+06E1 U+06E2 U+06ED U+06E5 U+06E6 U+06E4 | — |
| font.ttf | 29/29 | — | — |
| Indopak Nastaleeq.ttf | 29/29 | — | — |
| KacstBook.ttf | 2/29 | U+06D6 U+06D7 U+06D8 U+06D9 U+06DA U+06DB U+06DC U+06DE U+06E9 U+FDFA U+FDFD U+0670 U+0671 U+06DF U+06E0 U+06E1 U+06E2 U+06ED U+06E5 U+06E6 U+06E4 U+0653 U+0655 U+0656 U+0657 U+0615 U+0674 | U+0670 U+0671 |
| Katibeh-Regular.ttf | 24/29 | U+FDFA U+FDFD U+06E5 U+0657 U+0674 | — |
| KFGQPC Uthman Taha Naskh Regular.ttf | 6/29 | U+06D6 U+06D7 U+06D8 U+06D9 U+06DA U+06DB U+06DC U+06DE U+06E9 U+FDFD U+0671 U+06DF U+06E0 U+06E1 U+06E2 U+06ED U+06E5 U+06E6 U+06E4 U+0656 U+0657 U+0615 U+0674 | U+0671 |
| KFGQPC Uthmanic Script HAFS Regular.otf | 27/29 | U+FDFA U+FDFD | — |
| KFGQPCNastaleeq-Regular.ttf | 27/29 | U+FDFA U+FDFD | — |
| me_quran_volt_newmet.ttf | 25/29 | U+FDFA U+FDFD U+0615 U+0674 | — |
| MUHAMMADI QURANIC FONT.ttf | 26/29 | U+FDFA U+FDFD U+0615 | — |
| NotoNaskhArabic-Regular.ttf | 29/29 | — | — |
| Scheherazade-Bold.ttf | 27/29 | U+FDFA U+FDFD | — |
| Scheherazade-Regular.ttf | 27/29 | U+FDFA U+FDFD | — |
| UthmanicHafs_V22.ttf | 27/29 | U+FDFA U+FDFD | — |
| UthmanTN1.otf | 6/29 | U+06D6 U+06D7 U+06D8 U+06D9 U+06DA U+06DB U+06DC U+06DE U+06E9 U+FDFD U+0671 U+06DF U+06E0 U+06E1 U+06E2 U+06ED U+06E5 U+06E6 U+06E4 U+0656 U+0657 U+0615 U+0674 | U+0671 |

| Code | Mark | Uses in your text |
|---|---|---|
| U+06D6 | waqf: continuation preferred ۖ | 0 |
| U+06D7 | waqf: stop preferred ۗ | 0 |
| U+06D8 | waqf: compulsory stop ۘ | 0 |
| U+06D9 | waqf: no stop ۙ | 0 |
| U+06DA | waqf: permissible stop ۚ | 0 |
| U+06DB | waqf: either stop ۛ | 0 |
| U+06DC | saktah ۜ | 0 |
| U+06DE | rub el hizb ۞ | 0 |
| U+06E9 | sajdah ۩ | 0 |
| U+FDFA | ﷺ | 0 |
| U+FDFD | ﷽ | 0 |
| U+0670 | superscript alef | 6 |
| U+0671 | alef wasla ٱ | 14 |
| U+0640 | tatweel | 4 |
| U+06DF | small high rounded zero | 0 |
| U+06E0 | small high upright zero | 0 |
| U+06E1 | IndoPak sukun | 0 |
| U+0652 | standard sukun | 60 |
| U+06E2 | small high meem | 0 |
| U+06ED | small low meem | 0 |
| U+06E5 | small waw | 0 |
| U+06E6 | small yeh | 0 |
| U+06E4 | small high madda | 0 |
| U+0653 | maddah above | 0 |
| U+0655 | hamza below | 0 |
| U+0656 | subscript alef | 0 |
| U+0657 | inverted damma | 0 |
| U+0615 | small high tah | 0 |
| U+0674 | high hamza | 0 |

## Q7. Will Arabic shaping and mark positioning work (OpenType features)?

**Answer:** 21 of 23 fonts look fully equipped. Not fully: KacstBook.ttf, MUHAMMADI QURANIC FONT.ttf.

| Font | Arabic script tables | Joining features | Mark positioning | Mark-to-mark | Verdict |
|---|---|---|---|---|---|
| _PDMS_Saleem_QuranFont Regular.ttf | yes | init medi fina calt | mark | yes | good |
| Al Qalam Quran Majeed Web Regular.ttf | yes | init medi fina calt | mark | yes | good |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | yes | init medi fina calt | mark | yes | good |
| Amiri-Regular.ttf | yes | init medi fina rlig | mark | yes | good |
| AmiriQuran.ttf | yes | init medi fina rlig | mark | yes | good |
| AmiriQuranColored.ttf | yes | init medi fina rlig | mark | yes | good |
| DigitalKhattIndoPak.otf | yes | init medi fina rclt rlig | mark | yes | good |
| DigitalKhattV2.otf | yes | init medi fina rclt rlig | mark | yes | good |
| font-arabic2.woff2 | yes | init medi fina calt rlig | mark | yes | good |
| font.ttf | yes | init medi fina calt | mark | yes | good |
| Indopak Nastaleeq.ttf | yes | init medi fina calt | mark | yes | good |
| KacstBook.ttf | yes | init medi fina | mark | no | no mark-to-mark (stacked marks may collide) |
| Katibeh-Regular.ttf | yes | init medi fina calt rlig | mark | yes | good |
| KFGQPC Uthman Taha Naskh Regular.ttf | yes | init medi fina calt | mark | yes | good |
| KFGQPC Uthmanic Script HAFS Regular.otf | yes | init medi fina calt | mark | yes | good |
| KFGQPCNastaleeq-Regular.ttf | yes | init medi fina calt | mark | yes | good |
| me_quran_volt_newmet.ttf | yes | init medi fina calt rlig | mark | yes | good |
| MUHAMMADI QURANIC FONT.ttf | yes | init medi fina calt rlig | mark | no | no mark-to-mark (stacked marks may collide) |
| NotoNaskhArabic-Regular.ttf | yes | init medi fina rlig | mark | yes | good |
| Scheherazade-Bold.ttf | yes | init medi fina calt rlig | mark | yes | good |
| Scheherazade-Regular.ttf | yes | init medi fina calt rlig | mark | yes | good |
| UthmanicHafs_V22.ttf | yes | init medi fina calt rlig | mark | yes | good |
| UthmanTN1.otf | yes | init medi fina calt | mark | yes | good |

Features present does not guarantee good output; check the specimens in Q11.

## Q8. Do the glyphs work: any blank glyphs, zero-width letters, or no space/no-break space?

**Answer:** 11 of 23 fonts have a glyph or spacing problem.

| Font | Blank glyphs (mapped but empty) | Zero-width letters | Space | No-break space |
|---|---|---|---|---|
| Amiri-Regular.ttf | — | — | yes | yes |
| AmiriQuran.ttf | — | — | yes | yes |
| AmiriQuranColored.ttf | — | — | yes | yes |
| MUHAMMADI QURANIC FONT.ttf | — | — | yes | yes |
| Scheherazade-Bold.ttf | — | — | yes | yes |
| Scheherazade-Regular.ttf | — | — | yes | yes |
| _PDMS_Saleem_QuranFont Regular.ttf | — | — | yes | yes |
| Katibeh-Regular.ttf | — | — | yes | yes |
| Al Qalam Quran Majeed Web Regular.ttf | — | — | yes | yes |
| font-arabic2.woff2 | — | — | yes | yes |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | ( U+0028 ) U+0029 | — | yes | NO |
| font.ttf | ( U+0028 ) U+0029 | — | yes | NO |
| Indopak Nastaleeq.ttf | ( U+0028 ) U+0029 | — | yes | NO |
| NotoNaskhArabic-Regular.ttf | — | — | yes | yes |
| KFGQPC Uthmanic Script HAFS Regular.otf | — | — | yes | NO |
| KFGQPCNastaleeq-Regular.ttf | — | — | yes | NO |
| me_quran_volt_newmet.ttf | — | — | yes | NO |
| UthmanicHafs_V22.ttf | — | — | yes | yes |
| DigitalKhattV2.otf | ب U+0628 ٱ U+0671 ن U+0646 إ U+0625 ت U+062A ق U+0642 ذ U+0630 أ U+0623 غ U+063A ض U+0636 آ U+0622 ئ U+0626 ف U+0641 ج U+062C ة U+0629 ش U+0634 ز U+0632 | — | yes | NO |
| DigitalKhattIndoPak.otf | ب U+0628 ٱ U+0671 ن U+0646 إ U+0625 ت U+062A ق U+0642 ذ U+0630 أ U+0623 غ U+063A ض U+0636 آ U+0622 ئ U+0626 ف U+0641 ج U+062C ة U+0629 ش U+0634 ز U+0632 | — | yes | NO |
| KFGQPC Uthman Taha Naskh Regular.ttf | — | — | yes | NO |
| UthmanTN1.otf | — | — | yes | NO |
| KacstBook.ttf | — | — | yes | NO |

A missing no-break space matters when verse numbers are separated with U+00A0.

## Q10. Does my text use private-use codes or a different encoding of the same script?

**Answer:** 3 font(s) expect a different encoding or lack the private-use codes.

| Font | Problem |
|---|---|
| KacstBook.ttf | expects plain alef U+0627 |
| KFGQPC Uthman Taha Naskh Regular.ttf | expects plain alef U+0627 |
| UthmanTN1.otf | expects plain alef U+0627 |

## Q11. How does my text actually look in each font?

**Answer:** Specimens for the 6 best-ranked fonts (3 sample lines each).

_Specimens are only in report.html (fonts are embedded there)._

## Q12. How do the pause (waqf) signs look in each font?

**Answer:** Each pause sign drawn on the same word; a red cell means the font has no such glyph.

_(see report.html for the rendered view)_

## Q16. Who made each font, and what do its licence and embedding flags allow?

**Answer:** 7 of 23 fonts carry an embedding restriction flag; read each licence before shipping.

| Font | Family | Version | Glyphs | Embedding flags | Licence / copyright text | Licence URL |
|---|---|---|---|---|---|---|
| _PDMS_Saleem_QuranFont Regular.ttf | _PDMS_Saleem_QuranFont | Version 1.00 March 10, 2007 | 737 | preview & print | PAKISTAN DATA MANAGEMENT SERVICES  ELECTRONIC END USER LICENSE AGREEMENT FOR PDMS Saleem | http://www.pakdata.com |
| Al Qalam Quran Majeed Web Regular.ttf | Al Qalam Quran Majeed Web | Version 2.00 May 23, 2010 | 2,188 | preview & print | © Ghandhara © Credits: Abdul Majeed Khan, Arif Karim, Shakir-ul-Qadree, Jawad | http://www.alqlm.org/fonts |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | AlQuran IndoPak by QuranWBW | Version 2.100;November 26, 202 | 992 | installable (no restriction flag) | This font AlQuran-IndoPak-by-QuranWBW is made by Ayman Siddiqui and is based on Al Qalam Q | quranwbw.com E-mail: quranwbw[at]gmail.com |
| Amiri-Regular.ttf | Amiri | Version 1.000 | 6,710 | installable (no restriction flag) | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | https://scripts.sil.org/OFL |
| AmiriQuran.ttf | Amiri Quran | Version 1.000 | 1,446 | installable (no restriction flag) | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | https://scripts.sil.org/OFL |
| AmiriQuranColored.ttf | Amiri Quran Colored | Version 1.000 | 1,981 | installable (no restriction flag) | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | https://scripts.sil.org/OFL |
| DigitalKhattIndoPak.otf | DigitalKhatt IndoPak | Version 0.1 | 1,141 | editable | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | http://scripts.sil.org/OFL |
| DigitalKhattV2.otf | DigitalKhatt New Madina | Version 0.1 | 1,219 | editable | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | http://scripts.sil.org/OFL |
| font-arabic2.woff2 | Adobe Arabic | Version 2.006 | 1,510 | editable | Copyright 2000, 2002, 2004, 2011 Adobe Systems Incorporated. All Rights Reserved. | http://www.adobe.com/type/legal.html |
| font.ttf | AlQuran IndoPak by QuranWBW | Version 2.100;November 26, 202 | 992 | installable (no restriction flag) | This font AlQuran-IndoPak-by-QuranWBW is made by Ayman Siddiqui and is based on Al Qalam Q | quranwbw.com E-mail: quranwbw[at]gmail.com |
| Indopak Nastaleeq.ttf | AlQuran IndoPak by QuranWBW | Version 2.100;November 26, 202 | 992 | installable (no restriction flag) | This font AlQuran-IndoPak-by-QuranWBW is made by Ayman Siddiqui and is based on Al Qalam Q | quranwbw.com E-mail: quranwbw[at]gmail.com |
| KacstBook.ttf | KacstBook | 2.01 | 206 | installable (no restriction flag) | GPL | http://www.gnu.org/copyleft/gpl.html |
| Katibeh-Regular.ttf | Katibeh | Version 1.0000g | 1,188 | installable (no restriction flag) | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | http://scripts.sil.org/OFL |
| KFGQPC Uthman Taha Naskh Regular.ttf | KFGQPC Uthman Taha Naskh | Version 0.10 | 637 | installable (no restriction flag) | ELECTRONIC END-USER LICENSE AGREEMENT  By installing this Font You accept all the terms  | — |
| KFGQPC Uthmanic Script HAFS Regular.otf | KFGQPC Uthmanic Script HAFS | Version 0.09 | 1,071 | installable (no restriction flag) | ELECTRONIC END-USER LICENSE AGREEMENT  By installing this Font You accept all the terms  | — |
| KFGQPCNastaleeq-Regular.ttf | KFGQPC Nastaleeq | Version 0.10 | 1,214 | installable (no restriction flag) | ELECTRONIC END-USER LICENSE AGREEMENT  By installing this Font You accept all the terms  | — |
| me_quran_volt_newmet.ttf | me_quran | Version 1.003 April 26, 2005 | 564 | preview & print | Typeface and data © 2005, Meor Ridzuan. Free for non commercial use. Other use, contact me | — |
| MUHAMMADI QURANIC FONT.ttf | Muhammadi Quranic Font | 0.00 December 31, 2006 | 2,030 | restricted, preview & print | Arabic glyphs © 1999-2000 Paul C. Nelson. Latin glyphs © 2000-2001 John Hudson. | — |
| NotoNaskhArabic-Regular.ttf | Noto Naskh Arabic | 2.004; ttfautohint (v1.8.3) -l | 1,602 | installable (no restriction flag) | This Font Software is licensed under the SIL Open Font License, Version 1.1. This license  | http://scripts.sil.org/OFL |
| Scheherazade-Bold.ttf | Scheherazade | Version 2.100 (build 932/914) | 1,411 | installable (no restriction flag) | Copyright (c) 1994-2015, SIL International (http://www.sil.org/).  This Font Software is | http://scripts.sil.org/OFL |
| Scheherazade-Regular.ttf | Scheherazade | Version 2.100 (build 932/914) | 1,411 | installable (no restriction flag) | Copyright (c) 1994-2015, SIL International (http://www.sil.org/).  This Font Software is | http://scripts.sil.org/OFL |
| UthmanicHafs_V22.ttf | KFGQPC HAFS Uthmanic Script | Version 2.2 | 1,572 | installable (no restriction flag) | ELECTRONIC END-USER LICENSE AGREEMENT  By installing this Font You accept all the terms  | — |
| UthmanTN1.otf | KFGQPC Uthman Taha Naskh | Version 0.10 | 637 | installable (no restriction flag) | ELECTRONIC END-USER LICENSE AGREEMENT  By installing this Font You accept all the terms  | — |

The flags are a hint, not legal advice. The licence text is what counts.

## Q17. Which fonts have the characters typical of Uthmani, Imlaei and IndoPak text?

**Answer:** Most complete: Uthmani → Amiri-Regular.ttf (100%); Imlaei → Amiri-Regular.ttf (100%); IndoPak → Amiri-Regular.ttf (100%). Many fonts tie at 100%, so use Q2/Q11 to choose.

| Font | Uthmani | Imlaei | IndoPak | Private-use glyphs |
|---|---|---|---|---|
| _PDMS_Saleem_QuranFont Regular.ttf | 100% | 100% | 100% | 52 |
| Al Qalam Quran Majeed Web Regular.ttf | 94% | 100% | 100% | 52 |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | 100% | 100% | 100% | 435 |
| Amiri-Regular.ttf | 100% | 100% | 100% | 0 |
| AmiriQuran.ttf | 100% | 100% | 75% | 0 |
| AmiriQuranColored.ttf | 100% | 100% | 75% | 0 |
| DigitalKhattIndoPak.otf | 89% | 96% | 55% | 0 |
| DigitalKhattV2.otf | 100% | 100% | 50% | 0 |
| font-arabic2.woff2 | 22% | 73% | 55% | 0 |
| font.ttf | 100% | 100% | 100% | 435 |
| Indopak Nastaleeq.ttf | 100% | 100% | 100% | 435 |
| KacstBook.ttf | 6% | 69% | 5% | 0 |
| Katibeh-Regular.ttf | 94% | 100% | 90% | 1 |
| KFGQPC Uthman Taha Naskh Regular.ttf | 17% | 73% | 35% | 29 |
| KFGQPC Uthmanic Script HAFS Regular.otf | 100% | 100% | 100% | 0 |
| KFGQPCNastaleeq-Regular.ttf | 100% | 100% | 100% | 0 |
| me_quran_volt_newmet.ttf | 100% | 100% | 65% | 0 |
| MUHAMMADI QURANIC FONT.ttf | 100% | 100% | 95% | 0 |
| NotoNaskhArabic-Regular.ttf | 100% | 100% | 100% | 0 |
| Scheherazade-Bold.ttf | 100% | 100% | 100% | 2 |
| Scheherazade-Regular.ttf | 100% | 100% | 100% | 2 |
| UthmanicHafs_V22.ttf | 100% | 96% | 100% | 0 |
| UthmanTN1.otf | 17% | 73% | 35% | 29 |

Score = share of that script's typical characters the font maps. It says nothing about the look of the font. A large private-use count means the font may need text in its own encoding.

## Q18. Are any of my font files duplicates or the same font in two files?

**Answer:** 2 duplicate group(s) found.

| Kind | Files |
|---|---|
| same file | AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf = font.ttf = Indopak Nastaleeq.ttf |
| same font | KFGQPC Uthman Taha Naskh Regular.ttf = UthmanTN1.otf |

## Q20. What CSS do I put on my page to use the chosen fonts?

**Answer:** CSS written to fonts.css: every @font-face now carries its unicode-range value (primary = its full character map, each fallback = only the characters it supplies). The per-font values for all fonts are in Q25.

```css
@font-face {
  font-family: 'Quran';
  src: url('fonts/Amiri-Regular.subset.woff2') format('woff2');
  unicode-range: U+0020-007E,U+00A0-017F,U+01E6-01E7,U+0237,U+02BB-02BC,U+02BE-02BF,U+02C6-02C7,U+02D8-02DD,U+0300-0308,U+030A,U+030C,U+0312,U+0315,U+0325-0328,U+0600-0604,U+0606-06FF,U+0750-077F,U+0890-0891,U+08A0,U+08AC,U+08B6-08BD,U+08D1,U+08E4-08FE,U+1E02-1E03,U+1E0A-1E11,U+1E1E-1E1F,U+1E24-1E25,U+1E28-1E2B,U+1E40-1E41,U+1E56-1E57,U+1E60-1E63,U+1E6A-1E6F,U+1E80-1E85,U+1E92-1E93,U+1E96-1E97,U+1EF2-1EF3,U+2000-2015,U+2018-2022,U+2024,U+2026,U+2028-2030,U+2032-2033,U+2038-203A,U+203E,U+2042,U+2044,U+204F,U+2070,U+2074-2079,U+20AC,U+2212-2213,U+2215,U+221A,U+25CC,U+2E41,U+FB50-FBC1,U+FBD3-FD3F,U+FD50-FD8F,U+FD92-FDC7,U+FDF0-FDFD,U+FE70-FE72,U+FE74,U+FE76-FEFC,U+FEFF,U+1EE00-1EE03,U+1EE05-1EE1F,U+1EE21-1EE22,U+1EE24,U+1EE27,U+1EE29-1EE32,U+1EE34-1EE37,U+1EE39,U+1EE3B,U+1EE42,U+1EE47,U+1EE49,U+1EE4B,U+1EE4D-1EE4F,U+1EE51-1EE52,U+1EE54,U+1EE57,U+1EE59,U+1EE5B,U+1EE5D,U+1EE5F,U+1EE61-1EE62,U+1EE64,U+1EE67-1EE6A,U+1EE6C-1EE72,U+1EE74-1EE77,U+1EE79-1EE7C,U+1EE7E,U+1EE80-1EE89,U+1EE8B-1EE9B,U+1EEA1-1EEA3,U+1EEA5-1EEA9,U+1EEAB-1EEBB,U+1EEF0-1EEF1;
  font-display: swap;
}
.quran { font-family: 'Quran', serif; direction: rtl; }
```

## Q21. Can I make the font files smaller by keeping only the characters I use?

**Answer:** Subset fonts written to the fonts folder. Use the same unicode-range value in your @font-face for the subset file (last column).

| Font | Before | After | File / note | unicode-range for the subset |
|---|---|---|---|---|
| Amiri-Regular.ttf | 592 KB | 39 KB | fonts/Amiri-Regular.subset.woff2 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0655,U+0670-0671 |

Some licences require renaming a modified font; check yours before publishing a subset.

## Q22. Which characters does my text use, and how often?

**Answer:** 10 lines, 920 characters, 46 unique (33 letter, 9 mark, 3 symbol/punctuation, 1 invisible/format).

| Char | Code | Name | Kind | Uses |
|---|---|---|---|---|
| ␣ | U+0020 | Space | invisible/format | 89 |
| ( | U+0028 | Left Parenthesis | symbol/punctuation | 1 |
| ) | U+0029 | Right Parenthesis | symbol/punctuation | 1 |
| ، | U+060C | Arabic Comma | symbol/punctuation | 11 |
| ء | U+0621 | Arabic Letter Hamza | letter | 1 |
| آ | U+0622 | Arabic Letter Alef With Madda Above | letter | 3 |
| أ | U+0623 | Arabic Letter Alef With Hamza Above | letter | 10 |
| إ | U+0625 | Arabic Letter Alef With Hamza Below | letter | 9 |
| ئ | U+0626 | Arabic Letter Yeh With Hamza Above | letter | 2 |
| ا | U+0627 | Arabic Letter Alef | letter | 51 |
| ب | U+0628 | Arabic Letter Beh | letter | 12 |
| ة | U+0629 | Arabic Letter Teh Marbuta | letter | 4 |
| ت | U+062A | Arabic Letter Teh | letter | 12 |
| ج | U+062C | Arabic Letter Jeem | letter | 4 |
| ح | U+062D | Arabic Letter Hah | letter | 12 |
| د | U+062F | Arabic Letter Dal | letter | 9 |
| ذ | U+0630 | Arabic Letter Thal | letter | 1 |
| ر | U+0631 | Arabic Letter Reh | letter | 20 |
| ز | U+0632 | Arabic Letter Zain | letter | 1 |
| س | U+0633 | Arabic Letter Seen | letter | 10 |
| ش | U+0634 | Arabic Letter Sheen | letter | 2 |
| ص | U+0635 | Arabic Letter Sad | letter | 6 |
| ض | U+0636 | Arabic Letter Dad | letter | 4 |
| ط | U+0637 | Arabic Letter Tah | letter | 4 |
| ع | U+0639 | Arabic Letter Ain | letter | 11 |
| غ | U+063A | Arabic Letter Ghain | letter | 4 |
| ◌ـ | U+0640 | Arabic Tatweel | mark | 4 |
| ف | U+0641 | Arabic Letter Feh | letter | 7 |
| ق | U+0642 | Arabic Letter Qaf | letter | 5 |
| ك | U+0643 | Arabic Letter Kaf | letter | 9 |
| ل | U+0644 | Arabic Letter Lam | letter | 62 |
| م | U+0645 | Arabic Letter Meem | letter | 39 |
| ن | U+0646 | Arabic Letter Noon | letter | 35 |
| ه | U+0647 | Arabic Letter Heh | letter | 21 |
| و | U+0648 | Arabic Letter Waw | letter | 24 |
| ى | U+0649 | Arabic Letter Alef Maksura | letter | 4 |
| ي | U+064A | Arabic Letter Yeh | letter | 29 |
| ◌ٌ | U+064C | Arabic Dammatan | mark | 5 |
| ◌ٍ | U+064D | Arabic Kasratan | mark | 2 |
| ◌َ | U+064E | Arabic Fatha | mark | 158 |
| ◌ُ | U+064F | Arabic Damma | mark | 41 |
| ◌ِ | U+0650 | Arabic Kasra | mark | 67 |
| ◌ّ | U+0651 | Arabic Shadda | mark | 34 |
| ◌ْ | U+0652 | Arabic Sukun | mark | 60 |
| ◌ٰ | U+0670 | Arabic Letter Superscript Alef | mark | 6 |
| ٱ | U+0671 | Arabic Letter Alef Wasla | letter | 14 |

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

## Q25. What is the unicode-range value to put for each font?

**Answer:** The unicode-range value for each of the 23 fonts is in the last column (whole font) and, with text given, in the second-to-last column (your text only).

Copy-paste the value after `unicode-range:` in the @font-face of that font. “Your text only” is the short value that limits the font to the characters your text uses (plus space and no-break space); “whole font” is the full value covering everything the font maps — use it when the font may see any text.

| Font | Ranges | Mapped code points | unicode-range (your text only) | unicode-range (whole font) |
|---|---|---|---|---|
| _PDMS_Saleem_QuranFont Regular.ttf | 110 | 599 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0-00C1,U+00C8,U+00CB,U+00CD-00CE,U+00D3-00D4,U+00D7,U+00D9,U+00E0,U+00E2,U+00F7,U+00F9,U+00FB-00FC,U+00FF,U+0131,U+0152-0153,U+0160-0161,U+0178,U+0192,U+02C6-02C7,U+060C,U+0611,U+0613,U+0615,U+061B,U+061F,U+0621-063A,U+0640-0657,U+0660-066A,U+066D-066E,U+0670-0672,U+0674,U+0679,U+067E,U+0686,U+0688,U+0691,U+0698,U+06A4,U+06A9-06AA,U+06AF,U+06BA,U+06BE,U+06C1,U+06CC,U+06D2,U+06D4-06ED,U+06F0-06F9,U+2006,U+200C-2010,U+2013-2014,U+2018-201A,U+201C-201E,U+2020-2022,U+2024,U+2026,U+2030,U+2039-203A,U+2122,U+2421,U+25CC,U+E000-E001,U+E003-E004,U+E00E-E022,U+E811-E818,U+E820-E82D,U+E832-E836,U+FB50-FB51,U+FB56-FB59,U+FB6A-FB6D,U+FB7A-FB7D,U+FB8A-FB8B,U+FB8E-FB95,U+FBFC-FBFD,U+FC08-FC0A,U+FC0E,U+FC10,U+FC12,U+FC31-FC32,U+FC3F-FC44,U+FC4E-FC50,U+FC58-FC59,U+FC5E-FC62,U+FC6A,U+FC6D-FC70,U+FC73-FC75,U+FC8E-FC8F,U+FC91,U+FC94-FC95,U+FC9C-FC9F,U+FCA1-FCA4,U+FCA6,U+FCA8,U+FCAA,U+FCAC,U+FCB0,U+FCC9-FCD5,U+FCD8,U+FCDA-FCDD,U+FCF2-FCF4,U+FD30,U+FD3C-FD3F,U+FD88,U+FDF2,U+FDFA-FDFB,U+FDFD,U+FE70-FE72,U+FE74,U+FE76-FE8C,U+FE8E-FEFC |
| Al Qalam Quran Majeed Web Regular.ttf | 117 | 618 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0-00C1,U+00C8,U+00CB,U+00CD-00CE,U+00D3-00D4,U+00D7,U+00D9,U+00E0,U+00E2,U+00F7,U+00F9,U+00FB-00FC,U+00FF,U+0131,U+0152-0153,U+0160-0161,U+0178,U+0192,U+02C6-02C7,U+060C,U+0610-0611,U+0613-0615,U+061B,U+061F,U+0621-063A,U+0640-065D,U+0660-066A,U+066D-066E,U+0670-0672,U+0674,U+0679,U+067C,U+067E,U+0681,U+0685-0686,U+0688-0689,U+0691,U+0693,U+0696,U+0698,U+069A,U+06A4,U+06A9-06AB,U+06AF,U+06BA,U+06BC,U+06BE,U+06C1,U+06C3,U+06CC-06CD,U+06D0,U+06D2,U+06D4-06E4,U+06E6-06ED,U+06F0-06F9,U+200C-2011,U+2013-2014,U+2018-201A,U+201C-201E,U+2020-2022,U+2024,U+2026,U+2030,U+2039-203A,U+2122,U+2421,U+25CC,U+E000-E001,U+E003-E004,U+E00E-E022,U+E811-E818,U+E820-E82D,U+E832-E836,U+FB50-FB51,U+FB56-FB59,U+FB6A-FB6D,U+FB7A-FB7D,U+FB8A-FB8B,U+FB8E-FB95,U+FBFC-FBFD,U+FC08-FC0A,U+FC0E,U+FC10,U+FC12,U+FC31-FC32,U+FC3F-FC44,U+FC4E-FC50,U+FC58-FC59,U+FC5E-FC62,U+FC6A,U+FC6D-FC70,U+FC73-FC75,U+FC8E-FC8F,U+FC91,U+FC94-FC95,U+FC9C-FC9F,U+FCA1-FCA4,U+FCA6,U+FCA8,U+FCAA,U+FCAC,U+FCB0,U+FCC9-FCD5,U+FCD8,U+FCDA-FCDD,U+FCF2-FCF4,U+FD30,U+FD3C-FD3F,U+FD88,U+FDF2,U+FDFA-FDFB,U+FDFD,U+FE70-FE72,U+FE74,U+FE76-FE8C,U+FE8E-FEFC |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | 98 | 835 | U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020,U+0028-0029,U+002D,U+02C6-02C7,U+060C,U+0610-0611,U+0613-0615,U+0617,U+061B,U+061F,U+0621-063A,U+0640-0657,U+065A,U+0660-066A,U+066D-066E,U+0670-0672,U+0674,U+0679,U+067C,U+067E,U+0681,U+0685-0686,U+0688-0689,U+0691,U+0693,U+0696,U+0698,U+069A,U+06A4,U+06A9-06AB,U+06BA,U+06BC,U+06BE,U+06C1,U+06C3,U+06CC-06CD,U+06D0,U+06D2,U+06D4-06ED,U+06F0-06F9,U+200C-2011,U+2013-2014,U+2421,U+25CC,U+E000-E001,U+E003-E004,U+E00E-E023,U+E811-E818,U+E820-E82D,U+E835-E836,U+F500-F61F,U+F631-F63E,U+F64A-F660,U+F662-F69A,U+F73A-F73C,U+FB50-FB51,U+FB56-FB59,U+FB6A-FB6D,U+FB7A-FB7D,U+FB8A-FB8B,U+FB8E-FB95,U+FBFC-FBFD,U+FC08-FC0A,U+FC0E,U+FC10,U+FC12,U+FC31-FC32,U+FC3F-FC44,U+FC4E-FC50,U+FC58-FC59,U+FC5E-FC62,U+FC6A,U+FC6D-FC70,U+FC73-FC75,U+FC8E-FC8F,U+FC91,U+FC94-FC95,U+FC9C-FC9F,U+FCA1-FCA4,U+FCA6,U+FCA8,U+FCAA,U+FCAC,U+FCB0,U+FCC9-FCD5,U+FCD8,U+FCDA-FCDD,U+FCF2-FCF4,U+FD30,U+FD3C-FD3F,U+FD88,U+FDF2,U+FDFA-FDFB,U+FDFD,U+FE70-FE72,U+FE74,U+FE76-FE8C,U+FE8E-FEFC |
| Amiri-Regular.ttf | 98 | 1,699 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0-017F,U+01E6-01E7,U+0237,U+02BB-02BC,U+02BE-02BF,U+02C6-02C7,U+02D8-02DD,U+0300-0308,U+030A,U+030C,U+0312,U+0315,U+0325-0328,U+0600-0604,U+0606-06FF,U+0750-077F,U+0890-0891,U+08A0,U+08AC,U+08B6-08BD,U+08D1,U+08E4-08FE,U+1E02-1E03,U+1E0A-1E11,U+1E1E-1E1F,U+1E24-1E25,U+1E28-1E2B,U+1E40-1E41,U+1E56-1E57,U+1E60-1E63,U+1E6A-1E6F,U+1E80-1E85,U+1E92-1E93,U+1E96-1E97,U+1EF2-1EF3,U+2000-2015,U+2018-2022,U+2024,U+2026,U+2028-2030,U+2032-2033,U+2038-203A,U+203E,U+2042,U+2044,U+204F,U+2070,U+2074-2079,U+20AC,U+2212-2213,U+2215,U+221A,U+25CC,U+2E41,U+FB50-FBC1,U+FBD3-FD3F,U+FD50-FD8F,U+FD92-FDC7,U+FDF0-FDFD,U+FE70-FE72,U+FE74,U+FE76-FEFC,U+FEFF,U+1EE00-1EE03,U+1EE05-1EE1F,U+1EE21-1EE22,U+1EE24,U+1EE27,U+1EE29-1EE32,U+1EE34-1EE37,U+1EE39,U+1EE3B,U+1EE42,U+1EE47,U+1EE49,U+1EE4B,U+1EE4D-1EE4F,U+1EE51-1EE52,U+1EE54,U+1EE57,U+1EE59,U+1EE5B,U+1EE5D,U+1EE5F,U+1EE61-1EE62,U+1EE64,U+1EE67-1EE6A,U+1EE6C-1EE72,U+1EE74-1EE77,U+1EE79-1EE7C,U+1EE7E,U+1EE80-1EE89,U+1EE8B-1EE9B,U+1EEA1-1EEA3,U+1EEA5-1EEA9,U+1EEAB-1EEBB,U+1EEF0-1EEF1 |
| AmiriQuran.ttf | 44 | 266 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0,U+00A2-00A3,U+00A5,U+00A9,U+00AB,U+00AE,U+00B0,U+00B7,U+00BB,U+00D7,U+00F7,U+0305,U+030A,U+0325,U+060C,U+0615,U+0617-061B,U+061E-061F,U+0621-063A,U+0640-0658,U+065C,U+0660-0669,U+066E-0671,U+067A,U+06A1,U+06BA,U+06CC,U+06D6-06ED,U+06F0-06F9,U+08F0-08F3,U+2000-200F,U+2013-2014,U+2018-2019,U+201C-201D,U+2022,U+2026,U+2028-202F,U+20AC,U+2212,U+25CC,U+FD3E-FD3F,U+FDFA,U+FDFD |
| AmiriQuranColored.ttf | 44 | 266 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0,U+00A2-00A3,U+00A5,U+00A9,U+00AB,U+00AE,U+00B0,U+00B7,U+00BB,U+00D7,U+00F7,U+0305,U+030A,U+0325,U+060C,U+0615,U+0617-061B,U+061E-061F,U+0621-063A,U+0640-0658,U+065C,U+0660-0669,U+066E-0671,U+067A,U+06A1,U+06BA,U+06CC,U+06D6-06ED,U+06F0-06F9,U+08F0-08F3,U+2000-200F,U+2013-2014,U+2018-2019,U+201C-201D,U+2022,U+2026,U+2028-202F,U+20AC,U+2212,U+25CC,U+FD3E-FD3F,U+FDFA,U+FDFD |
| DigitalKhattIndoPak.otf | 23 | 96 | U+0020,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+000A,U+0020,U+034F,U+0614-0615,U+0617,U+0621-063A,U+0640-0657,U+0660-0669,U+0670-0671,U+06D6,U+06D8-06DF,U+06E2,U+06E6,U+06E8-06E9,U+06ED,U+089C,U+08D5-08D7,U+08D9,U+08DB,U+08DD-08DF,U+08E2,U+08F0-08F2,U+200D |
| DigitalKhattV2.otf | 13 | 90 | U+0020,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+000A,U+0020,U+034F,U+0621-063A,U+0640-0655,U+065C,U+0660-0669,U+0670-0671,U+06D6-06E3,U+06E5-06E9,U+06EC-06ED,U+08F0-08F3,U+200D |
| font-arabic2.woff2 | 78 | 802 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0-00FF,U+0131,U+0141-0142,U+0152-0153,U+0160-0161,U+0178,U+017D-017E,U+0192,U+02C6-02C7,U+02C9,U+02D8-02DD,U+03A9,U+03C0,U+0600-0603,U+060B-0615,U+061B,U+061E-061F,U+0621-063A,U+0640-065E,U+0660-066D,U+0670-06D5,U+06EE-06FF,U+0750-076D,U+2002-2003,U+2009-200A,U+200C-2010,U+2013-2014,U+2018-201A,U+201C-201E,U+2020-2022,U+2026,U+202A-202E,U+2030,U+2039-203A,U+2044,U+20AC,U+2113,U+2122,U+2126,U+212E,U+2202,U+2206,U+220F,U+2211-2212,U+2215,U+2219-221A,U+221E,U+222B,U+2248,U+2260,U+2264-2265,U+25CA,U+25CC,U+274A,U+FB01-FB02,U+FB50-FBB1,U+FBD3-FBE9,U+FBFC-FBFF,U+FC31-FC32,U+FC43-FC44,U+FC5E-FC64,U+FC67,U+FC6A,U+FC70,U+FC86-FC87,U+FCCC,U+FCFB-FCFE,U+FD05-FD08,U+FD0D-FD10,U+FD17-FD1A,U+FD21-FD24,U+FD29-FD2C,U+FD3E-FD3F,U+FDF2,U+FDFA,U+FDFC,U+FE80-FEFC |
| font.ttf | 98 | 835 | U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020,U+0028-0029,U+002D,U+02C6-02C7,U+060C,U+0610-0611,U+0613-0615,U+0617,U+061B,U+061F,U+0621-063A,U+0640-0657,U+065A,U+0660-066A,U+066D-066E,U+0670-0672,U+0674,U+0679,U+067C,U+067E,U+0681,U+0685-0686,U+0688-0689,U+0691,U+0693,U+0696,U+0698,U+069A,U+06A4,U+06A9-06AB,U+06BA,U+06BC,U+06BE,U+06C1,U+06C3,U+06CC-06CD,U+06D0,U+06D2,U+06D4-06ED,U+06F0-06F9,U+200C-2011,U+2013-2014,U+2421,U+25CC,U+E000-E001,U+E003-E004,U+E00E-E023,U+E811-E818,U+E820-E82D,U+E835-E836,U+F500-F61F,U+F631-F63E,U+F64A-F660,U+F662-F69A,U+F73A-F73C,U+FB50-FB51,U+FB56-FB59,U+FB6A-FB6D,U+FB7A-FB7D,U+FB8A-FB8B,U+FB8E-FB95,U+FBFC-FBFD,U+FC08-FC0A,U+FC0E,U+FC10,U+FC12,U+FC31-FC32,U+FC3F-FC44,U+FC4E-FC50,U+FC58-FC59,U+FC5E-FC62,U+FC6A,U+FC6D-FC70,U+FC73-FC75,U+FC8E-FC8F,U+FC91,U+FC94-FC95,U+FC9C-FC9F,U+FCA1-FCA4,U+FCA6,U+FCA8,U+FCAA,U+FCAC,U+FCB0,U+FCC9-FCD5,U+FCD8,U+FCDA-FCDD,U+FCF2-FCF4,U+FD30,U+FD3C-FD3F,U+FD88,U+FDF2,U+FDFA-FDFB,U+FDFD,U+FE70-FE72,U+FE74,U+FE76-FE8C,U+FE8E-FEFC |
| Indopak Nastaleeq.ttf | 98 | 835 | U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020,U+0028-0029,U+002D,U+02C6-02C7,U+060C,U+0610-0611,U+0613-0615,U+0617,U+061B,U+061F,U+0621-063A,U+0640-0657,U+065A,U+0660-066A,U+066D-066E,U+0670-0672,U+0674,U+0679,U+067C,U+067E,U+0681,U+0685-0686,U+0688-0689,U+0691,U+0693,U+0696,U+0698,U+069A,U+06A4,U+06A9-06AB,U+06BA,U+06BC,U+06BE,U+06C1,U+06C3,U+06CC-06CD,U+06D0,U+06D2,U+06D4-06ED,U+06F0-06F9,U+200C-2011,U+2013-2014,U+2421,U+25CC,U+E000-E001,U+E003-E004,U+E00E-E023,U+E811-E818,U+E820-E82D,U+E835-E836,U+F500-F61F,U+F631-F63E,U+F64A-F660,U+F662-F69A,U+F73A-F73C,U+FB50-FB51,U+FB56-FB59,U+FB6A-FB6D,U+FB7A-FB7D,U+FB8A-FB8B,U+FB8E-FB95,U+FBFC-FBFD,U+FC08-FC0A,U+FC0E,U+FC10,U+FC12,U+FC31-FC32,U+FC3F-FC44,U+FC4E-FC50,U+FC58-FC59,U+FC5E-FC62,U+FC6A,U+FC6D-FC70,U+FC73-FC75,U+FC8E-FC8F,U+FC91,U+FC94-FC95,U+FC9C-FC9F,U+FCA1-FCA4,U+FCA6,U+FCA8,U+FCAA,U+FCAC,U+FCB0,U+FCC9-FCD5,U+FCD8,U+FCDA-FCDD,U+FCF2-FCF4,U+FD30,U+FD3C-FD3F,U+FD88,U+FDF2,U+FDFA-FDFB,U+FDFD,U+FE70-FE72,U+FE74,U+FE76-FE8C,U+FE8E-FEFC |
| KacstBook.ttf | 21 | 203 | U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652 | U+0020,U+060C,U+061B,U+061F,U+0621-063A,U+0640-0652,U+0660-066A,U+066D,U+06F9,U+FC5E-FC62,U+FD3E-FD3F,U+FDF2,U+FE70,U+FE72,U+FE74,U+FE76,U+FE78,U+FE7A,U+FE7C,U+FE7E,U+FE80-FEFC |
| Katibeh-Regular.ttf | 182 | 982 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0000,U+000D,U+0020-007E,U+00A0-0148,U+014A-017E,U+0192,U+01FC-01FF,U+0218-021B,U+0237,U+02C6-02C7,U+02D8-02DD,U+0300-0304,U+0306-0308,U+030A-030C,U+0312,U+0326-0328,U+0335-0338,U+0394,U+03A9,U+03BC,U+03C0,U+0600-0604,U+0606-060C,U+060E-0617,U+061B,U+061F-0656,U+0658-0673,U+0675-06BE,U+06C1-06E4,U+06E6-06FF,U+0750-077F,U+08A0,U+08A2-08AB,U+08E4-08E9,U+08F0-08F6,U+1E80-1E85,U+1EF2-1EF3,U+200C-200F,U+2013-2014,U+2018-201A,U+201C-201E,U+2020-2022,U+2026,U+202A-202E,U+2030,U+2039-203A,U+2044,U+20A3-20A4,U+20AC,U+2113,U+2122,U+2126,U+212E,U+2153-2154,U+215B-215E,U+2202,U+2206,U+220F,U+2211-2212,U+221A,U+221E,U+222B,U+2248,U+2260,U+2264-2265,U+25A0-25A3,U+25C7-25CA,U+25EF,U+F8FF,U+FB01-FB02,U+FB51,U+FB53-FB55,U+FB57-FB59,U+FB5B-FB5D,U+FB5F-FB61,U+FB63-FB65,U+FB67-FB69,U+FB6B-FB6D,U+FB6F-FB71,U+FB73-FB75,U+FB77-FB79,U+FB7B-FB7D,U+FB7F-FB81,U+FB83,U+FB85,U+FB87,U+FB89,U+FB8B,U+FB8D,U+FB8F-FB91,U+FB93-FB95,U+FB97-FB99,U+FB9B-FB9D,U+FB9F,U+FBA1-FBA3,U+FBA7-FBA9,U+FBAB-FBAD,U+FBAF,U+FBB1-FBBF,U+FBC1,U+FBD4-FBD6,U+FBD8,U+FBDA,U+FBDC,U+FBDF,U+FBE1,U+FBE3,U+FBE5-FBE9,U+FBFD-FBFF,U+FC18,U+FC1F,U+FC21,U+FC2A,U+FC3B,U+FC3D,U+FC40,U+FC42-FC43,U+FC49,U+FC53,U+FC5B-FC5D,U+FC81,U+FC83,U+FC86,U+FC90,U+FCAA,U+FCB0,U+FCB3,U+FCBB,U+FCC7,U+FCCA,U+FCCC-FCCD,U+FCD1,U+FCD9,U+FCEB,U+FCF5,U+FCF7,U+FCFB,U+FCFF,U+FD05,U+FD0E-FD0F,U+FD13,U+FD17,U+FD1B,U+FD21,U+FD2A-FD2B,U+FD3C-FD3F,U+FDFC,U+FE82,U+FE84,U+FE86,U+FE88,U+FE8A-FE8C,U+FE8E,U+FE90-FE92,U+FE94,U+FE96-FE98,U+FE9A-FE9C,U+FE9E-FEA0,U+FEA2-FEA4,U+FEA6-FEA8,U+FEAA,U+FEAC,U+FEAE,U+FEB0,U+FEB2-FEB4,U+FEB6-FEB8,U+FEBA-FEBC,U+FEBE-FEC0,U+FEC2-FEC4,U+FEC6-FEC8,U+FECA-FECC,U+FECE-FED0,U+FED2-FED4,U+FED6-FED8,U+FEDA-FEDC,U+FEDE-FEE0,U+FEE2-FEE4,U+FEE6-FEE8,U+FEEA-FEEC,U+FEEE,U+FEF0,U+FEF2-FEFE |
| KFGQPC Uthman Taha Naskh Regular.ttf | 89 | 293 | U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670 | U+0020-003E,U+005B-005D,U+007B,U+007D,U+00AB,U+00B0,U+00B6-00B7,U+00BB,U+00D7,U+00F7,U+0601,U+060C,U+0610-0613,U+061B,U+061E-061F,U+0621-063A,U+0640-0655,U+0660-066A,U+066E,U+0670,U+0679,U+067E,U+0686,U+0688,U+0691,U+0698,U+06A9,U+06AF,U+06BA,U+06BE,U+06C1,U+06CC,U+06D2,U+06F0-06F9,U+200C-200F,U+2018-2019,U+201C-201D,U+2039-203A,U+F00A-F026,U+FB57-FB59,U+FB67-FB69,U+FB7B-FB7D,U+FB89,U+FB8B,U+FB8D,U+FB8F-FB91,U+FB93-FB95,U+FB9F,U+FBA7-FBA9,U+FBAF,U+FBE8-FBE9,U+FD3E-FD3F,U+FDF2,U+FDFA,U+FE82,U+FE84,U+FE86,U+FE88,U+FE8A-FE8C,U+FE8E,U+FE90-FE92,U+FE94,U+FE96-FE98,U+FE9A-FE9C,U+FE9E-FEA0,U+FEA2-FEA4,U+FEA6-FEA8,U+FEAA,U+FEAC,U+FEAE,U+FEB0,U+FEB2-FEB4,U+FEB6-FEB8,U+FEBA-FEBC,U+FEBE-FEC0,U+FEC2-FEC4,U+FEC6-FEC8,U+FECA-FECC,U+FECE-FED0,U+FED2-FED4,U+FED6-FED8,U+FEDA-FEDC,U+FEDE-FEE0,U+FEE2-FEE4,U+FEE6-FEE8,U+FEEA-FEEC,U+FEEE,U+FEF0,U+FEF2-FEFC |
| KFGQPC Uthmanic Script HAFS Regular.otf | 4 | 271 | U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020,U+0030-0039,U+0600-06FF,U+200C-200F |
| KFGQPCNastaleeq-Regular.ttf | 8 | 411 | U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020,U+0030-0039,U+0600-06FF,U+200C-200F,U+FD30-FD3B,U+FD50-FD8F,U+FD92-FDC7,U+FDF0-FDF9 |
| me_quran_volt_newmet.ttf | 36 | 275 | U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0000,U+000D,U+0020,U+0305,U+036D-036F,U+060C,U+061B,U+061F,U+0621-063A,U+0640-065B,U+065F-066A,U+066D,U+0670-0671,U+06D6-06ED,U+200C-200F,U+FB50-FB51,U+FC31-FC32,U+FC42,U+FC45-FC47,U+FC6A-FC6B,U+FC6D,U+FC70,U+FC86-FC87,U+FC91-FC92,U+FC94,U+FC9C-FC9D,U+FC9F,U+FCA1-FCA4,U+FCA6,U+FCC9-FCCC,U+FCCE-FCD0,U+FCD2-FCD5,U+FCDA-FCDD,U+FD3E-FD3F,U+FDF2,U+FE80-FEFC |
| MUHAMMADI QURANIC FONT.ttf | 150 | 999 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0001,U+0020-007E,U+00A0-00AC,U+00AE-00B4,U+00B6,U+00B8-017F,U+0192,U+01FA-01FF,U+0218-0219,U+02BC,U+02C6-02C7,U+02D8-02DD,U+0323,U+0326,U+060C,U+061B,U+061F,U+0621-063A,U+0640-0657,U+0660-066B,U+066D,U+0670-06ED,U+06F0-06FE,U+1E0C-1E0D,U+1E24-1E25,U+1E62-1E63,U+1E6C-1E6D,U+1E80-1E85,U+1E92,U+1EF2-1EF3,U+200C-200F,U+2013-2014,U+2018-201A,U+201C-201E,U+2020-2022,U+2026,U+2030,U+2039-203A,U+2074,U+20AC,U+2122,U+2212,U+2215,U+25CC,U+FB00-FB04,U+FB51,U+FB53-FB55,U+FB57-FB59,U+FB5B-FB5D,U+FB5F-FB61,U+FB63-FB65,U+FB68-FB69,U+FB6B-FB6D,U+FB6F-FB71,U+FB73-FB75,U+FB77-FB79,U+FB7B-FB7D,U+FB7F-FB81,U+FB83,U+FB85,U+FB87,U+FB89,U+FB8B,U+FB8D,U+FB8F-FB91,U+FB93-FB95,U+FB97-FB99,U+FB9F,U+FBA1,U+FBA5,U+FBA7-FBA9,U+FBAB-FBAD,U+FBAF,U+FBB1,U+FBD4-FBD6,U+FBD8,U+FBDA,U+FBDC,U+FBDF,U+FBE1,U+FBE3,U+FBE5,U+FBE8-FBE9,U+FBFD-FC25,U+FC29-FC37,U+FC3B-FC44,U+FC48-FC5A,U+FC64-FC7B,U+FC80-FC88,U+FC8A-FC8F,U+FC91-FCB7,U+FCBA-FCC3,U+FCC7-FCD8,U+FCDA-FCDE,U+FCE0,U+FCE2,U+FCE4,U+FCE6,U+FCEB-FCEC,U+FCEF,U+FCF1,U+FCFB-FCFE,U+FD05-FD10,U+FD17-FD1A,U+FD21-FD24,U+FD29-FD30,U+FD3E-FD3F,U+FD86,U+FD88,U+FD8A,U+FD8D,U+FD8F,U+FDB5,U+FDBA,U+FDF2,U+FE82,U+FE84,U+FE86,U+FE88,U+FE8A-FE8C,U+FE8E,U+FE90-FE92,U+FE94,U+FE96-FE98,U+FE9A-FE9C,U+FE9E-FEA0,U+FEA2-FEA4,U+FEA6-FEA8,U+FEAA,U+FEAC,U+FEAE,U+FEB0,U+FEB2-FEB4,U+FEB6-FEB8,U+FEBA-FEBC,U+FEBE-FEC0,U+FEC2-FEC4,U+FEC6-FEC8,U+FECA-FECC,U+FECE-FED0,U+FED2-FED4,U+FED6-FED8,U+FEDA-FEDC,U+FEDE-FEE0,U+FEE2-FEE4,U+FEE6-FEEC,U+FEEE,U+FEF0,U+FEF2,U+FEF5-FEFC |
| NotoNaskhArabic-Regular.ttf | 28 | 1,122 | U+0020,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0000,U+000D,U+0020-0021,U+002C,U+002E,U+0030-003A,U+00A0,U+00AB,U+00BB,U+0600-0604,U+0606-061B,U+061E-06FF,U+0750-077F,U+08A0,U+08A2-08AC,U+08E4-08FE,U+200B-2011,U+204F,U+25CC,U+2E41,U+FB50-FBC1,U+FBD3-FD3F,U+FD50-FD8F,U+FD92-FDC7,U+FDF0-FDFD,U+FE70-FE74,U+FE76-FEFC,U+FEFF |
| Scheherazade-Bold.ttf | 38 | 629 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+0160-0161,U+0178,U+017D-017E,U+0192,U+02C6-02C7,U+02C9,U+02DA,U+02DC,U+0600-061C,U+061E-06FF,U+0750-077F,U+08A0-08B4,U+08B6-08B7,U+08B9-08BD,U+08E3-08FF,U+2000-2015,U+2018-201A,U+201C-201E,U+2020-2022,U+2026-2030,U+2039-203A,U+2060,U+2066-2069,U+206C-206D,U+20AC,U+2122,U+2212,U+2219-221A,U+25CC,U+F130-F131,U+FD3E-FD3F,U+FDF2,U+FDFC,U+FEFF |
| Scheherazade-Regular.ttf | 38 | 629 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+0160-0161,U+0178,U+017D-017E,U+0192,U+02C6-02C7,U+02C9,U+02DA,U+02DC,U+0600-061C,U+061E-06FF,U+0750-077F,U+08A0-08B4,U+08B6-08B7,U+08B9-08BD,U+08E3-08FF,U+2000-2015,U+2018-201A,U+201C-201E,U+2020-2022,U+2026-2030,U+2039-203A,U+2060,U+2066-2069,U+206C-206D,U+20AC,U+2122,U+2212,U+2219-221A,U+25CC,U+F130-F131,U+FD3E-FD3F,U+FDF2,U+FDFC,U+FEFF |
| UthmanicHafs_V22.ttf | 12 | 608 | U+0020,U+0028-0029,U+00A0,U+060C,U+0621,U+0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671 | U+0020,U+0028-0029,U+0030-0039,U+005B,U+005D,U+00A0,U+0600-0621,U+0623-06FF,U+200C-200F,U+25CC,U+FC00-FD1D,U+FD50-FD7D |
| UthmanTN1.otf | 89 | 293 | U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670 | U+0020-003E,U+005B-005D,U+007B,U+007D,U+00AB,U+00B0,U+00B6-00B7,U+00BB,U+00D7,U+00F7,U+0601,U+060C,U+0610-0613,U+061B,U+061E-061F,U+0621-063A,U+0640-0655,U+0660-066A,U+066E,U+0670,U+0679,U+067E,U+0686,U+0688,U+0691,U+0698,U+06A9,U+06AF,U+06BA,U+06BE,U+06C1,U+06CC,U+06D2,U+06F0-06F9,U+200C-200F,U+2018-2019,U+201C-201D,U+2039-203A,U+F00A-F026,U+FB57-FB59,U+FB67-FB69,U+FB7B-FB7D,U+FB89,U+FB8B,U+FB8D,U+FB8F-FB91,U+FB93-FB95,U+FB9F,U+FBA7-FBA9,U+FBAF,U+FBE8-FBE9,U+FD3E-FD3F,U+FDF2,U+FDFA,U+FE82,U+FE84,U+FE86,U+FE88,U+FE8A-FE8C,U+FE8E,U+FE90-FE92,U+FE94,U+FE96-FE98,U+FE9A-FE9C,U+FE9E-FEA0,U+FEA2-FEA4,U+FEA6-FEA8,U+FEAA,U+FEAC,U+FEAE,U+FEB0,U+FEB2-FEB4,U+FEB6-FEB8,U+FEBA-FEBC,U+FEBE-FEC0,U+FEC2-FEC4,U+FEC6-FEC8,U+FECA-FECC,U+FECE-FED0,U+FED2-FED4,U+FED6-FED8,U+FEDA-FEDC,U+FEDE-FEE0,U+FEE2-FEE4,U+FEE6-FEE8,U+FEEA-FEEC,U+FEEE,U+FEF0,U+FEF2-FEFC |

```css
/* _PDMS_Saleem_QuranFont Regular.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* Al Qalam Quran Majeed Web Regular.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf — your text only (11 ranges) */
unicode-range: U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* Amiri-Regular.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* AmiriQuran.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* AmiriQuranColored.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* DigitalKhattIndoPak.otf — your text only (9 ranges) */
unicode-range: U+0020,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* DigitalKhattV2.otf — your text only (9 ranges) */
unicode-range: U+0020,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* font-arabic2.woff2 — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* font.ttf — your text only (11 ranges) */
unicode-range: U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* Indopak Nastaleeq.ttf — your text only (11 ranges) */
unicode-range: U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* KacstBook.ttf — your text only (9 ranges) */
unicode-range: U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652;

/* Katibeh-Regular.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* KFGQPC Uthman Taha Naskh Regular.ttf — your text only (11 ranges) */
unicode-range: U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670;

/* KFGQPC Uthmanic Script HAFS Regular.otf — your text only (10 ranges) */
unicode-range: U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* KFGQPCNastaleeq-Regular.ttf — your text only (10 ranges) */
unicode-range: U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* me_quran_volt_newmet.ttf — your text only (10 ranges) */
unicode-range: U+0020,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* MUHAMMADI QURANIC FONT.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* NotoNaskhArabic-Regular.ttf — your text only (11 ranges) */
unicode-range: U+0020,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* Scheherazade-Bold.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* Scheherazade-Regular.ttf — your text only (12 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* UthmanicHafs_V22.ttf — your text only (13 ranges) */
unicode-range: U+0020,U+0028-0029,U+00A0,U+060C,U+0621,U+0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670-0671;

/* UthmanTN1.otf — your text only (11 ranges) */
unicode-range: U+0020,U+0028-0029,U+060C,U+0621-0623,U+0625-062A,U+062C-062D,U+062F-0637,U+0639-063A,U+0640-064A,U+064C-0652,U+0670;
```
