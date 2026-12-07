import re
import typing as t
from dataclasses import dataclass
from pathlib import Path

import networkx as nx
import sympy as sp

from helpers.geometry import Coord2D, midpoint

LOCATION_RE = re.compile(r"([A-Z]+) is at (-?\d+),(-?\d+)")
OFFSET_RE = re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)")
BETWEEN_RE = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")


@dataclass(frozen=True, slots=True)
class Location:
    """Spec from: `<loc> is at <x>,<y>`."""

    coord: Coord2D

    @property
    def deps(self) -> tuple[()]:  # noqa: D102
        return ()


@dataclass(frozen=True, slots=True)
class Offset:
    """Spec from: `<loc> is <dx>,<dy> from <ref>`."""

    ref: str
    dx: int
    dy: int

    @property
    def deps(self) -> tuple[str]:  # noqa: D102
        return (self.ref,)


@dataclass(frozen=True, slots=True)
class Between:
    """Spec from: `<loc> is between <a> and <b>`."""

    a: str
    b: str

    @property
    def deps(self) -> tuple[str, str]:  # noqa: D102
        return (self.a, self.b)


SPEC_T: t.TypeAlias = Location | Offset | Between


def _parse_spec(raw_spec: str) -> tuple[str, SPEC_T]:
    spec: SPEC_T
    if match := LOCATION_RE.fullmatch(raw_spec):
        loc, x, y = match.groups()
        spec = Location(Coord2D(x=int(x), y=int(y)))
    elif match := OFFSET_RE.fullmatch(raw_spec):
        loc, dx, dy, ref = match.groups()
        spec = Offset(ref=ref, dx=int(dx), dy=int(dy))
    elif match := BETWEEN_RE.fullmatch(raw_spec):
        loc, a, b = match.groups()
        spec = Between(a=a, b=b)
    else:
        raise ValueError(f"Unknown specification: '{raw_spec}'")

    return loc, spec


def parse_location_instructions(raw_instructions: str) -> dict[str, SPEC_T]:
    """
    Parse the provided newline-delimited location instructions into resolved specifications.

    Raw instructions are assumed to be one of the following:
        * `<loc> is at <x>,<y>` -> `Location`
        * `<loc> is <dx>,<dy> from <ref>` -> `Offset`
        * `<loc> is between <a> and <b>` -> `Between`

    Where `loc`, `ref`, `a`, and `b` are named by a sequence of capital letters, `(x,y)` is an
    integer 2D cartesian coordinate pair, and `dx` and `dy` are integers.
    """
    return dict(_parse_spec(line) for line in raw_instructions.splitlines())


def parse_instruction_list(raw_instructions: str) -> list[tuple[str, SPEC_T]]:  # noqa: D103
    return [_parse_spec(line) for line in raw_instructions.splitlines()]


def _build_graph(specs: dict[str, SPEC_T]) -> nx.DiGraph:
    """Build the dependency graph that represents the provided location instructions."""
    g = nx.DiGraph()
    for node, spec in specs.items():
        g.add_node(node)  # Explicitly add so nodes are present if they don't have incoming edges
        g.add_edges_from((dep, node) for dep in spec.deps)

    return g


def find_target(raw_instructions: str, target: str = "SHOVEL") -> Coord2D:
    """Locate the target location based on the specifications provided by `raw_instructions`."""
    specs = parse_location_instructions(raw_instructions)
    if target not in specs:
        raise ValueError(f"Target '{target}' does not appear to be in the location instructions")

    # Topological sort to resolve the specs necessary to locate target
    g = _build_graph(specs)
    necessary = nx.ancestors(g, target) | {target}  # Include target so it's resolved in the loop
    resolution_order = nx.topological_sort(g.subgraph(necessary))

    resolved: dict[str, Coord2D] = {}
    for node in resolution_order:
        spec = specs[node]
        match spec:
            case Location(coord):
                resolved[node] = coord
            case Offset(ref, dx, dy):
                resolved[node] = resolved[ref].shift(dx, dy)
            case Between(a, b):
                resolved[node] = midpoint(resolved[a], resolved[b])

    return resolved[target]


