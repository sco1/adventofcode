import heapq
import math
import re
import typing as t
from collections import abc, deque
from dataclasses import dataclass
from pathlib import Path

from helpers.geometry import BoundingBox, Coord2D, iter_neighbors
from helpers.parsing import parse_hashed_map

HEADER_RE = re.compile(r"Room \"(\w)\":")


@dataclass
class Room:  # noqa: D101
    name: str
    recursive: list[str]
    mundane: set[Coord2D]
    bbox: BoundingBox

    @classmethod
    def from_raw(cls, raw_template: str) -> t.Self:
        """
        Parse the provided room schematic into its components.

        Each square room is broken into 3 blank line delimited components:
            * Header, as `Room: "<name>"`, where `name` is a single character (case sensitive)
            * Recursive map, as a newline delimited grid of room names
            * Mundane map, as a newline delimited grid detailing the room's layout, where `#`
            denotes a wall and `.` denotes an empty space.

        A `BoundingBox` is also built to contain the room's mundane map.
        """
        raw_header, raw_recursive, raw_mundane = raw_template.split("\n\n")

        header_match = HEADER_RE.fullmatch(raw_header)
        if header_match is None:
            raise ValueError(f"Could not parse header from: '{raw_header}'")

        return cls(
            name=header_match[1],
            recursive=raw_recursive.splitlines(),
            mundane=parse_hashed_map(raw_mundane),
            bbox=BoundingBox.enclose_map(raw_mundane),
        )


def parse_schematic(raw_schematic: str) -> dict[str, Room]:
    """
    Parse the provided workshop schematic into its component `Room`s.

    Each square room is broken into 3 blank line delimited components:
        * Header, as `Room: "<name>"`, where `name` is a single character (case sensitive)
        * Recursive map, as a newline delimited grid of room names
        * Mundane map, as a newline delimited grid detailing the room's layout, where `#` denotes a
        wall and `.` denotes an empty space.
    """
    schematics = {}
    for s in raw_schematic.split("\n\n\n"):
        room = Room.from_raw(s)
        schematics[room.name] = room

    return schematics


