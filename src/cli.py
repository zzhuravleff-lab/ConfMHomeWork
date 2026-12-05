"""Интерфейс командной строки для транслятора конфигурации."""

import argparse
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    """Создаёт и настраивает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="cfg2toml",
        description="Транслятор учебного конфигурационного языка в TOML.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=Path,
        help="Путь к входному файлу конфигурации.",
    )
    return parser


def read_input_file(file_path: Path) -> str:
    """Читает содержимое входного файла в кодировке UTF-8."""
    if not file_path.is_file():
        raise FileNotFoundError(f"Входной файл не найден: {file_path}")
    return file_path.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI-приложения."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        source_text = read_input_file(args.input)
    except OSError as exc:
        print(f"Ошибка ввода-вывода: {exc}", file=sys.stderr)
        return 1

    """На Этапе 2 здесь будет вызов парсера и генератора TOML."""
    sys.stdout.write(source_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())