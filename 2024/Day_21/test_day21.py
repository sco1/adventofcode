import pytest

from .aoc_2024_day21 import (
    DIRECTIONAL,
    Keypad,
    NUMERIC,
    _candidate_paths,
    _numeric_part,
    _sequence_cost,
    total_complexity,
)

SAMPLE_INPUT = """\
029A
980A
179A
456A
379A
"""


def test_parse_numeric_keypad() -> None:
    assert len(NUMERIC.keys) == 11
    assert NUMERIC.keys["7"] == (0, 0)
    assert NUMERIC.keys["0"] == (1, 3)
    assert NUMERIC.keys["A"] == (2, 3)
    assert NUMERIC.gap == (0, 3)


def test_parse_directional_keypad() -> None:
    assert len(DIRECTIONAL.keys) == 5
    assert DIRECTIONAL.keys["^"] == (1, 0)
    assert DIRECTIONAL.keys["A"] == (2, 0)
    assert DIRECTIONAL.keys["<"] == (0, 1)
    assert DIRECTIONAL.gap == (0, 0)


NUMERIC_PART_CASES = (
    ("029A", 29),
    ("980A", 980),
    ("179A", 179),
    ("456A", 456),
    ("379A", 379),
)


@pytest.mark.parametrize(("code", "truth_value"), NUMERIC_PART_CASES)
def test_numeric_part(code: str, truth_value: int) -> None:
    assert _numeric_part(code) == truth_value


def test_numeric_part_missing_a_raises() -> None:
    with pytest.raises(ValueError, match="does not end with"):
        _numeric_part("029")


CANDIDATE_PATH_CASES = (
    (NUMERIC, "A", "A", {"A"}),
    (NUMERIC, "A", "0", {"<A"}),
    (NUMERIC, "2", "9", {">^^A", "^^>A"}),
    (NUMERIC, "A", "1", {"^<<A"}),
    (NUMERIC, "7", "0", {">vvvA"}),
    (DIRECTIONAL, "A", "<", {"v<<A"}),
    (DIRECTIONAL, "<", "^", {">^A"}),
    (DIRECTIONAL, "A", "v", {"<vA", "v<A"}),
)


@pytest.mark.parametrize(("keypad", "start", "end", "truth_paths"), CANDIDATE_PATH_CASES)
def test_candidate_paths(keypad: Keypad, start: str, end: str, truth_paths: set[str]) -> None:
    assert _candidate_paths(keypad, start, end) == truth_paths


LAYER_CASES = (
    (0, 12),
    (1, 28),
    (2, 68),
)


@pytest.mark.parametrize(("n_robots", "truth_len"), LAYER_CASES)
def test_sequence_cost_layers(n_robots: int, truth_len: int) -> None:
    assert _sequence_cost("029A", n_robots) == truth_len


SEQUENCE_COST_CASES = (
    ("029A", 68),
    ("980A", 60),
    ("179A", 68),
    ("456A", 64),
    ("379A", 64),
)


@pytest.mark.parametrize(("code", "truth_len"), SEQUENCE_COST_CASES)
def test_sequence_cost(code: str, truth_len: int) -> None:
    assert _sequence_cost(code) == truth_len


def test_total_complexity() -> None:
    assert total_complexity(SAMPLE_INPUT) == 126384
