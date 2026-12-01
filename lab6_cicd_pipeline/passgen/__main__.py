"""CLI: python -m passgen --length 16 --symbols"""
import argparse
import sys

from . import Policy, PolicyError, __version__, generate_password

DESCRIPTION = "Генератор паролей для учебных учёток по политике (длина, классы символов)."
EPILOG = """Примеры:
  python -m passgen                       пароль по умолчанию (12 символов: a-z, A-Z, 0-9)
  python -m passgen -l 16 --symbols       16 символов + спецсимволы
  python -m passgen -n 5 --no-upper       5 паролей без заглавных букв
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="passgen",
        description=DESCRIPTION,
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-l", "--length", type=int, default=12, help="длина пароля (6..128, по умолчанию 12)")
    parser.add_argument("-n", "--count", type=int, default=1, help="сколько паролей сгенерировать (по умолчанию 1)")
    parser.add_argument("--no-lower", action="store_true", help="не использовать строчные буквы")
    parser.add_argument("--no-upper", action="store_true", help="не использовать заглавные буквы")
    parser.add_argument("--no-digits", action="store_true", help="не использовать цифры")
    parser.add_argument("--symbols", action="store_true", help="добавить спецсимволы !@#$%%^&*()-_=+[]{}?")
    parser.add_argument("--version", action="version", version=f"passgen {__version__}")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.count < 1:
        print("error: --count must be >= 1", file=sys.stderr)
        return 2
    policy = Policy(
        length=args.length,
        lower=not args.no_lower,
        upper=not args.no_upper,
        digits=not args.no_digits,
        symbols=args.symbols,
    )
    try:
        for _ in range(args.count):
            print(generate_password(policy))
    except PolicyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
