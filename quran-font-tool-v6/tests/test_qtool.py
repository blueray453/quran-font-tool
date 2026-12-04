"""Automated tests for qtool. Run from the project folder:  python3 -m unittest discover -s tests -v
They use the fonts bundled in fonts/ (a test is skipped if its font is missing) and small inline texts, so they need no network."""
import argparse, importlib.util, json, subprocess, sys, tempfile, unittest, warnings
warnings.simplefilter("ignore", ResourceWarning)
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("qtool", ROOT / "qtool.py")
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
FONTS, SKIPPED = q.load_fonts([ROOT / "fonts"])
BY_NAME = {f["path"].name: f for f in FONTS}

def args(**kw):
    d = dict(samples=0, fail_samples=0, primary=None, css_src="../fonts/", css_range="text", merge_gap=0, exclude_pua=False)
    d.update(kw); return argparse.Namespace(**d)

def ctx(lines, corpora=None, fonts=None, ids=None):
    items = [(ids[i] if ids else f"L{i + 1}", t, None) for i, t in enumerate(lines)]
    return q.Ctx(args(), fonts if fonts is not None else FONTS, [], q.make_rows("t", items), dict(q.WEIGHTS), None, corpora)

VERSES = ["بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ", "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ", "الرَّحْمَٰنِ الرَّحِيمِ", "مَالِكِ يَوْمِ الدِّينِ",
          "إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ", "اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ", "صِرَاطَ الَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ الْمَغْضُوبِ عَلَيْهِمْ وَلَا الضَّالِّينَ",
          "قُلْ هُوَ اللَّهُ أَحَدٌ", "اللَّهُ الصَّمَدُ", "لَمْ يَلِدْ وَلَمْ يُولَدْ", "وَلَمْ يَكُنْ لَهُ كُفُوًا أَحَدٌ", "قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ"]
def corpus(): return q.Corpus("mini-imlaei", Path("mini-imlaei.json"), [(f"{i + 1}:1", t) for i, t in enumerate(VERSES)], "imlaei", "mini (Imlaei)")


class TextLoading(unittest.TestCase):
    def tmp(self, data):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8"); json.dump(data, f, ensure_ascii=False); f.close(); return f.name
    def test_dict_uses_entry_key_as_id(self):
        items, gk = q.read_json_rows(self.tmp({"1:1": {"id": 1, "text": "ا", "surah": 1}, "1:2": {"id": 2, "text": "ب", "surah": 1}}), "text", None, None)
        self.assertEqual([i for i, _, _ in items], ["1:1", "1:2"]); self.assertEqual(gk, "surah")
    def test_explicit_id_key_wins(self):
        items, _ = q.read_json_rows(self.tmp({"a": {"id": "X1", "text": "ا"}}), "text", "id", None)
        self.assertEqual(items[0][0], "X1")
    def test_list_input_prefers_verse_key(self):
        items, _ = q.read_json_rows(self.tmp([{"verse_key": "2:5", "text": "ا"}, {"id": 7, "text": "ب"}]), "text", None, None)
        self.assertEqual([i for i, _, _ in items], ["2:5", "7"])
    def test_tsv_lines_keep_ids(self):
        items = q.read_text_items("stdin", ["d001:1\tالحمد لله", "plain line"])
        self.assertEqual(items[0][0], "d001:1"); self.assertEqual(items[1][0], "stdin:2")
    def test_invisible_and_trim_recorded(self):
        r = q.make_rows("t", [("a", "\u200fابت \n", None)])[0]
        self.assertEqual(r["text"], "ابت"); self.assertTrue(r["had_invisible"] and r["trimmed"])


