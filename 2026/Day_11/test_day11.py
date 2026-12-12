import operator

import pytest

from .aoc_2026_day11 import Instruction, Op, count_inputs, parse_instructions, run_instructions

PARSER_CASES = (
    ("acc = acc + -3", Instruction(kind=Op.ADD, val=-3, cond=None)),
    ("acc = 93 - acc", Instruction(kind=Op.SUB, val=93, cond=None)),
    ("acc = acc + 10 if acc < 100", Instruction(kind=Op.ADD, val=10, cond=(operator.lt, 100))),
    ("acc = acc + 10 if acc > 100", Instruction(kind=Op.ADD, val=10, cond=(operator.gt, 100))),
)


@pytest.mark.parametrize(("instruction", "truth_out"), PARSER_CASES)
def test_instruction_parse(instruction: str, truth_out: Instruction) -> None:
    assert Instruction.from_raw(instruction) == truth_out


SAMPLE_INPUT = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


def test_logistics_software() -> None:
    instructions = parse_instructions(SAMPLE_INPUT)
    assert run_instructions(instructions, 2026) == 3545


def test_count_inputs() -> None:
    instructions = parse_instructions(SAMPLE_INPUT)
    assert count_inputs(instructions, 2026) == 40
