import pytest

from helpers.parsing import parse_hashed_map
from .aoc_2026_day03 import count_squares

ONE_GRID_ALIGNED_SQUARE_A = """\
#...#
.....
.....
.....
#...#
"""

ONE_GRID_ALIGNED_SQUARE_B = """\
.#..#
.....
.....
.#..#
.....
"""

ONE_GRID_ALIGNED_SQUARE_C = """\
.....
.....
.##..
.##..
.....
"""

ONE_GRID_ALIGNED_SQUARE_D = """\
#.###
.##.#
##.##
.#.#.
.##.#
"""

TWO_GRID_ALIGNED_SQUARES_A = """\
#..#
.##.
.##.
#..#
"""

TWO_GRID_ALIGNED_SQUARES_B = """\
#...#
.....
..#.#
.....
#.#.#
"""

TWO_GRID_ALIGNED_SQUARES_C = """\
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
"""

TWO_GRID_ALIGNED_SQUARES_D = """\
.##..
.##.#
.....
#.##.
..##.
"""

FIVE_GRID_ALIGNED_SQUARES = """\
#.#.#
.....
#.#.#
.....
#.#.#
"""

THIRTY_GRID_ALIGNED_SQUARES = """\
#####
#####
#####
#####
#####
"""

GRID_SQUARE_COUNT_TEST_CASES = (
    (ONE_GRID_ALIGNED_SQUARE_A, 1),
    (ONE_GRID_ALIGNED_SQUARE_B, 1),
    (ONE_GRID_ALIGNED_SQUARE_C, 1),
    (ONE_GRID_ALIGNED_SQUARE_D, 1),
    (TWO_GRID_ALIGNED_SQUARES_A, 2),
    (TWO_GRID_ALIGNED_SQUARES_B, 2),
    (TWO_GRID_ALIGNED_SQUARES_C, 2),
    (TWO_GRID_ALIGNED_SQUARES_D, 2),
    (FIVE_GRID_ALIGNED_SQUARES, 5),
    (THIRTY_GRID_ALIGNED_SQUARES, 30),
)


@pytest.mark.parametrize(("tree_map", "truth_count"), GRID_SQUARE_COUNT_TEST_CASES)
def test_grid_aligned_square_count(tree_map: str, truth_count: int) -> None:
    TREE_COORDS = parse_hashed_map(tree_map)
    assert count_squares(TREE_COORDS, grid_aligned=True) == truth_count


ONE_SQUARE_A = """\
#...#
.....
.....
.....
#...#
"""

ONE_SQUARE_B = """\
.#...
....#
.....
#....
...#.
"""

ONE_SQUARE_C = """\
..#..
.....
#...#
.....
..#..
"""

ONE_SQUARE_D = """\
....#..
.......
#......
.......
......#
.......
..#....
"""

FIVE_SQUARES = """\
#.###
.##.#
##.##
.#.#.
.##.#
"""
SIX_SQUARES_A = """\
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
"""

SIX_SQUARES_B = """\
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
"""


ONENINESIX_SQUARES = """\
#######
#######
#######
#######
#######
#######
#######
"""

SQUARE_COUNT_TEST_CASES = (
    (ONE_SQUARE_A, 1),
    (ONE_SQUARE_B, 1),
    (ONE_SQUARE_C, 1),
    (ONE_SQUARE_D, 1),
    (FIVE_SQUARES, 5),
    (SIX_SQUARES_A, 6),
    (SIX_SQUARES_B, 6),
    (ONENINESIX_SQUARES, 196),
)


@pytest.mark.parametrize(("tree_map", "truth_count"), SQUARE_COUNT_TEST_CASES)
def test_square_count(tree_map: str, truth_count: int) -> None:
    TREE_COORDS = parse_hashed_map(tree_map)
    assert count_squares(TREE_COORDS, grid_aligned=False) == truth_count
