# Quran font tool (`qtool`)

One program that answers the practical questions about Arabic and Qur'anic fonts and text: *do these fonts cover my text? which fonts should I combine? how does it look? which script is my text? is each file really the font its name says?* The report lists every **question followed by its answer**, so you can see what each check is for.

It reads **all fonts in the `fonts/` folder** and **all text in the `input/` folder** (or text piped in), and writes a fresh report to `output/` every time you run it. Add or remove a font, run again, get a new report.

## Quick start

1. Install Python 3.9+ and the two libraries:
   ```
   pip install -r requirements.txt
   ```
2. Put your fonts (`.ttf`, `.otf`, `.woff`, `.woff2`) in `fonts/`. Put your Arabic text in `input/` as `.txt` files, one line per verse/sentence/word.
3. Run it:
   - macOS / Linux: `sh run.sh`  (or `python3 qtool.py`)
   - Windows: double-click `run.bat` (or `python qtool.py`)
4. Open `output/report.html` in a browser.

The package ships with 24 font files (23 have Arabic letters; the other is an icon font that is skipped) and a sample text (`input/sample.txt`: Surah Al-Fatiha plus three verified hadith — Sahih al-Bukhari 1 and Sahih Muslim 101 from sunnah.com, and the hadith of Abu Malik al-Ash'ari from Sahih Muslim on Maktabat Shamela; see `input/SOURCES.md` for the exact pages). A sample report is already in `output/`, and it is overwritten on every run.

## Folder layout

```
quran-font-tool/
  qtool.py            the program (one file)
  run.sh / run.bat    shortcuts for the default run
  requirements.txt    fonttools, brotli
  fonts/              your fonts: add, remove, or organise in subfolders
  input/              your text: every *.txt here is used when you give no other text
  output/             the report — report.html plus separate data files for the two tabs: report-font.md/.json and report-text.md/.json; overwritten each run
  docs/QUESTIONS.md   what every question means and how it is computed
  docs/FONTS.md       inventory of the fonts in this package (with licence warnings)
```

## Adding and removing fonts

Just copy files into `fonts/` (subfolders are searched too) or delete them, then run again. Files without Arabic letters (for example an icon font) are skipped and listed. To see what was found without making a report:

```
python qtool.py list
```

To use fonts from another place: `python qtool.py --fonts /path/to/fonts` (repeat the option for several folders).

## Giving it text

Text priority: `--text` / `--text-file` / stdin first. **If you give no text at all, every `input/*.txt` file is used (in this package: `input/sample.txt`) and the report says so** — the header shows "package default — no text was given", so there is never a doubt about what was analysed. Use `--no-input` to disable the fallback entirely.

```
python qtool.py                                  # fonts/ + input/*.txt (default, and the report says so)
python qtool.py --text-file my_verses.txt
python qtool.py --text "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَـٰلَمِينَ"
cat lines.txt | python qtool.py                  # stdin (any program that prints Arabic lines)
```

With `jq`, print one line per verse (use `-r` so there are no JSON quotes):

```
jq -r '.[].text' uthmani.json | python qtool.py
jq -r 'to_entries[] | select(.key|startswith("2:")) | .value.text' uthmani.json | python qtool.py pick
```

Windows tip: if piped Arabic looks wrong in PowerShell, save the text to a UTF-8 file and use `--text-file`.

## Commands

`python qtool.py [command] [options]`, default command is `report` (all questions).

| Command | Questions it runs |
|---|---|
| `report` | everything below |
| `check` | 1 coverage, 5 Qur'anic marks, 7 shaping, 8 glyph health |
| `pick` | 2 best fonts, 4 font combination |
| `show` | 11 how the text looks, 12 how the pause signs look |
| `ship` | 16 licence/embedding flags, 17 script compatibility, 18 duplicates, 25 unicode-range values, 27 file name vs font name + table sizes |
| `text` | 10 encoding/private-use, 23 which script, 24 unusual characters, 26 Unicode-point verification |
| `list` | print the fonts found, then stop |

Question numbers never change, so `--only 1,4,23` always means the same thing. Details: `docs/QUESTIONS.md`.

## The two tabs

The HTML report and the data files are split the way you think about the work:

| Tab | File | Questions |
|---|---|---|
| **Font analysis** | `report-font.json`, `report-font.md` | 1, 2, 4, 5, 7, 8, 11, 12, 16, 17, 18, 25, 27 |
| **Text analysis** | `report-text.json`, `report-text.md` | 10, 23, 24, 26 |

## Options

| Option | Meaning |
|---|---|
| `--fonts DIR` | font folder or file (repeatable). Default: `fonts/` next to `qtool.py` |
| `--text`, `--text-file`, `--stdin` | text sources (see above) |
| `--no-input` | do not fall back to `input/*.txt` |
| `--only 1,4,23` | run only these questions |
| `--out DIR` | output folder. Default: `output/` next to `qtool.py` |
| `--format html,md,json` | which report files to write (default all three) |
| `--primary FILE` | force the primary font for question 4 |
| `--refs DIR` | folder of Quran JSON files; lines are matched to verse keys (Q23) |
| `--sample-lines N` | limit specimen lines in Q11 (default: **all** lines of your input) |
| `--embed top\|all\|none` | how many fonts are embedded in the HTML (default **all**, so every font shows specimens) |
| `-q` | print nothing to the console |

## What you get in `output/`

| File | Content |
|---|---|
| `report.html` | the question-and-answer report with two tabs (Font analysis / Text analysis), rendered specimens (all input lines, all fonts embedded — works offline) |
| `report-font.json` / `report-font.md` | the font-analysis questions as data / Markdown |
| `report-text.json` / `report-text.md` | the text-analysis questions as data / Markdown |

## Common jobs

- **"Which font should I use for my site?"** `python qtool.py report --only 2,4,11`, then open `output/report.html`; Q25 holds the `unicode-range` value of every font.
- **"Does this new font work for my text?"** drop it in `fonts/`, run, look at Q1, Q8, Q11, Q26.
- **"Which script is my text?"** `python qtool.py text --refs /path/to/quran-json-folder` (Uthmani, Imlaei or IndoPak, plus verse keys for exact matches).
- **"Is this file really the font it claims to be?"** Q27: internal name table vs file name, plus per-table sizes as a fingerprint.

## Troubleshooting

| Problem | What to do |
|---|---|
| `No Arabic fonts found` | put fonts in `fonts/`, or pass `--fonts DIR` |
| `Missing dependency` | `pip install -r requirements.txt` |
| `.woff2` fonts are skipped or fail | `pip install brotli` |
| Many questions say "Skipped: needs Arabic text" | give text (`input/*.txt`, stdin, `--text`) |
| Report is large (~10 MB) | every font is embedded so all specimens render; use `--embed top` (6 best fonts) or `--embed none` |
| Arabic looks wrong in the terminal | the files are fine; open the HTML report |

## Limits you should know

- Coverage checks the font's **character map**. A font can have every character and still position marks badly; use the specimens (Q11, Q12) and shaping check (Q7) to judge.
- Script identification (Q23) is a heuristic. Many verses are spelled identically in Uthmani and Imlaei, so one short line cannot be told apart; use more text or `--refs`.
- Embedding and licence flags are hints, not legal advice. **No licence files came with the bundled fonts**; see `docs/FONTS.md` and check each licence before you redistribute the package or publish a font.
- Not included (optional ideas): mark-collision detection, PNG specimens without font fallback, visual font diff, three-script text comparison.

Version 1.2.0
