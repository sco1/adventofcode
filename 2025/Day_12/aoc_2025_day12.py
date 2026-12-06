import typing as t
from collections import abc
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

from helpers.geometry import BoundingBox, COORD
from helpers.parsing import parse_hashed_map


@dataclass(frozen=True, slots=True)
class ChristmasPresent:  # noqa: D101
    idx: int
    points: set[COORD]
    bbox: BoundingBox

    @property
    def point_count(self) -> int:  # noqa: D102
        return len(self.points)

    @classmethod
    def from_raw(cls, raw_shape: list[str]) -> ChristmasPresent:
        """
        Parse a christmas present shape from the provided raw spec.

        Raw specs are assumed to be of the form `<idx>\n<shape>`, where `idx` is the zero-based
        present index and `shape` is a series of lines visually describing the shape of the present
        using `#` to show that a point is part of the shape and `.` otherwise.
        """
        raw_idx, *shape_spec = raw_shape

        raw_idx, *_ = raw_idx.split(":")
        idx = int(raw_idx)

        points = parse_hashed_map("\n".join(shape_spec))
        bbox = BoundingBox(points)

        return cls(
            idx=idx,
            points=points,
            bbox=bbox,
        )


@dataclass(frozen=True, slots=True)
class PresentRegion:  # noqa: D101
    width: int
    length: int
    counts: list[int]

    @classmethod
    def from_raw(cls, raw_spec: str) -> PresentRegion:
        """
        Parse a present region from the provided raw specification.

        Raw specs are assumed to be of the form `<dims>:<counts>`, where `dims` specifies the region
        dimensions as `<width>x<length>`, and `counts` is a series of space-delimited integers
        defining the desired quantity of each shape of present.

        For example, the region `4x4: 0 0 0 0 2 0` has width `4`, length `4`, and only needs `2` of
        present `4`.
        """
        raw_dim, raw_counts = raw_spec.split(":")

        width, length = (int(n) for n in raw_dim.split("x"))
        counts = [int(n) for n in raw_counts.strip().split()]

        return cls(width=width, length=length, counts=counts)


def parse_christmas_situation(
    situation_report: str,
) -> tuple[list[ChristmasPresent], list[PresentRegion]]:
    """
    Parse the provided Christmas situation report into its present & region components.

    The report is assumed to contain one or more blank line delimited present specifications
    followed by a blank line, then one or more newline delimited present region specifications.
    """
    present_chunks = []
    chunk: list[str] = []
    for line in situation_report.splitlines():
        # Regions are not newline delimited, so we should exit the for loop with chunk as the list
        # of region specifications
        if not line:
            present_chunks.append(chunk)
            chunk = []
            continue

        chunk.append(line)

    presents = [ChristmasPresent.from_raw(r) for r in present_chunks]
    regions = [PresentRegion.from_raw(r) for r in chunk]

    return presents, regions


class RegionFit(Enum):  # noqa: D101
    FITS = auto()
    NOT_FIT = auto()
    UNKNOWN = auto()


def classify_region(region: PresentRegion, presents: abc.Sequence[ChristmasPresent]) -> RegionFit:
    """
    Perform an initial classification of the provided present region and its presents.

    Initial classification is performed as follows:
        * `RegionFit.NOT_FIT`: The region does not have enough cells to contain all presents without
        overlap
        * `RegionFit.FITS`: The region has sufficient space to contain all presents without
        interlocking
        * `RegionFit.UNKNOWN`: The region may have sufficient space for all presents if they are
        interlocked (Christmas present Tetris)

    NOTE: It is assumed that `presents` contains all the presents for the given `region` and in the
    order they are described by the situation report

    NOTE: For convenience, a `3x3` Christmas present bounding box is used rather than a generalized
    solution; all presents encountered so far have been constrained to this area.
    """
    # First check if the region volume can hold the total present volumes
    cells_needed = 0
    for req, present in zip(region.counts, presents, strict=True):
        cells_needed += req * present.point_count

    region_volume = region.length * region.width
    if cells_needed > region_volume:
        return RegionFit.NOT_FIT

    # Then check if the region is sufficiently large to hold all presents without overlap
    # From the puzzle sample & input, the maximum present size is 3 so we can just hardcode it
    # rather than generalize
    n_slots = (region.width // 3) * (region.length // 3)
    if n_slots >= sum(region.counts):
        return RegionFit.FITS

    return RegionFit.UNKNOWN


class ReportSummary(t.NamedTuple):  # noqa: D101
    fit: int
    no_fit: int
    unknown: int


def check_report_packing(
    regions: abc.Iterable[PresentRegion], presents: abc.Sequence[ChristmasPresent]
) -> ReportSummary:
    """
    Determine how many region specifications can contain the specified arrangement of presents.

    NOTE: Present interlocking is currently not considered by this check; a count of these candidate
    regions, if any, are returned as a separate count.
    """
    n_fit = 0
    n_unknown = 0
    n_no_fit = 0
    for r in regions:
        match classify_region(r, presents):
            case RegionFit.FITS:
                n_fit += 1
            case RegionFit.UNKNOWN:
                n_unknown += 1
            case RegionFit.NOT_FIT:
                n_no_fit += 1

    return ReportSummary(fit=n_fit, no_fit=n_no_fit, unknown=n_unknown)


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    presents, regions = parse_christmas_situation(puzzle_input)
    # Turns out we don't need to do interlocking lol
    print(f"Part One: {check_report_packing(regions, presents).fit}")
