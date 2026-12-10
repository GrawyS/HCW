"""Тесты этапа 1: синтаксис языка (комментарии, числа, строки, массивы)."""

import unittest

from helpers import error_of, evaluate


class CommentsTest(unittest.TestCase):
    """Однострочные и многострочные комментарии."""

    def test_line_comment_is_ignored(self):
        """Текст после // до конца строки игнорируется."""
        text = "// заголовок\nglobal a = 0o1 // хвост\n"
        self.assertEqual(evaluate(text), {"a": 1})

    def test_block_comment_is_ignored(self):
        """Многострочный комментарий #| ... |# игнорируется."""
        text = "#|\nпервая\nвторая\n|#\nglobal a = 0o2\n"
        self.assertEqual(evaluate(text), {"a": 2})

    def test_block_comment_inside_declaration(self):
        """Комментарий может стоять между частями объявления."""
        text = "global #| раз |# a = #| два |# 0o3"
        self.assertEqual(evaluate(text), {"a": 3})

    def test_block_comment_closes_at_first_end_mark(self):
        """Комментарий заканчивается на первом |#."""
        text = "#| a |# global x = 0o1 #| b |#"
        self.assertEqual(evaluate(text), {"x": 1})

    def test_comment_marks_inside_string_are_text(self):
        """Внутри строки // и #| не начинают комментарий."""
        text = 'global s = "a // b #| c |#"'
        self.assertEqual(evaluate(text), {"s": "a // b #| c |#"})

    def test_unclosed_block_comment_is_error(self):
        """Незакрытый #| даёт синтаксическую ошибку."""
        self.assertIsNotNone(error_of("global a = 0o1\n#| нет конца"))

    def test_only_comments_give_empty_result(self):
        """Текст из одних комментариев даёт пустой результат."""
        self.assertEqual(evaluate("// ничего\n#| и тут |#"), {})


class NumbersTest(unittest.TestCase):
    """Восьмеричные числа 0[oO][0-7]+."""

    def test_octal_lowercase_prefix(self):
        """Префикс 0o: 0o17 равно 15."""
        self.assertEqual(evaluate("global n = 0o17"), {"n": 15})

    def test_octal_uppercase_prefix(self):
        """Префикс 0O тоже допустим."""
        self.assertEqual(evaluate("global n = 0O777"), {"n": 511})

    def test_octal_zero_and_leading_zeros(self):
        """Допустимы 0o0 и ведущие нули."""
        self.assertEqual(evaluate("global n = 0o0007"), {"n": 7})

    def test_digit_eight_is_error(self):
        """Цифра 8 не входит в восьмеричную запись."""
        self.assertIsNotNone(error_of("global n = 0o18"))

    def test_prefix_without_digits_is_error(self):
        """Один префикс 0o без цифр недопустим."""
        self.assertIsNotNone(error_of("global n = 0o"))

    def test_decimal_and_sign_are_errors(self):
        """Десятичные числа и знак не описаны в языке."""
        for text in ("global n = 17", "global n = -0o1", "global n = 0x1"):
            with self.subTest(text=text):
                self.assertIsNotNone(error_of(text))


class StringsTest(unittest.TestCase):
    """Строки в двойных кавычках."""

    def test_simple_string(self):
        """Обычная строка с пробелами и кириллицей."""
        text = 'global s = "Это строка"'
        self.assertEqual(evaluate(text), {"s": "Это строка"})

    def test_empty_string(self):
        """Пустая строка допустима."""
        self.assertEqual(evaluate('global s = ""'), {"s": ""})

    def test_unclosed_string_is_error(self):
        """Строка без закрывающей кавычки - ошибка."""
        self.assertIsNotNone(error_of('global s = "abc'))

    def test_string_cannot_span_lines(self):
        """Перенос строки внутри строкового литерала недопустим."""
        self.assertIsNotNone(error_of('global s = "a\nb"'))

    def test_single_quotes_are_errors(self):
        """Одинарные кавычки не задают строку."""
        self.assertIsNotNone(error_of("global s = 'a'"))


