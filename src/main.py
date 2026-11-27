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
        super().__init__()
        self.constants = {}

    def number(self, token):
        return float(token)

    def name(self, token):
        return str(token)

    def string(self, token):
        return str(token)[2:-2].strip()

    def array(self, items):
        return [item for item in items if item is not None]

    def const_decl(self, items):
        name, value = items
        self.constants[name] = value
        return None

    def eval_stmt(self, items):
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


def dict_to_toml(data):
    """Превращает словарь в строку TOML."""
    lines = []
    for key, value in data.items():
        if isinstance(value, list):
            items = [f'"{v}"' if isinstance(v, str) else str(v) for v in value]
            array_str = ", ".join(items)
            lines.append(f"{key} = [{array_str}]")
        elif isinstance(value, str):
            lines.append(f'{key} = "{value}"')
        elif isinstance(value, float):
            lines.append(f"{key} = {value}")
    return "\n".join(lines)


def main():
    """Точка входа."""
    parser = argparse.ArgumentParser(description="Транслятор в TOML")
    parser.add_argument("--input", required=True, help="Путь к входному файлу")
    parser.add_argument(
        "--output", required=True, help="Путь к выходному файлу"
    )
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            input_text = f.read()
    except FileNotFoundError:
        print(f"Ошибка: Файл {args.input} не найден.", file=sys.stderr)
        sys.exit(1)

    data = translate(input_text)
    toml_text = dict_to_toml(data)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(toml_text)

    print(f"Успешно: {args.output}")


if __name__ == "__main__":
    main()
