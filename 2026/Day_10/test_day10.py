import networkx as nx

from .aoc_2026_day10 import (
    Region,
    count_broadcast_instructions,
    count_shelter_instructions,
    parse_regions,
)

SAMPLE_REGION = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################
"""

SAMPLE_INPUT = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""


def test_parse_region() -> None:
    r = Region.from_raw(SAMPLE_REGION)

    assert len(r.paths) == 45
    assert len(r.crystals) == 82
    assert len(r.robots) == 3
    assert len(r.shelters) == 3


def test_parse_map() -> None:
    assert len(parse_regions(SAMPLE_INPUT)) == 3


def test_region_graph() -> None:
    r = Region.from_raw(SAMPLE_REGION)
    g = r.to_graph()

    assert len(g.nodes) == (len(r.paths) + len(r.robots) + len(r.shelters))
    assert nx.number_connected_components(g) == len(r.robots)


def test_count_shelter_instructions() -> None:
    regions = parse_regions(SAMPLE_INPUT)

    assert count_shelter_instructions(regions[0]) == 28
    assert count_shelter_instructions(regions[1]) == 36
    assert count_shelter_instructions(regions[2]) == 48


def test_count_broadcast_instructions() -> None:
    regions = parse_regions(SAMPLE_INPUT)

    assert count_broadcast_instructions(regions[0]) == 21
    assert count_broadcast_instructions(regions[1]) == 16
    assert count_broadcast_instructions(regions[2]) == 34
