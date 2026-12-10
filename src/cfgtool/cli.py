"""Интерфейс командной строки транслятора."""

import argparse
import json
import sys

from cfgtool.errors import ConfigError
from cfgtool.evaluator import Evaluator
from cfgtool.parser import parse

EXIT_OK = 0
EXIT_ERROR = 1
JSON_INDENT = 2
INPUT_ENCODING = "utf-8-sig"
OUTPUT_ENCODING = "utf-8"


def build_arg_parser():
    """Создаёт разбор аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="cfgtool",
        description="Транслятор учебного конфигурационного языка в JSON. "
                    "Текст читается из стандартного ввода.",
    )
    parser.add_argument(
        "-o", "--output", required=True,
        help="путь к файлу, в который будет записан результат (JSON)")
    return parser


def read_input(stream):
    """Читает весь текст конфигурации из двоичного потока."""
    try:
        return stream.read().decode(INPUT_ENCODING)
    except UnicodeDecodeError as error:
        raise ConfigError("входной текст должен быть в кодировке UTF-8") \
            from error


def translate(text):
    """Переводит текст конфигурации в текст JSON."""
    constants = Evaluator().run(parse(text))
    return json.dumps(constants, ensure_ascii=False, indent=JSON_INDENT)


def write_output(path, text):
    """Записывает результат в файл."""
    try:
        with open(path, "w", encoding=OUTPUT_ENCODING) as handle:
            handle.write(text + "\n")
    except OSError as error:
        raise ConfigError(f"не удалось записать '{path}': {error}") \
            from error


def main(argv=None, stdin=None):
    """Запускает транслятор и возвращает код завершения."""
    args = build_arg_parser().parse_args(argv)
    stream = stdin if stdin is not None else sys.stdin.buffer
    try:
        result = translate(read_input(stream))
        write_output(args.output, result)
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    print(f"Результат записан в {args.output}")
    return EXIT_OK
