from pathlib import Path

import networkx as nx

from helpers.geometry import Coord2D, iter_neighbors
from helpers.parsing import parse_map_objects


def parse_racetrack(raw_map: str) -> tuple[nx.Graph, Coord2D, Coord2D, set[Coord2D]]:
    """
    Parse the provided Race Condition Festival racetrack map into its components.

    The racetrack map is assumed to be provided as an ASCII grid, where `.` represents an empty
    track tile, `#` represents a wall, `S` represents the start position, and `E` represents the end
    position; the start and end positions also count as empty track tiles.

    A graph representation of the track tiles is returned, along with the start and end positions
    and a collection of the wall coordinates.

    NOTE: It is assumed that the racetrack is completely enclosed by walls.
    """
    start: Coord2D | None = None
    end: Coord2D | None = None
    walls = set()
    racetrack = nx.Graph()
    for loc, c in parse_map_objects(raw_map, empty_tile=""):
        if c == "S":
            start = loc
        if c == "E":
            end = loc

        if c == "#":
            walls.add(loc)
        else:
            racetrack.add_node(loc)

    if start is None:
        raise ValueError("Could not identify start location")
    if end is None:
        raise ValueError("Could not identify end location")

    # Connect the open tiles
    # The racetrack is assumed to be fully enclosed by walls so we shouldn't need to do a bounds
    # check
    for tile in racetrack.nodes:
        for n in iter_neighbors(tile):
            if n in walls:
                continue

            racetrack.add_edge(tile, n)

    return racetrack, start, end, walls


def _build_cheat_jumps(max_cheat: int) -> tuple[tuple[int, int, int], ...]:
    """Build the `(dx, dy, jump_len)` jumps within `max_cheat` Manhattan distance."""
    jumps = []
    for dx in range(-max_cheat, max_cheat + 1):
        remaining = max_cheat - abs(dx)
        for dy in range(-remaining, remaining + 1):
            jump_len = abs(dx) + abs(dy)
            if jump_len < 2:  # Staying put or a single step can't save any time
                continue

            jumps.append((dx, dy, jump_len))

    return tuple(jumps)


def count_cheats(raw_map: str, min_savings: int = 100, max_cheat: int = 2) -> int:
    """
    Count the cheats that save at least `min_savings` picoseconds for the given racetrack.

    When a program runs through the racetrack, it starts at the start position. Then, it is allowed
    to move up, down, left, or right; each such move takes `1` picosecond. The goal is to reach the
    end position as quickly as possible. There is only a single path from the start to the end of a
    given racetrack.

    Exactly once during a race, a program may disable collision for up to `2` picoseconds. This
    allows the program to pass through walls as if they were regular track. At the end of the cheat,
    the program must be back on normal track again.
    """
    # For this approach we don't actually need the walls
    racetrack, start, end, _ = parse_racetrack(raw_map)

    # Each track contains only a single path, so each tile's index is its distance from the start
    race_path = nx.shortest_path(racetrack, start, end)
    tile_dists = {tile: idx for idx, tile in enumerate(race_path)}

    # Because there is only a single path, the cheat is just a jump between track tiles with a
    # maximum distance of n. For each tile, we can jump n steps in each direction and see if it
    # results in a time savings.
    n_cheats = 0
    cheat_jumps = _build_cheat_jumps(max_cheat)
    for tile, d_start in tile_dists.items():
        for dx, dy, jump_len in cheat_jumps:
            d_jumped = tile_dists.get(tile.shift(dx, dy))
            if d_jumped is None:  # Jump landed us in a wall or off the map
                continue

            # The jump takes 2 picoseconds; backward jumps have negative savings
            if d_jumped - d_start - jump_len >= min_savings:
                n_cheats += 1

    return n_cheats


if __name__ == "__main__":
    puzzle_input_file = Path(__file__).parent / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    print(f"Part One: {count_cheats(puzzle_input)}")
    print(f"Part Two: {count_cheats(puzzle_input, max_cheat=20)}")
