import networkx as nx

from helpers.geometry import Coord2D
from .aoc_2026_day06 import _build_coordinates, find_center_node, parse_light_manual, part_two

SAMPLE_INPUT = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
# fmt:off
TRUTH_GRAPH = nx.Graph(
    [
        (7, 8),
        (6, 9), (6, 8),
        (1, 4), (1, 6),
        (5, 7), (5, 6), (5, 2),
        (9, 2), (9, 4),
        (3, 1),
        (8, 3),
    ]
)
# fmt:on


def test_manual_parse() -> None:
    assert nx.utils.graphs_equal(parse_light_manual(SAMPLE_INPUT), TRUTH_GRAPH)


def test_find_center_node() -> None:
    assert find_center_node(TRUTH_GRAPH) == 6


TRUTH_COORDS = {
    1: Coord2D(1, 2),
    2: Coord2D(2, 0),
    3: Coord2D(0, 2),
    4: Coord2D(2, 2),
    5: Coord2D(1, 0),
    6: Coord2D(1, 1),
    7: Coord2D(0, 0),
    8: Coord2D(0, 1),
    9: Coord2D(2, 1),
}


def test_build_coords() -> None:
    assert _build_coordinates(TRUTH_GRAPH) == TRUTH_COORDS


TEST_TARGETS = {
    1: Coord2D(11, 20),
    2: Coord2D(10, 22),
    3: Coord2D(12, 20),
}


def test_part_two() -> None:
    TRUTH_COORD = Coord2D(12, 22)
    assert part_two(TRUTH_GRAPH, 7, TEST_TARGETS) == TRUTH_COORD
