# Задача 4: Чат-бот поддержки студентов вуза

**Студент:** Волк С.

## Постановка

> ### 4. Чат-бот поддержки студентов вуза
>
> Справочник ответов по учебным вопросам. User: как задать вопрос, чего бот не умеет. Tech: источник FAQ, лимиты.
> OpenAPI: поиск ответа, список категорий FAQ, отправка обратной связи, health.

## Документация

* [Руководство пользователя](docs/user.md) — как начать, как задать вопрос, чего бот не умеет, частые проблемы;
* [Техническая документация](docs/tech.md) — архитектура, структура репозитория, запуск, источник FAQ, лимиты;
* OpenAPI: [`openapi.yaml`](openapi.yaml) — 6 операций: `health`, поиск ответа, список категорий, ответы категории,
  ответ по id, отправка обратной связи.

## Как посмотреть спецификацию

**Вариант 1 — Swagger UI на stub-сервере:**

```bash
pip install Flask PyYAML
python api/stub.py
# откройте http://localhost:8080/docs
```

**Вариант 2 — без запуска:** вставьте содержимое `openapi.yaml` на <https://editor.swagger.io>.

## Проверка

```bash
python scripts/validate_spec.py             # структура OpenAPI 3.x: paths, info, components, $ref, operationId
python -m unittest discover -s tests -t .   # 11 тестов: спека валидна, stub соответствует спеке
```

Примеры запросов к stub:

```bash
curl "localhost:8080/answers/search?q=стипендия"
curl localhost:8080/categories
curl -X POST localhost:8080/feedback -H "Content-Type: application/json" \
     -d '{"answerId":1,"helpful":false,"comment":"Срок устарел"}'
```

## Связность документов

Одни и те же сущности и числа во всех трёх частях: категории `scholarship` / `schedule` / `documents`, лимиты
(30 запросов в минуту, `q` ≤ 100 символов, комментарий ≤ 500), единый формат ошибки `{"error": "..."}`.
