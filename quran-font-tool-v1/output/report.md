# Font and text report

9 text line(s) from input/sample.txt, 23 Arabic font(s) from /tmp/pkg/quran-font-tool/fonts. Skipped: fontawesome-webfont.woff2 (no Arabic letters).

## Q1. Does each font cover my text, and which characters or lines break?

**Answer:** 18 of 23 fonts cover every line. Fully covering: _PDMS_Saleem_QuranFont Regular.ttf, Al Qalam Quran Majeed Web Regular.ttf, AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf, Amiri-Regular.ttf, AmiriQuran.ttf, AmiriQuranColored.ttf ….

| Font | Rating | Characters covered | Lines fully covered | Missing characters (× uses) |
|---|---|---|---|---|
| Amiri-Regular.ttf | Full | 100.00% | 9/9 | — |
| AmiriQuran.ttf | Full | 100.00% | 9/9 | — |
| AmiriQuranColored.ttf | Full | 100.00% | 9/9 | — |
| MUHAMMADI QURANIC FONT.ttf | Full | 100.00% | 9/9 | — |
| NotoNaskhArabic-Regular.ttf | Full | 100.00% | 9/9 | — |
| UthmanicHafs_V22.ttf | Full (via decomposition) | 100.00% | 9/9 | — |
| Scheherazade-Bold.ttf | Full | 100.00% | 9/9 | — |
| Scheherazade-Regular.ttf | Full | 100.00% | 9/9 | — |
| _PDMS_Saleem_QuranFont Regular.ttf | Full | 100.00% | 9/9 | — |
| Katibeh-Regular.ttf | Full | 100.00% | 9/9 | — |
| Al Qalam Quran Majeed Web Regular.ttf | Full | 100.00% | 9/9 | — |
| font-arabic2.woff2 | Full | 100.00% | 9/9 | — |
| KFGQPC Uthmanic Script HAFS Regular.otf | Full | 100.00% | 9/9 | — |
| KFGQPCNastaleeq-Regular.ttf | Full | 100.00% | 9/9 | — |
| me_quran_volt_newmet.ttf | Full | 100.00% | 9/9 | — |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | Full | 100.00% | 9/9 | — |
| font.ttf | Full | 100.00% | 9/9 | — |
| Indopak Nastaleeq.ttf | Full | 100.00% | 9/9 | — |
| DigitalKhattV2.otf | Partial | 99.76% | 8/9 | ، U+060C×1 |
| DigitalKhattIndoPak.otf | Partial | 99.76% | 8/9 | ، U+060C×1 |
| KFGQPC Uthman Taha Naskh Regular.ttf | Poor | 96.61% | 3/9 | ٱ U+0671×14 |
| UthmanTN1.otf | Poor | 96.61% | 3/9 | ٱ U+0671×14 |
| KacstBook.ttf | Poor | 95.16% | 3/9 | ٱ U+0671×14  ٰ U+0670×6 |

## Q2. Which fonts are best for my text, in order?

**Answer:** Top: Amiri-Regular.ttf, then AmiriQuran.ttf, AmiriQuranColored.ttf. (18 fonts tie on coverage.)

| # | Font | Rating | Lines covered | Script fit |
|---|---|---|---|---|
| 1 | Amiri-Regular.ttf | Full | 9/9 | 100% |
| 2 | AmiriQuran.ttf | Full | 9/9 | 100% |
| 3 | AmiriQuranColored.ttf | Full | 9/9 | 100% |
| 4 | MUHAMMADI QURANIC FONT.ttf | Full | 9/9 | 100% |
| 5 | NotoNaskhArabic-Regular.ttf | Full | 9/9 | 100% |

18 fonts tie on coverage; the order among them follows the tie-breaks below, so judge the look in Q11. Ranking: lines fully covered, fewest missing characters, fewest glyph problems (Q8), fit with the detected script (Uthmani), then fewest private-use glyphs.

## Q3. Which missing characters can a font still build from parts (decomposition)?

**Answer:** 1 font(s) lack a character but have its parts.

| Font | Missing | Built from | Uses |
|---|---|---|---|
| UthmanicHafs_V22.ttf | آ U+0622 | ا U+0627 + ٓ U+0653 | 1 |

