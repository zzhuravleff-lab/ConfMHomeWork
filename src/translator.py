"""Единая точка трансляции исходного текста конфигурации в TOML."""

from src.evaluator import evaluate_entries
from src.parser import parse_configuration
from src.toml_serializer import serialize_to_toml


def translate_to_toml(source: str) -> str:
    """Выполняет синтаксический разбор, вычисление констант и вывод TOML."""
    entries = parse_configuration(source)
    evaluated = evaluate_entries(entries)
    return serialize_to_toml(evaluated)