"""Вычисление значений: перевод дерева разбора в данные Python."""

from cfgtool.errors import ConfigError
from cfgtool.operations import FUNCTIONS, OperationError, add

OCTAL_BASE = 8
PREFIX_LENGTH = 2
QUOTE_LENGTH = 1


class Evaluator:
    """Обходит дерево разбора и собирает объявленные константы."""

    def __init__(self):
        """Создаёт пустой набор констант и таблицу обработчиков узлов."""
        self.constants = {}
        self.handlers = {
            "number": self.number,
            "string": self.string,
            "array": self.array,
            "const_expr": self.const_expr,
            "add": self.add,
            "name_ref": self.name_ref,
            "call": self.call,
        }

    def run(self, tree):
        """Вычисляет все объявления и возвращает словарь констант."""
        for declaration in tree.children:
            self.declare(declaration)
        return self.constants

    def declare(self, node):
        """Обрабатывает объявление global имя = значение."""
        name = str(node.children[0])
        if name in self.constants:
            raise ConfigError(
                f"константа {name} уже объявлена", node.meta.line)
        self.constants[name] = self.value(node.children[1])

    def value(self, node):
        """Вычисляет значение узла по таблице обработчиков."""
        return self.handlers[node.data](node)

    def number(self, node):
        """Переводит восьмеричную запись 0o17 в целое число."""
        digits = str(node.children[0])[PREFIX_LENGTH:]
        return int(digits, OCTAL_BASE)

    def string(self, node):
        """Возвращает текст строки без кавычек."""
        return str(node.children[0])[QUOTE_LENGTH:-QUOTE_LENGTH]

    def array(self, node):
        """Вычисляет элементы массива по порядку."""
        return [self.value(child) for child in node.children]

    def const_expr(self, node):
        """Вычисляет константное выражение ${...}."""
        return self.value(node.children[0])

    def add(self, node):
        """Вычисляет сумму двух операндов."""
        left, right = (self.value(child) for child in node.children)
        try:
            return add(left, right)
        except OperationError as error:
            raise ConfigError(str(error), node.meta.line) from error

    def name_ref(self, node):
        """Возвращает значение ранее объявленной константы."""
        name = str(node.children[0])
        if name not in self.constants:
            raise ConfigError(
                f"константа {name} не объявлена", node.meta.line)
        return self.constants[name]

    def call(self, node):
        """Вычисляет вызов функции concat() или sort()."""
        name = str(node.children[0])
        function = FUNCTIONS.get(name)
        if function is None:
            raise ConfigError(f"неизвестная функция {name}", node.meta.line)
        args = [self.value(child) for child in node.children[1:]]
        try:
            return function(args)
        except OperationError as error:
            raise ConfigError(str(error), node.meta.line) from error
