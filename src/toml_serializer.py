"""Сериализация вычисленной конфигурации в формат TOML."""

from src.evaluator import RuntimeValue

_ESCAPES: dict[str, str] = {
    "\\": "\\\\",
    '"': '\\"',
    "\b": "\\b",
    "\t": "\\t",
    "\n": "\\n",
    "\f": "\\f",
    "\r": "\\r",
}


def serialize_to_toml(config: dict[str, RuntimeValue]) -> str:
    """Преобразует словарь верхнего уровня в строку формата TOML."""
    lines: list[str] = []
    for key, value in config.items():
        formatted = _format_value(value)
        lines.append(f"{key} = {formatted}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def _format_value(value: RuntimeValue) -> str:
    """Форматирует отдельное значение (число, строку или массив) в TOML."""
    if isinstance(value, float):
        return _format_number(value)
    if isinstance(value, str):
        return _format_string(value)
    if isinstance(value, list):
        items = ", ".join(_format_value(item) for item in value)
        return f"[{items}]"
    raise TypeError(f"Неподдерживаемый тип значения для TOML: {type(value)}")


def _format_number(number: float) -> str:
    """Форматирует число с плавающей точкой в корректный литерал TOML."""
    text = repr(number)
    if text.endswith(".0"):
        return text
    if "." not in text and "e" not in text.lower():
        return f"{text}.0"
    return text


def _format_string(text: str) -> str:
    """Экранирует строку в базовую строку TOML в двойных кавычках."""
    escaped = "".join(_ESCAPES.get(ch, ch) for ch in text)
    return f'"{escaped}"'