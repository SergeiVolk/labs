"""Парсер диапазона дат. Формат дат — строго YYYY-MM-DD.

Правила:
* границы диапазона включительно;
* любая невалидная дата или диапазон start > end -> ValueError
  (кроме is_valid_date, которая просто возвращает False).
"""
import datetime
import re

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_valid_date(s: str) -> bool:
    """True, если s — существующая календарная дата в формате YYYY-MM-DD."""
    if not isinstance(s, str) or not _DATE_RE.fullmatch(s):
        return False
    try:
        datetime.date.fromisoformat(s)
    except ValueError:
        return False
    return True


def _parse(s: str) -> datetime.date:
    if not is_valid_date(s):
        raise ValueError(f"invalid date: {s!r}")
    return datetime.date.fromisoformat(s)


def days_between(start: str, end: str) -> int:
    """Число дней между датами (end - start); 0 допустим, end < start -> ValueError."""
    d1, d2 = _parse(start), _parse(end)
    if d2 < d1:
        raise ValueError("end is before start")
    return (d2 - d1).days


def in_range(date: str, start: str, end: str) -> bool:
    """True, если start <= date <= end (границы включительно)."""
    d, d1, d2 = _parse(date), _parse(start), _parse(end)
    if d1 > d2:
        raise ValueError("start is after end")
    return d1 <= d <= d2
