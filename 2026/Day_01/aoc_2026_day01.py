import math
import operator
from collections import Counter, abc
from pathlib import Path


def n_most_common(ids: abc.Iterable[int], n: int = 3) -> list[int]:
    """
    Return the `n` most common gizmo IDs from the given ID collection.

    Raw IDs are assumed to be a newline-delimited string of integers.
    """
    counts = Counter(ids)
    return [giz_id for giz_id, _ in counts.most_common(n)]


def n_least_common(ids: abc.Iterable[int], n: int = 3) -> list[int]:
    """
    Return the `n` most common gizmo IDs from the given ID collection.

    Raw IDs are assumed to be a newline-delimited string of integers.
    """
    counts = Counter(ids)
    return [giz_id for giz_id, _ in sorted(counts.items(), key=operator.itemgetter(1))[:n]]


def part_one(raw_ids: str) -> int:
    """
    Find the prodcuct of the three most common gizmo IDs.

    `raw_ids` is assumed to be a newline-delimited string of integers.
    """
    ids = (int(n) for n in raw_ids.splitlines())
    common_ids = n_most_common(ids, 3)
    return math.prod(common_ids)


def part_two(raw_ids: str) -> int:
    """
    Find the prodcuct of the three least common gizmo IDs.

    `raw_ids` is assumed to be a newline-delimited string of integers.
    """
    ids = (int(n) for n in raw_ids.splitlines())
    common_ids = n_least_common(ids, 3)
    return math.prod(common_ids)


if __name__ == "__main__":
    puzzle_input_file = Path(__file__).parent / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    print(f"Part One: {part_one(puzzle_input)}")
    print(f"Part Two: {part_two(puzzle_input)}")
