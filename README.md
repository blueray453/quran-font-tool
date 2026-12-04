# Quran font tool (`qtool`) 2.0

One program that answers the practical questions about Arabic and Qur'anic **fonts**, your **text**, and the two **together**. Every result is a **question followed by its answer**. The report has three tabs, and every check lives in exactly one of them:

| Tab | Id | About | Needs |
|---|---|---|---|
| **Fonts** | F1–F5 | the font files: identity and duplicates, licence, script compatibility, Qur'anic marks, shaping | fonts only |
| **Text** | T1–T3 | your text: what is wrong with it, which script it is, every Unicode point | text only |
| **Fonts × Text** | C1–C5 | both: ranked list of **all** fonts with sample lines and per-font answers, which characters/lines are not rendered and by which font, font combination, `unicode-range` | both |

## Quick start

1. Python 3.9+ and the libraries: `pip install -r requirements.txt` (`uharfbuzz` is recommended, see below).
2. Fonts go in `fonts/` (`.ttf .otf .woff .woff2`, subfolders are searched). Text goes in `input/` as `.json` or `.txt`.
3. Run: `sh run.sh` / double-click `run.bat` / `python3 qtool.py`
4. Open `output/report.html`.

The package ships with 24 font files (23 have Arabic; the icon font is skipped) and **your `input/arabic-lines.json`** (302 lines, group key `dua`). The report in `output/` was made from it and is overwritten on every run. The old sample text is in `input/examples/`.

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

IDs matter: every issue, failing character and failing line in the report is traced back to the **line ID** in your file. Your file is never modified; the Text tab only lists what is wrong.

## What you get

* **Fonts × Text → C1**: *all* fonts ranked best first with a transparent 0–100 score. Each card shows lines of your text rendered in that font (characters it cannot draw are marked red), a score breakdown, and answers to six questions (all lines rendered? which characters are not rendered and why? script fit? shaping? glyph/spacing problems? encoding?). Identical font files are marked "same font as …".
* **Fonts × Text → C2/C3**: the same facts seen from the character side (`⦗ U+2997 is not rendered by any of the 23 fonts …`) and from the line side (which lines fail, how many fonts fail on each).
* **Text → T1**: everything wrong with the text, with severity and line IDs (Latin letters, ASCII punctuation, foreign symbols, orphan marks, mixed digits, non-canonical mark order, repeated lines …). Checks that found nothing are listed too.
* **Fonts → F1**: file name vs internal name, name-table fields, table sizes, glyph count, checksum, and which files are the same font.

## Colour key

Red = not rendered / problem, yellow = warning or fallback, blue = note, green = fine, violet / magenta = Uthmani / IndoPak signs. The same colours are used on characters inside your text, in grids and in badges, so a red character in any tab is a character some font cannot draw.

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

## Options

```
python qtool.py [report|font|text|both|list] [options]
  --fonts DIR          font folder or file (repeatable)       --out DIR      output folder
  --only F1,T1,C1      only these questions                   --format html,md,json
  --samples N          sample lines per font card (0 = none)  --fail-samples N   extra failing lines per card
  --weights ...        score weights                          --primary FILE    force the primary font in C4
  --refs DIR           Quran JSON files for verse matching    --no-input        never fall back to input/
```

`font` runs F1–F5, `text` T1–T3, `both` C1–C5, `report` all of them. Outputs: `report.html` plus `report-font`, `report-text`, `report-both` as `.md` and `.json`.

## Notes and limits

* **Not rendered** is judged from each font's character map, then double-checked for glyphs that draw nothing. Some fonts (DigitalKhatt) leave the letter glyphs empty on purpose and build them in OpenType shaping; with `uharfbuzz` installed the tool shapes those letters and only counts a real failure. Without it they are shown as "unverified" and not counted.
* **Script compatibility (F3)** measures character support, not visual style.
* **Sample lines** use a subset of each font holding only the characters of the shown lines (shaping tables kept), so `report.html` stays small. The fonts are the ones in `fonts/`; no licence files came with them (see `docs/FONTS.md`).
* Every question is explained in `docs/QUESTIONS.md`, including how the old Q-numbers map to the new ids.

## Folder layout

```
qtool.py            the program (one file)
run.sh / run.bat    shortcuts for the default run
requirements.txt    fonttools, brotli, uharfbuzz
fonts/              your fonts
input/              your text (*.json, *.txt); input/examples/ holds the old sample text
output/             the report (overwritten each run)
docs/QUESTIONS.md   what every question means and how it is computed
docs/FONTS.md       inventory of the bundled fonts (with licence warnings)
```
