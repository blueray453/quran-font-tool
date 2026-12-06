# Quran font tool (`qtool`) 2.2

One program that answers the practical questions about Arabic and Qur'anic **fonts**, your **text**, the **reference Qur'an texts**, and the three **together**. Every result is a **question followed by its answer**. The report has four tabs, and every check lives in exactly one of them:

| Tab | Ids | About | Needs |
|---|---|---|---|
| **Fonts** | F1–F8 | the font files: identity and duplicates, provenance and licence, script compatibility and encoding model, Qur'anic marks, shaping, technical format, vertical metrics (x-height, cap height, ascender, descender, line gap, line height), advance widths and kerning | fonts only |
| **Text** | T1–T4 | your text: what is wrong with it, which script and which verses, every Unicode point; the reference Qur'an texts and how their scripts differ | text (T1–T3) / reference texts (T4) |
| **Fonts × Text** | C1–C7 | the fonts against your text: ranked list of **all** fonts, which characters/lines are not rendered, font combination, `@font-face`, whole-Qur'an coverage per script, and how much width and line height each font needs for your text | fonts + text (C1–C5, C7) / + references (C6) |
| **Variable fonts** | V1 | interactive view of every variable font: axes with min / default / max, sliders, named instances, live preview, **Copy CSS** (the tab appears only when there is a variable font) | variable fonts |

## Quick start

1. Python 3.9+ and the libraries: `pip install -r requirements.txt` (`uharfbuzz` is recommended, see Notes).
2. Fonts go in `fonts/` (`.ttf .otf .woff .woff2`, subfolders are searched). Your text goes in `input/` (`.json` or `.txt`). Reference Qur'an texts go in `references/` (`.json`).
3. Run: `sh run.sh` / double-click `run.bat` / `python3 qtool.py`
4. Open `output/report.html`.

The package ships with 25 font files (24 have Arabic, one of them variable; the icon font is skipped), your `input/arabic-lines.json` (302 duas, group key `dua`) and `references/imlaei-script-ayah-by-ayah.json` (6,236 verses, Imlaei). The report in `output/` was made from them and is overwritten on every run.

## Giving it text

The first source that is given wins, and the report header always says which one was used.

```
python qtool.py --json my.json                    # {"id": {"id":..,"text":..}, ...} or a list of such objects
python qtool.py --json my.json --text-key text --id-key id --group-key dua
python qtool.py --text-file verses.txt            # one line per verse; "ID<TAB>text" keeps your own IDs
python qtool.py --text "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَـٰلَمِينَ"
jq -r '.[] | [.id,.text] | @tsv' lines.json | python qtool.py      # stdin, IDs kept
python qtool.py                                   # nothing given: every input/*.json and input/*.txt
```

The line ID is the entry's own key (`d001:1`, `1:1`) unless you pass `--id-key`. Every issue, failing character and failing line in the report is traced back to that ID. Your file is never modified.

## Giving it Qur'an reference texts

```
python qtool.py --refs references/                # a folder of Quran JSON files (this is also the default)
python qtool.py --refs imlaei.json --refs uthmani.json --refs indopak.json
python qtool.py --no-refs                         # ignore references/
```

A reference is a JSON object `{"1:1": {"verse_key": "1:1", "text": "…"}, …}` (or a list). The script (Imlaei / Uthmani / IndoPak) is read from the file name, or from an optional `references/manifest.json` (`{"references":[{"file":"x.json","script":"uthmani","label":"…","source":"…"}]}`), or detected from the text. With references the tool:

* **identifies which of your lines are Qur'anic verses** (T2): exact, same consonants (marks or spelling differ), your line is part of a verse, your line quotes verses, or a near match with different letters (a possible typo), with the differing words highlighted;
* flags deviations in **T1** (marks/spelling = note, different letters = warning);
* describes the references and **compares scripts verse by verse** when you give two or more (T4, `verse_differences.csv`);
* rates every font (Full / Full via decomposition / Near-full / Partial / Poor) on the **whole Qur'an in each script** (C6, `quran_coverage.csv`) and shows a chip per script on every font card.

## What you get

* **C1** ranks *all* fonts with a transparent 0–100 score. Each card shows lines of your text in that font (characters it cannot draw are red), a failure strip, sub-scores and six answers.
* **C2 / C3**: the same facts from the character side (a character × font grid) and from the line side.
* **T1**: everything wrong with the text, with severity, line IDs and the problems highlighted in context.
* **F1**: file name vs internal name, name-table fields, table sizes, checksum, duplicates. **F2**: designer, manufacturer, dates, licence signal. **F6**: outlines, colour tables, variable axes, cmap tables, shaping-only glyphs, claimed vs actual Unicode ranges.
* Files next to the report: `fonts.csv`, `characters.csv`, `line_matches.csv`, `quran_coverage.csv`, `verse_differences.csv` (spreadsheets) and `fonts.css` (an `@font-face` with `unicode-range` per font, best first).