def _axis_equations(
    specs: list[tuple[str, SPEC_T]], axis: int
) -> tuple[list[sp.Expr], dict[str, sp.Symbol]]:
    """
    Build the linear equations relating every named location along a single coordinate axis.

    Each instruction is converted into one expression that equals zero when the instruction holds:
        * `L is at x,y` -> `L - x`
        * `L is dx,dy from R` -> `L - R - dx`
        * `L is between A and B` -> `2L - A - B`

    `axis` selects the coordinate component (`0` for x, `1` for y); the two axes are independent so
    each is solved as its own system.

    Returns the list of expressions, one per instruction in input order, along with a mapping of
    location name to its `sympy.Symbol` for this axis. The mapping is ordered by sorted name.
    """
    # Every name gets a symbol, including names that are only ever referenced by another instruction
    locs: set[str] = set()
    deps: set[str] = set()
    for loc, s in specs:
        locs.add(loc)
        deps.update(s.deps)
    joined = locs | deps

    # Construct symbols directly rather than relying on Sympy to parse from strings to avoid names
    # being interpreted as sympy constants
    # Sort so the symbol order is deterministic
    sym = {name: sp.Symbol(f"{name}_{axis}") for name in sorted(joined)}

    exprs = []
    for loc, s in specs:
        match s:
            case Location(coord):
                # L = x  ->  L - x = 0
                exprs.append(sym[loc] - coord[axis])
            case Offset(ref, dx, dy):
                # L = R + d  ->  L - R - d = 0
                exprs.append(sym[loc] - sym[ref] - (dx, dy)[axis])
            case Between(a, b):
                # L = (A + B) / 2  ->  2L - A - B = 0
                exprs.append(2 * sym[loc] - sym[a] - sym[b])
            case _:
                raise TypeError(f"Unknown spec: {s}")

    return exprs, sym


def _solve_axis(specs: list[tuple[str, SPEC_T]], axis: int, target: str) -> int:
    """
    Solve for the `target` location's coordinate component along the specified `axis`.

    The full system of instructions is solved at once so locations can be determined from any
    combination of instructions. Note that the system as a whole may be underdetermined; only the
    target is checked for full resolution

    A `ValueError` is raised if:
        * `target` does not appear in any instruction
        * The instructions contradict each other
        * The instructions do not uniquely determine the target
        * The target's coordinate is not an integer
    """
    exprs, sym = _axis_equations(specs, axis)
    if target not in sym:
        raise ValueError(f"Target '{target}' does not appear to be in the location instructions")

    # linsolve returns a set containing a single solution tuple, ordered to match the provided
    # symbols, or an empty set if no assignment satisfies every equation
    result = sp.linsolve(exprs, list(sym.values()))
    if result.is_empty:
        raise ValueError("Could not resolve the provided instruction set")

    # sympy sets aren't indexable, so pull the solution tuple from the set's args
    # The solution is zipped against the symbol mapping's keys (the location names), which share the
    # same sorted order as the symbols provided to linsolve
    solution = result.args[0]
    solved_val = dict(zip(sym, solution))[target]

    # For an underdetermined system, sympy expresses unresolved values in terms of the remaining
    # unknown symbols; any free symbols mean the target is not uniquely determined
    if solved_val.free_symbols:
        raise ValueError(f"Target '{target}' still dependent on {solved_val.free_symbols}")

    # Solved values are exact rationals; intermediate locations may land on half-coordinates but the
    # target itself must be an integer
    if not solved_val.is_Integer:
        raise ValueError(f"Target '{target}' resolved to a fractional coordinate: {solved_val}")

    return int(solved_val)


def resolve_target(raw_instructions: str, target: str = "X") -> Coord2D:
    """
    Locate the target using every instruction provided by `raw_instructions`.

    Unlike `find_target`, all instructions are retained, including duplicate definitions, and each
    is treated as a linear equation rather than a one-way assignment. The x and y components are
    independent, so each is solved as a separate system.
    """
    # I tried doing it the hard way for like 4 hours and it didn't work so I'll go with the easy way
    specs = parse_instruction_list(raw_instructions)
    return Coord2D(x=_solve_axis(specs, 0, target), y=_solve_axis(specs, 1, target))


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    print(f"Part One: {find_target(puzzle_input)}")
    print(f"Part Two: {resolve_target(puzzle_input, "X")}")
