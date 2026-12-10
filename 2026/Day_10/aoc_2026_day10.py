import math
import typing as t
from dataclasses import dataclass
from heapq import heappop, heappush
from pathlib import Path

import networkx as nx

from helpers.geometry import BoundingBox, Coord2D, MoveDir
from helpers.parsing import parse_map_objects

CARDINAL = (MoveDir.NORTH, MoveDir.EAST, MoveDir.SOUTH, MoveDir.WEST)


@dataclass(frozen=True, slots=True)
class Region:  # noqa: D101
    paths: set[Coord2D]
    crystals: set[Coord2D]
    robots: set[Coord2D]
    shelters: set[Coord2D]

    bbox: BoundingBox

    @classmethod
    def from_raw(cls, raw_map: str) -> t.Self:
        """
        Parse a region from it's raw mapping.

        Each region is assumed to be a newline-delimited grid of tiles, where a tile is described as
        one of the following: paths (.), crystals (#), robots (@), and shelters (S).
        """
        paths = set()
        crystals = set()
        robots = set()
        shelters = set()
        for coord, c in parse_map_objects(raw_map, emit_empty=True):
            match c:
                case ".":
                    paths.add(coord)
                case "#":
                    crystals.add(coord)
                case "@":
                    robots.add(coord)
                case "S":
                    shelters.add(coord)
                case _:
                    raise ValueError(f"Unknown symbol at {coord}: '{c}'")

        bbox = BoundingBox.enclose_map(raw_map)
        return cls(paths=paths, crystals=crystals, robots=robots, shelters=shelters, bbox=bbox)

    def to_graph(self) -> nx.Graph:
        """Convert the region components into an undirected graph whose edges are open paths."""
        # Fun little function I just discovered, creates a graph where nodes are already connected
        # So we can just delete the crystal nodes to get our region mapped appropriately
        g = nx.grid_2d_graph(self.bbox.x_bound, self.bbox.y_bound)
        g.remove_nodes_from(self.crystals)

        return g


def parse_regions(raw_map: str) -> list[Region]:
    """
    Parse the provided map into its component regions.

    One or more regions may be provided, delimited by a blank line. Each region is assumed to be a
    newline-delimited grid of tiles, where a tile is described as one of the following: paths (.),
    crystals (#), robots (@), and shelters (S).
    """
    return [Region.from_raw(chunk) for chunk in raw_map.strip().split("\n\n")]


def count_shelter_instructions(region: Region) -> int:
    """
    Calculate the minimum number of instructions necessary to move each robot to its shelter.

    Robots may only occupy paths or shelters & will never move onto crystals; two robots may not
    simultaneously occupy the same path or shelter.

    NOTE: Through empirical evidence, the elves have determined that each robot appears to only be
    connected to one shelter.
    """
    region_graph = region.to_graph()

    instruction_count = 0
    for robot in region.robots:
        connected = nx.node_connected_component(region_graph, robot)
        for shelter in region.shelters:
            if shelter in connected:
                break
        else:
            raise ValueError(f"Could not locate a shelter accessible to robot at {robot}")

        instruction_count += nx.shortest_path_length(region_graph, robot, shelter)

    return instruction_count


def count_broadcast_instructions(region: Region) -> int:
    """
    Calculate the minimum number of instructions necessary to move each robot to its shelter.

    Instructions are sent to the region's robots in broadcast mode; each robot receives the same
    instruction and moves at once. Instructions are sent until all robots are in a shelter
    simultaneously.

    Robots may only occupy paths or shelters & will never move onto crystals; two robots may not
    simultaneously occupy the same path or shelter.

    NOTE: Through empirical evidence, the elves have determined that each robot appears to only be
    connected to one shelter.
    """
    # Beating myself over the head with A* until I maybe learn it fully someday
    region_graph = region.to_graph()
    # Generate a lookup table for each point's distance to the shelter on their path for the A*
    # hueristic
    shelter_dist = nx.multi_source_dijkstra_path_length(region_graph, region.shelters)

    def heuristic(state: tuple[Coord2D, ...]) -> int:
        return max(shelter_dist[p] for p in state)  # type: ignore[no-any-return]

    def step(p: Coord2D, move: MoveDir) -> Coord2D:
        """Step in the provided direction; if the move is not possible then return it unchanged."""
        stepped = move.shift(p)
        if stepped in region_graph:
            return stepped
        else:
            return p

    start = tuple(sorted(region.robots))
    best_cost = {start: 0}
    queue = [(heuristic(start), 0, start)]
    while queue:
        _, cost, state = heappop(queue)
        if cost > best_cost[state]:
            continue

        # All robots are safe!
        if all(p in region.shelters for p in state):
            return cost

        next_cost = cost + 1
        for move in CARDINAL:
            next_state = tuple(step(p, move) for p in state)
            if next_cost < best_cost.get(next_state, math.inf):
                best_cost[next_state] = next_cost
                heappush(queue, (next_cost + heuristic(next_state), next_cost, next_state))

    raise ValueError("No instruction sequence places every robot in a shelter")


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    regions = parse_regions(puzzle_input)

    print(f"Part One: {math.prod(count_shelter_instructions(r) for r in regions)}")
    print(f"Part Two: {math.prod(count_broadcast_instructions(r) for r in regions)}")
