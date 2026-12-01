"""FAQ-движок для бота вуза: поиск ответа по ключевым словам с простым scoring.

Как считается релевантность
---------------------------
Запрос нормализуется и разбивается на токены (без стоп-слов, без дублей). Для каждого токена запроса
ищется лучшее совпадение среди токенов записи FAQ; вес совпадения зависит от поля:

    keywords — 3,   question — 2,   answer — 1

score записи = сумма лучших весов по всем токенам запроса. Записи с score == 0 отбрасываются,
остальные сортируются по убыванию score, при равенстве — по id (детерминированно).
"""
import re
from dataclasses import dataclass, field
from typing import Iterable, List, Sequence, Tuple

WEIGHT_KEYWORDS = 3
WEIGHT_QUESTION = 2
WEIGHT_ANSWER = 1

MIN_TOKEN_LEN = 2

STOPWORDS = frozenset(
    """
    а без бы в во вот для до его ее если есть еще за и из или их как ко ли мне можно мой моя на над не но о об
    он она они оно от по под при про с со так там то у что это я где когда какой какая какие кто почему нужно
    the a an is are of to in on for and or
    """.split()
)

_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)  # буквы и цифры любых алфавитов, без «_»


def normalize(text: str) -> str:
    """Нижний регистр, «ё» → «е»."""
    return text.lower().replace("ё", "е")


def tokenize(text: str) -> List[str]:
    """Нормализованные токены без стоп-слов и слишком коротких слов (порядок сохраняется)."""
    return [
        tok
        for tok in _TOKEN_RE.findall(normalize(text))
        if len(tok) >= MIN_TOKEN_LEN and tok not in STOPWORDS
    ]


def tokens_match(a: str, b: str) -> bool:
    """Приблизительное совпадение словоформ без морфологического анализатора.

    * короткие слова (< 6 букв) — одно должно быть началом другого («сайт» ~ «сайте»);
    * длинные — общий префикс не короче max(5, min_len - 2) («стипендия» ~ «стипендию»,
      но «пароль» !~ «паровоз»).
    """
    if a == b:
        return True
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    if len(short) < 6:
        return long_.startswith(short) and len(short) >= 3
    common = 0
    for x, y in zip(a, b):
        if x != y:
            break
        common += 1
    return common >= max(5, len(short) - 2)


@dataclass(frozen=True)
class FaqEntry:
    id: int
    question: str
    answer: str
    keywords: Sequence[str] = field(default_factory=tuple)


@dataclass(frozen=True)
class Match:
    entry: FaqEntry
    score: int


class FaqEngine:
    def __init__(self, entries: Iterable[FaqEntry]) -> None:
        self._index: List[Tuple[FaqEntry, List[Tuple[int, List[str]]]]] = []
        for entry in entries:
            fields = [
                (WEIGHT_KEYWORDS, [t for kw in entry.keywords for t in tokenize(kw)]),
                (WEIGHT_QUESTION, tokenize(entry.question)),
                (WEIGHT_ANSWER, tokenize(entry.answer)),
            ]
            self._index.append((entry, fields))

    def search(self, query: str, limit: int = 3) -> List[Match]:
        """Найти записи по запросу; пустой список, если совпадений нет."""
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        if limit < 1:
            raise ValueError("limit must be >= 1")
        query_tokens = list(dict.fromkeys(tokenize(query)))  # без дублей, порядок сохранён
        if not query_tokens:
            return []
        matches = []
        for entry, fields in self._index:
            score = 0
            for q_tok in query_tokens:
                best = 0
                for weight, tokens in fields:
                    if weight > best and any(tokens_match(q_tok, t) for t in tokens):
                        best = weight
                score += best
            if score:
                matches.append(Match(entry, score))
        matches.sort(key=lambda m: (-m.score, m.entry.id))
        return matches[:limit]