class ArraysTest(unittest.TestCase):
    """Массивы [ значение значение ... ]."""

    def test_empty_array(self):
        """Пустой массив."""
        self.assertEqual(evaluate("global a = []"), {"a": []})

    def test_array_of_numbers_and_strings(self):
        """Элементы разделяются пробелами и могут быть разных типов."""
        text = 'global a = [ 0o1 "два" 0o3 ]'
        self.assertEqual(evaluate(text), {"a": [1, "два", 3]})

    def test_array_without_spaces_around_brackets(self):
        """Пробелы после [ и перед ] не обязательны."""
        self.assertEqual(evaluate('global a = [0o1 "x"]'), {"a": [1, "x"]})

    def test_nested_arrays(self):
        """Массивы вкладываются друг в друга."""
        text = "global a = [ [0o1 [0o2]] [] ]"
        self.assertEqual(evaluate(text), {"a": [[1, [2]], []]})

    def test_array_with_newlines(self):
        """Элементы могут стоять на разных строках."""
        text = "global a = [\n  0o1\n  0o2 // второй\n]"
        self.assertEqual(evaluate(text), {"a": [1, 2]})

    def test_comma_is_error(self):
        """Запятая как разделитель не допускается."""
        self.assertIsNotNone(error_of("global a = [0o1, 0o2]"))

    def test_unclosed_array_is_error(self):
        """Массив без ] - ошибка."""
        self.assertIsNotNone(error_of("global a = [0o1 0o2"))


class DeclarationsTest(unittest.TestCase):
    """Объявления global имя = значение и имена."""

    def test_several_declarations_keep_order(self):
        """Объявления идут в порядке записи."""
        text = "global b = 0o1\nglobal a = 0o2\n"
        self.assertEqual(list(evaluate(text)), ["b", "a"])

    def test_names_with_letters_and_digits(self):
        """Имя начинается с буквы, дальше буквы и цифры."""
        text = "global aB9 = 0o1 global Z = 0o2"
        self.assertEqual(evaluate(text), {"aB9": 1, "Z": 2})

    def test_bad_names_are_errors(self):
        """Имена с цифры, с подчёркиванием или дефисом недопустимы."""
        for name in ("1a", "_a", "a_b", "a-b"):
            with self.subTest(name=name):
                self.assertIsNotNone(error_of(f"global {name} = 0o1"))

    def test_name_may_start_with_keyword(self):
        """Имя globalx - обычное имя, а не слово global."""
        self.assertEqual(evaluate("global globalx = 0o1"), {"globalx": 1})

    def test_missing_equals_is_error(self):
        """Без знака = объявление неверно."""
        self.assertIsNotNone(error_of("global a 0o1"))

    def test_missing_value_is_error(self):
        """Без значения объявление неверно."""
        self.assertIsNotNone(error_of("global a ="))

    def test_value_without_declaration_is_error(self):
        """Значение вне объявления недопустимо."""
        self.assertIsNotNone(error_of("0o1"))

    def test_empty_text_gives_empty_result(self):
        """Пустой текст даёт пустой словарь."""
        self.assertEqual(evaluate(""), {})


class ErrorLinesTest(unittest.TestCase):
    """Номера строк в сообщениях об ошибках."""

    def test_syntax_error_line(self):
        """Ошибка на третьей строке сообщает о строке 3."""
        error = error_of("global a = 0o1\nglobal b = 0o2\nglobal c = ?\n")
        self.assertEqual(error.line, 3)
        self.assertIn("строка 3", str(error))

    def test_end_of_text_error_line(self):
        """Обрыв в конце текста сообщает о последней строке."""
        error = error_of("global a = 0o1\nglobal b =")
        self.assertEqual(error.line, 2)
        self.assertIn("конец текста", str(error))

    def test_duplicate_constant_error(self):
        """Повторное объявление имени - ошибка с номером строки."""
        error = error_of("global a = 0o1\nglobal a = 0o2")
        self.assertEqual(error.line, 2)
        self.assertIn("уже объявлена", str(error))


if __name__ == "__main__":
    unittest.main()
