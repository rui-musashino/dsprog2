import math
from dataclasses import field

import flet as ft

# ---------------------------------------------------------------------------
# 計算のロジック（画面から切り離して、テストしやすくする）
# ---------------------------------------------------------------------------

ERROR = "Error"


def format_number(num: float) -> str:
    """表示用に数値を整える。整数なら小数点を付けず、長い小数は丸める。"""
    if isinstance(num, float) and (math.isnan(num) or math.isinf(num)):
        return ERROR
    if abs(num) >= 1e15:
        return f"{num:.10g}"
    if num % 1 == 0:
        return str(int(num))
    return f"{round(num, 10):.10g}"


def calculate(operand1: float, operand2: float, operator: str) -> str:
    """二項演算（+ - * / xʸ）を行い、表示用の文字列を返す。"""
    try:
        if operator == "+":
            return format_number(operand1 + operand2)
        if operator == "-":
            return format_number(operand1 - operand2)
        if operator == "*":
            return format_number(operand1 * operand2)
        if operator == "/":
            if operand2 == 0:
                return ERROR
            return format_number(operand1 / operand2)
        if operator == "xʸ":
            return format_number(math.pow(operand1, operand2))
    except (OverflowError, ValueError):
        return ERROR
    return format_number(operand2)


def _tan_degrees(x: float) -> float:
    # 90°, 270° などでは tan が定義されないのでエラーにする
    if (x - 90) % 180 == 0:
        raise ValueError("tan is undefined")
    return math.tan(math.radians(x))


# 科学計算モードの単項演算（表示中の数に1回で作用する）。角度は「度」で扱う
UNARY_FUNCTIONS = {
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": _tan_degrees,
    "log": math.log10,
    "ln": math.log,
    "√": math.sqrt,
    "x²": lambda x: x**2,
    "1/x": lambda x: 1 / x,
    "x!": lambda x: (
        float(math.factorial(int(x))) if 0 <= x <= 170 and x % 1 == 0 else math.nan
    ),
    "eˣ": math.exp,
}

CONSTANTS = {"π": math.pi, "e": math.e}


def apply_unary(name: str, value: float) -> str:
    """単項演算を行い、表示用の文字列を返す。定義域の外ならエラー。"""
    try:
        result = UNARY_FUNCTIONS[name](value)
        # sin 180° などが 1.2e-16 になるのを 0 に丸める
        if abs(result) < 1e-12:
            result = 0.0
        return format_number(result)
    except (ValueError, ZeroDivisionError, OverflowError):
        return ERROR


# ---------------------------------------------------------------------------
# 画面
# ---------------------------------------------------------------------------


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class ScientificButton(CalcButton):
    """科学計算モードのボタン。数字・四則演算と区別できるよう青緑にする。"""

    bgcolor: ft.Colors = ft.Colors.TEAL_700
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalcApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 380
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        # 途中の式（例: 12 +）を小さく、結果を大きく表示する
        self.expression = ft.Text(value="", size=14, color=ft.Colors.WHITE_54)
        self.result = ft.Text(value="0", size=36, color=ft.Colors.WHITE)

        self.mode_switch = ft.Switch(
            label="科学計算モード",
            value=False,
            active_color=ft.Colors.TEAL_300,
            label_text_style=ft.TextStyle(color=ft.Colors.WHITE_70, size=13),
            on_change=self.toggle_mode,
        )

        def sci(label):
            return ScientificButton(content=label, on_click=self.button_clicked)

        def digit(label, expand=1):
            return DigitButton(content=label, expand=expand, on_click=self.button_clicked)

        def action(label):
            return ActionButton(content=label, on_click=self.button_clicked)

        def extra(label):
            return ExtraActionButton(content=label, on_click=self.button_clicked)

        self.scientific_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(controls=[sci("sin"), sci("cos"), sci("tan"), sci("π")]),
                ft.Row(controls=[sci("log"), sci("ln"), sci("eˣ"), sci("e")]),
                ft.Row(controls=[sci("√"), sci("x²"), sci("xʸ"), sci("1/x")]),
                ft.Row(
                    controls=[
                        sci("x!"),
                        ft.Text(
                            "角度は度（DEG）",
                            size=12,
                            color=ft.Colors.WHITE_54,
                            expand=3,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ]
                ),
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(controls=[self.mode_switch]),
                ft.Row(controls=[self.expression], alignment=ft.MainAxisAlignment.END),
                ft.Row(controls=[self.result], alignment=ft.MainAxisAlignment.END),
                self.scientific_panel,
                ft.Row(controls=[extra("AC"), extra("+/-"), extra("%"), action("/")]),
                ft.Row(controls=[digit("7"), digit("8"), digit("9"), action("*")]),
                ft.Row(controls=[digit("4"), digit("5"), digit("6"), action("-")]),
                ft.Row(controls=[digit("1"), digit("2"), digit("3"), action("+")]),
                ft.Row(controls=[digit("0", expand=2), digit("."), action("=")]),
            ]
        )

    def toggle_mode(self, e):
        self.scientific_panel.visible = self.mode_switch.value
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        current = self.result.value

        if current == ERROR or data == "AC":
            self.result.value = "0"
            self.expression.value = ""
            self.reset()
            if data == "AC":
                self.update()
                return

        if data in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."):
            if self.new_operand or self.result.value == "0":
                self.result.value = "0." if data == "." else data
                self.new_operand = False
            elif not (data == "." and "." in self.result.value):
                self.result.value += data

        elif data in ("+", "-", "*", "/", "xʸ"):
            # 前の演算子が残っていれば先に計算する（例: 2 + 3 * → 5 *）
            if not self.new_operand:
                self.result.value = calculate(
                    self.operand1, float(self.result.value), self.operator
                )
            self.operator = data
            if self.result.value == ERROR:
                self.expression.value = ""
                self.reset()
            else:
                self.operand1 = float(self.result.value)
                self.expression.value = f"{self.result.value} {data}"
                self.new_operand = True
                self.has_pending = True

        elif data == "=":
            operand2 = float(self.result.value)
            if self.has_pending:
                self.expression.value = (
                    f"{format_number(self.operand1)} {self.operator} "
                    f"{format_number(operand2)} ="
                )
            else:
                self.expression.value = ""
            self.result.value = calculate(self.operand1, operand2, self.operator)
            self.reset()

        elif data == "%":
            self.result.value = format_number(float(self.result.value) / 100)
            self.new_operand = True

        elif data == "+/-":
            value = float(self.result.value)
            self.result.value = format_number(-value)

        elif data in UNARY_FUNCTIONS:
            value = float(self.result.value)
            self.expression.value = f"{data}({format_number(value)})"
            self.result.value = apply_unary(data, value)
            self.new_operand = True

        elif data in CONSTANTS:
            self.result.value = format_number(CONSTANTS[data])
            self.new_operand = True

        self.update()

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True
        self.has_pending = False


def main(page: ft.Page):
    page.title = "科学電卓 - DS Programming II"
    page.bgcolor = ft.Colors.BLUE_GREY_900
    page.window.width = 440
    page.window.height = 720
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    calc = CalcApp()

    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
