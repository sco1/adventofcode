from pathlib import Path

PUZZLE_DIR = Path(__file__).parent


def find_string_period(barcode: str) -> int:
    """
    Find the fewest number of instructions required to reprint the provided `barcode`.

    Barcodes consist of an ordered list of any of six colors: red (`r`), orange (`o`), yellow (`y`),
    green (`g`), blue (`b`), and violet (`v`). Barcodes may contain "can't read" characters, denoted
    as `?`, which can be any color.

    Return the shortest set of instruction colors required to reproduce the barcode.

    For example, `?rv` can be reproduced using `vr` -> `vrv` and `??bg?v??` can be reproduced using
    `bvbg` -> `bvbgbvbg`; note that trailing characters are trimmed off.
    """
    for p in range(1, len(barcode)):  # Iterate over increasing period widths
        for shift in range(p):
            # Find the unique colors in this periodic slice
            #
            # Flow goes as follows:
            #   * 0 unique colors -> the slice is all wildcards, can be any instruction
            #   * 1 unique color -> instruction here must be this color
            #   * 2+ unique colors -> no instruction can generate, so period is invalid
            charset = set(barcode[shift::p]) - {"?"}
            if len(charset) > 1:
                break
        else:
            # This period went through without failing, so it should be the shortest valid period
            return p

    # Fallthrough, the barcode is not periodic
    return len(barcode)


if __name__ == "__main__":
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip().splitlines()

    print(f"Part One: {sum(find_string_period(b) for b in puzzle_input)}")
    print(f"Part Two: {find_string_period("".join(puzzle_input))}")
