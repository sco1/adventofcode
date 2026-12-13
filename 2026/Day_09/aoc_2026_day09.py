import typing as t
from collections import abc, deque
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from helpers.geometry import BoundingBox, Coord2D, MoveDir, iter_neighbors
from helpers.parsing import parse_map_objects


class NodeKind(StrEnum):  # noqa: D101
    OBSTRUCTION = "#"
    VTRACE = "|"
    HTRACE = "-"
    FTRACE = "F"
    STRACE = "7"
    LTRACE = "L"
    JTRACE = "J"


TRACES = frozenset(set(NodeKind) - {NodeKind.OBSTRUCTION})

# Map the valid connections & cost of each trace type in one spot for lookup
NODE_MAPPING = {
    NodeKind.OBSTRUCTION: ((), 0),  # No-op filler so it doesn't need special handling
    NodeKind.VTRACE: ((MoveDir.NORTH, MoveDir.SOUTH), 2),
    NodeKind.HTRACE: ((MoveDir.WEST, MoveDir.EAST), 3),
    NodeKind.FTRACE: ((MoveDir.EAST, MoveDir.SOUTH), 5),
    NodeKind.STRACE: ((MoveDir.WEST, MoveDir.SOUTH), 7),
    NodeKind.LTRACE: ((MoveDir.EAST, MoveDir.NORTH), 11),
    NodeKind.JTRACE: ((MoveDir.WEST, MoveDir.NORTH), 13),
}


@dataclass(frozen=True, slots=True)
class Node:  # noqa: D101
    kind: NodeKind
    connections: tuple[MoveDir, ...]
    base_cost: int

    def print_cost(self, coord: Coord2D) -> int:
        """
        Calculate the print cost for the current node based on its board position.

        Each node starts with a base print cost, which is multiplied by a positional cost factor of
        `(1 + y + 1000*x)`.
        """
        cost_factor = 1 + coord.y + 1000 * coord.x
        return self.base_cost * cost_factor


def parse_mainboard(raw_design: str) -> dict[Coord2D, Node]:
    """
    Parse the provided mainboard schematic into its known trace components.

    The mainboard schematic is assumed to be a newline-delimited grid of characters:
        * `#` is an obstruction; no traces can pass through this tile
        * `.` is a damaged trace (Not parsed by this method)
        * `|` is a vertical trace; it connects to the tiles above and below it
        * `-` is a horizontal trace; it connects to its left and right
        * `F` connects to the tile below it and the tile to the right
        * `7` connects to the tile below it and the tile to the left
        * `L` connects to the tile above it and the tile to the right
        * `J` connects to the tile above it and the tile to the left
    """
    board_map: dict[Coord2D, Node] = {}
    for coord, c in parse_map_objects(raw_design):
        try:
            kind = NodeKind(c)
        except ValueError as e:
            raise ValueError(f"Unknown symbol: {c}") from e

        connections, cost = NODE_MAPPING[kind]
        board_map[Coord2D(*coord)] = Node(kind=kind, connections=connections, base_cost=cost)

    return board_map


@dataclass(slots=True)
class Mainboard:  # noqa: D101
    nodes: dict[Coord2D, Node]
    bbox: BoundingBox

    def print_cost(self) -> int:
        """Calculate the total printing cost of the mainboard."""
        return sum(n.print_cost(c) for c, n in self.nodes.items())

    @classmethod
    def from_raw(cls, raw_design: str) -> t.Self:
        """
        Parse the provided mainboard schematic into its known trace components.

        The mainboard schematic is assumed to be a newline-delimited grid of characters:
            * `#` is an obstruction; no traces can pass through this tile
            * `.` is a damaged trace (Not parsed by this method)
            * `|` is a vertical trace; it connects to the tiles above and below it
            * `-` is a horizontal trace; it connects to its left and right
            * `F` connects to the tile below it and the tile to the right
            * `7` connects to the tile below it and the tile to the left
            * `L` connects to the tile above it and the tile to the right
            * `J` connects to the tile above it and the tile to the left

        A bounding box is also created that bounds the entire schematic, allowing for downstream
        identification of damaged trace locations.
        """
        nodes = parse_mainboard(raw_design)
        bbox = BoundingBox.enclose_map(raw_design)

        return cls(nodes=nodes, bbox=bbox)


