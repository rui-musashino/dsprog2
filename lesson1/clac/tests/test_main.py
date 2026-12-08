"""電卓の計算ロジックのテスト（画面を使わずに確かめる）。

実行: このフォルダ（lesson1/clac）で `uv run pytest`
"""

from main import ERROR, apply_unary, calculate, format_number


def test_format_number():
    assert format_number(3.0) == "3"
    assert format_number(0.1 + 0.2) == "0.3"
    assert format_number(-2.5) == "-2.5"


def test_basic_operations():
    assert calculate(2, 3, "+") == "5"
    assert calculate(2, 3, "-") == "-1"
    assert calculate(2, 3, "*") == "6"
    assert calculate(7, 2, "/") == "3.5"
    assert calculate(1, 0, "/") == ERROR


def test_power():
    assert calculate(2, 10, "xʸ") == "1024"
    assert calculate(-8, 0.5, "xʸ") == ERROR


def test_trigonometric_in_degrees():
    assert apply_unary("sin", 30) == "0.5"
    assert apply_unary("cos", 60) == "0.5"
    assert apply_unary("tan", 45) == "1"
    assert apply_unary("sin", 180) == "0"
    assert apply_unary("tan", 90) == ERROR


def test_log_and_exp():
    assert apply_unary("log", 1000) == "3"
    assert apply_unary("ln", 1) == "0"
    assert apply_unary("eˣ", 0) == "1"
    assert apply_unary("log", 0) == ERROR
    assert apply_unary("ln", -1) == ERROR


def test_other_functions():
    assert apply_unary("√", 16) == "4"
    assert apply_unary("√", -4) == ERROR
    assert apply_unary("x²", 12) == "144"
    assert apply_unary("1/x", 4) == "0.25"
    assert apply_unary("1/x", 0) == ERROR
    assert apply_unary("x!", 5) == "120"
    assert apply_unary("x!", 2.5) == ERROR
