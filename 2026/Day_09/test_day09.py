import pytest

from helpers.geometry import Coord2D, MoveDir
from .aoc_2026_day09 import Mainboard, Node, NodeKind, fix_board, parse_mainboard, repair_board

SAMPLE_INPUT = """\
...#..
......
F...F.
L..7..
......
...#..
"""

LARGER_SAMPLE = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

# fmt: off
TRUTH_NODES = {
    Coord2D(3, 0): Node(kind=NodeKind.OBSTRUCTION, connections=(), base_cost=0),
    Coord2D(0, 2): Node(kind=NodeKind.FTRACE, connections=(MoveDir.EAST, MoveDir.SOUTH), base_cost=5),
    Coord2D(4, 2): Node(kind=NodeKind.FTRACE, connections=(MoveDir.EAST, MoveDir.SOUTH), base_cost=5),
    Coord2D(0, 3): Node(kind=NodeKind.LTRACE, connections=(MoveDir.EAST, MoveDir.NORTH), base_cost=11),
    Coord2D(3, 3): Node(kind=NodeKind.STRACE, connections=(MoveDir.WEST, MoveDir.SOUTH), base_cost=7),
    Coord2D(3, 5): Node(kind=NodeKind.OBSTRUCTION, connections=(), base_cost=0),
}
# fmt: on


def test_parse_motherboard() -> None:
    assert parse_mainboard(SAMPLE_INPUT) == TRUTH_NODES


NODE_PRINT_TEST_CASES = (
    (Node(NodeKind.VTRACE, connections=(), base_cost=2), Coord2D(0, 0), 2),
    (Node(NodeKind.VTRACE, connections=(), base_cost=2), Coord2D(2, 25), 4052),
    (Node(NodeKind.JTRACE, connections=(), base_cost=13), Coord2D(0, 0), 13),
    (Node(NodeKind.JTRACE, connections=(), base_cost=13), Coord2D(2, 25), 26_338),
)


@pytest.mark.parametrize(("node", "coord", "truth_out"), NODE_PRINT_TEST_CASES)
def test_node_print(node: Node, coord: Coord2D, truth_out: int) -> None:
    assert node.print_cost(coord) == truth_out


SMALL_PRINT = """\
F-7
|#|
L-J
"""

LARGE_PRINT = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
"""

BOARD_PRINT_TEST_CASES = (
    (SMALL_PRINT, 50_104),
    (LARGE_PRINT, 1_853_455),
)


@pytest.mark.parametrize(("raw_board", "truth_out"), BOARD_PRINT_TEST_CASES)
def test_print_time(raw_board: str, truth_out: int) -> None:
    mb = Mainboard.from_raw(raw_board)
    assert mb.print_cost() == truth_out


BOARD_FIX_CASES = (
    (SAMPLE_INPUT, 290_521),
    (LARGER_SAMPLE, 1_853_455),
)


@pytest.mark.parametrize(("raw_board", "truth_out"), BOARD_FIX_CASES)
def test_board_fix(raw_board: str, truth_out: int) -> None:
    mb = Mainboard.from_raw(raw_board)
    fixed = fix_board(mb)

    assert fixed.print_cost() == truth_out


BOARD_REPAIR_CASES = (
    (SAMPLE_INPUT, 662_985),
    (LARGER_SAMPLE, 2_663_193),
)


@pytest.mark.parametrize(("raw_board", "truth_out"), BOARD_REPAIR_CASES)
def test_board_repair(raw_board: str, truth_out: int) -> None:
    mb = Mainboard.from_raw(raw_board)
    fixed = repair_board(mb)

    assert fixed.print_cost() == truth_out
