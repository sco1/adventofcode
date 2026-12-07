import pytest

from helpers.geometry import Coord2D
from .aoc_2026_day07 import (
    Between,
    Location,
    Offset,
    SPEC_T,
    _build_graph,
    find_target,
    parse_location_instructions,
    resolve_target,
)


def test_parse_location() -> None:
    RAW = "A is at 10606,13707"
    TRUTH_SPEC = Location(Coord2D(10606, 13707))

    assert parse_location_instructions(RAW) == {"A": TRUTH_SPEC}


def test_parse_offset() -> None:
    RAW = "B is +17,-161 from A"
    TRUTH_SPEC = Offset(ref="A", dx=17, dy=-161)

    assert parse_location_instructions(RAW) == {"B": TRUTH_SPEC}


def test_parse_between() -> None:
    RAW = "SHOVEL is between F and C"
    TRUTH_SPEC = Between(a="F", b="C")

    assert parse_location_instructions(RAW) == {"SHOVEL": TRUTH_SPEC}


def test_parse_unknown_raises() -> None:
    RAW = "Beep bop boop"
    with pytest.raises(ValueError):
        parse_location_instructions(RAW)


SAMPLE_INPUT = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

TRUTH_SPEC: dict[str, SPEC_T] = {
    "A": Location(Coord2D(10606, 13707)),
    "B": Offset(ref="A", dx=17, dy=-161),
    "C": Offset(ref="D", dx=-91, dy=60),
    "E": Location(Coord2D(10379, 13888)),
    "G": Offset(ref="H", dx=0, dy=0),
    "SHOVEL": Between(a="F", b="C"),
    "F": Location(Coord2D(9960, 13817)),
    "D": Between(a="E", b="B"),
}

# fmt: off
TRUTH_EDGES = {('A', 'B'), ('B', 'D'), ('C', 'SHOVEL'), ('D', 'C'), ('E', 'D'), ('H', 'G'), ('F', 'SHOVEL')}
# fmt: on


def test_parse_puzzle_input() -> None:
    assert parse_location_instructions(SAMPLE_INPUT) == TRUTH_SPEC


def test_build_graph() -> None:
    g = _build_graph(TRUTH_SPEC)
    TRUTH_NODES = {"A", "B", "C", "E", "G", "SHOVEL", "F", "D", "H"}

    assert set(g.nodes) == TRUTH_NODES
    assert set(g.edges) == TRUTH_EDGES


def test_find_target() -> None:
    assert find_target(SAMPLE_INPUT) == Coord2D(10185, 13797)


def test_resolve_target() -> None:
    assert resolve_target(SAMPLE_INPUT, target="SHOVEL") == Coord2D(10185, 13797)
