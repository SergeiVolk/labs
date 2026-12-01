"""Генерация пароля по политике."""
import secrets
from typing import Optional

from .policy import Policy


def generate_password(policy: Policy, rng: Optional[secrets.SystemRandom] = None) -> str:
    """Сгенерировать пароль, гарантированно содержащий символ каждого включённого класса.

    rng — для тестов можно передать детерминированный random.Random(seed);
    по умолчанию используется криптостойкий secrets.SystemRandom.
    """
    policy.validate()
    rng = rng or secrets.SystemRandom()
    classes = policy.classes()
    # по одному символу из каждого класса — гарантирует выполнение политики
    chars = [rng.choice(alphabet) for alphabet in classes]
    pool = "".join(classes)
    chars += [rng.choice(pool) for _ in range(policy.length - len(chars))]
    rng.shuffle(chars)
    return "".join(chars)
