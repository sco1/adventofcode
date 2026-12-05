from __future__ import annotations

import itertools
import math
import typing as t
from collections import abc
from enum import Enum
from functools import cached_property

import more_itertools as miter

COORD: t.TypeAlias = tuple[int, int]


class Coord2D(t.NamedTuple):  # noqa: D101
    x: int
    y: int


class MoveDir(Enum):
    """2D Neighbor deltas, assuming the y-axis points downward."""

    NORTHWEST = (-1, -1)
    NORTH = (0, -1)
    NORTHEAST = (1, -1)
    EAST = (1, 0)
    SOUTHEAST = (1, 1)
    SOUTH = (0, 1)
    SOUTHWEST = (-1, 1)
    WEST = (-1, 0)

    def shift(self, start: COORD) -> COORD:
        """Apply the enumerated deltas to the provided start coordinate."""
        x, y = start
        dx, dy = self.value
        return (x + dx, y + dy)

    def rot_90(self, reverse: bool = False) -> MoveDir:
        """
        Rotate the current direction 90 degrees.

        If `reverse` is `True`, the direction is rotated CCW, otherwise it is rotated CW.
        """
        s_x, s_y = self.value
        if reverse:
            return MoveDir((s_y, -s_x))
        else:
            return MoveDir((-s_y, s_x))


DIAGONALS = {MoveDir.NORTHWEST, MoveDir.NORTHEAST, MoveDir.SOUTHEAST, MoveDir.SOUTHWEST}


def iter_neighbors(
    start: COORD, include_diagonal: bool = False
) -> abc.Generator[COORD, None, None]:
    """
    Iterate over the 2D neighbors of the provided coordinate.

    Use the `include_diagonal` flag to include diagonal neighbors.

    NOTE: It is assumed that the y-axis points downwards.
    NOTE: Iteration order is dependent on the definition of the `MoveDir` enum.
    """
    for move in MoveDir:
        if not include_diagonal and move in DIAGONALS:
            continue

        yield move.shift(start)


def iter_diagonals(start: COORD) -> abc.Generator[COORD, None, None]:
    """
    Iterate over the 2D diagonal neighbors of the provided coordinate.

    NOTE: It is assumed that the y-axis points downwards.
    NOTE: Iteration order is dependent on the definition of the `MoveDir` enum.
    """
    for move in MoveDir:
        if move not in DIAGONALS:
            continue

        yield move.shift(start)


def get_bounds(coords: abc.Iterable[abc.Sequence[int]], padding: int = 0) -> tuple[range, ...]:
    """
    Calculate the bounding range(s) for each dimension of the provided coordinates.

    An integer `padding` width may be provided to create a uniform padding around the provided
    boundary.

    NOTE: Coordinates can be of any dimension, but it is assumed that all coordinates are of the
    same dimension.
    """
    if not coords:
        raise ValueError("Cannot find bounds of an empty collection.")

    if padding < 0:
        raise ValueError(f"Padding spec cannot be a negative number. Received: {padding}")

    seekable_coords = miter.seekable(coords)
    n_dims = len(next(seekable_coords))

    bounds = []
    for dim in range(n_dims):
        seekable_coords.seek(0)
        lbound, rbound = miter.minmax((coord[dim] for coord in seekable_coords))

        bounds.append(range(lbound - padding, rbound + 1 + padding))

    return tuple(bounds)


