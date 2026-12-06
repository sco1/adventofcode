import itertools
import typing as t
from fractions import Fraction
from pathlib import Path

import sympy as sp


class MachineSpec(t.NamedTuple):
    """Factory Machine initialization specifications."""

    light_diagram: list[bool]
    wiring_schematic: list[list[int]]
    joltage_requirement: list[int]

    n_lights: int
    n_buttons: int
    n_joltage_banks: int

    @classmethod
    def from_raw(cls, raw_spec: str) -> t.Self:
        """
        Parse the machine's initialization parameters from its manual.

        Machine specifications are assumed to be provided in the following form:

        ```
        [<indicator light diagram>] (<button wiring schematic(s)>) {<joltage requirements>}
        ```

        * The indicator light diagram is provided as a single sequence of characters enclosed by
        square brackets (`[]`), where `.` indicates off and `#` indicates on, e.g. `[.##.]`
        * Button wiring schematics are provided as one or more groups of comma-delimited integers
        enclosed by parentheses (`()`), where each integer represents an indicator light index, e.g.
        `(3) (1,3) (2)`
        * Joltage requirements are provided as a single sequence of comma-delimited integers
        enclosed by curly braces (`{}`), where each integer represents a joltage back requirement,
        e.g. `{3,5,4,7}`
        """
        raw_lights, *raw_schematics, raw_joltage = raw_spec.split()

        lights = [True if c == "#" else False for c in raw_lights.strip("[]")]
        joltage = [int(c) for c in raw_joltage.strip("{}").split(",")]

        schematics = []
        for s in raw_schematics:
            schematics.append([int(c) for c in s.strip("()").split(",")])

        return cls(
            light_diagram=lights,
            wiring_schematic=schematics,
            joltage_requirement=joltage,
            n_lights=len(lights),
            n_buttons=len(schematics),
            n_joltage_banks=len(joltage),
        )


def best_button_press(machine: MachineSpec) -> int:
    """Determine the fewest number of button presses necessary to achieve correct initialization."""
    # Since each button press is a toggle, the minimal solution will only require at most one press
    # of any button, which allows us to greatly constrain a brute force approach
    # I'm sure there's probably a smarter solution, but this works well enough for the puzzle
    for n_press in range(1, machine.n_buttons + 1):
        for press_sequence in itertools.combinations(machine.wiring_schematic, n_press):
            # For each button pressed, add up the number of times each light is toggled; mod 2 then
            # maps this back to a boolean end state
            end_state = [
                bool(sum(i in p for p in press_sequence) % 2) for i in range(machine.n_lights)
            ]

            # Since we're iterating from smallest to largest number of button presses, we can
            # return as soon as the first solution is found
            if end_state == machine.light_diagram:
                return n_press

    raise ValueError("Could not identify a toggle sequence that matches the desired state.")


class PivotFormula(t.NamedTuple):
    """
    A pivot variable expressed in terms of the machine's free variables.

    The represented relationship is `x_pivot = rhs - Σ coeffs[k] · free_vals[k]`, where `coeffs` is
    ordered to match the machine's free-variable columns.
    """

    pivot_col: int
    rhs: Fraction
    coeffs: tuple[Fraction, ...]

    def eval(self, free_vals: t.Sequence[int]) -> Fraction:
        """Calculate the pivot variable's value for the provided free variable values."""
        # Seed Fraction[0] to force sum to be a Fraction
        return self.rhs - sum((c * v for c, v in zip(self.coeffs, free_vals)), Fraction(0))


def _to_fraction(n: sp.Rational) -> Fraction:
    """Convert an exact sympy rational into a `Fraction`."""
    return Fraction(int(n.p), int(n.q))


def optimize_joltage_press(machine: MachineSpec) -> Fraction | None:
    """Determine the fewest number of button presses necessary to achieve the correct joltage."""
    # Construct a matrix based on how the buttons interact with the joltage bank, where rows are
    # each joltage bank and columns are the buttons; a cell is 1 if the button adds a jolt to the
    # bank, 0 otherwise
    #
    # For example, a machine spec of [.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7} gives:
    #
    #         (3) (1,3) (2) (2,3) (0,2) (0,1)
    # bank 0 [ 0    0    0    0     1     1 ]
    # bank 1 [ 0    1    0    0     0     1 ]
    # bank 2 [ 0    0    1    1     1     0 ]
    # bank 3 [ 1    1    0    1     0     0 ]
    #
    # See: https://docs.sympy.org/latest/modules/matrices/matrices.html#creating-matrices for info
    # on the lambda constructor
    m = sp.Matrix(
        machine.n_joltage_banks,
        machine.n_buttons,
        lambda i, j: int(i in machine.wiring_schematic[j]),
    )

    # Append a column for the joltage requirements
    aug = m.row_join(sp.Matrix(machine.joltage_requirement))

    # Reduce the matrix to set up the equations for our search
    # Pivots are the column indices of the leading 1, one per nonzero row
    reduced, pivots = aug.rref()

    # Free columns, i.e. every button column that isn't in pivots
    free = [j for j in range(machine.n_buttons) if j not in pivots]

    # Each nonzero row of the reduced matrix solves for exactly one pivot button in terms of the
    # free buttons
    #
    # From the above example, where our free buttons are 3 (2,3) and 5 (0,1):
    #
    #   b0 b1 b2 b3 b4 b5 | rhs
    # [  1  0  0  1  0 -1 |  2 ]  ->  x0 = 2 - x3 + x5
    # [  0  1  0  0  0  1 |  5 ]  ->  x1 = 5 - x5
    # [  0  0  1  1  0 -1 |  1 ]  ->  x2 = 1 - x3 + x5
    # [  0  0  0  0  1  1 |  3 ]  ->  x4 = 3 - x5
    formulas = []
    for r, p in enumerate(pivots):
        formulas.append(
            PivotFormula(
                pivot_col=p,
                rhs=_to_fraction(reduced[r, -1]),
                coeffs=tuple(_to_fraction(reduced[r, f]) for f in free),
            )
        )

    # Calculate the inclusive upper bound on the number of presses for each free button
    # Joltage banks only ever increase, so a button can't be pressed more times than the lowest bank
    # value that it's wired to
    bounds = [
        min(machine.joltage_requirement[i] for i in machine.wiring_schematic[j]) for j in free
    ]

    # Identify the fewest total button presses across all valid free variable combinations; a
    # combination is valid if every pivot variable evaluates to a non-negative integer.
    best: Fraction | None = None
    for free_vals in itertools.product(*(range(ub + 1) for ub in bounds)):
        total = Fraction(sum(free_vals))
        for formula in formulas:
            x = formula.eval(free_vals)
            if x.denominator != 1 or x < 0:
                break
            total += x
        else:
            if best is None or total < best:
                best = total

    return best


if __name__ == "__main__":
    puzzle_input_file = Path(__file__).parent / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    specs = [MachineSpec.from_raw(m) for m in puzzle_input.splitlines()]

    print(f"Part One: {sum(best_button_press(s) for s in specs)}")
    print(f"Part Two: {sum(optimize_joltage_press(s) for s in specs)}")  # type: ignore[misc]
