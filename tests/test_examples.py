"""Тесты этапа 2: два примера конфигураций из разных предметных областей."""

import os
import unittest

from cfgtool.cli import EXIT_OK
from helpers import example_path, read_json, run_cli, workdir

SERVER_HOSTS = [
    "a.example.org", "b.example.org", "c.example.org", "example.org"]
SUBJECTS = [
    "Базы данных", "Конфигурационное управление", "Математика",
    "Робототехника", "Физика"]


def translate_example(name):
    """Переводит файл из examples через командную строку."""
    with open(example_path(name), encoding="utf-8") as handle:
        text = handle.read()
    with workdir() as folder:
        path = os.path.join(folder, "result.json")
        code, _, _ = run_cli(text, "-o", path)
        return code, read_json(path)


class ServerExampleTest(unittest.TestCase):
    """Пример 1: конфигурация веб-сервера."""

    def test_server_config(self):
        """Порты, адреса и список хостов вычисляются верно."""
        code, data = translate_example("server.cfg")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data["basePort"], 8000)
        self.assertEqual(data["ports"], [8000, 8001, 8002])
        self.assertEqual(data["baseUrl"], "https://example.org")
        self.assertEqual(data["apiUrl"], "https://example.org/api/v1")
        self.assertEqual(data["allHosts"], SERVER_HOSTS)

    def test_server_keys_keep_order(self):
        """Ключи результата идут в порядке объявления."""
        _, data = translate_example("server.cfg")
        self.assertEqual(list(data)[:3], ["host", "basePort", "apiPort"])


class StudyPlanExampleTest(unittest.TestCase):
    """Пример 2: учебный план."""

    def test_study_plan(self):
        """Часы, предметы и расписание вычисляются верно."""
        code, data = translate_example("study_plan.cfg")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(data["title"], "Учебный план ИКБО-32-25")
        self.assertEqual(data["weeks"], [3, 4])
        self.assertEqual(data["totalHours"], 80)
        self.assertEqual(data["subjects"], SUBJECTS)
        self.assertEqual(data["marks"], [3, 3, 4, 5])

    def test_study_plan_schedule(self):
        """Расписание - вложенные массивы с выражениями."""
        _, data = translate_example("study_plan.cfg")
        self.assertEqual(data["schedule"], [
            ["Пн", ["лекция", "практика"]],
            ["Вт", ["алгебра", "физика"]],
        ])


if __name__ == "__main__":
    unittest.main()
