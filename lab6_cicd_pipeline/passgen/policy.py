"""Политика пароля и проверка пароля на соответствие ей."""
import string
from dataclasses import dataclass

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{}?"

MAX_LENGTH = 128


class PolicyError(ValueError):
    """Политика некорректна (нельзя сгенерировать пароль)."""


@dataclass(frozen=True)
class Policy:
    length: int = 12
    lower: bool = True
    upper: bool = True
    digits: bool = True
    symbols: bool = False

    def classes(self):
        """Включённые классы символов (в порядке lower, upper, digits, symbols)."""
        result = []
        if self.lower:
            result.append(LOWER)
        if self.upper:
            result.append(UPPER)
        if self.digits:
            result.append(DIGITS)
        if self.symbols:
            result.append(SYMBOLS)
        return result

    def validate(self) -> None:
        if not isinstance(self.length, int) or isinstance(self.length, bool):
            raise PolicyError("length must be an integer")
        if self.length > MAX_LENGTH:
            raise PolicyError(f"length must be <= {MAX_LENGTH}")
        classes = self.classes()
        if not classes:
            raise PolicyError("at least one character class must be enabled")
        if self.length < len(classes):
            raise PolicyError(
                f"length must be >= number of enabled classes ({len(classes)})"
            )
        if self.length < 6:
            raise PolicyError("length must be >= 6")


def check_password(password: str, policy: Policy) -> bool:
    """True, если пароль удовлетворяет политике (длина и наличие/отсутствие классов)."""
    policy.validate()
    if len(password) != policy.length:
        return False
    checks = (
        (policy.lower, LOWER),
        (policy.upper, UPPER),
        (policy.digits, DIGITS),
        (policy.symbols, SYMBOLS),
    )
    allowed = ""
    for enabled, alphabet in checks:
        has_class = any(ch in alphabet for ch in password)
        if enabled:
            allowed += alphabet
            if not has_class:
                return False
        elif has_class:
            return False
    return all(ch in allowed for ch in password)
