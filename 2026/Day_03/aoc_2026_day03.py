from itertools import combinations
from pathlib import Path

from helpers.geometry import COORD
from helpers.parsing import parse_hashed_map


def count_squares(coords: set[COORD], grid_aligned: bool = True) -> int:
    """
    Count the number of unique squares that can be formed from the provided set of XY coordinates.

    If `grid_aligned` is `True`, squares are assumed to be aligned along the XY axes; otherwise, the
    squares can have any arbitrary rotation.
    """
    # Iterate over pairs of coordinates, treating them as diagonals, and see if they form a square
    seen: set[tuple[COORD, COORD, COORD, COORD]] = set()
    for a, c in combinations(coords, 2):
        a_x, a_y = a
        c_x, c_y = c

        if grid_aligned:
            # For grid aligned squares, we can just mirror the points across the axes and check that
            # they are of the same length
            width = abs(c_x - a_x)
            height = abs(c_y - a_y)
            if width != height:
                continue

            b = (a_x, c_y)
            d = (c_x, a_y)
        else:
            # When mirroring across the diagonals, calculate the numerator first and throw out any
            # that aren't evenly divisible so we stay with integer math
            b_x = (a_x + c_x) - (c_y - a_y)
            b_y = (a_y + c_y) + (c_x - a_x)

            d_x = (a_x + c_x) + (c_y - a_y)
            d_y = (a_y + c_y) - (c_x - a_x)

            if any((n % 2) for n in (b_x, b_y, d_x, d_y)):
                continue

            b = (b_x // 2, b_y // 2)
            d = (d_x // 2, d_y // 2)

        # See if the points that would form a square from our pair exist in our coordinate set
        if (b in coords) and (d in coords):
            # Sort the points to provide a stable square representation
            square = tuple(sorted(((a_x, a_y), b, (c_x, c_y), d)))
            seen.add(square)  # type: ignore[arg-type]

    return len(seen)


PUZZLE_DIR = Path(__file__).parent

if __name__ == "__main__":
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()
    TREE_COORDS = parse_hashed_map(puzzle_input)

    print(f"Part One: {count_squares(TREE_COORDS)}")
    print(f"Part Two: {count_squares(TREE_COORDS, grid_aligned=False)}")
