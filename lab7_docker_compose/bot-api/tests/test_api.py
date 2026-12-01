"""Тесты API на in-memory хранилище (БД не нужна): python -m unittest discover -s tests -t ."""
import unittest

from app.main import create_app
from app.repo import MemoryRepo, escape_like, normalize_keywords


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.repo = MemoryRepo()
        self.client = create_app(self.repo).test_client()
        self.client.post("/faq", json={
            "question": "Как получить стипендию?",
            "answer": "Подайте заявление в деканат до 10 числа.",
            "keywords": ["стипендия", "деканат"],
        })
        self.client.post("/faq", json={
            "question": "Где найти расписание?",
            "answer": "На сайте вуза в разделе «Студентам».",
            "keywords": ["расписание"],
        })


class TestHealth(ApiTestCase):
    def test_ok(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json(), {"status": "ok", "db": "up"})

    def test_db_down_gives_503(self):
        client = create_app(MemoryRepo(available=False)).test_client()
        resp = client.get("/health")
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.get_json()["db"], "down")


class TestSearch(ApiTestCase):
    def test_finds_by_keyword(self):
        data = self.client.get("/faq/search", query_string={"q": "стипендия"}).get_json()
        self.assertEqual(data["count"], 1)
        self.assertIn("деканат", data["results"][0]["answer"])

    def test_case_insensitive_and_substring(self):
        data = self.client.get("/faq/search", query_string={"q": "РАСПИС"}).get_json()
        self.assertEqual(data["count"], 1)

    def test_finds_by_text_when_not_in_keywords(self):
        data = self.client.get("/faq/search", query_string={"q": "сайте"}).get_json()
        self.assertEqual(data["count"], 1)

    def test_nothing_found_gives_empty_list(self):
        resp = self.client.get("/faq/search", query_string={"q": "общежитие"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["results"], [])

    def test_missing_or_blank_q_is_400(self):
        self.assertEqual(self.client.get("/faq/search").status_code, 400)
        self.assertEqual(self.client.get("/faq/search", query_string={"q": "   "}).status_code, 400)

    def test_too_long_q_is_400(self):
        self.assertEqual(self.client.get("/faq/search", query_string={"q": "a" * 101}).status_code, 400)

    def test_cyrillic_is_not_escaped_in_json(self):
        raw = self.client.get("/faq/search", query_string={"q": "стипендия"}).get_data(as_text=True)
        self.assertIn("стипендию", raw)


class TestAdd(ApiTestCase):
    def test_add_returns_201_and_record(self):
        resp = self.client.post("/faq", json={
            "question": "Как пересдать экзамен?", "answer": "Через деканат.", "keywords": ["Пересдача", "экзамен", "пересдача"],
        })
        self.assertEqual(resp.status_code, 201)
        body = resp.get_json()
        self.assertEqual(body["keywords"], ["пересдача", "экзамен"])  # нормализация + дубли убраны
        self.assertEqual(self.client.get("/faq").get_json()["count"], 3)

    def test_added_item_is_searchable(self):
        self.client.post("/faq", json={"question": "Где общежитие?", "answer": "ул. Студенческая, 1", "keywords": "общежитие"})
        self.assertEqual(self.client.get("/faq/search", query_string={"q": "общежитие"}).get_json()["count"], 1)

    def test_keywords_optional(self):
        resp = self.client.post("/faq", json={"question": "Q?", "answer": "A."})
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.get_json()["keywords"], [])

    def test_duplicate_question_is_409(self):
        resp = self.client.post("/faq", json={"question": "как получить стипендию?", "answer": "x"})
        self.assertEqual(resp.status_code, 409)

    def test_validation_errors_are_400(self):
        bad_payloads = [
            None,
            [],
            {},
            {"question": "", "answer": "a"},
            {"question": "q", "answer": "  "},
            {"question": 5, "answer": "a"},
            {"question": "q" * 501, "answer": "a"},
            {"question": "q", "answer": "a" * 4001},
            {"question": "q", "answer": "a", "keywords": 42},
            {"question": "q", "answer": "a", "keywords": [1, 2]},
            {"question": "q", "answer": "a", "keywords": ["k"] * 21},
        ]
        for payload in bad_payloads:
            with self.subTest(payload=str(payload)[:40]):
                resp = self.client.post("/faq", json=payload) if payload is not None else self.client.post("/faq", data="not json")
                self.assertEqual(resp.status_code, 400)
                self.assertIn("error", resp.get_json())


class TestHelpers(unittest.TestCase):
    def test_escape_like(self):
        self.assertEqual(escape_like("100%_a\\b"), "100\\%\\_a\\\\b")

    def test_normalize_keywords(self):
        self.assertEqual(normalize_keywords(" A, b ,a,, "), "a,b")
        self.assertEqual(normalize_keywords(None), "")
        self.assertEqual(normalize_keywords(["X", "x", " y "]), "x,y")


if __name__ == "__main__":
    unittest.main()