def _bfs(start: Coord2D, walls: set[Coord2D], bbox: BoundingBox) -> dict[Coord2D, int]:
    """Calculate the step distance from `start` to every reachable open cell inside `bbox`."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        curr = queue.popleft()
        for n in iter_neighbors(curr):
            if (n in dist) or (n in walls) or (n not in bbox):
                continue

            dist[n] = dist[curr] + 1
            queue.append(n)

    return dist


type Door = t.Literal["N", "E", "S", "W"]
type DoorTable = dict[Door, dict[Door, float]]  # table[a][b] = steps from door a to door b
type Node = tuple[int, int, Door]  # (col, row, door) of a recursive grid cell
OFFSETS: dict[Door, tuple[int, int]] = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
OPPOSITE: dict[Door, Door] = {"N": "S", "E": "W", "S": "N", "W": "E"}


def _get_mundane_doors(wall_length: int) -> dict[Door, Coord2D]:
    """Locate the four doors of a square mundane room; each sits at the middle of its wall."""
    if not wall_length % 2:
        raise ValueError(f"Wall length must be odd, received: {wall_length}")

    midpoint = wall_length // 2
    return {
        "N": Coord2D(midpoint, 0),
        "E": Coord2D(wall_length - 1, midpoint),
        "S": Coord2D(midpoint, wall_length - 1),
        "W": Coord2D(0, midpoint),
    }


def _doors2nodes(doors: dict[Door, Coord2D]) -> dict[Door, Node]:
    return {d: (c.x, c.y, d) for d, c in doors.items()}


def _build_mundane_dist_table(room: Room) -> DoorTable:
    """
    Build the door-to-door step distances for the provided room deployed in mundane mode.

    Doors that cannot reach each other within the room are given a distance of `math.inf`.
    """
    doors = _get_mundane_doors(len(room.bbox.x_bound))

    table: DoorTable = {}
    for src_door, src_coord in doors.items():
        dist = _bfs(src_coord, room.mundane, room.bbox)
        table[src_door] = {d: dist.get(dc, math.inf) for d, dc in doors.items()}

    return table


def _iter_edges(
    node: Node, grid: list[str], tables: dict[str, DoorTable]
) -> abc.Iterator[tuple[Node, float]]:
    """Yield `(next_node, cost)` pairs for each move available from the provided node."""
    col, row, door = node

    # Walk through the current child room to one of its other doors
    for other, cost in tables[grid[row][col]][door].items():
        if (other != door) and (cost != math.inf):
            yield (col, row, other), cost

    # Step through the doorway into the neighboring child room, if there is one
    dx, dy = OFFSETS[door]
    n_col, n_row = col + dx, row + dy
    if (0 <= n_row < len(grid)) and (0 <= n_col < len(grid[0])):
        yield (n_col, n_row, OPPOSITE[door]), 1


def _grid_dijkstra(
    grid: list[str], dist_tables: dict[str, DoorTable], sources: abc.Iterable[Node]
) -> dict[Node, float]:
    """
    Calculate the fewest steps from any source to each reachable door node in the recursive grid.

    Each cell of `grid` denotes a child room, which is mapped into its door-to-door distances by a
    corresponding entry in `dist_tables`.

    Nodes are `(col, row, door)` tuples; unreachable nodes are omitted.
    """
    dist: dict[Node, float] = dict.fromkeys(sources, 0)
    heap: list[tuple[float, Node]] = [(0, s) for s in dist]
    heapq.heapify(heap)

    while heap:
        d, node = heapq.heappop(heap)
        if d > dist[node]:
            # A shorter route to this node was already found
            continue

        for next_node, cost in _iter_edges(node, grid, dist_tables):
            next_d = d + cost
            if next_d < dist.get(next_node, math.inf):
                dist[next_node] = next_d
                heapq.heappush(heap, (next_d, next_node))

    return dist


def _build_expansion(rooms: dict[str, Room], prev: dict[str, DoorTable]) -> dict[str, DoorTable]:
    """Build the door-to-door step distances for every room, one recursion level above `prev`."""
    # A room at this level is its recursive grid of child rooms, described by its table in prev. The
    # room's doors are the outward-facing doors of the middle room on each wall, so it serves as a
    # child table at the next level of recursion.
    new: dict[str, DoorTable] = {}
    for name, room in rooms.items():
        wall_length = len(room.recursive)
        door_nodes = _doors2nodes(_get_mundane_doors(wall_length))

        table: DoorTable = {}
        for src_door, src_node in door_nodes.items():
            dist = _grid_dijkstra(room.recursive, prev, [src_node])
            table[src_door] = {d: dist.get(dn, math.inf) for d, dn in door_nodes.items()}

        new[name] = table

    return new


def shortest_crossing(rooms: dict[str, Room], n_expansions: int, start: str = "T") -> int:
    """
    Calculate the fewest steps across the fully expanded workshop from west to east.

    The workshop is a single recursive deployment of the `start` room, expanded `n_expansions` times
    before every room is deployed in mundane mode.
    """
    # The expanded map is far too large to build, so it is resolved one level at a time:
    #   1. Reduce each mundane room to a table of step distances between its four doors
    #   2. Build each successive level's tables from the level below
    #   3. Search the `start` room's grid using the tables for the rooms it directly contains, from
    # every west door in its left column to any east door in its right column
    dist_tables = {name: _build_mundane_dist_table(room) for name, room in rooms.items()}
    for _ in range(n_expansions):
        dist_tables = _build_expansion(rooms, dist_tables)

    # The only open cells on the workshop's west and east walls are the doors of the rooms along
    # them, so these doors are must be the start and end positions
    grid = rooms[start].recursive
    wall_length = len(grid)
    dist = _grid_dijkstra(grid, dist_tables, [(0, row, "W") for row in range(wall_length)])

    steps = min(dist.get((wall_length - 1, row, "E"), math.inf) for row in range(wall_length))
    if steps == math.inf:
        raise ValueError("No path exists from the west wall to the east wall")

    return int(steps)


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    rooms = parse_schematic(puzzle_input)
    print(f"Part One: {shortest_crossing(rooms, 8)}")
