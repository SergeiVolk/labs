from typing import Dict, List, Optional


def add_book(books: Dict[str, dict], title: str, author: str, year: int) -> None:
    if title in books:
        raise ValueError("book already exists")
    books[title] = {"author": author, "year": year, "available": True}


def lend_book(books: Dict[str, dict], title: str) -> None:
    book = books.get(title)
    if book is None:
        raise KeyError("book not found")
    if not book["available"]:
        raise ValueError("already lent")
    book["available"] = False


def return_book(books: Dict[str, dict], title: str) -> None:
    book = books.get(title)
    if book is None:
        raise KeyError("book not found")
    book["available"] = True


def find_by_author(books: Dict[str, dict], author: str) -> List[str]:
    return [t for t, b in books.items() if b["author"].lower() == author.lower()]


def available_titles(books: Dict[str, dict]) -> List[str]:
    return sorted(t for t, b in books.items() if b["available"])
