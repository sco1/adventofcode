import typing as t
from collections import deque
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from helpers.geometry import BoundingBox, Coord2D, MoveDir, iter_neighbors
from helpers.parsing import parse_map_objects


class NodeKind(StrEnum):  # noqa: D101
    OBSTRUCTION = "#"
    VTRACE = "|"
    HTRACE = "-"
    FTRACE = "F"
    STRACE = "7"
    LTRACE = "L"
    JTRACE = "J"


TRACES = frozenset(set(NodeKind) - {NodeKind.OBSTRUCTION})

# Map the valid connections & cost of each trace type in one spot for lookup
NODE_MAPPING = {
    NodeKind.OBSTRUCTION: ((), 0),  # No-op filler so it doesn't need special handling
    NodeKind.VTRACE: ((MoveDir.NORTH, MoveDir.SOUTH), 2),
    NodeKind.HTRACE: ((MoveDir.WEST, MoveDir.EAST), 3),
    NodeKind.FTRACE: ((MoveDir.EAST, MoveDir.SOUTH), 5),
    NodeKind.STRACE: ((MoveDir.WEST, MoveDir.SOUTH), 7),
    NodeKind.LTRACE: ((MoveDir.EAST, MoveDir.NORTH), 11),
    NodeKind.JTRACE: ((MoveDir.WEST, MoveDir.NORTH), 13),
}


@dataclass(frozen=True, slots=True)
class Node:  # noqa: D101
    kind: NodeKind
    connections: tuple[MoveDir, ...]
    base_cost: int

    def print_cost(self, coord: Coord2D) -> int:
        """
        Calculate the print cost for the current node based on its board position.

        Each node starts with a base print cost, which is multiplied by a positional cost factor of
        `(1 + y + 1000*x)`.
        """
        cost_factor = 1 + coord.y + 1000 * coord.x
        return self.base_cost * cost_factor


def parse_mainboard(raw_design: str) -> dict[Coord2D, Node]:
    """
    Parse the provided mainboard schematic into its known trace components.

    The mainboard schematic is assumed to be a newline-delimited grid of characters:
        * `#` is an obstruction; no traces can pass through this tile
        * `.` is a damaged trace (Not parsed by this method)
        * `|` is a vertical trace; it connects to the tiles above and below it
        * `-` is a horizontal trace; it connects to its left and right
        * `F` connects to the tile below it and the tile to the right
        * `7` connects to the tile below it and the tile to the left
        * `L` connects to the tile above it and the tile to the right
        * `J` connects to the tile above it and the tile to the left
    """
    board_map: dict[Coord2D, Node] = {}
    for coord, c in parse_map_objects(raw_design):
        try:
            kind = NodeKind(c)
        except ValueError as e:
            raise ValueError(f"Unknown symbol: {c}") from e

        connections, cost = NODE_MAPPING[kind]
        board_map[Coord2D(*coord)] = Node(kind=kind, connections=connections, base_cost=cost)

    return board_map


@dataclass(slots=True)
class Mainboard:  # noqa: D101
    nodes: dict[Coord2D, Node]
    bbox: BoundingBox

    def print_cost(self) -> int:
        """Calculate the total printing cost of the mainboard."""
        return sum(n.print_cost(c) for c, n in self.nodes.items())

    @classmethod
    def from_raw(cls, raw_design: str) -> t.Self:
        """
        Parse the provided mainboard schematic into its known trace components.

        The mainboard schematic is assumed to be a newline-delimited grid of characters:
            * `#` is an obstruction; no traces can pass through this tile
            * `.` is a damaged trace (Not parsed by this method)
            * `|` is a vertical trace; it connects to the tiles above and below it
            * `-` is a horizontal trace; it connects to its left and right
            * `F` connects to the tile below it and the tile to the right
            * `7` connects to the tile below it and the tile to the left
            * `L` connects to the tile above it and the tile to the right
            * `J` connects to the tile above it and the tile to the left

        A bounding box is also created that bounds the entire schematic, allowing for downstream
        identification of damaged trace locations.
        """
        nodes = parse_mainboard(raw_design)
        bbox = BoundingBox.enclose_map(raw_design)

        return cls(nodes=nodes, bbox=bbox)


def _valid_connections(
    coord: Coord2D, d: MoveDir, candidates: dict[Coord2D, set[NodeKind]]
) -> set[NodeKind]:
    """Identify the allowable trace types between the provided `coord` and it's neighbor at `d`."""
    neighbor = coord.shift(*d.value)  # Retain as Coord2D; should really unify the helpers...
    back = d.flip()  # For the neighbor to run the corresponding check

    if neighbor in candidates:
        # Neighbor is in the grid, see if it can accept our connection
        # Also see if the neighbor has the ability to ignore our connection
        neighbor_kinds = candidates[neighbor]
        can_connect = any(back in NODE_MAPPING[k][0] for k in neighbor_kinds)
        can_stay_unconnected = any(back not in NODE_MAPPING[k][0] for k in neighbor_kinds)
    else:
        # Off board or obstruction
        can_connect = False
        can_stay_unconnected = True

    # Attempt to filter down `coord`'s existing node list based on the neighbor information
    valid_traces = set()
    for k in candidates[coord]:
        points_at_neighbor = d in NODE_MAPPING[k][0]
        if points_at_neighbor and can_connect:
            valid_traces.add(k)
        elif not points_at_neighbor and can_stay_unconnected:
            valid_traces.add(k)

    return valid_traces


def fix_board(mainboard: Mainboard) -> Mainboard:
    """Resolve the trace type for as many damaged traces as possible."""
    # Gather the coordinates along with their possible trace types
    # Damaged traces are not tracked as nodes so they need to be collected via the bounding box
    # Obstruction traces can be safely ignored since they are not connectable
    candidates: dict[Coord2D, set[NodeKind]] = {}
    for c in mainboard.bbox.iter_points():
        coord = Coord2D(*c)
        if coord in mainboard.nodes:
            existing = mainboard.nodes[coord]
            if existing.kind == NodeKind.OBSTRUCTION:
                continue

            candidates[coord] = {existing.kind}
        else:
            # Damaged trace, start as all possible non-obstruction trace types
            candidates[coord] = set(TRACES)

    # Iterate through all of the nodes and attempt to refine down the possible candidate traces
    # based on the neighboring node information
    # Once a node cannot be refined further it is dropped from the queue
    queue = deque(candidates)
    while queue:
        coord = queue.popleft()
        refined = set(candidates[coord])  # Copy so we can modify & push back
        for d in (MoveDir.NORTH, MoveDir.EAST, MoveDir.SOUTH, MoveDir.WEST):
            refined &= _valid_connections(coord=coord, d=d, candidates=candidates)

        if not refined:
            raise ValueError(f"Something went wrong with the trace resolution at {coord}")

        if len(refined) < len(candidates[coord]):
            candidates[coord] = refined
            queue.extend(Coord2D(*c) for c in iter_neighbors(coord) if c in candidates)

    # Once here we can't narrow down the candidate traces any further with the information present
    # Build a new board based on the nodes that only have one candidate trace type
    # The original obstructions are also added back in
    new_nodes = {c: n for c, n in mainboard.nodes.items() if n.kind == NodeKind.OBSTRUCTION}
    for c, k in candidates.items():
        if len(k) == 1:
            kind = k.pop()
            new_nodes[c] = Node(kind, *NODE_MAPPING[kind])

    return Mainboard(nodes=new_nodes, bbox=mainboard.bbox)


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    mb = Mainboard.from_raw(puzzle_input)
    print(f"Part One: {fix_board(mb).print_cost()}")
    print(f"Part Two: {...}")
