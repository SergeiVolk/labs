"""Stub API справочника «Староста» — реализует операции из openapi.yaml на данных в памяти.

Запуск:  python api/stub.py      →  http://localhost:8080/docs (Swagger UI), /openapi.yaml (спека)
"""
import pathlib
import time
from collections import defaultdict, deque

from flask import Flask, Response, jsonify, request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATE_LIMIT = 30      # запросов
RATE_WINDOW = 60.0   # секунд

CATEGORIES = [
    {"id": "scholarship", "title": "Стипендии и выплаты"},
    {"id": "schedule", "title": "Расписание и экзамены"},
    {"id": "documents", "title": "Справки и документы"},
]
ANSWERS = [
    {"id": 1, "categoryId": "scholarship", "question": "Как получить стипендию?",
     "answer": "Подайте заявление в деканат до 10 числа текущего месяца.", "keywords": ["стипендия", "деканат"]},
    {"id": 2, "categoryId": "scholarship", "question": "Когда выплачивают стипендию?",
     "answer": "Стипендия выплачивается до 25 числа каждого месяца.", "keywords": ["стипендия", "выплата"]},
    {"id": 3, "categoryId": "schedule", "question": "Где найти расписание занятий?",
     "answer": "На сайте вуза в разделе «Студентам» и в личном кабинете.", "keywords": ["расписание", "занятия"]},
    {"id": 4, "categoryId": "schedule", "question": "Как пересдать экзамен?",
     "answer": "Возьмите направление на пересдачу в деканате.", "keywords": ["пересдача", "экзамен"]},
    {"id": 5, "categoryId": "documents", "question": "Где взять справку об обучении?",
     "answer": "Закажите в личном кабинете, готовность — 3 рабочих дня.", "keywords": ["справка", "обучение"]},
]
FEEDBACK = []


def create_app(rate_limit: int = RATE_LIMIT) -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    hits = defaultdict(deque)

    def error(status, message, **headers):
        resp = jsonify({"error": message})
        resp.status_code = status
        for key, value in headers.items():
            resp.headers[key.replace("_", "-")] = str(value)
        return resp

    @app.before_request
    def limit():
        if request.path in ("/health", "/docs", "/openapi.yaml"):
            return None
        now, bucket = time.monotonic(), hits[request.remote_addr]
        while bucket and now - bucket[0] > RATE_WINDOW:
            bucket.popleft()
        if len(bucket) >= rate_limit:
            return error(429, "rate limit exceeded", Retry_After=int(RATE_WINDOW - (now - bucket[0])) + 1)
        bucket.append(now)
        return None

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "version": "1.0.0"})

    @app.get("/answers/search")
    def search():
        q = (request.args.get("q") or "").strip()
        if not q or len(q) > 100:
            return error(400, "query parameter 'q' is required (1-100 characters)")
        try:
            limit_ = int(request.args.get("limit", 5))
        except ValueError:
            return error(400, "'limit' must be an integer")
        if not 1 <= limit_ <= 10:
            return error(400, "'limit' must be between 1 and 10")
        needle = q.lower()
        by_kw = [a for a in ANSWERS if any(needle in k for k in a["keywords"])]
        rest = [a for a in ANSWERS if a not in by_kw and (needle in a["question"].lower() or needle in a["answer"].lower())]
        results = (by_kw + rest)[:limit_]
        return jsonify({"query": q, "count": len(results), "results": results})

    @app.get("/categories")
    def categories():
        return jsonify([
            {**c, "answersCount": sum(1 for a in ANSWERS if a["categoryId"] == c["id"])} for c in CATEGORIES
        ])

    @app.get("/categories/<category_id>/answers")
    def category_answers(category_id):
        if category_id not in {c["id"] for c in CATEGORIES}:
            return error(404, "category not found")
        return jsonify([a for a in ANSWERS if a["categoryId"] == category_id])

    @app.get("/answers/<int:answer_id>")
    def get_answer(answer_id):
        for a in ANSWERS:
            if a["id"] == answer_id:
                return jsonify(a)
        return error(404, "answer not found")

    @app.post("/feedback")
    def feedback():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error(400, "JSON object expected")
        answer_id, helpful, comment = data.get("answerId"), data.get("helpful"), data.get("comment", "")
        if not isinstance(answer_id, int) or isinstance(answer_id, bool) or answer_id < 1:
            return error(400, "'answerId' must be a positive integer")
        if not isinstance(helpful, bool):
            return error(400, "'helpful' must be a boolean")
        if not isinstance(comment, str) or len(comment) > 500:
            return error(400, "'comment' must be a string up to 500 characters")
        if not any(a["id"] == answer_id for a in ANSWERS):
            return error(404, "answer not found")
        FEEDBACK.append({"answerId": answer_id, "helpful": helpful, "comment": comment})
        return jsonify({"id": len(FEEDBACK), "status": "accepted"}), 201

    @app.get("/openapi.yaml")
    def spec():
        return Response((ROOT / "openapi.yaml").read_text(encoding="utf-8"), mimetype="application/yaml")

    @app.get("/docs")
    def docs():
        return Response(SWAGGER_HTML, mimetype="text/html")

    return app


# Swagger UI подтягивается с CDN (нужен интернет в браузере); сам API от интернета не зависит.
SWAGGER_HTML = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><title>Swagger UI — API справочника</title>
<link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css"></head>
<body><div id="swagger-ui"></div>
<script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>window.ui = SwaggerUIBundle({url: "/openapi.yaml", dom_id: "#swagger-ui"});</script>
</body></html>"""


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=8080)
