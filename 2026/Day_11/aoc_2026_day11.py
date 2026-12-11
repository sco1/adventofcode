import operator
import re
import typing as t
from collections import abc
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

# Parses the the RHS only
INSTRUCTION_RE = re.compile(
    (
        r"(?:"  # Match only one of the two instruction types
        r"acc \+ (?P<add>-?\d+)"  # acc + X
        r"|"
        r"(?P<sub>-?\d+) - acc"  # X - acc
        r")"
        r"(?: if acc (?P<op>[<>]) (?P<y>-?\d+))?"  # Optional conditional: if acc < Y or if acc > Y
    )
)


class Op(Enum):  # noqa: D101
    ADD = auto()
    SUB = auto()


@dataclass(frozen=True, slots=True)
class Instruction:  # noqa: D101
    kind: Op
    val: int
    cond: tuple[abc.Callable[..., bool], int] | None

    @classmethod
    def from_raw(cls, raw_instruction: str) -> t.Self:
        """
        Parse the provided instruction into its components.

        Instructions are assumed to come in one of the following forms:
            * `acc = acc + X` - Add X to the current accumulator value and store the result
            * `acc = X - acc` - Subtract X from the current accumulator value and store the result

        Instructions may additionaly contain one of the following conditional expressions:
            * `... if acc < Y` - Run the instruction only if the accumulator value is less than Y
            * `... if acc > Y` - Run the instruction only if the accumulator value is greater than Y
        """
        _, rhs = raw_instruction.split(" = ")
        match = INSTRUCTION_RE.fullmatch(rhs)
        if match is None:
            raise ValueError(f"Unknown instruction format: '{raw_instruction}'")

        components = match.groupdict()

        # Only have 2 operators, so can just toggle between them
        if components["sub"] is None:
            kind = Op.ADD
            val = int(components["add"])
        else:
            kind = Op.SUB
            val = int(components["sub"])

        # Optional conditional, if op has a match then val must have a match
        if components["op"] is not None:
            y = int(components["y"])
            if components["op"] == "<":
                cond = (operator.lt, y)
            else:
                cond = (operator.gt, y)
        else:
            cond = None

        return cls(kind=kind, val=val, cond=cond)


def parse_instructions(raw_instructions: str) -> list:
    """Parse the provided collection of newline-delimited instructions into their components."""
    return [Instruction.from_raw(line) for line in raw_instructions.splitlines()]


def run_instructions(instructions: abc.Iterable[Instruction], item_id: int) -> int:
    """Execute the logistics software code against the provided item ID and return its location."""
    acc = item_id
    for i in instructions:
        if i.cond is not None:
            op, y = i.cond
            if not op(acc, y):
                continue

        if i.kind == Op.ADD:
            acc += i.val
        else:
            acc = i.val - acc

    return acc


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    instructions = parse_instructions(puzzle_input)
    print(f"Part One: {run_instructions(instructions, 2026)}")
    print(f"Part Two: {...}")
