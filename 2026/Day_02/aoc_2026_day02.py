import typing as t
from collections import Counter
from enum import IntEnum
from functools import lru_cache
from pathlib import Path


class Waypoint(IntEnum):  # noqa: D101
    RED = 0
    ORANGE = 1
    YELLOW = 2
    GREEN = 3
    BLUE = 4
    VIOLET = 5

    @classmethod
    @lru_cache
    def parse(cls, wp: str) -> t.Self:
        """Parse the provided waypoint character into its associated `Waypoint` color."""
        if not wp:
            raise ValueError("Waypoint cannot be empty")
        if len(wp) > 1:
            raise ValueError("Waypoint must be one character")

        match wp:
            case "r":
                return cls.RED
            case "o":
                return cls.ORANGE
            case "y":
                return cls.YELLOW
            case "g":
                return cls.GREEN
            case "b":
                return cls.BLUE
            case "v":
                return cls.VIOLET
            case _:
                raise ValueError(f"Unknown waypoint: '{wp}'")


def execute_program(program: str) -> int:
    """
    Navigate according to the specified `program` and return the total travel distance.

    It is assumed that the robot follows the waypoints in a repeating pattern of colors: red (`r`),
    orange (`o`), yellow (`y`), green (`g`), blue (`b`), and violet (`v`). The robot starts at a red
    waypoint.
    """
    dist = 0
    curr = Waypoint.RED
    for c in program:
        wp = Waypoint.parse(c)
        delta = wp - curr
        if delta <= 0:  # Check for wrap around
            delta += 6

        dist += delta
        curr = wp

    return dist


def find_longest(program: str) -> int:
    """
    Rearrange the provided `program` into a program that gives the most distance traveled.

    It is assumed that the robot follows the waypoints in a repeating pattern of colors: red (`r`),
    orange (`o`), yellow (`y`), green (`g`), blue (`b`), and violet (`v`). The robot starts at a red
    waypoint.
    """
    # Besides jumps to the same color, the max travel distance will be to the color to the left of
    # the current color, e.g. red->violet or violet->blue
    # Therefore, we want to rearrange our program to match this order, e.g. vrvb would become rvvb
    MAX_ORDER = "rvbgyo"

    sorted_program = ""
    frequencies = Counter(program)
    for c in MAX_ORDER:
        sorted_program += c * frequencies[c]

    return execute_program(sorted_program)


PUZZLE_DIR = Path(__file__).parent

if __name__ == "__main__":
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    print(f"Part One: {execute_program(puzzle_input)}")
    print(f"Part Two: {find_longest(puzzle_input)}")
