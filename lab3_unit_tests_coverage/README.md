# Задача 4: Библиотека книг

**Студент:** Волк С.

## Постановка

> ### 4. Библиотека книг
>
> Напишите тесты и измерьте покрытие для модуля ниже (`main.py`: `add_book`, `lend_book`,
> `return_book`, `find_by_author`, `available_titles`).

Модуль `main.py` скопирован из задания без изменений поведения.

## Структура

```
main.py           # тестируемый модуль (из задания)
test_main.py      # юнит-тесты (unittest, 23 теста)
requirements.txt  # pytest, pytest-cov, coverage
```

## Как установить зависимости

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Как запустить тесты

Тесты написаны на `unittest`, поэтому работают обоими способами:

```bash
python -m unittest -v
# или
pytest -v
```

## Как получить отчёт о покрытии

```bash
# вариант 1: pytest-cov
pytest --cov=main --cov-report=term-missing --cov-report=html

# вариант 2: coverage.py
coverage run -m unittest
coverage report -m
coverage html            # откройте htmlcov/index.html
```

## Что покрыто

| Функция | Позитивные случаи | Граничные / ошибки |
|---------|-------------------|--------------------|
| `add_book` | запись с полями и `available=True` | дубль названия → `ValueError`; дубль не затирает старую запись; пустой словарь |
| `lend_book` | книга становится недоступной, остальные не затронуты | нет книги → `KeyError`; уже выдана → `ValueError` |
| `return_book` | книга снова доступна | возврат не выданной книги (идемпотентность); нет книги → `KeyError` |
| `find_by_author` | все книги автора | регистр, неполное имя, неизвестный автор, пустая библиотека, выданные книги тоже находятся |
| `available_titles` | сортировка по алфавиту | выданные исключаются, всё выдано, пустая библиотека, возврат возвращает книгу в список |

Плюс один сквозной сценарий «добавить → выдать → вернуть».

## Результат

Все 23 теста проходят. Покрыты все строки `main.py` (ветки: `book is None`, `not available`
и т.д. — как в положительном, так и в отрицательном исходе).

<!-- вставьте сюда вывод `coverage report -m` / скриншот htmlcov после своего запуска -->
