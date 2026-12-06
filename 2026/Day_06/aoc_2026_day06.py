import math
from pathlib import Path

import networkx as nx

from helpers.geometry import Coord2D, slope

LIGHT_TARGETS = {
    1: Coord2D(47, 30),
    2: Coord2D(29, 59),
    3: Coord2D(56, 35),
}


def parse_light_manual(instruction_manual: str) -> nx.Graph:
    """
    Parse the provided lighting instruction manual into its graph representation.

    The lighting graph is assumed to be one or more lines of the form `<light>-<edges>`, where
    `edges` is a comma-delimited list of integers representing the lights that the leading `light`
    integer is connected to.

    For example, `7-8` means light `7` is connected to light `8`, and `6-9,8` means that light `6`
    is connected to both light `9` and light `8`; note that connections are not directional.
    """
    lights = nx.Graph()
    for line in instruction_manual.splitlines():
        raw_source, raw_connections = line.split("-")
        source = int(raw_source)
        connections = [int(n) for n in raw_connections.split(",")]

        lights.add_edges_from((source, dest) for dest in connections)

    return lights


def _grid_edge_length(grid: nx.Graph) -> int:
    """Largest 0-based row/column index `(n-1)` of a square `n x n` grid."""
    return math.isqrt(len(grid)) - 1


def _find_adjacent_corner_dists(grid: nx.Graph) -> tuple[dict[int, int], dict[int, int]]:
    """Locate two adjacent grid corners & calculate their distance dictionaries."""
    # Grid corners should be the only degree 2 nodes
    corners = []
    for node, degree in grid.degree:
        if degree == 2:
            corners.append(node)

    if len(corners) != 4:
        raise ValueError(f"Could not locate 4 corners in the provided grid (found {len(corners)})")

    # Start with the first BFS across the grid, we can pull an adjacent corner from these distances
    start_corner = corners[0]
    start_dists = nx.single_source_shortest_path_length(grid, start_corner)

    # Opposite corner should be the furthest distance, so pick one of the other two
    # Distances should be sorted already?
    for node in start_dists.keys():
        if node in corners[1:]:  # Since there are only 4 corners, list containment is fine
            break

    adjacent_corner = node
    adjacent_corner_dists = nx.single_source_shortest_path_length(grid, adjacent_corner)

    return start_dists, adjacent_corner_dists


def find_center_node(lights: nx.Graph) -> int:
    """
    Locate the node that is exactly in the middle of the provided light grid.

    It is assumed that each light (nodes) is connected to the orthogonally adjacent lights by wires
    (edges); no diagonal connections are present.

    NOTE: It is assumed that the light grid is square and of odd length, so it contains only one
    central node.
    """
    # Our grid is assumed to be an orthogonal n-sided square, where n is odd, so the center point
    # should be the point that has an (n-1) Manhattan distance from 2 adjacent corners
    center_dist = _grid_edge_length(lights)
    start_dists, adjacent_corner_dists = _find_adjacent_corner_dists(lights)

    for node in lights.nodes:
        if (start_dists[node] == center_dist) and (adjacent_corner_dists[node] == center_dist):
            return node  # type: ignore[no-any-return]

    raise RuntimeError("Could not identify the center node location")


def _build_coordinates(lights: nx.Graph) -> dict[int, Coord2D]:
    """
    Map the provided graph's nodes to 2D cartesian coordinates.

    NOTE: The coordinate system origin is anchored to the first corner node inserted into the graph.
    """
    edge_length = _grid_edge_length(lights)
    a_dists, b_dists = _find_adjacent_corner_dists(lights)

    light_coords = {}
    for node in lights.nodes:
        dist_a = a_dists[node]
        dist_b = b_dists[node]

        # If we get an odd value then we cannot assume Manhattan distances, likely because a node
        # is missing
        if (dist_a + dist_b + edge_length) % 2:
            raise ValueError("Provided light grid is not a complete square.")

        # Corner distanes to each node give us the diagonals, so we compute the intersection
        light_coords[node] = Coord2D(
            x=(dist_a + dist_b - edge_length) // 2,
            y=(dist_a - dist_b + edge_length) // 2,
        )

    return light_coords


def _apply_transform(
    coord: Coord2D, transform: tuple[bool, int], shift: tuple[int, int] = (0, 0)
) -> Coord2D:
    """
    Apply the transform to the provided coordinate.

    `transform` is assumed to be provided as a (reflect?, n_rotations), where `n_rotations`
    specifies the number of 90 degree clockwise rotations to perform. The coordinate system is
    assumed to be AOC-typical; positive x to the right and positive y down.

    If `shift` is provided, it is assumed to be a `(dx, dy)` tuple.
    """
    reflect, turns = transform
    if reflect:
        coord = coord.T

    for _ in range(turns):
        coord = coord.rot_90()

    coord = coord.shift(*shift)

    return coord


def _find_transform(
    light_coords: dict[int, Coord2D], targets: dict[int, Coord2D]
) -> tuple[bool, int, tuple[int, int]]:
    """
    Identify the transform that aligns the light grid with its target anchors.

    The resulting transform is a (reflect?, n_rotations, shift) tuple, where `n_rotations` specifies
    the number of 90 degree clockwise rotations to perform and shift is a `(dx, dy)` tuple.

    It is assumed that the provided grid and target anchors only has one valid solution; a missing
    solution or multiple solutions both raise.
    """
    # Since we have an orthogonal, square grid, there are only 8 transformations to check
    # For each possible transformation, the first node is anchored to its target, then the remaining
    # nodes are transformed & checked for a match. If all nodes match, then a valid transform has
    # been found.
    anchor_nodes = list(targets.keys())
    matching_transforms = []
    for reflect in (False, True):
        for turns in range(4):
            # Transform the first coord & find the shift for the remaining coords
            coord = _apply_transform(light_coords[anchor_nodes[0]], (reflect, turns))
            shift = slope(coord, targets[1])

            for n in anchor_nodes[1:]:
                check = _apply_transform(light_coords[n], (reflect, turns)).shift(*shift)
                if check != targets[n]:
                    break
            else:
                matching_transforms.append((reflect, turns, shift))

    if not matching_transforms:
        raise ValueError("Could not find a valid grid transform that matches the specified target")
    if len(matching_transforms) > 1:
        raise ValueError("Multiple valid transforms identified; targets may be in a straight line?")

    return matching_transforms[0]


def part_two(lights: nx.Graph, query_id: int, targets: dict[int, Coord2D]) -> Coord2D:  # noqa: D103
    grid_coords = _build_coordinates(lights)
    coord = grid_coords.get(query_id, None)
    if coord is None:
        raise ValueError(f"Light ID {query_id} is not in the provided light grid")

    *transform, shift = _find_transform(grid_coords, targets)
    return _apply_transform(coord, transform, shift)  # type: ignore[arg-type]


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    lights = parse_light_manual(puzzle_input)
    print(f"Part One: {find_center_node(lights)}")
    print(f"Part Two: {part_two(lights, 2026, LIGHT_TARGETS)}")
