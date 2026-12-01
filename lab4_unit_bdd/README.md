# Задача 4: Парсер диапазона дат (строки YYYY-MM-DD)

**Студент:** Волк С.

## Постановка

> ### 4. Парсер диапазона дат (строки YYYY-MM-DD)
>
> Реализуйте:
>
> ```python
> # main.py
> def is_valid_date(s: str) -> bool: ...
> def days_between(start: str, end: str) -> int:
>     """Число дней между датами (end - start), допускается 0; если end < start — ValueError."""
> def in_range(date: str, start: str, end: str) -> bool: ...
> ```
>
> Используйте `datetime.date` из стандартной библиотеки.
> BDD: валидная/невалидная дата, дата внутри/вне диапазона.

Нужно: юнит-тесты (≥ 5), BDD-сценарии Gherkin (≥ 3, с реальными шагами), описание цикла red → green → refactor.

## Структура

```
main.py                    # реализация
tests/test_main.py         # юнит-тесты (unittest, 22 теста)
features/date_range.feature# BDD-сценарии (Gherkin, English)
tests/test_bdd_steps.py    # step definitions (pytest-bdd)
pytest.ini                 # pythonpath=., testpaths=tests
requirements.txt
```

## Правила, принятые в реализации

| Тема | Решение |
|------|---------|
| Формат даты | строго `YYYY-MM-DD` (4-2-2 цифры, только дефисы); `20260315`, `2026-3-5`, `2026/03/15` — невалидны |
| `is_valid_date` | никогда не бросает исключений: любой мусор (включая не-строки) → `False` |
| `days_between` | `end - start`, `0` допустим; `end < start` или невалидная дата → `ValueError` |
| `in_range` | границы **включительно**; невалидная дата или `start > end` → `ValueError` |

## Запуск юнит-тестов

```bash
pip install -r requirements.txt
pytest tests/test_main.py -v
# без pytest:
python -m unittest tests.test_main -v
```

## Запуск BDD

```bash
pytest tests/test_bdd_steps.py -v
# всё сразу (юнит + BDD):
pytest -v
```

В `.feature` — 10 сценариев (один из них `Scenario Outline` на 7 примеров невалидных дат), шаги реализованы в
`tests/test_bdd_steps.py` и реально вызывают функции из `main.py`.

## Red → Green → Refactor (как это было)

**1. RED — тесты раньше кода.** Сначала написаны 22 юнит-теста, в `main.py` лежат только заглушки
(`raise NotImplementedError`). Результат: всё красное.

```
Ran 22 tests in 0.004s
FAILED (errors=25)        # 25 — потому что есть subTest'ы
```

**2. GREEN v1 — самая простая реализация** на `date.fromisoformat()`:

```python
def is_valid_date(s):
    try:
        date.fromisoformat(s); return True
    except ValueError:
        return False
```

Большинство тестов позеленело, но осталось три красных — и они нашли реальные дыры:

```
ERROR: test_non_string_is_invalid       # fromisoformat(None) бросает TypeError, а не ValueError
FAIL:  test_compact_iso_form_is_invalid # Python 3.11+ принимает "20260315" как валидную дату
FAIL:  test_start_after_end_raises      # in_range молча возвращал False для start > end
Ran 22 tests in 0.002s
FAILED (failures=2, errors=1)
```

**3. GREEN v2 — чиним красные тесты:** добавлена строгая проверка формата регулярным выражением
`\d{4}-\d{2}-\d{2}` + проверка `isinstance(s, str)`, `in_range` выбрасывает `ValueError` при `start > end`.

```
Ran 22 tests in 0.000s
OK
```

**4. REFACTOR — при зелёных тестах:** в v2 парсинг и проверки дублировались в каждой функции.
Вынесен хелпер `_parse()` (валидация + разбор в одном месте), импорт заменён на `import datetime`, чтобы
параметр `in_range(date, ...)` не затенял имя `date` и сигнатура осталась как в задании, добавлен docstring
с правилами. Поведение не менялось — тесты остались зелёными:

```
Ran 22 tests in 0.001s
OK
```

**Вывод:** тест на `"20260315"` — классический пример, где «очевидная» реализация через стандартную
библиотеку проходит happy-path, но нарушает контракт строгого формата; поймали это только потому, что
тест был написан до кода.
