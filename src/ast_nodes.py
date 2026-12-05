"""Узлы абстрактного синтаксического дерева (AST) для варианта 10."""

from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class ConstDecl:
    """Объявление константы на этапе трансляции: def имя := значение."""

    name: str
    value: "ExprNode"


@dataclass(frozen=True)
class ConstRef:
    """Ссылка на константу для вычисления: ${имя}."""

    name: str


@dataclass(frozen=True)
class NumberLiteral:
    """Числовой литерал формата \\d+\\.\\d*."""

    raw: str


@dataclass(frozen=True)
class StringLiteral:
    """Строковый литерал формата q(...)."""

    value: str


@dataclass(frozen=True)
class ArrayLiteral:
    """Массив значений формата [ elem; elem; ... ]."""

    items: tuple["ExprNode", ...]


@dataclass(frozen=True)
class EntryItem:
    """Верхнеуровневый элемент конфигурации (объявление константы или ключ)."""

    key: str | None
    node: Union[ConstDecl, "ExprNode"]


ExprNode = Union[ConstRef, NumberLiteral, StringLiteral, ArrayLiteral]