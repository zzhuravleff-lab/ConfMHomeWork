"""Синтаксический разбор учебного языка (вариант 10) с помощью Lark."""

from lark import Lark, Transformer, v_args
from lark.exceptions import LarkError

from src.ast_nodes import (
    ArrayLiteral,
    ConstDecl,
    ConstRef,
    EntryItem,
    ExprNode,
    NumberLiteral,
    StringLiteral,
)

GRAMMAR = r"""
    start: statement*

    ?statement: const_decl
              | kv_item

    const_decl: "def" NAME ":=" value ";"?

    kv_item: NAME "=" value ";"?

    ?value: array_val
          | const_ref
          | NUMBER -> number_val
          | STRING_Q -> string_val

    array_val: "[" [value (";" value)* [";"]] "]"

    const_ref: "${" NAME "}"

    NAME: /[a-z]+/
    NUMBER: /\d+\.\d*/
    STRING_Q: /q\((?:\\.|[^\\)])*\)/

    SL_COMMENT_SLASH: /\/\/[^\n]*/
    SL_COMMENT_DASH: /--[^\n]*/
    ML_COMMENT: /\{\{!--[\s\S]*?--\}\}/

    %import common.WS
    %ignore WS
    %ignore SL_COMMENT_SLASH
    %ignore SL_COMMENT_DASH
    %ignore ML_COMMENT
"""


class ParseConfigError(Exception):
    """Ошибка синтаксического анализа конфигурации."""


class _AstBuilder(Transformer):
    """Преобразует дерево разбора Lark в типизированные узлы AST."""

    @v_args(inline=True)
    def const_decl(self, name_tok, val_node: ExprNode) -> EntryItem:
        """Создаёт узел объявления константы."""
        decl = ConstDecl(name=str(name_tok), value=val_node)
        return EntryItem(key=None, node=decl)

    @v_args(inline=True)
    def kv_item(self, name_tok, val_node: ExprNode) -> EntryItem:
        """Создаёт именованный элемент конфигурации."""
        return EntryItem(key=str(name_tok), node=val_node)

    @v_args(inline=True)
    def number_val(self, num_tok) -> NumberLiteral:
        """Создаёт числовой литерал."""
        return NumberLiteral(raw=str(num_tok))

    @v_args(inline=True)
    def string_val(self, str_tok) -> StringLiteral:
        """Извлекает текст строки из конструкции q(...)."""
        raw_text = str(str_tok)[2:-1]
        unescaped = _unescape_q_string(raw_text)
        return StringLiteral(value=unescaped)

    def array_val(self, items: list[ExprNode]) -> ArrayLiteral:
        """Создаёт массив элементов."""
        return ArrayLiteral(items=tuple(items))

    @v_args(inline=True)
    def const_ref(self, name_tok) -> ConstRef:
        """Создаёт ссылку на константу."""
        return ConstRef(name=str(name_tok))

    def start(self, items: list[EntryItem]) -> list[EntryItem]:
        """Возвращает список элементов верхнего уровня."""
        return list(items)


def _unescape_q_string(raw_inner: str) -> str:
    """Обрабатывает экранированные символы внутри q(...)."""
    chars: list[str] = []
    idx = 0
    length = len(raw_inner)
    while idx < length:
        ch = raw_inner[idx]
        if ch == "\\" and idx + 1 < length:
            chars.append(raw_inner[idx + 1])
            idx += 2
        else:
            chars.append(ch)
            idx += 1
    return "".join(chars)


def create_parser() -> Lark:
    """Создаёт экземпляр парсера Lark для варианта 10."""
    return Lark(GRAMMAR, parser="lalr", maybe_placeholders=False)

def parse_configuration(
    source: str,
    parser: Lark | None = None,
) -> list[EntryItem]:
    """Разбирает исходный текст конфигурации и возвращает список узлов AST."""
    active_parser = parser or create_parser()
    try:
        tree = active_parser.parse(source)
        result = _AstBuilder().transform(tree)
    except LarkError as exc:
        raise ParseConfigError(f"Синтаксическая ошибка: {exc}") from exc
    return result