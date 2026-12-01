"""Генератор паролей для учебных учёток по политике (длина, классы символов)."""
from .policy import Policy, PolicyError, check_password
from .generator import generate_password

__all__ = ["Policy", "PolicyError", "check_password", "generate_password"]
__version__ = "1.0.0"
