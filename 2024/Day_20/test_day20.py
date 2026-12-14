import pytest

from .aoc_2024_day20 import count_cheats, parse_racetrack

SAMPLE_INPUT = """\
###############
#...#...#.....#
#.#.#.#.#.###.#
#S#...#.#.#...#
#######.#.#.###
#######.#.#...#
#######.#.###.#
###..E#...#...#
###.#######.###
#...###...#...#
#.#####.#.###.#
#.#...#.#.#...#
#.#.#.#.#.#.###
#...#...#...###
###############
"""


def test_parse_racetrack() -> None:
    racetrack, start, end, walls = parse_racetrack(SAMPLE_INPUT)

    assert start == (1, 3)
    assert end == (5, 7)
    assert len(racetrack) == 85
    assert len(walls) == 140


# Adapted from the puzzle description; truth values are a cumulative sum from the bottom up
CHEAT_TEST_CASES = (
    (2, 44),
    (4, 30),
    (6, 16),
    (8, 14),
    (10, 10),
    (12, 8),
    (20, 5),
    (36, 4),
    (38, 3),
    (40, 2),
    (64, 1),
)


@pytest.mark.parametrize(("min_savings", "truth_n_cheats"), CHEAT_TEST_CASES)
def test_count_cheats(min_savings: int, truth_n_cheats: int) -> None:
    assert count_cheats(SAMPLE_INPUT, min_savings=min_savings) == truth_n_cheats


# Adapted from the puzzle description; truth values are a cumulative sum from the bottom up
LONG_CHEAT_TEST_CASES = (
    (50, 285),
    (52, 253),
    (54, 222),
    (56, 193),
    (58, 154),
    (60, 129),
    (62, 106),
    (64, 86),
    (66, 67),
    (68, 55),
    (70, 41),
    (72, 29),
    (74, 7),
    (76, 3),
)


@pytest.mark.parametrize(("min_savings", "truth_n_cheats"), LONG_CHEAT_TEST_CASES)
def test_count_long_cheats(min_savings: int, truth_n_cheats: int) -> None:
    assert count_cheats(SAMPLE_INPUT, min_savings=min_savings, max_cheat=20) == truth_n_cheats
