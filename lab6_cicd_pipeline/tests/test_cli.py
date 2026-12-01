import contextlib
import io
import unittest

from passgen.__main__ import build_parser, main


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_default_run(self):
        code, out, _ = run([])
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip()), 12)

    def test_length_and_count(self):
        code, out, _ = run(["-l", "20", "-n", "3"])
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(len(line) == 20 for line in lines))

    def test_symbols_flag(self):
        code, out, _ = run(["-l", "30", "--symbols"])
        self.assertEqual(code, 0)
        self.assertTrue(any(not ch.isalnum() for ch in out.strip()))

    def test_bad_policy_returns_error_code(self):
        code, out, err = run(["-l", "3"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("error", err)

    def test_bad_count_returns_error_code(self):
        code, _, err = run(["-n", "0"])
        self.assertEqual(code, 2)
        self.assertIn("--count", err)

    def test_help_text_mentions_options(self):
        text = build_parser().format_help()
        for option in ("--length", "--symbols", "--no-upper", "--count"):
            self.assertIn(option, text)


if __name__ == "__main__":
    unittest.main()
