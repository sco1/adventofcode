import pytest

from helpers.geometry import BoundingBox
from helpers.parsing import parse_hashed_map
from .aoc_2025_day12 import (
    ChristmasPresent,
    PresentRegion,
    RegionFit,
    classify_region,
    parse_christmas_situation,
)

SAMPLE_PRESENT = """\
###
##.
##.
"""


def test_christmas_present_from_raw() -> None:
    RAW_SPEC = ["0:", *SAMPLE_PRESENT.splitlines()]

    TRUTH_POINTS = parse_hashed_map(SAMPLE_PRESENT)
    TRUTH_BBOX = BoundingBox(TRUTH_POINTS)
    TRUTH_OUT = ChristmasPresent(idx=0, points=TRUTH_POINTS, bbox=TRUTH_BBOX)

    assert ChristmasPresent.from_raw(RAW_SPEC) == TRUTH_OUT


def test_present_region_from_raw() -> None:
    RAW_SPEC = "12x5: 1 0 1 0 2 2"
    TRUTH_OUT = PresentRegion(width=12, length=5, counts=[1, 0, 1, 0, 2, 2])

    assert PresentRegion.from_raw(RAW_SPEC) == TRUTH_OUT


SAMPLE_INPUT = """\
0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2
"""


def test_parse_situation_report() -> None:
    presents, regions = parse_christmas_situation(SAMPLE_INPUT)

    assert len(presents) == 6
    assert len(regions) == 3


# All sample present shapes fit a 3x3 bounding box
SAMPLE_PRESENTS, _ = parse_christmas_situation(SAMPLE_INPUT)

CLASSIFY_REGION_CASES = (
    # Not enough cells, even with perfect packing
    (PresentRegion(width=3, length=3, counts=[0, 0, 0, 0, 2, 0]), RegionFit.NOT_FIT),
    (PresentRegion(width=4, length=4, counts=[0, 0, 0, 0, 3, 0]), RegionFit.NOT_FIT),
    # Enough 3x3 slots to hold every present without interlocking
    (PresentRegion(width=3, length=3, counts=[0, 0, 0, 0, 0, 1]), RegionFit.FITS),
    (PresentRegion(width=6, length=3, counts=[1, 1, 0, 0, 0, 0]), RegionFit.FITS),
    (PresentRegion(width=5, length=5, counts=[1, 0, 0, 0, 0, 0]), RegionFit.FITS),
    (PresentRegion(width=4, length=4, counts=[0, 0, 0, 0, 0, 0]), RegionFit.FITS),
    # Enough cells but too few slots, so placement depends on interlocking
    (PresentRegion(width=7, length=1, counts=[1, 0, 0, 0, 0, 0]), RegionFit.UNKNOWN),
    (PresentRegion(width=4, length=4, counts=[0, 0, 0, 0, 2, 0]), RegionFit.UNKNOWN),
    (PresentRegion(width=12, length=5, counts=[1, 0, 1, 0, 2, 2]), RegionFit.UNKNOWN),
    (PresentRegion(width=12, length=5, counts=[1, 0, 1, 0, 3, 2]), RegionFit.UNKNOWN),
)


@pytest.mark.parametrize(("region", "truth_out"), CLASSIFY_REGION_CASES)
def test_classify_region(region: PresentRegion, truth_out: RegionFit) -> None:
    assert classify_region(region, SAMPLE_PRESENTS) == truth_out
