"""Проверка структуры openapi.yaml и соответствия stub-сервера спецификации."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_spec  # noqa: E402
from api.stub import create_app  # noqa: E402

SPEC = validate_spec.load(ROOT / "openapi.yaml")


class TestSpec(unittest.TestCase):
    def test_structure_is_valid(self):
        errors, count = validate_spec.validate(SPEC)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(count, 6)

    def test_validator_detects_broken_ref(self):
        broken = {"openapi": "3.0.3", "info": {"title": "t", "version": "1"},
                  "paths": {"/a": {"get": {"operationId": "a", "responses": {"200": {"description": "ok",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Nope"}}}}}}}},
                  "components": {"schemas": {"X": {"type": "object"}}}}
        errors, _ = validate_spec.validate(broken)
        self.assertTrue(any("Nope" in e for e in errors))


class TestStubMatchesSpec(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_every_spec_path_is_served_by_stub(self):
        routes = {re.sub(r"<(?:\w+:)?(\w+)>", r"{\1}", r.rule) for r in create_app().url_map.iter_rules()}
        for path in SPEC["paths"]:
            camel_to_snake = {re.sub(r"\{\w+\}", "{x}", p): p for p in routes}
            self.assertIn(re.sub(r"\{\w+\}", "{x}", path), camel_to_snake, path)

    def test_health(self):
        self.assertEqual(self.client.get("/health").get_json()["status"], "ok")

    def test_search_found_and_empty(self):
        ok = self.client.get("/answers/search?q=стипендия").get_json()
        self.assertEqual(ok["count"], 2)
        empty = self.client.get("/answers/search?q=космос").get_json()
        self.assertEqual((empty["count"], empty["results"]), (0, []))

    def test_search_validation(self):
        self.assertEqual(self.client.get("/answers/search").status_code, 400)
        self.assertEqual(self.client.get("/answers/search?q=" + "a" * 101).status_code, 400)
        self.assertEqual(self.client.get("/answers/search?q=a&limit=0").status_code, 400)
        self.assertEqual(self.client.get("/answers/search?q=a&limit=11").status_code, 400)
        self.assertEqual(self.client.get("/answers/search?q=стипендия&limit=1").get_json()["count"], 1)

    def test_categories_and_answers_by_category(self):
        cats = self.client.get("/categories").get_json()
        self.assertEqual({c["id"] for c in cats}, {"scholarship", "schedule", "documents"})
        self.assertEqual(sum(c["answersCount"] for c in cats), 5)
        self.assertEqual(len(self.client.get("/categories/scholarship/answers").get_json()), 2)
        self.assertEqual(self.client.get("/categories/nope/answers").status_code, 404)

    def test_get_answer(self):
        self.assertEqual(self.client.get("/answers/1").get_json()["id"], 1)
        self.assertEqual(self.client.get("/answers/999").status_code, 404)

    def test_feedback(self):
        created = self.client.post("/feedback", json={"answerId": 1, "helpful": False, "comment": "устарело"})
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.get_json()["status"], "accepted")
        self.assertEqual(self.client.post("/feedback", json={"answerId": 999, "helpful": True}).status_code, 404)
        for bad in ({}, {"answerId": 1}, {"answerId": "1", "helpful": True}, {"answerId": 1, "helpful": "yes"},
                    {"answerId": 1, "helpful": True, "comment": "x" * 501}):
            with self.subTest(bad=bad):
                self.assertEqual(self.client.post("/feedback", json=bad).status_code, 400)

    def test_rate_limit_returns_429_with_retry_after(self):
        client = create_app(rate_limit=3).test_client()
        codes = [client.get("/categories").status_code for _ in range(4)]
        self.assertEqual(codes, [200, 200, 200, 429])
        self.assertIn("Retry-After", client.get("/categories").headers)

    def test_spec_and_docs_pages(self):
        self.assertIn("openapi: 3.0.3", self.client.get("/openapi.yaml").get_data(as_text=True))
        self.assertIn("swagger-ui", self.client.get("/docs").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
