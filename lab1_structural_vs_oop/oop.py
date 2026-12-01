"""Задача 4: Библиотека книг — ООП-стиль.

Ответственность распределена между двумя классами:
* Book    — знает своё состояние (название, автор, год, статус) и сам защищает его правила
            (нельзя выдать выданную, вернуть невыданную);
* Library — хранит коллекцию книг, следит за уникальностью названий, ищет и фильтрует.

Состояние инкапсулировано: снаружи Book доступен только на чтение (свойства), менять статус можно
лишь через lend()/give_back().

Правила (одинаковые в structural.py и oop.py): см. docstring structural.py.
"""
from datetime import date


class Book:
    def __init__(self, title, author, year):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be a non-empty string")
        if not isinstance(author, str) or not author.strip():
            raise ValueError("author must be a non-empty string")
        if not isinstance(year, int) or isinstance(year, bool) or not 1 <= year <= date.today().year:
            raise ValueError("year must be an integer between 1 and the current year")
        self._title = title.strip()
        self._author = author.strip()
        self._year = year
        self._available = True

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def year(self):
        return self._year

    @property
    def is_available(self):
        return self._available

    def lend(self):
        if not self._available:
            raise ValueError(f"book is already lent: {self._title}")
        self._available = False

    def give_back(self):
        if self._available:
            raise ValueError(f"book is already on the shelf: {self._title}")
        self._available = True

    def written_by(self, author_fragment):
        needle = author_fragment.strip().lower()
        return bool(needle) and needle in self._author.lower()

    def __str__(self):
        status = "доступна" if self._available else "выдана"
        return f"{self._title} — {self._author} ({self._year}), {status}"


class Library:
    def __init__(self):
        self._books = {}  # ключ — название в нижнем регистре

    def add_book(self, title, author, year):
        book = Book(title, author, year)
        key = book.title.lower()
        if key in self._books:
            raise ValueError(f"book already exists: {book.title}")
        self._books[key] = book

    def lend(self, title):
        self._get(title).lend()

    def return_book(self, title):
        self._get(title).give_back()

    def find_by_author(self, author_fragment):
        return [b for b in self._books.values() if b.written_by(author_fragment)]

    def available_books(self):
        return sorted((b for b in self._books.values() if b.is_available), key=lambda b: b.title.lower())

    def all_books(self):
        return list(self._books.values())

    def _get(self, title):
        try:
            return self._books[title.strip().lower()]
        except KeyError:
            raise LookupError(f"book not found: {title}") from None


def print_books(caption, books):
    print(caption)
    if not books:
        print("  (пусто)")
    for book in books:
        print("  " + str(book))


def demo():
    print("=== ООП-СТИЛЬ ===")
    library = Library()
    library.add_book("Dune", "Frank Herbert", 1965)
    library.add_book("Emma", "Jane Austen", 1815)
    library.add_book("Persuasion", "Jane Austen", 1817)
    library.add_book("Ubik", "Philip K. Dick", 1969)
    print_books("Каталог после добавления:", library.all_books())

    library.lend("Dune")
    print_books("Каталог после выдачи «Dune»:", library.all_books())
    print_books("Доступные после выдачи «Dune»:", library.available_books())

    for action, title in (("lend", "Dune"), ("lend", "Nothing"), ("return", "Emma")):
        try:
            (library.lend if action == "lend" else library.return_book)(title)
        except (ValueError, LookupError) as exc:
            print(f"Ошибка: {exc}")

    print_books("Книги автора «austen»:", library.find_by_author("austen"))

    library.return_book("Dune")
    print_books("Доступные после возврата «Dune»:", library.available_books())


if __name__ == "__main__":
    demo()
