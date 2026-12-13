import pytest

from helpers.geometry import BoundingBox
from .aoc_2026_day12 import parse_schematic, shortest_crossing

SAMPLE_INPUT = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""


def test_parse_schematic() -> None:
    schematics = parse_schematic(SAMPLE_INPUT)

    assert len(schematics) == 4
    assert schematics.keys() == {"T", "t", "9", "2"}

    check_room = schematics["T"]
    assert len(check_room.recursive) == 5
    assert len(check_room.recursive[0]) == 5
    assert len(check_room.mundane) == 14
    assert check_room.bbox == BoundingBox.from_dims(5, 5)


CROSSING_TEST_CASES = (
    (0, 40),
    (8, 19_472_200),
    # Intermediate cases obtained from help chat
    (1, 222),
    (2, 1168),
)


@pytest.mark.parametrize(("n_expansions", "truth_out"), CROSSING_TEST_CASES)
def test_shortest_crossing(n_expansions: int, truth_out: int) -> None:
    schematics = parse_schematic(SAMPLE_INPUT)
    assert shortest_crossing(schematics, n_expansions) == truth_out
