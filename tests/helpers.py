"""Общие вспомогательные средства для тестов."""

import contextlib
import io
import json
import os
import tempfile

from cfgtool.cli import main
from cfgtool.errors import ConfigError
from cfgtool.evaluator import Evaluator
from cfgtool.parser import parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, "examples")


def evaluate(text):
    """Разбирает текст и возвращает словарь констант."""
    return Evaluator().run(parse(text))


def error_of(text):
    """Возвращает ConfigError, который вызывает текст, либо None."""
    try:
        evaluate(text)
    except ConfigError as error:
        return error
    return None


@contextlib.contextmanager
def workdir():
    """Создаёт временный каталог и удаляет его после использования."""
    with tempfile.TemporaryDirectory() as folder:
        yield folder


def run_cli(text, *args):
    """Запускает main с текстом на входе; возвращает код, stdout, stderr."""
    data = text if isinstance(text, bytes) else text.encode("utf-8")
    stdin = io.BytesIO(data)
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(args), stdin=stdin)
    return code, out.getvalue(), err.getvalue()


def read_json(path):
    """Читает JSON-файл результата."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def example_path(name):
    """Возвращает путь к файлу из каталога examples."""
    return os.path.join(EXAMPLES, name)
