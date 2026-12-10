"""Вычисление значений: перевод дерева разбора в данные Python."""

from cfgtool.errors import ConfigError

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
