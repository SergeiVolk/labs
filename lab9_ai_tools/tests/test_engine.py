"""Тесты FAQ-движка (unittest; также запускаются через pytest)."""
import unittest

from faq_engine import FaqEngine, FaqEntry, normalize, tokenize
from faq_engine.engine import tokens_match

ENTRIES = [
    FaqEntry(1, "Как получить стипендию?", "Подайте заявление в деканат до 10 числа.", ("стипендия", "деканат")),
    FaqEntry(2, "Когда выплачивают стипендию?", "Выплата стипендии — до 25 числа каждого месяца.", ("стипендия", "выплата")),
    FaqEntry(3, "Где найти расписание занятий?", "На сайте вуза в разделе «Студентам».", ("расписание",)),
    FaqEntry(4, "Как пересдать экзамен?", "Возьмите направление на пересдачу в деканате.", ("пересдача", "экзамен")),
    FaqEntry(5, "Как подключиться к Wi-Fi в общежитии?", "Логин и пароль выдаёт комендант.", ("wifi", "интернет")),
    FaqEntry(6, "Как восстановить пароль от кабинета?", "Нажмите «Забыли пароль» на странице входа.", ("пароль", "кабинет")),
]


def ids(matches):
    return [m.entry.id for m in matches]


class TestNormalizeAndTokenize(unittest.TestCase):
    def test_lowercase_and_yo(self):
        self.assertEqual(normalize("ЁЛКА Ёж"), "елка еж")

    def test_punctuation_is_separator(self):
        self.assertEqual(tokenize("Стипендия, деканат!!! (срок)"), ["стипендия", "деканат", "срок"])

    def test_stopwords_and_short_tokens_removed(self):
        self.assertEqual(tokenize("Как получить стипендию в вузе?"), ["получить", "стипендию", "вузе"])
        self.assertEqual(tokenize("я и в на"), [])

    def test_hyphen_and_digits(self):
        self.assertEqual(tokenize("Wi-Fi 2026"), ["wi", "fi", "2026"])

    def test_underscore_is_not_part_of_token(self):
        self.assertEqual(tokenize("test_value"), ["test", "value"])


class TestTokensMatch(unittest.TestCase):
    def test_word_forms_match(self):
        for a, b in [("стипендия", "стипендию"), ("экзамен", "экзамена"), ("пересдать", "пересдача"),
                     ("сайт", "сайте"), ("справка", "справку")]:
            with self.subTest(a=a, b=b):
                self.assertTrue(tokens_match(a, b))
                self.assertTrue(tokens_match(b, a))

    def test_different_words_do_not_match(self):
        for a, b in [("пароль", "паровоз"), ("кабинет", "кабан"), ("сессия", "семестр"), ("зачет", "зачисление")]:
            with self.subTest(a=a, b=b):
                self.assertFalse(tokens_match(a, b))


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.engine = FaqEngine(ENTRIES)

    def test_no_matches_gives_empty_list(self):
        self.assertEqual(self.engine.search("космические корабли"), [])

    def test_several_matches_ranked_by_score(self):
        result = self.engine.search("стипендия деканат")
        self.assertEqual(ids(result)[0], 1)           # совпало по двум ключевым словам
        self.assertIn(2, ids(result))                 # «стипендия» есть и в другой записи
        self.assertGreater(result[0].score, result[1].score)

    def test_equal_scores_are_ordered_by_id(self):
        result = self.engine.search("стипендия")
        self.assertEqual(ids(result), [1, 2])
        self.assertEqual(result[0].score, result[1].score)

    def test_keyword_outranks_text_match(self):
        # «деканате» только в ответе записи 4, «деканат» — ключевое слово записи 1
        result = self.engine.search("деканат")
        self.assertEqual(ids(result), [1, 4])
        self.assertGreater(result[0].score, result[1].score)

    def test_case_punctuation_and_yo_insensitive(self):
        self.assertEqual(ids(self.engine.search("СТИПЕНДИЯ!!!")), ids(self.engine.search("стипендия")))

    def test_word_forms_found(self):
        self.assertEqual(ids(self.engine.search("как пересдать экзамены")), [4])

    def test_wifi_variants(self):
        self.assertEqual(ids(self.engine.search("wi-fi"))[:1], [5])
        self.assertEqual(ids(self.engine.search("WiFi"))[:1], [5])

    def test_no_false_positive_on_similar_prefix(self):
        engine = FaqEngine([FaqEntry(1, "Паровоз", "Про паровозы", ("паровоз",))])
        self.assertEqual(engine.search("пароль"), [])

    def test_empty_whitespace_and_stopword_only_queries(self):
        for query in ("", "   ", "как это", "!!!", "я и в"):
            with self.subTest(query=query):
                self.assertEqual(self.engine.search(query), [])

    def test_repeated_words_do_not_inflate_score(self):
        once = self.engine.search("стипендия")[0].score
        many = self.engine.search("стипендия стипендия стипендия")[0].score
        self.assertEqual(once, many)

    def test_limit(self):
        self.assertEqual(len(self.engine.search("стипендия деканат пароль", limit=2)), 2)
        self.assertEqual(len(self.engine.search("стипендия", limit=1)), 1)

    def test_invalid_limit_and_query_type(self):
        with self.assertRaises(ValueError):
            self.engine.search("стипендия", limit=0)
        with self.assertRaises(TypeError):
            self.engine.search(None)

    def test_empty_engine(self):
        self.assertEqual(FaqEngine([]).search("стипендия"), [])

    def test_entries_without_keywords(self):
        engine = FaqEngine([FaqEntry(1, "Где столовая?", "Корпус А, 1 этаж.")])
        self.assertEqual(ids(engine.search("столовая")), [1])


if __name__ == "__main__":
    unittest.main()
