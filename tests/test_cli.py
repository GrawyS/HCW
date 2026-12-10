"""Тесты этапа 1: командная строка, ввод из stdin и вывод в файл."""

import os
import unittest

from cfgtool.cli import EXIT_ERROR, EXIT_OK, translate
from helpers import example_path, read_json, run_cli, workdir


class TranslateTest(unittest.TestCase):
    """Функция translate: текст конфигурации в текст JSON."""

    def test_json_is_pretty_and_keeps_unicode(self):
        """JSON с отступами и без экранирования кириллицы."""
        result = translate('global s = "Привет"')
        self.assertEqual(result, '{\n  "s": "Привет"\n}')

    def test_empty_config_is_empty_object(self):
        """Пустая конфигурация даёт {}."""
        self.assertEqual(translate(""), "{}")


class CliTest(unittest.TestCase):
    """Запуск main с подменой стандартного ввода."""

    def test_result_is_written_to_file(self):
        """Результат попадает в файл из ключа -o."""
        with workdir() as folder:
            path = os.path.join(folder, "result.json")
            code, out, _ = run_cli("global a = 0o10", "-o", path)
            data = read_json(path)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data, {"a": 8})
        self.assertIn("Результат записан", out)

    def test_long_option_name(self):
        """Ключ --output работает так же, как -o."""
        with workdir() as folder:
            path = os.path.join(folder, "result.json")
            code, _, _ = run_cli("global a = 0o1", "--output", path)
            self.assertEqual(read_json(path), {"a": 1})
        self.assertEqual(code, EXIT_OK)

    def test_syntax_error_gives_message_and_no_file(self):
        """При ошибке: сообщение в stderr, код 1, файл не создаётся."""
        with workdir() as folder:
            path = os.path.join(folder, "result.json")
            code, out, err = run_cli("global a = ?", "-o", path)
            created = os.path.exists(path)
        self.assertEqual(code, EXIT_ERROR)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Ошибка: строка 1:"))
        self.assertFalse(created)

    def test_bom_is_accepted(self):
        """Файл с BOM (Блокнот Windows) читается без ошибок."""
        text = "\ufeffglobal a = 0o1".encode("utf-8")
        with workdir() as folder:
            path = os.path.join(folder, "result.json")
            code, _, _ = run_cli(text, "-o", path)
            self.assertEqual(read_json(path), {"a": 1})
        self.assertEqual(code, EXIT_OK)

    def test_invalid_utf8_is_error(self):
        """Ввод не в UTF-8 даёт понятную ошибку."""
        with workdir() as folder:
            path = os.path.join(folder, "r.json")
            code, _, err = run_cli(b"global a = \xff", "-o", path)
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("UTF-8", err)

    def test_unwritable_output_is_error(self):
        """Несуществующий каталог для результата даёт ошибку, а не трассу."""
        with workdir() as folder:
            path = os.path.join(folder, "нет", "result.json")
            code, _, err = run_cli("global a = 0o1", "-o", path)
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("не удалось записать", err)

    def test_output_key_is_required(self):
        """Без ключа -o программа завершается с кодом 2."""
        with self.assertRaises(SystemExit) as context:
            run_cli("global a = 0o1")
        self.assertEqual(context.exception.code, 2)

    def test_basic_example(self):
        """Пример examples/basic.cfg переводится целиком."""
        with open(example_path("basic.cfg"), encoding="utf-8") as handle:
            text = handle.read()
        with workdir() as folder:
            path = os.path.join(folder, "basic.json")
            code, _, _ = run_cli(text, "-o", path)
            data = read_json(path)
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data["version"], 15)
        self.assertEqual(data["matrix"], [[1, 2], [3, 4]])
        self.assertEqual(data["title"], "Привет // не комментарий")


if __name__ == "__main__":
    unittest.main()
