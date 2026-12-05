"""Вычисление констант на этапе трансляции и разрешение AST."""

from typing import Union

from src.ast_nodes import (
    ArrayLiteral,
    ConstDecl,
    ConstRef,
    EntryItem,
    ExprNode,
    NumberLiteral,
    StringLiteral,
)

RuntimeValue = Union[float, str, list["RuntimeValue"]]


class SemanticConfigError(Exception):
    """Ошибка семантики при вычислении констант или сборке конфигурации."""


def evaluate_entries(entries: list[EntryItem]) -> dict[str, RuntimeValue]:
    """Вычисляет константы и формирует итоговый словарь конфигурации."""
    constants: dict[str, RuntimeValue] = {}
    config: dict[str, RuntimeValue] = {}
    for item in entries:
        if isinstance(item.node, ConstDecl):
            _register_constant(item.node, constants)
        elif item.key is not None:
            _assign_config_key(item.key, item.node, constants, config)
    return config


def _register_constant(
    decl: ConstDecl,
    constants: dict[str, RuntimeValue],
) -> None:
    """Вычисляет значение константы и сохраняет её в таблице символов."""
    if decl.name in constants:
        raise SemanticConfigError(
            f"Повторное объявление константы '{decl.name}'."
        )
    constants[decl.name] = _eval_expr(decl.value, constants, {decl.name})


def _assign_config_key(
    key: str,
    expr: ExprNode,
    constants: dict[str, RuntimeValue],
    config: dict[str, RuntimeValue],
) -> None:
    """Вычисляет значение ключа конфигурации и записывает в словарь."""
    if key in config:
        raise SemanticConfigError(f"Повторное определение ключа '{key}'.")
    config[key] = _eval_expr(expr, constants, set())


def _eval_expr(
    node: ExprNode,
    constants: dict[str, RuntimeValue],
    visiting: set[str],
) -> RuntimeValue:
    """Рекурсивно вычисляет значение узла выражения."""
    if isinstance(node, NumberLiteral):
        return float(node.raw)
    if isinstance(node, StringLiteral):
        return node.value
    if isinstance(node, ArrayLiteral):
        return [_eval_expr(el, constants, visiting) for el in node.items]
    if isinstance(node, ConstRef):
        return _resolve_const_ref(node.name, constants, visiting)
    raise SemanticConfigError(f"Неизвестный узел выражения: {node!r}")


def _resolve_const_ref(
    name: str,
    constants: dict[str, RuntimeValue],
    visiting: set[str],
) -> RuntimeValue:
    """Возвращает значение константы по имени с проверкой существования."""
    if name in visiting:
        raise SemanticConfigError(
            f"Циклическая зависимость в константе '{name}'."
        )
    if name not in constants:
        raise SemanticConfigError(f"Неизвестная константа '{name}'.")
    return constants[name]