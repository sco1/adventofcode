import functools
import itertools
from dataclasses import dataclass
from pathlib import Path

from helpers.geometry import Coord2D
from helpers.parsing import parse_map_objects

NUMERIC_LAYOUT = """\
789
456
123
#0A
"""

DIRECTIONAL_LAYOUT = """\
#^A
<v>
"""


@dataclass(frozen=True, eq=False)
class Keypad:
    """
    A keypad's button locations, along with the location of its gap.

    NOTE: Keypads hash by identity so they can be passed to cached functions; the module-level
    keypad instances should be used rather than constructing new ones per call.
    """

    keys: dict[str, Coord2D]
    gap: Coord2D

    @classmethod
    def from_layout(cls, layout: str, gap_marker: str = "#") -> Keypad:
        """
        Build a keypad from the provided ASCII layout.

        Each character of the layout is assumed to be a single button, with the exception of
        `gap_marker`, which denotes the keypad's gap. The origin is the top left button, with the
        y-axis facing downwards.
        """
        keys = {}
        gap = None
        for loc, c in parse_map_objects(layout):
            if c == gap_marker:
                gap = loc
            else:
                keys[c] = loc

        if gap is None:
            raise ValueError("Could not locate keypad gap")

        return cls(keys=keys, gap=gap)


NUMERIC = Keypad.from_layout(NUMERIC_LAYOUT)
DIRECTIONAL = Keypad.from_layout(DIRECTIONAL_LAYOUT)


def _candidate_paths(keypad: Keypad, start: str, end: str) -> set[str]:
    """
    Generate the candidate directional sequences to move from `start` to `end` and press `end`.

    Each sequence groups its moves by direction (e.g. `<<^^`, not `<^<^`), and is terminated by `A`.
    Sequences that would cause the arm to aim at the keypad's gap and crash the robot are excluded.
    """
    s = keypad.keys[start]
    e = keypad.keys[end]
    dx = e.x - s.x
    dy = e.y - s.y

    h_shift = (">" if dx > 0 else "<") * abs(dx)
    v_shift = ("v" if dy > 0 else "^") * abs(dy)

    paths = set()  # Straight line & empty moves produce the same path twice, so drop dupes
    # On both keypads the gap is in a corner & we are moving in an L, so the paths can only hit the
    # gap at the turning points
    if Coord2D(e.x, s.y) != keypad.gap:
        paths.add(f"{h_shift}{v_shift}A")
    if Coord2D(s.x, e.y) != keypad.gap:
        paths.add(f"{v_shift}{h_shift}A")

    return paths


@functools.cache
def _press_cost(keypad: Keypad, start: str, end: str, depth: int) -> int:
    """
    Calculate the fewest human presses needed to move `keypad`'s arm from `start` to `end` & press.

    `depth` is the number of directional keypads in the chain above `keypad`, including the one
    pressed by the human; a `depth` of `0` means `keypad` is the human's own keypad.
    """
    # Human keypad always has a cost of 1
    if depth == 0:
        return 1

    # On initilization & after each press the robot arm is at A, so each candidate path must start
    # with A
    return min(
        sum(_press_cost(DIRECTIONAL, a, b, depth - 1) for a, b in itertools.pairwise(f"A{path}"))
        for path in _candidate_paths(keypad, start, end)
    )


def _sequence_cost(code: str, n_robots: int = 2) -> int:
    """
    Calculate the fewest human presses needed to type `code` on the numeric keypad.

    `n_robots` is the number of robot-operated directional keypads between the human's keypad and
    the robot at the numeric keypad.
    """
    depth = n_robots + 1  # Robot-operated directional keypads plus the human's
    return sum(_press_cost(NUMERIC, a, b, depth) for a, b in itertools.pairwise(f"A{code}"))


def _numeric_part(code: str) -> int:
    """Calculate the numeric part of the provided door code, ignoring leading zeroes."""
    if not code.endswith("A"):
        raise ValueError(f"Door code does not end with 'A': {code}")

    return int(code[:-1])


def total_complexity(raw_codes: str, n_robots: int = 2) -> int:
    """Sum the complexities of the provided door codes."""
    codes = [line.strip() for line in raw_codes.splitlines() if line.strip()]
    return sum(_sequence_cost(c, n_robots) * _numeric_part(c) for c in codes)


if __name__ == "__main__":
    puzzle_input_file = Path(__file__).parent / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    print(f"Part One: {total_complexity(puzzle_input)}")
    print(f"Part Two: {total_complexity(puzzle_input, n_robots=25)}")
