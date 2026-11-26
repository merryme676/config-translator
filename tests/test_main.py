"""Тесты для транслятора."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import translate


def test_numbers():
    """Тест чисел."""
    text = "x: 3.14;"
    assert translate(text) == {"x": 3.14}


def test_strings():
    """Тест строк."""
    text = "x: [[hello world]];"
    assert translate(text) == {"x": "hello world"}


def test_arrays():
    """Тест массивов."""
    text = "x: #(1.1, 2.2, 3.3);"
    assert translate(text) == {"x": [1.1, 2.2, 3.3]}


def test_comments():
    """Тест комментариев."""
    text = """
    С Это однострочный комментарий
    =begin
    Это многострочный
    комментарий
    =cut
    x: 1.0;
    """
    assert translate(text) == {"x": 1.0}


def test_eval():
    """Тест вычисления констант."""
    text = """
    x: 1.0;
    y: 2.0;
    """
    assert translate(text) == {"x": 1.0, "y": 2.0}