class Rendering(unittest.TestCase):
    @unittest.skipUnless("UthmanicHafs_V22.ttf" in BY_NAME, "font missing")
    def test_alef_madda_is_drawn_via_decomposition_not_failed(self):
        f = BY_NAME["UthmanicHafs_V22.ttf"]; c = ctx(["آمن"])
        self.assertNotIn(0x0622, f["cmap"])
        state, note = q.char_state(c, f, "آ")
        self.assertEqual(state, "decomp"); self.assertIn("ا", note)
        self.assertNotIn("آ", c.analyses()[f["file"]]["fail"])
    @unittest.skipUnless("DigitalKhattV2.otf" in BY_NAME, "font missing")
    def test_empty_nominal_glyph_is_not_a_failure(self):
        f = BY_NAME["DigitalKhattV2.otf"]; c = ctx(["بنت"])
        self.assertIn(q.char_state(c, f, "ب")[0], ("fixed", "unverified"))
    def test_missing_character_fails(self):
        c = ctx(["⦗⦘"]); an = c.analyses()
        self.assertTrue(all("⦗" in a["fail"] for a in an.values()))
    def test_every_font_is_ranked_and_scores_are_bounded(self):
        c = ctx(["الحمد لله رب العالمين", "قل هو الله أحد (3 Times)"]); r = c.ranked()
        self.assertEqual(len(r), len(FONTS))
        self.assertTrue(all(0 <= a["score"] <= 100 for a in c.analyses().values()))
    def test_weights_sum_to_100(self): self.assertAlmostEqual(sum(q.WEIGHTS.values()), 100)
    def test_rating_thresholds(self):
        self.assertEqual(q.rating_of(1, False, False), "Full"); self.assertEqual(q.rating_of(1, False, True), "Full (via decomposition)")
        self.assertEqual(q.rating_of(0.995, True, False), "Near-full"); self.assertEqual(q.rating_of(0.6, True, False), "Partial"); self.assertEqual(q.rating_of(0.1, True, False), "Poor")


class FontFacts(unittest.TestCase):
    @unittest.skipUnless("Scheherazade-Regular.ttf" in BY_NAME, "font missing")
    def test_ofl_font_is_open(self): self.assertEqual(q.licence_signal(BY_NAME["Scheherazade-Regular.ttf"])[1], "ok")
    @unittest.skipUnless("UthmanicHafs_V22.ttf" in BY_NAME, "font missing")
    def test_restrictive_licence_is_flagged(self): self.assertEqual(q.licence_signal(BY_NAME["UthmanicHafs_V22.ttf"])[0], "restricts modification")
    @unittest.skipUnless("DigitalKhattV2.otf" in BY_NAME, "font missing")
    def test_shaping_built_font_is_labelled(self): self.assertIn("shaping", q.encoding_model(BY_NAME["DigitalKhattV2.otf"]))
    @unittest.skipUnless("AmiriQuranColored.ttf" in BY_NAME, "font missing")
    def test_colour_font_detected(self): self.assertIn("COLR", BY_NAME["AmiriQuranColored.ttf"]["colour"])
    def test_name_hints_read_the_name_table(self):
        self.assertIn("Naskh", q.name_hints({"hint_text": "kfgqpc uthman taha naskh regular"}))
    def test_unicode_range_merge_and_pua(self):
        self.assertEqual(q.ranges("ace"), "U+0061,U+0063,U+0065"); self.assertEqual(q.ranges("ace", gap=1), "U+0061-0065")
        self.assertEqual(q.ranges(["a", "\ue001"], exclude_pua=True), "U+0061")
    def test_annotation_checklist_has_54_signs_plus_extras(self):
        self.assertEqual(len(q.ANNOTATIONS), 54); self.assertEqual(len(q.MARKS), 54 + len(q.EXTRA_MARKS))


class TextIssues(unittest.TestCase):
    def rows(self, lines):
        c = ctx(lines, fonts=FONTS[:1]); res = q.t1(c); return {r[0].split(":")[0]: r for r in res[2][0][2]}
    def test_latin_orphan_and_nfc_are_found(self):
        rows = self.rows(["الحمد لله (3 Times)", "نعبد ُ ولك", "ل\u0651\u064E"])
        self.assertIn("Latin letters inside the Arabic text", rows); self.assertIn("A mark with no letter before it", rows)
        self.assertIn("Marks not in canonical (NFC) order", rows)
    def test_persian_letters_are_found(self):
        rows = self.rows(["كتاب کتاب"]); self.assertTrue(any(k.startswith("Persian/Urdu letters") for k in rows))


