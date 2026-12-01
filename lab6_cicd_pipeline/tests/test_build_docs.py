import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_docs  # noqa: E402


class TestBuildDocs(unittest.TestCase):
    def test_build_creates_index_and_help(self):
        with tempfile.TemporaryDirectory() as tmp:
            index = build_docs.build(pathlib.Path(tmp) / "public")
            html_text = index.read_text(encoding="utf-8")
            help_text = (index.parent / "passgen-help.txt").read_text(encoding="utf-8")
        self.assertIn("--length", html_text)
        self.assertIn("passgen", html_text)
        self.assertIn("--symbols", help_text)

    def test_html_is_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            html_text = build_docs.build(pathlib.Path(tmp)).read_text(encoding="utf-8")
        # «<» из текста справки не должен ломать разметку
        self.assertNotIn("<URL", html_text.replace("&lt;URL", ""))


if __name__ == "__main__":
    unittest.main()