## The score (C1)

Nothing is dropped before scoring. Arabic letters, Arabic marks & signs and non-Arabic characters (Latin, digits, punctuation, symbols) each get their own coverage sub-score, weighted by how often your text uses them.

| Part | Weight |
|---|---|
| Arabic letters rendered | 30 |
| Arabic marks & signs rendered | 22 |
| Non-Arabic characters rendered | 12 |
| Lines rendered completely | 16 |
| Glyph health | 5 |
| Shaping and mark positioning | 10 |
| Fit with the script of your lines | 5 |

Change it with `--weights letters=40,other=5,...`. A part your text never uses is dropped and the rest are rescaled.

## Colour key

Red = not rendered / problem, yellow = warning or fallback, blue = note, green = fine, violet / magenta = Uthmani / IndoPak signs. The same colours are used on characters inside your text, in grids and in badges.

## Options

```
python qtool.py [report|font|text|both|list] [options]
  --fonts DIR          font folder or file (repeatable)       --out DIR      output folder
  --only F1,T1,C1      only these questions                   --format html,md,json
  --samples N          sample lines per font card (0 = none)  --fail-samples N   extra failing lines per card
  --weights ...        score weights                          --primary FILE    force the primary font (C4, --fail, --subset)
  --refs PATH          Quran JSON file/folder (repeatable)    --no-refs / --no-input   skip references / input folder
  --css-src PREFIX     url prefix in fonts.css                --css-range text|font   unicode-range scope
  --merge-gap N        merge unicode-ranges N code points apart    --exclude-pua   leave private-use code points out
  --subset DIR         write woff2 subsets of the primary font + fallbacks for your text
  --subset-force       also subset fonts whose licence restricts modification (only if your licence allows it)
  --fail               exit status 1 if the primary font cannot render every Arabic letter/mark of your text or every reference text
```

`font` runs F1–F8, `text` T1–T4, `both` C1–C7, `variable` V1, `report` all of them (a question that needs text or references is skipped with a message when there are none).

## Notes and limits

* **Metrics** (F7, F8, C7) are in em (font units ÷ units per em). Widths and the ink extents of your text are measured after shaping with HarfBuzz, so `uharfbuzz` is needed for C7 (without it C7 is skipped and F7/F8 fall back to the glyph table). HarfBuzz cannot read WOFF/WOFF2, so those fonts are converted to plain font data in memory first.
* **Not rendered** is decided per character and per font, the same way everywhere (text, cards, whole-Qur'an coverage): the character must be in the font's cmap; a character without its own glyph but whose base + mark are present counts as drawn **via decomposition** (as browsers do; verified with HarfBuzz when installed); a glyph that is mapped but empty is shaped with HarfBuzz and only counts as a failure if shaping draws nothing either (DigitalKhatt builds its letters that way). Without `uharfbuzz`, decomposition is trusted from the Unicode data and empty joining letters are shown as "unverified" and not counted.
* **Variable fonts** are analysed at their default instance (character coverage does not change along the axes). The **Variable fonts** tab shows each axis (min / default / max), sliders, the named instances and a live preview you can edit; **Copy CSS** copies the `@font-face` plus a rule for the current slider values (`wght` → `font-weight`, `wdth` → `font-stretch`, other axes → `font-variation-settings`; a checkbox switches every axis to `font-variation-settings`). `fonts.css` gets the same `font-weight` / `font-stretch` ranges, and `--subset` keeps the variation tables. The preview embeds the whole font (very large ones are cut to Arabic, ASCII and your text).
* **Script compatibility (F3)** measures character support, not visual style; the name hints and encoding model help but are hints.
* **Licence signals** (F2) are read from the licence text stored in the font and are not legal advice. `--subset` refuses fonts that restrict modification unless you force it.
* **Sample lines** use a subset of each font holding only the characters of the shown lines (shaping tables kept), so `report.html` stays small.
* Every question is explained in `docs/QUESTIONS.md`. Tests: `python3 -m unittest discover -s tests`.

## Folder layout

```
qtool.py            the program (one file)
run.sh / run.bat    shortcuts for the default run
requirements.txt    fonttools, brotli, uharfbuzz
fonts/              your fonts
input/              your text (*.json, *.txt); input/examples/ holds a small sample text
references/         reference Qur'an texts (*.json, optional manifest.json)
output/             the report and exports (overwritten each run)
tests/              automated tests
docs/QUESTIONS.md   what every question means and how it is computed
docs/FONTS.md       inventory of the bundled fonts (with licence warnings)
```
