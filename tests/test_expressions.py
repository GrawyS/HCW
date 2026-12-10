"""Тесты этапа 2: константные выражения ${...} и сложение."""

import unittest

from helpers import error_of, evaluate


class AdditionTest(unittest.TestCase):
    """Операция сложения в инфиксной форме."""

    def test_add_constant_and_number(self):
        """Пример из задания: ${имя + 1} (число записано как 0o1)."""
        text = "global a = 0o7 global b = ${a + 0o1}"
        self.assertEqual(evaluate(text)["b"], 8)

    def test_add_numbers_in_octal(self):
        """Операнды-числа переводятся из восьмеричной записи."""
        self.assertEqual(evaluate("global a = ${0o10 + 0o10}"), {"a": 16})

    def test_add_strings(self):
        """Строки при сложении склеиваются."""
        text = 'global a = ${"ab" + "cd"}'
        self.assertEqual(evaluate(text), {"a": "abcd"})

    def test_add_arrays(self):
        """Массивы при сложении объединяются."""
        text = "global a = ${[0o1] + [0o2 0o3]}"
        self.assertEqual(evaluate(text), {"a": [1, 2, 3]})

    def test_chain_is_left_associative(self):
        """a + b + c вычисляется слева направо."""
        self.assertEqual(evaluate("global a = ${0o1 + 0o2 + 0o3}"), {"a": 6})

    def test_parentheses(self):
        """Скобки допустимы и вложенные тоже."""
        text = "global a = ${(0o1 + (0o2 + 0o3)) + 0o4}"
        self.assertEqual(evaluate(text), {"a": 10})

    def test_no_spaces_and_newlines(self):
        """Пробелы внутри ${...} не обязательны, переводы строк допустимы."""
        self.assertEqual(evaluate("global a = ${0o1+0o2}"), {"a": 3})
        self.assertEqual(evaluate("global a = ${\n0o1\n+\n0o2\n}"), {"a": 3})

    def test_comment_inside_expression(self):
        """Внутри выражения можно писать комментарии."""
        text = "global a = ${0o1 #| один |# + 0o2 // два\n}"
        self.assertEqual(evaluate(text), {"a": 3})

    def test_mixed_types_are_error(self):
        """Складывать значения разных типов нельзя."""
        for text in ('${0o1 + "a"}', '${"a" + [0o1]}', "${[0o1] + 0o1}"):
            with self.subTest(text=text):
                error = error_of(f"global a = {text}")
                self.assertIn("нельзя сложить", str(error))

    def test_add_does_not_change_operands(self):
        """Сложение массивов не меняет исходные константы."""
        text = "global a = [0o1] global b = ${a + [0o2]}"
        self.assertEqual(evaluate(text), {"a": [1], "b": [1, 2]})


class ConstantsTest(unittest.TestCase):
    """Ссылки на константы и вложенность выражений."""

    def test_reference_alone(self):
        """${имя} возвращает значение константы любого типа."""
        text = 'global s = "x" global t = ${s} global a = [0o1]'
        self.assertEqual(evaluate(text + " global b = ${a}")["b"], [1])
        self.assertEqual(evaluate(text)["t"], "x")

    def test_expression_inside_array(self):
        """Выражение может быть элементом массива."""
        text = "global n = 0o2 global a = [ ${n} ${n + n} 0o7 ]"
        self.assertEqual(evaluate(text)["a"], [2, 4, 7])

    def test_nested_arrays_with_expressions(self):
        """Выражения работают в массивах любой вложенности."""
        text = "global n = 0o1 global a = [ [ ${n + n} ] [ [ ${n} ] ] ]"
        self.assertEqual(evaluate(text)["a"], [[2], [[1]]])

    def test_expression_inside_expression(self):
        """Выражение ${...} можно вкладывать в другое выражение."""
        text = "global a = ${${0o1 + 0o1} + 0o1}"
        self.assertEqual(evaluate(text), {"a": 3})

    def test_array_literal_with_expression_in_expression(self):
        """Массив внутри выражения может содержать выражения."""
        text = "global n = 0o3 global a = ${[${n}] + [${n + 0o1}]}"
        self.assertEqual(evaluate(text)["a"], [3, 4])

    def test_constant_may_use_earlier_constant_of_expression(self):
        """Константа, вычисленная выражением, доступна дальше."""
        text = "global a = 0o1 global b = ${a + a} global c = ${b + b}"
        self.assertEqual(evaluate(text)["c"], 4)

    def test_string_with_slashes_inside_expression(self):
        """// внутри строки в выражении не комментарий."""
        text = 'global u = ${"http://" + "x.org"}'
        self.assertEqual(evaluate(text), {"u": "http://x.org"})


class ExpressionErrorsTest(unittest.TestCase):
    """Ошибки в константных выражениях."""

    def test_undeclared_constant(self):
        """Ссылка на необъявленную константу."""
        error = error_of("global a = ${b}")
        self.assertIn("константа b не объявлена", str(error))

    def test_use_before_declaration(self):
        """Константу нельзя использовать до её объявления."""
        error = error_of("global a = ${b}\nglobal b = 0o1")
        self.assertEqual(error.line, 1)

    def test_self_reference(self):
        """Константа не может ссылаться на саму себя."""
        self.assertIsNotNone(error_of("global a = ${a + 0o1}"))

    def test_syntax_errors(self):
        """Неполные и неверные выражения - синтаксические ошибки."""
        bad = ("${}", "${0o1 +}", "${+ 0o1}", "${0o1 0o2}", "${(0o1}",
               "${0o1", "${0o1 + * 0o2}", "$0o1", "${0o1 - 0o2}")
        for text in bad:
            with self.subTest(text=text):
                self.assertIsNotNone(error_of(f"global a = {text}"))

    def test_decimal_number_in_expression_is_error(self):
        """Десятичные числа не входят в язык, даже в выражениях."""
        self.assertIsNotNone(error_of("global a = ${0o1 + 1}"))

    def test_error_line_in_multiline_text(self):
        """Ошибка вычисления указывает строку выражения."""
        text = 'global a = 0o1\nglobal b = ${a + "x"}\n'
        self.assertEqual(error_of(text).line, 2)


if __name__ == "__main__":
    unittest.main()
