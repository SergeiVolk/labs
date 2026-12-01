"""Проверка, что структурная и ООП-реализации ведут себя одинаково.

Запуск: python -m unittest discover -s tests -t . -v
"""
import contextlib
import io
import unittest

import oop
import structural


class StructuralAdapter:
    """Единый интерфейс поверх функций structural.py — чтобы гонять одни и те же тесты."""

    def __init__(self):
        self.books = []

    def add(self, title, author, year):
        structural.add_book(self.books, title, author, year)

    def lend(self, title):
        structural.lend_book(self.books, title)

    def give_back(self, title):
        structural.return_book(self.books, title)

    def by_author(self, fragment):
        return [b["title"] for b in structural.find_by_author(self.books, fragment)]

    def available(self):
        return [b["title"] for b in structural.list_available(self.books)]


class OopAdapter:
    def __init__(self):
        self.library = oop.Library()

    def add(self, title, author, year):
        self.library.add_book(title, author, year)

    def lend(self, title):
        self.library.lend(title)

    def give_back(self, title):
        self.library.return_book(title)

    def by_author(self, fragment):
        return [b.title for b in self.library.find_by_author(fragment)]

    def available(self):
        return [b.title for b in self.library.available_books()]


class BehaviourMixin:
    """Набор тестов поведения; конкретный класс задаёт make()."""

    def make(self):
        raise NotImplementedError

    def setUp(self):
        self.lib = self.make()
        self.lib.add("Dune", "Frank Herbert", 1965)
        self.lib.add("Emma", "Jane Austen", 1815)
        self.lib.add("Persuasion", "Jane Austen", 1817)

    def test_new_books_are_available_and_sorted(self):
        self.lib.add("Alpha", "Someone", 2000)
        self.assertEqual(self.lib.available(), ["Alpha", "Dune", "Emma", "Persuasion"])

    def test_duplicate_title_rejected_case_insensitive(self):
        with self.assertRaises(ValueError):
            self.lib.add("dune", "Other Author", 1999)

    def test_invalid_data_rejected(self):
        for args in (("", "A", 2000), ("T", " ", 2000), ("T", "A", 0), ("T", "A", 3000), ("T", "A", "1999"), ("T", "A", True)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    self.lib.add(*args)

    def test_lend_removes_from_available(self):
        self.lib.lend("Dune")
        self.assertEqual(self.lib.available(), ["Emma", "Persuasion"])

    def test_lend_is_case_insensitive(self):
        self.lib.lend("dUnE")
        self.assertNotIn("Dune", self.lib.available())

    def test_lend_twice_raises_value_error(self):
        self.lib.lend("Dune")
        with self.assertRaises(ValueError):
            self.lib.lend("Dune")

    def test_lend_unknown_raises_lookup_error(self):
        with self.assertRaises(LookupError):
            self.lib.lend("Nothing")

    def test_return_makes_available_again(self):
        self.lib.lend("Dune")
        self.lib.give_back("Dune")
        self.assertIn("Dune", self.lib.available())

    def test_return_not_lent_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.lib.give_back("Dune")

    def test_return_unknown_raises_lookup_error(self):
        with self.assertRaises(LookupError):
            self.lib.give_back("Nothing")

    def test_find_by_author_fragment_case_insensitive(self):
        self.assertEqual(self.lib.by_author("AUSTEN"), ["Emma", "Persuasion"])

    def test_find_by_author_includes_lent_books(self):
        self.lib.lend("Emma")
        self.assertEqual(self.lib.by_author("austen"), ["Emma", "Persuasion"])

    def test_find_by_author_nothing_found_or_blank(self):
        self.assertEqual(self.lib.by_author("Nobody"), [])
        self.assertEqual(self.lib.by_author("   "), [])


class TestStructural(BehaviourMixin, unittest.TestCase):
    def make(self):
        return StructuralAdapter()


class TestOop(BehaviourMixin, unittest.TestCase):
    def make(self):
        return OopAdapter()


class TestEncapsulation(unittest.TestCase):
    def test_book_state_is_read_only_in_oop(self):
        book = oop.Book("Dune", "Frank Herbert", 1965)
        with self.assertRaises(AttributeError):
            book.is_available = False
        with self.assertRaises(AttributeError):
            book.title = "Other"


class TestSameResult(unittest.TestCase):
    def run_demo(self, module):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            module.demo()
        return out.getvalue().splitlines()[1:]  # без строки-заголовка стиля

    def test_demo_output_is_identical(self):
        self.assertEqual(self.run_demo(structural), self.run_demo(oop))


if __name__ == "__main__":
    unittest.main()