class BoundingBox:
    """Simple bounding box for the provided coordinates, supporting membership testing."""

    def __init__(self, coords: abc.Iterable[COORD]) -> None:
        self.x_bound, self.y_bound = get_bounds(coords)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BoundingBox):
            return NotImplemented

        return all(
            (
                (self.x_bound == other.x_bound),
                (self.y_bound == other.y_bound),
            )
        )

    @cached_property
    def area(self) -> int:  # noqa: D102
        return len(self.x_bound) * len(self.y_bound)

    def __contains__(self, query: COORD) -> bool:
        x, y = query
        return x in self.x_bound and y in self.y_bound

    def iter_points(self, row_major: bool = False) -> abc.Iterable[COORD]:
        """
        Iterate over all coordinates contained in the bounding box.

        If `row_major` is `True`, coordinates are yielded right and then down, otherwise
        coordinates are yielded down and then right.
        """
        if row_major:
            for y, x in itertools.product(self.y_bound, self.x_bound):
                yield (x, y)
        else:
            for x, y in itertools.product(self.x_bound, self.y_bound):
                yield (x, y)

    def iter_edges(self) -> abc.Iterable[COORD]:
        """Iterate over the edge coordinates of the bounding box."""
        # top/bottom
        for coord in itertools.product((self.x_bound[0], self.x_bound[-1]), self.y_bound):
            yield coord

        # left/right
        for coord in itertools.product(self.x_bound, (self.y_bound[0], self.y_bound[-1])):
            yield coord

    def render_points(self, points: set[COORD]) -> str:
        """Render a hashmap of the provided coordinates inside the bounding box."""
        rows = []
        for y in self.y_bound:
            cols = []
            for x in self.x_bound:
                if (x, y) in points:
                    cols.append("#")
                else:
                    cols.append(".")

            rows.append("".join(cols))

        return "\n".join(rows)

    def wrap_shift(self, start: COORD, dx: int, dy: int) -> COORD:
        """Bounds-aware wrapping translation of the provided start coordinate."""
        width = max(self.x_bound)
        height = max(self.y_bound)

        sx, sy = start
        tx, ty = sx + dx, sy + dy

        return ((tx % (width + 1)), (ty % (height + 1)))

    @classmethod
    def enclose_map(cls, raw_map: str) -> BoundingBox:
        """Build a bounding box that encloses the entirety of the provided map."""
        rows = raw_map.splitlines()
        max_y = len(rows) - 1
        max_x = len(rows[0]) - 1

        return cls(((0, 0), (max_x, max_y)))

    @classmethod
    def from_dims(cls, width: int, height: int) -> BoundingBox:
        """Build a bounding box that encloses a rectangle of the provided dimensions."""
        return cls(((0, 0), (width - 1, 0), (width - 1, height - 1), (0, height - 1)))


def manhattan_distance(p1: COORD, p2: COORD) -> int:
    """
    Calculate the Manhattan distance between the provided pair of 2D coordinates.

    See: https://en.wikipedia.org/wiki/Taxicab_geometry
    """
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def euclidean_distance(p1: abc.Collection[int], p2: abc.Collection[int]) -> float:
    """
    Calculate the Euclidean distance between the provided pair of ND coordinates.

    See: https://en.wikipedia.org/wiki/Euclidean_distance
    """
    if len(p1) != len(p2):
        raise ValueError(
            f"Input coordinates must be the same dimension. Received: {(len(p1), len(p2))}"
        )

    return math.sqrt(sum(pow(p - q, 2) for p, q in zip(p1, p2)))


def slope(p1: COORD, p2: COORD) -> tuple[int, int]:
    """Calculate the slope of the line from `p1` to `p2` as a `(dx, dy)` tuple."""
    dx, dy = (p2[0] - p1[0]), (p2[1] - p1[1])
    return (dx, dy)


class Compressed2D:
    """
    Coordinate compression of a sparse set of 2D points onto a small grid.

    Each axis is compressed independently: the unique values along an axis are sorted and mapped
    to the odd indices `1, 3, 5, ...`. The even indices represent the gaps between consecutive
    unique values.

    Indices `0` and `2n` form a one-cell border around all of the compressed points.
    """

    def __init__(self, coords: abc.Iterable[COORD]) -> None:
        tmp = list(coords)
        self.x_map = self.compress_axis(c[0] for c in tmp)
        self.y_map = self.compress_axis(c[1] for c in tmp)

    @property
    def width(self) -> int:
        """Width of the compressed grid, including the gap columns and outer border."""
        return 2 * len(self.x_map) + 1

    @property
    def height(self) -> int:
        """Height of the compressed grid, including the gap rows and outer border."""
        return 2 * len(self.y_map) + 1

    @property
    def bbox(self) -> BoundingBox:
        """Bounding box of the full compressed grid, with its origin at `(0, 0)`."""
        return BoundingBox.from_dims(self.width, self.height)

    def compress_point(self, point: COORD) -> COORD:
        """
        Map the provided real-space point to its compressed coordinate.

        NOTE: Only coordinates present in the original input can be compressed; a `KeyError` is
        raised for any other point.
        """
        p_x, p_y = point
        return (self.x_map[p_x], self.y_map[p_y])

    @staticmethod
    def compress_axis(values: abc.Iterable[int]) -> dict[int, int]:
        """
        Build a mapping of each unique value to its compressed index along a single axis.

        Unique values are sorted ascending and mapped to odd indices (`2 * rank + 1`), leaving the
        even indices free to represent the gaps between them.
        """
        return {val: (2 * idx + 1) for idx, val in enumerate(sorted(set(values)))}