def _valid_connections(
    coord: Coord2D, d: MoveDir, candidates: dict[Coord2D, set[NodeKind]]
) -> set[NodeKind]:
    """Identify the allowable trace types between the provided `coord` and it's neighbor at `d`."""
    neighbor = d.shift(coord)
    back = d.flip()  # For the neighbor to run the corresponding check

    if neighbor in candidates:
        # Neighbor is in the grid, see if it can accept our connection
        # Also see if the neighbor has the ability to ignore our connection
        neighbor_kinds = candidates[neighbor]
        can_connect = any(back in NODE_MAPPING[k][0] for k in neighbor_kinds)
        can_stay_unconnected = any(back not in NODE_MAPPING[k][0] for k in neighbor_kinds)
    else:
        # Off board or obstruction
        can_connect = False
        can_stay_unconnected = True

    # Attempt to filter down `coord`'s existing node list based on the neighbor information
    valid_traces = set()
    for k in candidates[coord]:
        points_at_neighbor = d in NODE_MAPPING[k][0]
        if points_at_neighbor and can_connect:
            valid_traces.add(k)
        elif not points_at_neighbor and can_stay_unconnected:
            valid_traces.add(k)

    return valid_traces


def fix_board(mainboard: Mainboard) -> Mainboard:
    """Resolve the trace type for as many damaged traces as possible."""
    # Gather the coordinates along with their possible trace types
    # Damaged traces are not tracked as nodes so they need to be collected via the bounding box
    # Obstruction traces can be safely ignored since they are not connectable
    candidates: dict[Coord2D, set[NodeKind]] = {}
    for c in mainboard.bbox.iter_points():
        coord = Coord2D(*c)
        if coord in mainboard.nodes:
            existing = mainboard.nodes[coord]
            if existing.kind == NodeKind.OBSTRUCTION:
                continue

            candidates[coord] = {existing.kind}
        else:
            # Damaged trace, start as all possible non-obstruction trace types
            candidates[coord] = set(TRACES)

    # Iterate through all of the nodes and attempt to refine down the possible candidate traces
    # based on the neighboring node information
    # Once a node cannot be refined further it is dropped from the queue
    queue = deque(candidates)
    while queue:
        coord = queue.popleft()
        refined = set(candidates[coord])  # Copy so we can modify & push back
        for d in (MoveDir.NORTH, MoveDir.EAST, MoveDir.SOUTH, MoveDir.WEST):
            refined &= _valid_connections(coord=coord, d=d, candidates=candidates)

        if not refined:
            raise ValueError(f"Something went wrong with the trace resolution at {coord}")

        if len(refined) < len(candidates[coord]):
            candidates[coord] = refined
            queue.extend(Coord2D(*c) for c in iter_neighbors(coord) if c in candidates)

    # Once here we can't narrow down the candidate traces any further with the information present
    # Build a new board based on the nodes that only have one candidate trace type
    # The original obstructions are also added back in
    new_nodes = {c: n for c, n in mainboard.nodes.items() if n.kind == NodeKind.OBSTRUCTION}
    for coord, k in candidates.items():
        if len(k) == 1:
            kind = k.pop()
            new_nodes[coord] = Node(kind, *NODE_MAPPING[kind])

    return Mainboard(nodes=new_nodes, bbox=mainboard.bbox)


type Edge = tuple[Coord2D, MoveDir]  # Undirected edge between two neighboring traces


class ContradictionError(Exception): ...  # noqa: D101


def _normalize_key(coord: Coord2D, d: MoveDir) -> Edge:
    """
    Normalize the provided Edge components into their corresponding storage key.

    To simplify downstream logic, the undirected edges are always stored as East or South: a North
    connection from A to B is the same as a South connection from B to A
    """
    if (d == MoveDir.EAST) or (d == MoveDir.SOUTH):
        return coord, d
    else:
        flipped = d.flip()
        return d.shift(coord), flipped


def _edge2nodes(edge: Edge) -> tuple[Coord2D, Coord2D]:
    coord, d = edge
    return coord, d.shift(coord)


CARDINAL = (MoveDir.NORTH, MoveDir.EAST, MoveDir.SOUTH, MoveDir.WEST)
KIND_FROM_CONNECTIONS = {
    frozenset(connections): kind
    for kind, (connections, _) in NODE_MAPPING.items()
    if kind != NodeKind.OBSTRUCTION
}


