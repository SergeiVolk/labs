"""Задача 4: Библиотека книг — СТРУКТУРНЫЙ стиль.

Данные — обычные словари внутри списка; логика — самостоятельные функции, которые
принимают список книг первым аргументом. Состояния «спрятать» некуда: любая функция
может изменить любой словарь, поэтому корректность держится на дисциплине вызывающего кода.

Правила (одинаковые в structural.py и oop.py):
* книга определяется названием (без учёта регистра) — дубликаты названий запрещены;
* поиск по автору — по фрагменту имени, без учёта регистра;
* ошибки: ValueError (неверные данные, книга уже выдана / уже на полке, дубль),
  LookupError (книга не найдена).
"""
from datetime import date

STATUS_AVAILABLE = "доступна"
STATUS_LENT = "выдана"


# ---------- вспомогательные функции ----------

def _check_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _check_year(year):
    if not isinstance(year, int) or isinstance(year, bool) or not 1 <= year <= date.today().year:
        raise ValueError("year must be an integer between 1 and the current year")
    return year


def _find_book(books, title):
    """Вернуть словарь книги по названию или бросить LookupError."""
    wanted = title.strip().lower()
    for book in books:
        if book["title"].lower() == wanted:
            return book
    raise LookupError(f"book not found: {title}")


# ---------- операции из постановки ----------

def add_book(books, title, author, year):
    """Добавить книгу (по умолчанию — доступна)."""
    title, author, year = _check_text(title, "title"), _check_text(author, "author"), _check_year(year)
    for book in books:
        if book["title"].lower() == title.lower():
            raise ValueError(f"book already exists: {title}")
    books.append({"title": title, "author": author, "year": year, "available": True})


def lend_book(books, title):
    """Выдать книгу читателю."""
    book = _find_book(books, title)
    if not book["available"]:
        raise ValueError(f"book is already lent: {book['title']}")
    book["available"] = False


def return_book(books, title):
    """Принять книгу обратно."""
    book = _find_book(books, title)
    if book["available"]:
        raise ValueError(f"book is already on the shelf: {book['title']}")
    book["available"] = True


def find_by_author(books, author_fragment):
    """Все книги, в имени автора которых есть фрагмент (регистр не важен)."""
    needle = author_fragment.strip().lower()
    return [b for b in books if needle and needle in b["author"].lower()]


def list_available(books):
    """Доступные книги, по алфавиту названий."""
    return sorted((b for b in books if b["available"]), key=lambda b: b["title"].lower())


# ---------- вывод и демонстрация ----------

def format_book(book):
    status = STATUS_AVAILABLE if book["available"] else STATUS_LENT
    return f"{book['title']} — {book['author']} ({book['year']}), {status}"


def print_books(caption, books):
    print(caption)
    if not books:
        print("  (пусто)")
    for book in books:
        print("  " + format_book(book))


def demo():
    print("=== СТРУКТУРНЫЙ СТИЛЬ ===")
    books = []
    add_book(books, "Dune", "Frank Herbert", 1965)
    add_book(books, "Emma", "Jane Austen", 1815)
    add_book(books, "Persuasion", "Jane Austen", 1817)
    add_book(books, "Ubik", "Philip K. Dick", 1969)
    print_books("Каталог после добавления:", books)

    lend_book(books, "Dune")
    print_books("Каталог после выдачи «Dune»:", books)
    print_books("Доступные после выдачи «Dune»:", list_available(books))

    for action, title in (("lend", "Dune"), ("lend", "Nothing"), ("return", "Emma")):
        try:
            (lend_book if action == "lend" else return_book)(books, title)
        except (ValueError, LookupError) as exc:
            print(f"Ошибка: {exc}")

    print_books("Книги автора «austen»:", find_by_author(books, "austen"))

    return_book(books, "Dune")
    print_books("Доступные после возврата «Dune»:", list_available(books))


if __name__ == "__main__":
    demo()
