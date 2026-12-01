"""Сборка статической «документации» для деплоя: CLI-справка + инструкция -> public/index.html.

Это и есть упрощённый CD-артефакт: пайплайн публикует каталог public/ (GitHub Pages / artifact).
"""
import html
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from passgen import __version__  # noqa: E402
from passgen.__main__ import build_parser  # noqa: E402

PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>passgen {version} — генератор паролей для учебных учёток</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 46rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
    pre  {{ background: #f4f4f4; padding: 1rem; overflow-x: auto; border-radius: 6px; }}
    code {{ background: #f4f4f4; padding: 0 .25rem; border-radius: 3px; }}
  </style>
</head>
<body>
  <h1>passgen {version}</h1>
  <p>Консольный генератор паролей по политике: длина и классы символов (строчные, заглавные, цифры, спецсимволы).
     Пароль всегда содержит хотя бы один символ каждого включённого класса.</p>

  <h2>Установка и запуск</h2>
  <pre>git clone &lt;URL репозитория&gt;
cd lab6_cicd_pipeline
python -m passgen -l 16 --symbols</pre>

  <h2>Справка CLI</h2>
  <pre>{help_text}</pre>

  <h2>Коды возврата</h2>
  <ul>
    <li><code>0</code> — успех;</li>
    <li><code>2</code> — некорректная политика или аргументы (сообщение в stderr).</li>
  </ul>
</body>
</html>
"""


def build(out_dir: pathlib.Path) -> pathlib.Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    help_text = build_parser().format_help()
    (out_dir / "passgen-help.txt").write_text(help_text, encoding="utf-8")
    index = out_dir / "index.html"
    index.write_text(
        PAGE.format(version=__version__, help_text=html.escape(help_text)), encoding="utf-8"
    )
    return index


if __name__ == "__main__":
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "public"
    path = build(target)
    print(f"built: {path}")
