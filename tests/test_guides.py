import re, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "demo"))
from guides import LANGS, NAV, PAGES, page_md  # noqa: E402


class GuidesTests(unittest.TestCase):
    def test_every_page_in_every_language(self):
        for kind in PAGES:
            for lang in LANGS:
                md = page_md(kind, lang)
                self.assertTrue(md.startswith("# "), (kind, lang))
                # No phone numbers at all: only the national helplines 1930 / 112 may appear.
                self.assertFalse(re.search(r"\d{5,}", md), (kind, lang))

    def test_tables_are_well_formed(self):
        for kind in PAGES:
            for lang in LANGS:
                for block in re.findall(r"(?:^\|.*\|$\n?)+", page_md(kind, lang), flags=re.M):
                    widths = {line.count("|") for line in block.strip().split("\n")}
                    self.assertEqual(len(widths), 1, (kind, lang, block[:80]))

    def test_nav_labels_complete(self):
        for lang in LANGS:
            self.assertEqual(set(NAV[lang]), set(NAV["en"]), lang)


if __name__ == "__main__":
    unittest.main()
