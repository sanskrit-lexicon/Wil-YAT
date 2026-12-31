import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


STAMP = "_Created: 23-06-2026 · Last updated: 05-09-2026_"
PAGE = """---
source_scan: scan.jpg
source_page: Title
volume: 2
source_url: https://example.org/scan
---

# Page heading

"""


class CombinedPrefaces(unittest.TestCase):
    def build(self, page):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = shutil.copy(Path(__file__).with_name("build_combined.py"), root)
            for suffix, body in [(".md", "First line"), (".ru.md", "Первая строка")]:
                (root / ("wil01" + suffix)).write_text(page + body, encoding="utf-8")
            subprocess.run([sys.executable, "-I", script], check=True, stdout=subprocess.DEVNULL,
                           env=dict(os.environ, DICT="wil"))
            return tuple((root / f"wilpref_all.{lang}.md").read_text(encoding="utf-8")
                         for lang in ("en", "ru"))

    def test_dated_pages_match_pages_starting_with_yaml(self):
        plain = self.build(PAGE)
        dated = self.build(STAMP + "\n\n" + PAGE)
        self.assertEqual(dated, plain)
        self.assertIn("- [Page 01 — Title (vol. 2)](#page-01-title-vol-2)", dated[0])
        self.assertIn("## Страница 01 — Title (vol. 2)", dated[1])
        for result, first in zip(dated, ("First line", "Первая строка")):
            self.assertIn(f"[scan.jpg](https://example.org/scan)</sub>\n\n{first}", result)

    def test_date_without_front_matter_is_preserved(self):
        for prose in ("An introduction\n\n---\n\n", "---\n\n", "---\nAuthor's note\n---\n\n"):
            page = STAMP + "\n\n" + prose
            self.assertIn(page + "First line", self.build(page)[0])
