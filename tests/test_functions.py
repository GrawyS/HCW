"""Тесты этапа 2: функции concat() и sort() и модуль operations."""

import unittest

from cfgtool.operations import OperationError, add, concat, sort_array
from helpers import error_of, evaluate


class ConcatTest(unittest.TestCase):
    """Функция concat()."""

    def test_concat_strings(self):
        """Строки склеиваются."""
        text = 'global a = ${concat("ab", "cd", "e")}'
        self.assertEqual(evaluate(text), {"a": "abcde"})

    def test_concat_arrays(self):
        """Массивы объединяются в один."""
        text = "global a = ${concat([0o1], [], [0o2 0o3])}"
        self.assertEqual(evaluate(text), {"a": [1, 2, 3]})

    def test_concat_single_argument(self):
        """Один аргумент возвращается без изменений."""
        self.assertEqual(evaluate('global a = ${concat("x")}'), {"a": "x"})

    def test_concat_with_constants(self):
        """Аргументами могут быть константы и выражения."""
        text = 'global s = "a" global a = ${concat(s, s + "b", "c")}'
        self.assertEqual(evaluate(text)["a"], "aabc")

    def test_concat_does_not_flatten_nested_arrays(self):
        """Вложенные массивы остаются вложенными."""
        text = "global a = ${concat([[0o1]], [[0o2]])}"
        self.assertEqual(evaluate(text), {"a": [[1], [2]]})

    def test_concat_without_arguments_is_error(self):
        """concat() без аргументов - ошибка."""
        self.assertIn("хотя бы один", str(error_of("global a = ${concat()}")))

    def test_concat_numbers_is_error(self):
        """Числа склеивать нельзя."""
        self.assertIsNotNone(error_of("global a = ${concat(0o1, 0o2)}"))

    def test_concat_mixed_is_error(self):
        """Строки и массивы вместе - ошибка."""
        text = 'global a = ${concat("a", [0o1])}'
        self.assertIn("одного типа", str(error_of(text)))


class SortTest(unittest.TestCase):
    """Функция sort()."""

    def test_sort_numbers(self):
        """Числа сортируются по возрастанию."""
        text = "global a = ${sort([0o12 0o1 0o7 0o1])}"
        self.assertEqual(evaluate(text), {"a": [1, 1, 7, 10]})

    def test_sort_strings(self):
        """Строки сортируются по алфавиту."""
        text = 'global a = ${sort(["b" "a" "Б" "в"])}'
        self.assertEqual(evaluate(text), {"a": ["a", "b", "Б", "в"]})

    def test_sort_empty_array(self):
        """Пустой массив остаётся пустым."""
        self.assertEqual(evaluate("global a = ${sort([])}"), {"a": []})

    def test_sort_returns_new_array(self):
        """Исходная константа не меняется."""
        text = "global a = [0o3 0o1] global b = ${sort(a)}"
        self.assertEqual(evaluate(text), {"a": [3, 1], "b": [1, 3]})

    def test_sort_mixed_is_error(self):
        """Числа и строки вместе сортировать нельзя."""
        text = 'global a = ${sort([0o1 "a"])}'
        self.assertIn("одних чисел", str(error_of(text)))

    def test_sort_nested_arrays_is_error(self):
        """Массив из массивов сортировать нельзя."""
        self.assertIsNotNone(error_of("global a = ${sort([[0o1] [0o2]])}"))

    def test_sort_not_array_is_error(self):
        """sort() принимает только массив."""
        self.assertIn("принимает массив",
                      str(error_of("global a = ${sort(0o1)}")))

    def test_sort_wrong_argument_count(self):
        """sort() принимает ровно один аргумент."""
        for call in ("sort()", "sort([], [])"):
            with self.subTest(call=call):
                text = "global a = ${" + call + "}"
                self.assertIn("ровно один", str(error_of(text)))


class CompositionTest(unittest.TestCase):
    """Совместное использование операций и функций."""

    def test_sort_of_concat(self):
        """sort(concat(...)) объединяет и сортирует."""
        text = "global a = ${sort(concat([0o3], [0o1 0o2]))}"
        self.assertEqual(evaluate(text), {"a": [1, 2, 3]})

    def test_concat_of_sorts_and_sum(self):
        """Функции и сложение комбинируются свободно."""
        text = 'global a = ${concat(sort(["b" "a"]), ["z"]) + ["y"]}'
        self.assertEqual(evaluate(text), {"a": ["a", "b", "z", "y"]})

    def test_function_result_as_array_element(self):
        """Результат функции можно положить в массив."""
        text = "global a = [ ${sort([0o2 0o1])} 0o3 ]"
        self.assertEqual(evaluate(text), {"a": [[1, 2], 3]})

    def test_unknown_function(self):
        """Неизвестная функция - ошибка с её именем."""
        error = error_of("global a = ${max(0o1)}")
        self.assertIn("неизвестная функция max", str(error))

    def test_function_name_is_not_a_constant(self):
        """Имя без скобок ищется среди констант, а не среди функций."""
        error = error_of("global a = ${sort}")
        self.assertIn("константа sort не объявлена", str(error))


class OperationsModuleTest(unittest.TestCase):
    """Прямые вызовы функций модуля operations."""

    def test_add_raises_operation_error(self):
        """add() сообщает об ошибке типов исключением OperationError."""
        with self.assertRaises(OperationError):
            add(1, "a")

    def test_concat_and_sort_direct(self):
        """concat() и sort_array() работают без разбора текста."""
        self.assertEqual(concat([[1], [2]]), [1, 2])
        self.assertEqual(sort_array([["b", "a"]]), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
