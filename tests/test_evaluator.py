"""Тесты этапа 1: вычисление значений и порядок констант."""

import unittest

from cfgtool.evaluator import Evaluator
from cfgtool.parser import parse
from helpers import evaluate


class EvaluatorTest(unittest.TestCase):
    """Класс Evaluator и таблица обработчиков."""

    def test_value_types(self):
        """Числа - int, строки - str, массивы - list."""
        result = evaluate('global n = 0o1 global s = "x" global a = []')
        self.assertIsInstance(result["n"], int)
        self.assertIsInstance(result["s"], str)
        self.assertIsInstance(result["a"], list)

    def test_new_evaluator_is_empty(self):
        """Новый вычислитель не содержит констант."""
        self.assertEqual(Evaluator().constants, {})

    def test_run_returns_constants(self):
        """run возвращает тот же словарь, что хранится в constants."""
        evaluator = Evaluator()
        result = evaluator.run(parse("global a = 0o5"))
        self.assertIs(result, evaluator.constants)

    def test_large_number(self):
        """Длинные восьмеричные числа считаются точно."""
        self.assertEqual(evaluate("global n = 0o7777777777"), {"n": 1073741823})


if __name__ == "__main__":
    unittest.main()
