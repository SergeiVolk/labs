# Задача 4: Чат-бот FAQ для студентов вуза

**Студент:** Волк С.

## Постановка

> ### 4. Чат-бот FAQ для студентов вуза
>
> Бэкенд с базой вопросов-ответов + PostgreSQL. Compose: `bot-api` и `db`. Эндпоинты: найти ответ по
> ключевому слову, добавить FAQ. Миграции/инициализация схемы при старте (скрипт или SQL-том).

## Архитектура

```
 клиент (curl/Postman)
        │  HTTP :8000
        ▼
 ┌──────────────┐   postgresql://…@db:5432   ┌──────────────────┐
 │   bot-api    │ ─────────────────────────► │        db        │
 │ Flask+gunicorn│        сеть backend        │ postgres:16-alpine│
 └──────────────┘                             └──────────────────┘
                                                │ volume pgdata  (данные)
                                                │ ./db/init.sql → /docker-entrypoint-initdb.d (схема + seed)
```

| Сервис | Образ | Порты | Назначение |
|--------|-------|-------|------------|
| `bot-api` | собирается из `bot-api/Dockerfile` (python:3.12-slim, gunicorn, не root) | `8000` → хост | REST API бота |
| `db` | `postgres:16-alpine` | наружу **не** публикуется | хранение FAQ |

**Порядок старта:** `bot-api` зависит от `db` через `depends_on: condition: service_healthy` — API поднимается
только после того, как `pg_isready` в `db` стал успешным.

**Инициализация схемы:** файл `db/init.sql` монтируется в `/docker-entrypoint-initdb.d/` — официальный образ
postgres выполняет его один раз при первом создании тома: создаётся таблица `faq`, уникальный индекс по
`lower(question)` и 6 стартовых вопросов-ответов.

## Структура

```
compose.yaml            # db + bot-api, сеть, том, healthcheck'и
.env.example            # пример переменных окружения (реальный .env не коммитится)
db/init.sql             # схема + начальные данные
bot-api/
  Dockerfile            # образ приложения + HEALTHCHECK
  requirements.txt
  app/main.py           # Flask-приложение (эндпоинты)
  app/repo.py           # PostgresRepo (боевой) и MemoryRepo (для тестов)
  tests/test_api.py     # 16 юнит-тестов API без БД
```

## Запуск

Нужны Docker и Docker Compose v2.

```bash
cp .env.example .env            # при желании поменяйте пароль
docker compose up --build -d
docker compose ps               # оба сервиса должны быть healthy
```

Остановка: `docker compose down` (данные сохраняются в томе `pgdata`);
полный сброс вместе с данными и повторный запуск `init.sql`: `docker compose down -v`.

## Проверка работоспособности

```bash
# 1. health (API + связь с БД)
curl -s localhost:8000/health
# {"db":"up","status":"ok"}

# 2. поиск ответа по ключевому слову (seed-данные из init.sql)
curl -s "localhost:8000/faq/search?q=стипендия"
# {"count":1,"query":"стипендия","results":[{"answer":"Подайте заявление в деканат ...","id":1,...}]}

# 3. добавить вопрос-ответ
curl -s -X POST localhost:8000/faq -H "Content-Type: application/json" \
  -d '{"question":"Где столовая?","answer":"Корпус А, 1 этаж.","keywords":["столовая","еда"]}'
# 201 Created

# 4. найти только что добавленное
curl -s "localhost:8000/faq/search?q=столовая"

# 5. то же самое повторно -> 409 (дубль вопроса); пустой q -> 400
curl -s -o /dev/null -w "%{http_code}\n" "localhost:8000/faq/search?q="     # 400
```

Данные сохраняются между перезапусками:

```bash
docker compose restart
curl -s "localhost:8000/faq/search?q=столовая"      # запись на месте (том pgdata)
docker compose logs bot-api                         # логи запросов
docker compose exec db psql -U faqbot -d faqbot -c "SELECT id, question FROM faq;"
```

## API

| Метод и путь | Описание | Коды |
|--------------|----------|------|
| `GET /health` | статус API и БД | 200 / 503 (БД недоступна) |
| `GET /faq/search?q=<слово>` | поиск по ключевым словам, вопросу и ответу (без учёта регистра, по подстроке); совпадения по ключевым словам идут первыми | 200 / 400 (пустой или слишком длинный `q`) |
| `GET /faq` | весь справочник | 200 |
| `POST /faq` | добавить FAQ: `{"question": str, "answer": str, "keywords": [str]}` (keywords — необязательно) | 201 / 400 (валидация) / 409 (такой вопрос уже есть) |

Ключевые слова нормализуются (нижний регистр, без дублей). Спецсимволы `%` и `_` в поисковом запросе
экранируются — ищутся буквально; параметры в SQL передаются через подстановку драйвера (без SQL-инъекций).

## Тесты (без Docker и БД)

```bash
cd bot-api
pip install Flask
python -m unittest discover -s tests -t . -v
```

16 тестов проверяют эндпоинты на in-memory хранилище: поиск (ключевое слово, регистр, подстрока, пусто),
добавление (201, нормализация, дубль 409, 11 вариантов невалидного ввода → 400), health при недоступной БД (503).