class References(unittest.TestCase):
    def match(self, line):
        c = ctx([line], [corpus()]); m = c.ref_matches(); return m[0] if m else None
    def test_exact(self): self.assertEqual(self.match(VERSES[1])["tier"], 0)
    def test_same_consonants_when_marks_differ(self):
        m = self.match(VERSES[1].replace("\u064F", "")); self.assertEqual(m["tier"], 1); self.assertTrue(m["diffs"])
    def test_line_inside_a_verse(self):
        m = self.match("أَنْعَمْتَ عَلَيْهِمْ غَيْرِ الْمَغْضُوبِ"); self.assertEqual(m["tier"], 2); self.assertEqual(m["keys"], ["7:1"])
    def test_line_quoting_a_verse(self):
        m = self.match("اللهم قُلْ هُوَ اللَّهُ أَحَدٌ ثم اسأل"); self.assertEqual(m["tier"], 3)
    def test_near_match_with_a_typo(self):
        m = self.match(VERSES[6].replace("الضَّالِّينَ", "الظَّالِّينَ")); self.assertEqual(m["tier"], 4); self.assertTrue(any(k == "letters" for k, _, _ in m["diffs"]))
    def test_unrelated_line_does_not_match(self): self.assertIsNone(self.match("اللهم اغفر لي ذنبي كله دقه وجله"))
    def test_word_diff_separates_marks_from_letters(self):
        _, d = q.word_diff("الرحمن الرحيم", "الرَّحْمَٰنِ الرَّحِيمِ"); self.assertTrue(all(k == "marks/spelling" for k, _, _ in d))
        _, d = q.word_diff("الرحمن الرحم", "الرَّحْمَٰنِ الرَّحِيمِ"); self.assertTrue(any(k == "letters" for k, _, _ in d))
    def test_script_detected_from_file_name(self):
        f = tempfile.NamedTemporaryFile("w", suffix="-uthmani.json", delete=False, encoding="utf-8")
        json.dump({f"1:{i}": {"text": t} for i, t in enumerate(VERSES, 1)}, f, ensure_ascii=False); f.close()
        self.assertEqual(q.collect_corpora([f.name])[0].script, "uthmani")
    def test_corpus_coverage_rates_a_font(self):
        c = ctx(["ا"], [corpus()]); cc = c.corpus_cov()[0]
        self.assertEqual(len(cc["rows"]), len(FONTS)); self.assertTrue(all(r["verses"] == len(VERSES) for r in cc["rows"].values()))


class CommandLine(unittest.TestCase):
    def run_cli(self, *a, stdin=None):
        return subprocess.run([sys.executable, str(ROOT / "qtool.py"), *a], capture_output=True, text=True, input=stdin, encoding="utf-8", cwd=ROOT)
    def test_report_files_are_written(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.run_cli("--no-input", "--no-refs", "--text", "الحمد لله رب العالمين", "--only", "T1,C1,C2,C5", "-q", "--out", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            for n in ("report.html", "report-text.json", "report-both.json", "fonts.csv", "characters.csv", "fonts.css"): self.assertTrue((Path(d) / n).exists(), n)
    def test_stdin_tsv_keeps_ids(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.run_cli("--no-refs", "--only", "T3", "-q", "--out", d, stdin="my-id-1\tالحمد لله\n")
            self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("my-id-1", (Path(d) / "report-text.json").read_text(encoding="utf-8"))
    @unittest.skipUnless("KacstBook.ttf" in BY_NAME and "Amiri-Regular.ttf" in BY_NAME, "fonts missing")
    def test_fail_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            common = ("--no-input", "--no-refs", "--text", "الرَّحْمَٰنِ الرَّحِيمِ", "--only", "C1", "-q", "--out", d, "--fail")
            self.assertEqual(self.run_cli(*common, "--primary", "Amiri-Regular.ttf").returncode, 0)
            self.assertEqual(self.run_cli(*common, "--primary", "KacstBook.ttf").returncode, 1)
    def test_subset_refuses_restricted_licence_without_force(self):
        if "UthmanicHafs_V22.ttf" not in BY_NAME: self.skipTest("font missing")
        with tempfile.TemporaryDirectory() as d:
            r = self.run_cli("--no-input", "--no-refs", "--text", "الحمد لله", "--only", "C1", "-q", "--out", d, "--primary", "UthmanicHafs_V22.ttf", "--subset", str(Path(d) / "sub"))
            self.assertIn("NOT written", r.stdout)


if __name__ == "__main__":
    unittest.main()
