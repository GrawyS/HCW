"""Операции и функции константных выражений: сложение, concat, sort."""

SORT_ARGUMENTS = 1
SORTABLE_KINDS = (set(), {int}, {str})
TYPE_NAMES = {int: "число", str: "строка", list: "массив"}


class OperationError(ValueError):
    """Недопустимые операнды или аргументы операции."""


def type_name(value):
    """Возвращает название типа значения по-русски."""
    return TYPE_NAMES[type(value)]


def add(left, right):
    """Складывает два числа, две строки или два массива."""
    if type(left) is not type(right):
        raise OperationError(
            f"нельзя сложить {type_name(left)} и {type_name(right)}")
    return left + right


def concat(args):
    """Склеивает строки в строку или массивы в один массив."""
    if not args:
        raise OperationError("concat() требует хотя бы один аргумент")
    first = args[0]
    if not isinstance(first, (str, list)):
        raise OperationError("concat() принимает строки или массивы")
    if any(type(item) is not type(first) for item in args):
        raise OperationError(
            "concat(): все аргументы должны быть одного типа")
    if isinstance(first, str):
        return "".join(args)
    return [element for item in args for element in item]


def sort_array(args):
    """Возвращает отсортированную копию массива чисел или строк."""
    if len(args) != SORT_ARGUMENTS:
        raise OperationError("sort() принимает ровно один аргумент")
    items = args[0]
    if not isinstance(items, list):
        raise OperationError("sort() принимает массив")
    if {type(item) for item in items} not in SORTABLE_KINDS:
        raise OperationError(
            "sort() сортирует массив из одних чисел или из одних строк")
    return sorted(items)


FUNCTIONS = {"concat": concat, "sort": sort_array}
