"""
Транслятор учебного конфигурационного языка в TOML.
"""

import argparse
import sys
from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора Lark в словарь Python."""

    def __init__(self):
        """Инициализация словаря констант."""
        super().__init__()
        self.constants = {}

    def NUMBER(self, token):
        """Обработка числа."""
        return float(token)

    def NAME(self, token):
        """Обработка имени."""
        return str(token)

    def STRING(self, token):
        """Обработка строки."""
        return str(token)[2:-2].strip()

    def array(self, items):
        """Обработка массива."""
        return [item for item in items if item is not None]

    def const_decl(self, items):
        """Обработка объявления константы."""
        name, value = items
        self.constants[name] = value
        return None

    def eval_stmt(self, items):
        """Обработка вычисления константы."""
        name = str(items[0])
        if name not in self.constants:
            raise ValueError(f"Константа '{name}' не определена")
        return self.constants[name]


def translate(input_text):
    """Переводит текст с учебного языка в Python-словарь."""
    grammar_path = Path(__file__).parent / "grammar.lark"
    with open(grammar_path, "r", encoding="utf-8") as f:
        grammar = f.read()

    parser = Lark(grammar, parser="lalr")

    try:
        tree = parser.parse(input_text)
        transformer = ConfigTransformer()
        transformer.transform(tree)
        return transformer.constants
    except UnexpectedInput as e:
        print(f"Синтаксическая ошибка: {e}", file=sys.stderr)
        sys.exit(1)


def format_value(value):
    """Форматирует значение для TOML."""
    if isinstance(value, list):
        items = [f'"{v}"' if isinstance(v, str) else str(v) for v in value]
        return "[" + ", ".join(items) + "]"
    if isinstance(value, str):
        return f'"{value}"'
    return str(value)


def dict_to_toml(data):
    """Превращает словарь в строку TOML."""
    lines = []
    for key, value in data.items():
        formatted = format_value(value)
        lines.append(f"{key} = {formatted}")
    return "\n".join(lines)


def parse_command_line():
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Транслятор в TOML")
    parser.add_argument(
        "--input", required=True, help="Путь к входному файлу"
    )
    parser.add_argument(
        "--output", required=True, help="Путь к выходному файлу"
    )
    return parser.parse_args()


def read_input_file(path):
    """Читает входной файл."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"Ошибка: Файл {path} не найден.", file=sys.stderr)
        sys.exit(1)


def write_output_file(path, content):
    """Записывает результат в файл."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Успешно: {path}")


def main():
    """Точка входа."""
    args = parse_command_line()
    input_text = read_input_file(args.input)
    data = translate(input_text)
    toml_text = dict_to_toml(data)
    write_output_file(args.output, toml_text)


if __name__ == "__main__":
    main()
