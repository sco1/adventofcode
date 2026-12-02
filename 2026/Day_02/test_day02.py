import pytest

from .aoc_2026_day02 import Waypoint, execute_program, find_longest

WAYPOINT_PARSE_CASES = (
    ("r", Waypoint.RED),
    ("o", Waypoint.ORANGE),
    ("y", Waypoint.YELLOW),
    ("g", Waypoint.GREEN),
    ("b", Waypoint.BLUE),
    ("v", Waypoint.VIOLET),
)


@pytest.mark.parametrize(("wp", "truth_out"), WAYPOINT_PARSE_CASES)
def test_waypoint_parse(wp: str, truth_out: Waypoint) -> None:
    assert Waypoint.parse(wp) == truth_out


def test_waypoint_parse_empty_raises() -> None:
    with pytest.raises(ValueError, match="empty"):
        Waypoint.parse("")


def test_waypoint_parse_too_long_raises() -> None:
    with pytest.raises(ValueError, match="one character"):
        Waypoint.parse("abc")


def test_waypoint_parse_invalid_char_raises() -> None:
    with pytest.raises(ValueError, match="Unknown"):
        Waypoint.parse("z")


INSTRUCTION_TEST_CASES = (
    ("o", 1),
    ("ob", 4),
    ("obb", 10),
    ("obbv", 11),
    ("obbvb", 16),
    ("roygbv", 11),
    ("vbgyor", 30),
    ("vvvvvv", 35),
)


@pytest.mark.parametrize(("program", "truth_dist"), INSTRUCTION_TEST_CASES)
def test_part_one(program: str, truth_dist: int) -> None:
    assert execute_program(program) == truth_dist


LONGEST_TEST_CASES = (
    ("rybryb", 32),
    ("vrvbvg", 33),
    ("groovyyoyo", 55),
    ("roygbvroygbvroygbv", 103),
)


@pytest.mark.parametrize(("program", "truth_dist"), LONGEST_TEST_CASES)
def test_part_two(program: str, truth_dist: int) -> None:
    assert find_longest(program) == truth_dist
