"""bot-api: FAQ-бот для студентов вуза (Flask).

Эндпоинты:
  GET  /health            — состояние сервиса и БД
  GET  /faq/search?q=...  — найти ответы по ключевому слову
  GET  /faq               — весь справочник
  POST /faq               — добавить вопрос-ответ (JSON: question, answer, keywords[])
"""
import os

from flask import Flask, jsonify, request

from .repo import DuplicateQuestion, PostgresRepo

MAX_QUESTION = 500
MAX_ANSWER = 4000
MAX_KEYWORDS = 20


def create_app(repo=None) -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False  # кириллица в ответах читаемая
    if repo is None:
        repo = PostgresRepo(os.environ["DATABASE_URL"])
    app.config["REPO"] = repo

    def error(status: int, message: str):
        return jsonify({"error": message}), status

    @app.get("/health")
    def health():
        if repo.ping():
            return jsonify({"status": "ok", "db": "up"})
        return jsonify({"status": "degraded", "db": "down"}), 503

    @app.get("/faq/search")
    def search():
        q = (request.args.get("q") or "").strip()
        if not q:
            return error(400, "query parameter 'q' is required")
        if len(q) > 100:
            return error(400, "query parameter 'q' is too long (max 100)")
        results = repo.search(q)
        return jsonify({"query": q, "count": len(results), "results": results})

    @app.get("/faq")
    def list_faq():
        items = repo.list_all()
        return jsonify({"count": len(items), "results": items})

    @app.post("/faq")
    def add_faq():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error(400, "JSON object expected")
        question = data.get("question")
        answer = data.get("answer")
        keywords = data.get("keywords", [])
        if not isinstance(question, str) or not question.strip():
            return error(400, "'question' must be a non-empty string")
        if not isinstance(answer, str) or not answer.strip():
            return error(400, "'answer' must be a non-empty string")
        if len(question.strip()) > MAX_QUESTION:
            return error(400, f"'question' is too long (max {MAX_QUESTION})")
        if len(answer.strip()) > MAX_ANSWER:
            return error(400, f"'answer' is too long (max {MAX_ANSWER})")
        if not isinstance(keywords, (list, str)) or (
            isinstance(keywords, list) and (len(keywords) > MAX_KEYWORDS or not all(isinstance(k, str) for k in keywords))
        ):
            return error(400, f"'keywords' must be a string or a list of up to {MAX_KEYWORDS} strings")
        try:
            created = repo.add(question.strip(), answer.strip(), keywords)
        except DuplicateQuestion:
            return error(409, "this question already exists")
        return jsonify(created), 201

    return app