# Don't really gain much from constructing a Graph via networkx, so just implement state ourselves
@dataclass(slots=True)
class BoardLoop:  # noqa: D101
    # Shared components that don't change after initialization
    adjacency: dict[Coord2D, tuple[Edge, ...]]  # Map every trace to its possible connections
    n_traces: int

    # Mutable components
    edges: dict[Edge, bool | None]  # Connection state: on/off/unknown
    path_ends: dict[Coord2D, Coord2D]
    n_connected: int = 0

    @classmethod
    def from_mainboard(cls, mainboard: Mainboard) -> t.Self:
        """
        Initialize the starting state from the provided mainboard.

        Only connections between two traces are stored. For traces that aren't damaged, their
        connections start ON and the rest start OFF, otherwise connections are unknown.
        """
        nodes = mainboard.nodes

        # Damaged traces are all nodes in the board's bbox that aren't in `nodes`
        trace_list: list[Coord2D] = []
        for p in mainboard.bbox.iter_points():
            coord = Coord2D(*p)
            if (coord not in nodes) or (nodes[coord].kind != NodeKind.OBSTRUCTION):
                trace_list.append(coord)
        traces = set(trace_list)

        # Build the possible connections, all starting unknown
        adjacency: dict[Coord2D, tuple[Edge, ...]] = {}
        edges: dict[Edge, bool | None] = {}
        for coord in trace_list:
            connections = []
            for d in CARDINAL:
                if d.shift(coord) in traces:
                    key = _normalize_key(coord, d)
                    connections.append(key)
                    edges[key] = None

            adjacency[coord] = tuple(connections)

        # Build the existing traces through `_set_edge`, so conflicts and path tracking are handled
        state = cls(adjacency=adjacency, n_traces=len(trace_list), edges=edges, path_ends={})
        for coord, node in nodes.items():
            if node.kind == NodeKind.OBSTRUCTION:
                continue

            for d in CARDINAL:
                is_on = d in node.connections
                if d.shift(coord) not in traces:
                    if is_on:
                        raise ValueError(
                            f"Trace {coord} ({node.kind}) connects {d.name} to a non-trace"
                        )

                    continue  # Nothing existing for this direction

                _ = state._set_edge(_normalize_key(coord, d), is_on)

        return state

    def _copy(self) -> t.Self:
        """Build a new instance using copies of the mutable components of the current state."""
        return type(self)(
            # Shared components that don't change after initialization
            adjacency=self.adjacency,
            n_traces=self.n_traces,
            # Mutable components
            edges=dict(self.edges),
            path_ends=dict(self.path_ends),
            n_connected=self.n_connected,
        )

    def _end_of(self, coord: Coord2D) -> Coord2D:
        """
        Return the path's corresponding endpoint, or itself if there is no available path.

        NOTE: It is assumed that the query coordinate is a path endpoint.
        """
        return self.path_ends.get(coord, coord)

    def _n_on(self, coord: Coord2D) -> int:
        """Count the ON connections at `coord`."""
        return sum((self.edges[e] is True) for e in self.adjacency[coord])

    def _edge_between(self, a: Coord2D, b: Coord2D) -> Edge | None:
        """Return the connection between neighboring traces `a` and `b`, if one exists."""
        for e in self.adjacency[a]:
            if b in _edge2nodes(e):
                return e

        return None

    def _join_paths(self, edge: Edge) -> list[Coord2D]:
        """
        Update the path ends for a connection that was just set ON.

        Closing a loop is only allowed if this is the final connection. After joining two paths, if
        the new ends are next to each other, the connection between them is OFF unless it would be
        the final connection.

        Returns the traces affected by any connection forced OFF.
        """
        a, b = _edge2nodes(edge)
        # Validate connectivity before proceeding; each trace can only have a maximum of 2
        # connections
        for c in (a, b):
            if self._n_on(c) > 2:
                raise ContradictionError(f"Trace {c} has more than 2 connections")

        end_a, end_b = self._end_of(a), self._end_of(b)
        if end_a == b:
            # a & b are the two ends of the same path, so this connection closes a loop
            # Since we are searching for one loop for the entire board, raise if we would create a
            # closed loop before the entire board is repaired
            if self.n_connected != self.n_traces:
                raise ContradictionError(f"{edge} closes a loop before every trace is connected")

            self.path_ends.pop(a, None)
            self.path_ends.pop(b, None)
            return []

        # Pop before adding to ensure that lone trace(s) are correctly re-added to the path tracking
        self.path_ends.pop(a, None)
        self.path_ends.pop(b, None)
        self.path_ends[end_a] = end_b
        self.path_ends[end_b] = end_a

        between = self._edge_between(end_a, end_b)
        if (between is None) or (self.edges[between] is not None):
            return []
        if (self.n_connected + 1) == self.n_traces:
            # Full board loop is completed
            return []

        return self._set_edge(between, False)

    def _set_edge(self, edge: Edge, state: bool) -> list[Coord2D]:
        """
        Set `edge` to ON or OFF and return the traces that need to be re-queued for checks.

        Setting an edge to its existing state is a no-op and returns no traces. Attempting to set an
        edge to its opposite existing state is a contradiction & raises.

        NOTE: Always use this method to update the state of an edge, as it also updates the
        corresponding path tracking if a new edge is connected.
        """
        curr = self.edges[edge]
        if curr is state:
            return []
        if curr is not None:
            raise ContradictionError(f"Edge {edge} is already {curr}, cannot set to {state}")

        self.edges[edge] = state
        affected = list(_edge2nodes(edge))
        if state:
            self.n_connected += 1
            affected.extend(self._join_paths(edge))

        return affected

    def _check_trace(self, coord: Coord2D) -> list[Coord2D]:
        """
        Apply the validation rules to a single trace & return the trace(s) affected by any changes.

        * `on > 2` or `on + unknown < 2` -> Contradiction
        * `on == 2` -> Set unknown connections OFF
        * `on + unknown == 2` -> Set unknown connections ON
        """
        n_on = 0
        unknown: list[Edge] = []
        for e in self.adjacency[coord]:
            state = self.edges[e]
            if state is None:
                unknown.append(e)
            elif state:
                n_on += 1

        if n_on > 2:
            raise ContradictionError(f"Trace {coord} has more than 2 connections")
        if n_on + len(unknown) < 2:
            raise ContradictionError(f"Trace {coord} can't reach 2 connections")

        if not unknown:
            return []

        # Update traces where we have sufficient information to infer the remaining connections
        if n_on == 2:
            # Trace is already fully connected, cannot accept additional connections
            fill = False
        elif (n_on + len(unknown)) == 2:
            # Trace has enough connections resolved that the remaining can be set ON without
            # contradiction
            fill = True
        else:
            return []  # Not enough information yet

        affected: list[Coord2D] = []
        for e in unknown:
            affected.extend(self._set_edge(e, fill))

        return affected

    def _guess_edge(self) -> Edge:
        """Pick an unknown connection to guess, preferring one next to a path end."""
        # To limit path extension options, prefer path ends that have the fewest unknown connections
        best: Edge | None = None
        best_n_unknown = 5  # A trace has at most 4 connections
        for end in self.path_ends:
            unknown = [e for e in self.adjacency[end] if self.edges[e] is None]
            if unknown and (len(unknown) < best_n_unknown):
                best, best_n_unknown = unknown[0], len(unknown)
                if best_n_unknown == 2:
                    break  # After propagation this is the lowest possible

        if best is not None:
            return best

        # No path end has an unknown connection, so fall back to any unknown connection
        for e, state in self.edges.items():
            if state is None:
                return e

        # Shouldn't get here unless there's a logic issue in the solving loop
        raise RuntimeError("No unknown connections left to guess")

    def _propagate(self, start: abc.Iterable[Coord2D]) -> None:
        """Check traces, starting from `start`, until no more connections can be decided."""
        queue = deque(start)
        while queue:
            queue.extend(self._check_trace(queue.popleft()))

    @property
    def is_solved(self) -> bool:
        """Return True if all trace connections are resolved."""
        return None not in self.edges.values()

    def _search(self) -> t.Self:
        """
        Depth-first search from an already-propagated state.

        Pick an unknown connection and try it ON in a copy, then OFF in a copy. Each copy is
        propagated from the cells the guess affected, then searched further.
        """
        if self.is_solved:
            return self

        edge = self._guess_edge()
        for state in (True, False):
            trial = self._copy()
            try:
                trial._propagate(trial._set_edge(edge, state))
                return trial._search()
            except ContradictionError:
                continue

        raise ContradictionError(f"Neither state of {edge} leads to a solution")

    def solve(self) -> t.Self:
        """
        Fully resolve the board into a single loop, returning the solved state.

        Raises `ContradictionError` if no possible resolution of damaged traces forms a single loop.
        """
        self._propagate(list(self.adjacency))
        return self._search()

    def to_mainboard(self, bbox: BoundingBox) -> Mainboard:
        """
        Build a `Mainboard` from the current connection states.

        NOTE: Only traces with exactly 2 ON connections are included, so a partially solved board is
        a possible output. The loop state solver does not track obstructions so they are also not
        included, but they do not contribute to print cost.
        """
        nodes: dict[Coord2D, Node] = {}
        for coord, coord_edges in self.adjacency.items():
            directions = []
            for e in coord_edges:
                if self.edges[e] is not True:
                    continue

                origin, d = e
                directions.append(d if origin == coord else d.flip())

            if len(directions) != 2:
                continue  # Not resolved yet

            kind = KIND_FROM_CONNECTIONS[frozenset(directions)]
            nodes[coord] = Node(kind, *NODE_MAPPING[kind])

        return Mainboard(nodes=nodes, bbox=bbox)


def repair_board(mainboard: Mainboard) -> Mainboard:
    """Attempt to fully repair the board so that every trace forms one closed loop."""
    solved = BoardLoop.from_mainboard(mainboard).solve()
    return solved.to_mainboard(mainboard.bbox)


if __name__ == "__main__":
    PUZZLE_DIR = Path(__file__).parent
    puzzle_input_file = PUZZLE_DIR / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    mb = Mainboard.from_raw(puzzle_input)
    print(f"Part One: {fix_board(mb).print_cost()}")
    print(f"Part Two: {repair_board(mb).print_cost()}")
