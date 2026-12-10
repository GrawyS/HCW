"""Синтаксический разбор текста конфигурации с помощью Lark (LALR)."""

from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedInput

from cfgtool.errors import ConfigError
from cfgtool.grammar import GRAMMAR

END_OF_TEXT = "$END"
NO_LINE = -1
PARSER = Lark(GRAMMAR, parser="lalr", propagate_positions=True)


def describe_error(error):
    """Формирует понятное сообщение о синтаксической ошибке."""
    if isinstance(error, UnexpectedCharacters):
        return f"недопустимый символ {error.char!r}"
    token = getattr(error, "token", None)
    if token is None or token.type == END_OF_TEXT:
        return "неожиданный конец текста"
    return f"неожиданный элемент {str(token)!r}"


def error_line(error, text):
    """Возвращает номер строки ошибки; конец текста - последняя строка."""
    if error.line not in (None, NO_LINE):
        return error.line
    return text.count("\n") + 1


def parse(text):
    """Строит дерево разбора или выбрасывает ConfigError."""
    try:
        return PARSER.parse(text)
    except UnexpectedInput as error:
        message = describe_error(error)
        raise ConfigError(message, error_line(error, text)) from error
