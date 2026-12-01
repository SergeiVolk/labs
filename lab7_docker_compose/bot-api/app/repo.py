"""Слой хранения FAQ: PostgreSQL (боевой) и in-memory (для тестов)."""
import threading
from typing import Dict, List, Optional


class DuplicateQuestion(Exception):
    """Такой вопрос уже есть в базе."""


def escape_like(text: str) -> str:
    """Экранировать спецсимволы LIKE (\\, %, _), чтобы ключевое слово искалось буквально."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def normalize_keywords(keywords) -> str:
    """Список/строку ключевых слов -> 'слово1,слово2' (нижний регистр, без дублей, без пустых)."""
    if keywords is None:
        return ""
    if isinstance(keywords, str):
        keywords = keywords.split(",")
    seen, result = set(), []
    for kw in keywords:
        kw = str(kw).strip().lower()
        if kw and kw not in seen:
            seen.add(kw)
            result.append(kw)
    return ",".join(result)


def _row_to_dict(row) -> Dict:
    return {
        "id": row[0],
        "question": row[1],
        "answer": row[2],
        "keywords": [k for k in row[3].split(",") if k],
    }


class PostgresRepo:
    """Хранилище на PostgreSQL. Схема создаётся скриптом db/init.sql при первом старте БД."""

    def __init__(self, dsn: str) -> None:
        import psycopg  # импорт здесь, чтобы тесты без БД не требовали драйвера

        self._psycopg = psycopg
        self._dsn = dsn

    def _connect(self):
        return self._psycopg.connect(self._dsn, connect_timeout=3)

    def ping(self) -> bool:
        try:
            with self._connect() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception:
            return False

    def search(self, keyword: str) -> List[Dict]:
        pattern = f"%{escape_like(keyword.strip())}%"
        sql = (
            "SELECT id, question, answer, keywords FROM faq "
            "WHERE keywords ILIKE %(p)s ESCAPE '\\' "
            "   OR question ILIKE %(p)s ESCAPE '\\' "
            "   OR answer   ILIKE %(p)s ESCAPE '\\' "
            "ORDER BY (keywords ILIKE %(p)s ESCAPE '\\') DESC, id"
        )
        with self._connect() as conn:
            rows = conn.execute(sql, {"p": pattern}).fetchall()
        return [_row_to_dict(r) for r in rows]

    def list_all(self) -> List[Dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT id, question, answer, keywords FROM faq ORDER BY id").fetchall()
        return [_row_to_dict(r) for r in rows]

    def add(self, question: str, answer: str, keywords) -> Dict:
        kw = normalize_keywords(keywords)
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "INSERT INTO faq (question, answer, keywords) VALUES (%s, %s, %s) "
                    "RETURNING id, question, answer, keywords",
                    (question, answer, kw),
                ).fetchone()
        except self._psycopg.errors.UniqueViolation as exc:
            raise DuplicateQuestion(question) from exc
        return _row_to_dict(row)


class MemoryRepo:
    """Хранилище в памяти — для юнит-тестов API без поднятой БД."""

    def __init__(self, available: bool = True) -> None:
        self._rows: List[Dict] = []
        self._next_id = 1
        self._lock = threading.Lock()
        self.available = available

    def ping(self) -> bool:
        return self.available

    def search(self, keyword: str) -> List[Dict]:
        needle = keyword.strip().lower()
        by_kw, others = [], []
        for row in self._rows:
            in_kw = any(needle in k for k in row["keywords"])
            in_text = needle in row["question"].lower() or needle in row["answer"].lower()
            if in_kw:
                by_kw.append(dict(row))
            elif in_text:
                others.append(dict(row))
        return by_kw + others

    def list_all(self) -> List[Dict]:
        return [dict(r) for r in self._rows]

    def add(self, question: str, answer: str, keywords) -> Optional[Dict]:
        with self._lock:
            if any(r["question"].lower() == question.lower() for r in self._rows):
                raise DuplicateQuestion(question)
            row = {
                "id": self._next_id,
                "question": question,
                "answer": answer,
                "keywords": [k for k in normalize_keywords(keywords).split(",") if k],
            }
            self._next_id += 1
            self._rows.append(row)
            return dict(row)