This works only if the font positions the combining mark correctly: check it in Q11.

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
| U+0652 | standard sukun | 28 |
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
| NotoNaskhArabic-Regular.ttf | — | — | yes | yes |
| UthmanicHafs_V22.ttf | — | — | yes | yes |
| Scheherazade-Bold.ttf | — | — | yes | yes |
| Scheherazade-Regular.ttf | — | — | yes | yes |
| _PDMS_Saleem_QuranFont Regular.ttf | — | — | yes | yes |
| Katibeh-Regular.ttf | — | — | yes | yes |
| Al Qalam Quran Majeed Web Regular.ttf | — | — | yes | yes |
| font-arabic2.woff2 | — | — | yes | yes |
| KFGQPC Uthmanic Script HAFS Regular.otf | — | — | yes | NO |
| KFGQPCNastaleeq-Regular.ttf | — | — | yes | NO |
| me_quran_volt_newmet.ttf | — | — | yes | NO |
| AlQuran-IndoPak-by-QuranWBW.v.4.2.2-WL.ttf | — | — | yes | NO |
| font.ttf | — | — | yes | NO |
| Indopak Nastaleeq.ttf | — | — | yes | NO |
| DigitalKhattV2.otf | ب U+0628 ٱ U+0671 ن U+0646 إ U+0625 ت U+062A ق U+0642 ذ U+0630 أ U+0623 غ U+063A ض U+0636 آ U+0622 ئ U+0626 ف U+0641 ج U+062C | — | yes | NO |
| DigitalKhattIndoPak.otf | ب U+0628 ٱ U+0671 ن U+0646 إ U+0625 ت U+062A ق U+0642 ذ U+0630 أ U+0623 غ U+063A ض U+0636 آ U+0622 ئ U+0626 ف U+0641 ج U+062C | — | yes | NO |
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

**Answer:** CSS written to fonts.css (primary font plus fallbacks limited by unicode-range).

```css
@font-face {
  font-family: 'Quran';
  src: url('fonts/Amiri-Regular.ttf') format('truetype');
  font-display: swap;
}
.quran { font-family: 'Quran', serif; direction: rtl; }
```

## Q21. Can I make the font files smaller by keeping only the characters I use?

**Answer:** Not run. Add --subset to create .woff2 files with only your characters.

| Font | Current size |
|---|---|
| Amiri-Regular.ttf | 592 KB |

## Q22. Which characters does my text use, and how often?

**Answer:** 9 lines, 451 characters, 39 unique (29 letter, 8 mark, 1 invisible/format, 1 symbol/punctuation).

| Char | Code | Name | Kind | Uses |
|---|---|---|---|---|
| ␣ | U+0020 | Space | invisible/format | 38 |
| ، | U+060C | Arabic Comma | symbol/punctuation | 1 |
| آ | U+0622 | Arabic Letter Alef With Madda Above | letter | 1 |
| أ | U+0623 | Arabic Letter Alef With Hamza Above | letter | 2 |
| إ | U+0625 | Arabic Letter Alef With Hamza Below | letter | 6 |
| ئ | U+0626 | Arabic Letter Yeh With Hamza Above | letter | 1 |
| ا | U+0627 | Arabic Letter Alef | letter | 15 |
| ب | U+0628 | Arabic Letter Beh | letter | 5 |
| ت | U+062A | Arabic Letter Teh | letter | 7 |
| ج | U+062C | Arabic Letter Jeem | letter | 2 |
| ح | U+062D | Arabic Letter Hah | letter | 5 |
| د | U+062F | Arabic Letter Dal | letter | 4 |
| ذ | U+0630 | Arabic Letter Thal | letter | 1 |
| ر | U+0631 | Arabic Letter Reh | letter | 13 |
| س | U+0633 | Arabic Letter Seen | letter | 5 |
| ص | U+0635 | Arabic Letter Sad | letter | 2 |
| ض | U+0636 | Arabic Letter Dad | letter | 2 |
| ط | U+0637 | Arabic Letter Tah | letter | 2 |
| ع | U+0639 | Arabic Letter Ain | letter | 7 |
| غ | U+063A | Arabic Letter Ghain | letter | 2 |
| ◌ـ | U+0640 | Arabic Tatweel | mark | 4 |
| ف | U+0641 | Arabic Letter Feh | letter | 2 |
| ق | U+0642 | Arabic Letter Qaf | letter | 1 |
| ك | U+0643 | Arabic Letter Kaf | letter | 5 |
| ل | U+0644 | Arabic Letter Lam | letter | 35 |
| م | U+0645 | Arabic Letter Meem | letter | 21 |
| ن | U+0646 | Arabic Letter Noon | letter | 17 |
| ه | U+0647 | Arabic Letter Heh | letter | 13 |
| و | U+0648 | Arabic Letter Waw | letter | 10 |
| ى | U+0649 | Arabic Letter Alef Maksura | letter | 3 |
| ي | U+064A | Arabic Letter Yeh | letter | 15 |
| ◌ٍ | U+064D | Arabic Kasratan | mark | 1 |
| ◌َ | U+064E | Arabic Fatha | mark | 71 |
| ◌ُ | U+064F | Arabic Damma | mark | 14 |
| ◌ِ | U+0650 | Arabic Kasra | mark | 49 |
| ◌ّ | U+0651 | Arabic Shadda | mark | 21 |
| ◌ْ | U+0652 | Arabic Sukun | mark | 28 |
| ◌ٰ | U+0670 | Arabic Letter Superscript Alef | mark | 6 |
| ٱ | U+0671 | Arabic Letter Alef Wasla | letter | 14 |

## Q23. Which script is my text: Uthmani, Imlaei or IndoPak?

**Answer:** Uthmani (weak: only a few lines).

| Line type | Lines |
|---|---|
| uthmani | 6 |
| imlaei-like | 3 |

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
