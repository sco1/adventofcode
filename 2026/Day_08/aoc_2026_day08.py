import itertools
import math
import typing as t
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class PasswordSpec:  # noqa: D101
    seed: str
    start: int  # 1-indexed
    length: int

    @classmethod
    def from_raw(cls, raw_spec: str, enhanced_security: bool = False) -> t.Self:
        """
        Parse a password specification from the provided string.

        The raw specification is assumed to be of the form:

        ```
        Seed: <seed>
        Password start: <start>
        Password length: <length>
        ```

        Where seed is a `str` and <start>, <length> are both `int`.
        """
        seed, raw_start, raw_length, *_ = (
            line.split(":")[1].strip() for line in raw_spec.splitlines()
        )

        start = int(raw_start)
        if enhanced_security:
            start += 100_000_000_000_000

        return cls(seed=seed, start=start, length=int(raw_length))


def build_password(spec: PasswordSpec) -> str:
    """
    Build a password based on the provided password specifications.

    To build the password, the specification's seed is expanded in steps until it is long enough
    to contain the password's string at the specified start location. For each step `N` the `N`
    letters that start from the `Nth` letter in the seed string are copied in the reverse order to
    the end of the seed string.

    For example, with a starting seed of `abcde`, the steps run as follows:

    ```
    Step 1:
    abcde
    ^    v
    abcdea

    Step 2:
    abcdea
     ^^   vv
    abcdeacb

    ...
    ```
    """
    # I just know this is going to be too simple to survive Part 2
    min_length = spec.start + spec.length
    seed = spec.seed
    for n in itertools.count():
        chunk = seed[n : (2 * n + 1)]
        seed += chunk[::-1]

        if len(seed) > min_length:
            break

    return seed[(spec.start - 1) : (spec.start - 1 + spec.length)]


def _char_at(seed: str, idx: int) -> str:
    """Return the character located at `idx` (0-based) of the fully expanded seed string."""
    # Based on the expansion algorithm, we are able to determine which step wrote a specific
    # position without needing to generate the entire expanded string; an expanded character is
    # essentially a pointer back to a previous character, which we can trace all the way back to the
    # initial seed
    seed_len = len(seed)
    while idx >= seed_len:
        offset = idx - seed_len  # nth character added after the initial seed

        # The expansion algorithm is written in such a way that the total number of characters added
        # through a given step is triangular, expressed as T(n) = n(n+1)/2, e.g. (1, 3, 6, 10, ...)
        # Solving T(n) <= offset for n tells us which step the character came from
        step = (math.isqrt(8 * offset + 1) - 1) // 2 + 1

        # With the step known, we can map the character back to its source location
        block_idx = offset - (step - 1) * step // 2
        idx = (2 * step - 2) - block_idx  # Map the reversed position back

    return seed[idx]


def build_password_differently(spec: PasswordSpec) -> str:
    """
    Build a password based on the provided password specifications.

    The overall algorithm is the same as described in `build_password`, but implemented without
    keeping track of the entire running seed string because it's 2026 and only a trillionaire could
    afford that much memory.
    """
    # Turns out I was 100% correct :)
    start_idx = spec.start - 1
    return "".join(_char_at(spec.seed, idx) for idx in range(start_idx, (start_idx + spec.length)))


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    spec = PasswordSpec.from_raw(puzzle_input)
    print(f"Part One: {build_password(spec)}")

    enhanced_spec = PasswordSpec.from_raw(puzzle_input, enhanced_security=True)
    print(f"Part Two: {build_password_differently(enhanced_spec)}")
