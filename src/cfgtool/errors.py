"""Исключения транслятора."""


class ConfigError(Exception):
    """Ошибка в тексте конфигурации, при его вычислении или вводе-выводе."""

    def __init__(self, message, line=None):
        """Запоминает номер строки (если он известен) и сообщение."""
        text = message if line is None else f"строка {line}: {message}"
        super().__init__(text)
        self.line = line
