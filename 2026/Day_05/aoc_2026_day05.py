from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True, frozen=True)
class Append:  # noqa: D101
    digits: str


@dataclass(slots=True, frozen=True)
class Multiply:  # noqa: D101
    factor: int


@dataclass(slots=True, frozen=True)
class Divide:  # noqa: D101
    divisor: int


@dataclass(slots=True, frozen=True)
class Replace:  # noqa: D101
    old: str
    new: str


@dataclass(slots=True, frozen=True)
class Octal:  # noqa: D101
    pass


@dataclass(slots=True, frozen=True)
class Backspace:  # noqa: D101
    pass


type ButtonT = Append | Multiply | Divide | Replace | Octal | Backspace


def parse_buttons(available_buttons: str) -> list[ButtonT]:
    """
    Parse a whitespace-delimited button specification into its corresponding button(s).

    Buttons are specified as one of the following, where `A` and `B` are integers:
        * `[A]` -> `Append`
        * `[*A]` -> `Multiply`
        * `[/A]` -> `Divide`
        * `[A->B]` -> `Replace`
        * `[oct]` -> `Octal`
        * `[bksp]` -> `Backspace`

    A `ValueError` is raised for any unrecognized button specification.
    """
    buttons: list[ButtonT] = []
    for raw in available_buttons.split():
        raw = raw.strip("[]")
        match raw:
            case "oct":
                buttons.append(Octal())
            case "bksp":
                buttons.append(Backspace())
            case _ if raw.startswith("*"):
                factor = int(raw[1:])
                buttons.append(Multiply(factor))
            case _ if raw.startswith("/"):
                divisor = int(raw[1:])
                buttons.append(Divide(divisor))
            case _ if "->" in raw:
                old, _, new = raw.partition("->")
                buttons.append(Replace(old, new))
            case _ if raw.isdigit():
                buttons.append(Append(raw))
            case _:
                raise ValueError(f"Unknown button: [{raw}]")

    return buttons


class FancyMicrowave:  # noqa: D101
    def __init__(self, available_buttons: str, screen_size: int | None = None) -> None:
        """
        Build a fancy microwave with the provided buttons, starting with a display value of `0`.

        If `screen_size` is specified, the display is limited to the number of digits specified;
        button presses whose result would exceed it are ignored and the display is left unchanged.
        """
        self.buttons = parse_buttons(available_buttons)
        self.screen_size = screen_size
        self.display = "0"

    def __str__(self) -> str:
        return self.display

    @property
    def displayval(self) -> int:
        """The integer value currently shown on the display."""
        return int(self.display)

    def _set_display(self, val: str = "0") -> None:
        """Set the display to `val` unless it has more digits than the screen allows."""
        if self.screen_size is not None:
            if len(val) > self.screen_size:
                return

        self.display = val

    def _append(self, digits: str) -> None:
        """Append `digits` to the display; a display of `0` is replaced by `digits` instead."""
        if self.display == "0":
            self._set_display(digits)
        else:
            self._set_display(self.display + digits)

    def _mult(self, factor: int) -> None:
        """Multiply the displayed value by `factor`."""
        self._set_display(str(self.displayval * factor))

    def _div(self, divisor: int) -> None:
        """Divide the displayed value by `divisor`, rounded down."""
        self._set_display(str(self.displayval // divisor))

    def _repl(self, old: str, new: str) -> None:
        """Replace all instances of `old` in the displayed digits with `new`."""
        self._set_display(self.display.replace(old, new))

    def _oct(self) -> None:
        """Replace the displayed value with the digits of its octal representation."""
        self._set_display(format(self.displayval, "o"))

    def _bksp(self) -> None:
        """Remove the rightmost displayed digit; a single-digit display always becomes `0`."""
        if len(self.display) == 1:
            self._set_display("0")
        else:
            self._set_display(self.display[:-1])

    def press(self, button: ButtonT) -> None:
        """
        Apply the provided `button`'s operation to the display.

        A `ValueError` is raised if `button` is not a known button type.
        """
        match button:
            case Append(digits):
                self._append(digits)
            case Multiply(factor):
                self._mult(factor)
            case Divide(divisor):
                self._div(divisor)
            case Replace(old, new):
                self._repl(old, new)
            case Octal():
                self._oct()
            case Backspace():
                self._bksp()
            case _:
                raise ValueError(f"Unknown button: {type(button)}")


def sum_reachable(
    available_buttons: str, max_presses: int | None = 3, screen_size: int | None = None
) -> int:
    """
    Sum all distinct display values reachable from a starting display of `0`.

    `max_presses` limits the number of button presses; if `None`, the search continues until no new
    values can be reached.

    `screen_size` limits the number of displayed digits; button presses whose result would exceed it
    leave the display unchanged. If `None`, the display size is unbounded.

    NOTE: At least one of `max_presses` or `screen_size` should be specified or the search may run
    until the heat death of the universe.
    """
    fm = FancyMicrowave(available_buttons, screen_size=screen_size)

    # Good ol' BFS
    seen = {fm.displayval}
    curr = {fm.displayval}  # Start values for the current depth
    presses = 0
    while curr and (max_presses is None or presses < max_presses):
        next_vals: set[int] = set()
        for val in curr:
            for button in fm.buttons:
                fm.display = str(val)
                fm.press(button)
                if fm.displayval not in seen:
                    seen.add(fm.displayval)
                    next_vals.add(fm.displayval)

        curr = next_vals
        presses += 1

    return sum(seen)


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    print(f"Part One: {sum_reachable(puzzle_input, max_presses=3, screen_size=None)}")
    print(f"Part Two: {sum_reachable(puzzle_input, max_presses=None, screen_size=4)}")
