"""Юнит-тесты для main.py (задача 4 — «Библиотека книг»).

Написаны на unittest: запускаются и через `python -m unittest`, и через `pytest`.
"""
import unittest

import main


class BookTestCase(unittest.TestCase):
    """Базовый класс: у каждого теста свежая «библиотека»."""

    def setUp(self):
        self.books = {}
        main.add_book(self.books, "Dune", "Frank Herbert", 1965)
        main.add_book(self.books, "Emma", "Jane Austen", 1815)
        main.add_book(self.books, "Persuasion", "Jane Austen", 1817)


class TestAddBook(BookTestCase):
    def test_adds_book_with_fields_and_available_flag(self):
        main.add_book(self.books, "Ubik", "Philip K. Dick", 1969)
        self.assertEqual(
            self.books["Ubik"],
            {"author": "Philip K. Dick", "year": 1969, "available": True},
        )

    def test_duplicate_title_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            main.add_book(self.books, "Dune", "Someone Else", 2000)

    def test_duplicate_does_not_overwrite_existing_record(self):
        with self.assertRaises(ValueError):
            main.add_book(self.books, "Dune", "Someone Else", 2000)
        self.assertEqual(self.books["Dune"]["author"], "Frank Herbert")

    def test_add_to_empty_dict(self):
        books = {}
        main.add_book(books, "A", "B", 1)
        self.assertEqual(list(books), ["A"])


class TestLendBook(BookTestCase):
    def test_lend_marks_book_unavailable(self):
        main.lend_book(self.books, "Dune")
        self.assertFalse(self.books["Dune"]["available"])

    def test_lend_does_not_touch_other_books(self):
        main.lend_book(self.books, "Dune")
        self.assertTrue(self.books["Emma"]["available"])

    def test_lend_unknown_title_raises_key_error(self):
        with self.assertRaises(KeyError):
            main.lend_book(self.books, "Nope")

    def test_lend_already_lent_raises_value_error(self):
        main.lend_book(self.books, "Dune")
        with self.assertRaisesRegex(ValueError, "already lent"):
            main.lend_book(self.books, "Dune")


class TestReturnBook(BookTestCase):
    def test_return_makes_book_available_again(self):
        main.lend_book(self.books, "Dune")
        main.return_book(self.books, "Dune")
        self.assertTrue(self.books["Dune"]["available"])

    def test_return_of_not_lent_book_is_idempotent(self):
        main.return_book(self.books, "Dune")
        self.assertTrue(self.books["Dune"]["available"])

    def test_return_unknown_title_raises_key_error(self):
        with self.assertRaises(KeyError):
            main.return_book(self.books, "Nope")


class TestFindByAuthor(BookTestCase):
    def test_finds_all_books_of_author(self):
        self.assertEqual(
            main.find_by_author(self.books, "Jane Austen"), ["Emma", "Persuasion"]
        )

    def test_search_is_case_insensitive(self):
        self.assertEqual(main.find_by_author(self.books, "jAnE aUsTeN"), ["Emma", "Persuasion"])

    def test_unknown_author_gives_empty_list(self):
        self.assertEqual(main.find_by_author(self.books, "Nobody"), [])

    def test_partial_name_does_not_match(self):
        self.assertEqual(main.find_by_author(self.books, "Austen"), [])

    def test_empty_library(self):
        self.assertEqual(main.find_by_author({}, "Jane Austen"), [])

    def test_finds_lent_books_too(self):
        main.lend_book(self.books, "Emma")
        self.assertIn("Emma", main.find_by_author(self.books, "Jane Austen"))


class TestAvailableTitles(BookTestCase):
    def test_all_available_sorted_alphabetically(self):
        self.assertEqual(main.available_titles(self.books), ["Dune", "Emma", "Persuasion"])

    def test_lent_books_are_excluded(self):
        main.lend_book(self.books, "Emma")
        self.assertEqual(main.available_titles(self.books), ["Dune", "Persuasion"])

    def test_returned_book_comes_back(self):
        main.lend_book(self.books, "Emma")
        main.return_book(self.books, "Emma")
        self.assertIn("Emma", main.available_titles(self.books))

    def test_everything_lent_gives_empty_list(self):
        for title in list(self.books):
            main.lend_book(self.books, title)
        self.assertEqual(main.available_titles(self.books), [])

    def test_empty_library(self):
        self.assertEqual(main.available_titles({}), [])


class TestFullScenario(unittest.TestCase):
    def test_lend_and_return_cycle(self):
        books = {}
        main.add_book(books, "Dune", "Frank Herbert", 1965)
        main.lend_book(books, "Dune")
        self.assertEqual(main.available_titles(books), [])
        main.return_book(books, "Dune")
        self.assertEqual(main.available_titles(books), ["Dune"])


if __name__ == "__main__":
    unittest.main()
