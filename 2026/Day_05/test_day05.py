from .aoc_2026_day05 import (
    Append,
    Backspace,
    Divide,
    FancyMicrowave,
    Multiply,
    Octal,
    Replace,
    parse_buttons,
    sum_reachable,
)

SAMPLE_INPUT = "[9] [*9] [/2] [1->9] [oct] [bksp]"
TRUTH_BUTTONS = [
    Append("9"),
    Multiply(9),
    Divide(2),
    Replace("1", "9"),
    Octal(),
    Backspace(),
]


def test_button_parse() -> None:
    assert parse_buttons(SAMPLE_INPUT) == TRUTH_BUTTONS


def test_append() -> None:
    fm = FancyMicrowave("")
    button = Append("3")

    fm.press(button)
    assert fm.display == "3"

    fm.press(button)
    assert fm.display == "33"


def test_mult() -> None:
    fm = FancyMicrowave("")
    button = Multiply(11)

    fm.press(button)
    assert fm.display == "0"

    fm.display = "123"
    fm.press(button)
    assert fm.display == "1353"


def test_div() -> None:
    fm = FancyMicrowave("")
    fm.display = "118"
    button = Divide(7)

    fm.press(button)
    assert fm.display == "16"

    fm.press(button)
    assert fm.display == "2"


def test_repl() -> None:
    fm = FancyMicrowave("")

    fm.press(Replace("0", "8"))
    assert fm.display == "8"

    fm.display = "101"
    fm.press(Replace("1", "8"))
    assert fm.display == "808"


def test_oct() -> None:
    fm = FancyMicrowave("")
    fm.display = "123"
    button = Octal()

    fm.press(button)
    assert fm.display == "173"

    fm.press(button)
    assert fm.display == "255"


def test_bksp() -> None:
    fm = FancyMicrowave("")
    fm.display = "26"
    button = Backspace()

    fm.press(button)
    assert fm.display == "2"

    fm.press(button)
    assert fm.display == "0"

    fm.press(button)
    assert fm.display == "0"


def test_screen_truncation() -> None:
    fm = FancyMicrowave("", screen_size=4)
    fm.display = "8192"

    fm.press(Multiply(2))
    assert fm.display == "8192"


def test_sum_combinations() -> None:
    assert sum_reachable(SAMPLE_INPUT, max_presses=3, screen_size=None) == 4268


def test_most_combinstions() -> None:
    assert sum_reachable(SAMPLE_INPUT, max_presses=None, screen_size=4) == 35_332_647
