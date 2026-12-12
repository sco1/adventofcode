import operator
import re
import typing as t
from collections import abc, defaultdict
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

import more_itertools as miter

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


SPAN_T: t.TypeAlias = tuple[int, int, int]


def _split_conditional(
    instruction: Instruction, left: int, right: int
) -> tuple[tuple[int, int], tuple[int, int]]:
    if instruction.cond is None:
        return (left, right), (1, 0)

    op, y = instruction.cond
    if op is operator.lt:
        # acc < y executes for values up to y-1
        return (left, min(right, y - 1)), (max(left, y), right)
    elif op is operator.gt:
        # acc > y executes for values y+1 and up
        return (max(left, y + 1), right), (left, min(right, y))

    raise ValueError(f"Unsupported conditional type: {op}")


def _apply_instruction(instruction: Instruction, left: int, right: int) -> tuple[int, int]:
    if instruction.kind == Op.ADD:
        # Preserves ordering
        return (left + instruction.val), (right + instruction.val)
    elif instruction.kind == Op.SUB:
        # Reverses ordering
        return (instruction.val - right), (instruction.val - left)


def _step(spans: abc.Iterable[SPAN_T], instruction: Instruction) -> list[SPAN_T]:
    """Update the coverage spans based on the provided instruction."""
    changes: defaultdict[int, int] = defaultdict(int)

    def _insert(left: int, right: int, count: int) -> None:
        # To make the flow more general, helpers signal a no-op by returning a range where
        # left > right
        if left <= right:
            changes[left] += count
            changes[right + 1] -= count

    for left, right, count in spans:
        executes, skipped = _split_conditional(instruction, left, right)
        _insert(*skipped, count)  # Keep values skipped by a conditional as-is
        if changes[0] <= changes[1]:
            _insert(*_apply_instruction(instruction, *executes), count)

    # Update the spans based on the changes made by the instruction
    new_spans: list[SPAN_T] = []
    span_starts = sorted(changes)
    counter = 0
    for start, next_start in miter.sliding_window(span_starts, 2):
        counter += changes[start]
        if counter == 0:
            continue  # No input reaches a value in this window

        end = next_start - 1
        # Merge with the previous span if the counts are the same
        if new_spans and (new_spans[-1][2] == counter) and (new_spans[-1][1] + 1 == start):
            new_spans[-1] = (new_spans[-1][0], end, counter)
        else:
            new_spans.append((start, end, counter))

    return new_spans


def count_inputs(instructions: abc.Iterable[Instruction], item_id: int) -> int:
    """Count the number of starting values for which the logistics software locates `item_id`."""
    # I'm not sure there's enough RAM in the universe to try every possible combination, so a
    # different approach is needed. Instead, track the number of inputs that correspond to a
    # specific output by giving them all a starting value of 1 before instructions are run; because
    # neighboring target IDs will typically share a count, the actual counts can be composed as a
    # collection of ID ranges which will be updated as instructions are applied.
    spans: list[SPAN_T] = [(-(10**15), 10**15, 1)]  # Initial seed range
    for i in instructions:
        spans = _step(spans, i)

    for left, right, count in spans:
        if left <= item_id <= right:
            return count

    raise ValueError(f"Could not locate instructions that yield item ID: {item_id}")


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    instructions = parse_instructions(puzzle_input)
    print(f"Part One: {run_instructions(instructions, 2026)}")
    print(f"Part Two: {count_inputs(instructions, 2026)}")
