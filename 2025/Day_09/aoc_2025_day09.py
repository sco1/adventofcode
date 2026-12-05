import itertools
from collections import abc
from pathlib import Path

from helpers.geometry import BoundingBox, COORD, Compressed2D, iter_neighbors


def parse_tiles(tile_map: str) -> list[COORD]:
    """
    Parse the provided theater tile map into its specified red tile locations.

    Locations of the red tiles in the theater are assumed to be provided as newline-delimited
    coordinates of `X,Y` integers.
    """
    red_tiles = []
    for line in tile_map.splitlines():
        raw_x, raw_y = line.split(",")
        red_tiles.append((int(raw_x), int(raw_y)))

    return red_tiles


def calculate_areas(available_tiles: abc.Iterable[COORD]) -> list[tuple[int, COORD, COORD]]:
    """Calculate all possible rectangular areas formed by pairs of red tile locations."""
    areas = []
    for (a_x, a_y), (b_x, b_y) in itertools.combinations(available_tiles, 2):
        # Assume tiles are unit height & add one so we don't incorrectly get zero area
        area = (abs(a_x - b_x) + 1) * (abs(a_y - b_y) + 1)
        areas.append((area, (a_x, a_y), (b_x, b_y)))

    areas.sort(reverse=True)
    return areas


def part_two(available_tiles: abc.Iterable[COORD]) -> int:
    """
    Find the largest rectangle formed by a pair of tiles that fits within the bounded tile region.

    The tile region is bounded by adding edges between consecutive tiles, creating a closed polygon.
    """
    # Build edges between the compressed input tiles
    compressed = Compressed2D(available_tiles)
    endpoints = zip(available_tiles, available_tiles[1:] + available_tiles[:1])
    compressed_edges = set()
    for a, b in endpoints:
        ca_x, ca_y = compressed.compress_point(a)
        cb_x, cb_y = compressed.compress_point(b)

        # Walk between the compressed endpoints
        for cx in range(min(ca_x, cb_x), max(ca_x, cb_x) + 1):
            for cy in range(min(ca_y, cb_y), max(ca_y, cb_y) + 1):
                compressed_edges.add((cx, cy))

    # Flood fill from the origin to get all the points outside of our light area
    bbox = compressed.bbox
    outside = {(0, 0)}
    to_visit = [(0, 0)]
    while to_visit:
        cell = to_visit.pop()
        for c in iter_neighbors(cell):
            if c not in bbox:
                continue
            if c in compressed_edges or c in outside:
                continue

            outside.add(c)
            to_visit.append(c)

    # Walk through the rectangles
    # calculate_areas is ordered from largest to smallest area, so we can break on the first
    # rectangle that is within our light area
    areas = calculate_areas(available_tiles)
    for area, a, d in areas:
        c_rect = BoundingBox((compressed.compress_point(a), compressed.compress_point(d)))
        for pt in c_rect.iter_points():
            if pt in outside:
                break
        else:
            return area


if __name__ == "__main__":
    puzzle_input_file = Path(__file__).parent / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    red_tiles = parse_tiles(puzzle_input)

    areas = calculate_areas(red_tiles)
    print(f"Part One: {areas[0][0]}")
    print(f"Part Two: {part_two(red_tiles)}")
