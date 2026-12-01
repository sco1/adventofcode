from .aoc_2026_day01 import n_least_common, n_most_common, part_one, part_two

SAMPLE_INPUT = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def test_n_most_common() -> None:
    ids = (int(n) for n in SAMPLE_INPUT.splitlines())
    assert set(n_most_common(ids, 3)) == {43, 57, 76}


def test_n_least_common() -> None:
    ids = (int(n) for n in SAMPLE_INPUT.splitlines())
    assert set(n_least_common(ids, 3)) == {45, 55, 78}


def test_part_one() -> None:
    assert part_one(SAMPLE_INPUT) == 186_276


def test_part_two() -> None:
    assert part_two(SAMPLE_INPUT) == 193_050
