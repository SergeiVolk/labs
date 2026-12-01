# Задача 4: Генератор паролей для учебных учёток

**Студент:** Волк С.

![CI/CD](https://github.com/<user>/<repo>/actions/workflows/ci.yml/badge.svg)
<!-- замените <user>/<repo> на свои после публикации репозитория -->

## Постановка

> ### 4. Генератор паролей для учебных учёток
>
> Модуль генерации пароля по политике (длина, классы символов). Тесты политики. Пайплайн тестирует и
> «деплоит» CLI-справку / статическую инструкцию (Pages или artifact).

## Что внутри

```
passgen/
  policy.py        # Policy (длина, классы символов), валидация, check_password()
  generator.py     # generate_password(): символ из каждого класса + добор + shuffle (secrets)
  __main__.py      # CLI: python -m passgen -l 16 --symbols -n 3
tests/             # 29 unit-тестов (политика, генератор, CLI, сборка документации)
scripts/
  build_docs.py    # собирает public/index.html (CLI-справка + инструкция)
  deploy.sh        # учебный «деплой»: копирует public/ в целевой каталог с логом
.github/workflows/ci.yml   # пайплайн GitHub Actions
.gitlab-ci.yml             # эквивалент для GitLab
```

**Политика:** длина 6–128; включаемые классы — строчные, заглавные, цифры, спецсимволы
`!@#$%^&*()-_=+[]{}?`; хотя бы один класс; длина ≥ числа включённых классов. Сгенерированный пароль
всегда содержит минимум один символ каждого включённого класса и не содержит символов выключенных.
Генерация — через `secrets.SystemRandom` (криптостойко).

## Как запустить локально

Зависимости не нужны (только стандартная библиотека, Python 3.10+).

```bash
# тесты
python -m unittest discover -s tests -t . -v

# CLI
python -m passgen                    # 12 символов: a-z, A-Z, 0-9
python -m passgen -l 16 --symbols    # + спецсимволы
python -m passgen -n 5 --no-upper    # 5 паролей без заглавных
python -m passgen --help

# собрать «документацию» и сымитировать деплой
python scripts/build_docs.py public
bash scripts/deploy.sh deploy_target
```

## Как устроен CI/CD

Файл `.github/workflows/ci.yml`, три задачи (jobs):

| Job | Когда | Что делает |
|-----|-------|------------|
| `test` | push и pull request в `main` | матрица Python 3.10 / 3.11 / 3.12, `python -m unittest discover` — **падает красным при провале любого теста** |
| `build-docs` | после успешного `test` | `scripts/build_docs.py` собирает `public/` (CLI-справка + инструкция), выкладывает как **workflow artifact** `passgen-docs` |
| `deploy` | **только** push в `main` (не для PR и не для других веток) после `build-docs` | публикация `public/` на **GitHub Pages** (`actions/deploy-pages`) |

Схема: `test (3 версии Python) → build-docs (artifact) → deploy (Pages, только main)`.

**Что считается успешным деплоем:** зелёный job `deploy`, в нём виден URL страницы
(`https://<user>.github.io/<repo>/`), а по нему открывается страница с CLI-справкой `passgen`.
Для PR деплой не запускается — виден только артефакт `passgen-docs` (его можно скачать со страницы запуска).

> Один раз в репозитории: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
> Секреты не используются.

### Как проверить статус CI

1. Вкладка **Actions** репозитория → последний запуск «CI/CD» (или badge вверху README).
2. Внутри запуска — три job'а; в `build-docs` внизу страницы блок **Artifacts → passgen-docs**.
3. Чтобы увидеть «красный» пайплайн: сломайте любой тест (например, поменяйте ожидаемую длину в
   `tests/test_generator.py`), сделайте push — job `test` станет красным, `build-docs` и `deploy`
   не запустятся.

Для GitLab есть эквивалентный `.gitlab-ci.yml` (stages: test → build → deploy, `pages` публикует `public/`).

## Скриншот успешного прогона

<!-- после первого push вставьте сюда скриншот вкладки Actions / Pipelines -->
