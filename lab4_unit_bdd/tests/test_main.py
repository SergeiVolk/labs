"""Юнит-тесты для main.py (задача 4 — «Парсер диапазона дат»).

Запуск: `pytest tests/test_main.py` или `python -m unittest tests.test_main`
"""
import unittest

import main


class TestIsValidDate(unittest.TestCase):
    def test_regular_date_is_valid(self):
        self.assertTrue(main.is_valid_date("2026-03-15"))

    def test_leap_day_in_leap_year_is_valid(self):
        self.assertTrue(main.is_valid_date("2028-02-29"))

    def test_leap_day_in_common_year_is_invalid(self):
        self.assertFalse(main.is_valid_date("2026-02-29"))

    def test_month_13_is_invalid(self):
        self.assertFalse(main.is_valid_date("2026-13-01"))

    def test_day_zero_is_invalid(self):
        self.assertFalse(main.is_valid_date("2026-01-00"))

    def test_wrong_separator_is_invalid(self):
        self.assertFalse(main.is_valid_date("2026/03/15"))

    def test_compact_iso_form_is_invalid(self):
        # date.fromisoformat() в Python 3.11+ принимает "20260315" — нам нужен строгий YYYY-MM-DD
        self.assertFalse(main.is_valid_date("20260315"))

    def test_missing_zero_padding_is_invalid(self):
        self.assertFalse(main.is_valid_date("2026-3-5"))

    def test_empty_and_garbage_are_invalid(self):
        for value in ("", " ", "hello", "2026-03-15 "):
            with self.subTest(value=value):
                self.assertFalse(main.is_valid_date(value))

    def test_non_string_is_invalid(self):
        self.assertFalse(main.is_valid_date(None))


class TestDaysBetween(unittest.TestCase):
    def test_same_day_is_zero(self):
        self.assertEqual(main.days_between("2026-03-15", "2026-03-15"), 0)

    def test_simple_difference(self):
        self.assertEqual(main.days_between("2026-01-01", "2026-01-31"), 30)

    def test_across_month_and_year_boundary(self):
        self.assertEqual(main.days_between("2025-12-31", "2026-01-01"), 1)

    def test_leap_year_february(self):
        self.assertEqual(main.days_between("2028-02-28", "2028-03-01"), 2)
        self.assertEqual(main.days_between("2026-02-28", "2026-03-01"), 1)

    def test_end_before_start_raises(self):
        with self.assertRaises(ValueError):
            main.days_between("2026-03-15", "2026-03-14")

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            main.days_between("2026-02-30", "2026-03-01")
        with self.assertRaises(ValueError):
            main.days_between("2026-03-01", "not-a-date")


class TestInRange(unittest.TestCase):
    def test_inside(self):
        self.assertTrue(main.in_range("2026-03-15", "2026-03-01", "2026-03-31"))

    def test_boundaries_are_inclusive(self):
        self.assertTrue(main.in_range("2026-03-01", "2026-03-01", "2026-03-31"))
        self.assertTrue(main.in_range("2026-03-31", "2026-03-01", "2026-03-31"))

    def test_before_and_after(self):
        self.assertFalse(main.in_range("2026-02-28", "2026-03-01", "2026-03-31"))
        self.assertFalse(main.in_range("2026-04-01", "2026-03-01", "2026-03-31"))

    def test_single_day_range(self):
        self.assertTrue(main.in_range("2026-03-01", "2026-03-01", "2026-03-01"))

    def test_start_after_end_raises(self):
        with self.assertRaises(ValueError):
            main.in_range("2026-03-15", "2026-03-31", "2026-03-01")

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            main.in_range("2026-13-01", "2026-03-01", "2026-03-31")


if __name__ == "__main__":
    unittest.main()
