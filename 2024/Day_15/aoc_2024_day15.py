from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from helpers.geometry import BoundingBox, Coord2D, MoveDir
from helpers.parsing import parse_map_objects


def parse_warehouse_map(
    raw_map: str, widen: bool = False
) -> tuple[set[Coord2D], set[Coord2D], Coord2D]:
    """
    Parse the provided warehouse map into its components.

    The warehouse map is assumed to be provided as a grid of characters, where `#` represents a
    wall, `O` represents a box, and `@` represents the robot worker's start location.

    If `widen` is `True`, the map tiles are expanded to describe the actual warehouse layout:
        * If the tile is `#`, the new map contains `##` instead.
        * If the tile is `O`, the new map contains `[]` instead.
        * If the tile is `.`, the new map contains `..` instead.
        * If the tile is `@`, the new map contains `@.` instead.

    NOTE: For the widened map, boxes are stored according to the location of their left edge only.
    """
    walls = set()
    boxes = set()
    start_loc: Coord2D | None = None

    if widen:
        translation = str.maketrans(
            {
                "#": "##",
                "O": "[]",
                ".": "..",
                "@": "@.",
            }
        )
        raw_map = raw_map.translate(translation)

    for loc, c in parse_map_objects(raw_map):
        match c:
            case "#":
                walls.add(loc)
            case "O":
                boxes.add(loc)
            case "@":
                start_loc = loc
            # [] are only seen for widened maps; store the box as the left edge & skip the right
            case "[":
                boxes.add(loc)
            case "]":
                continue
            case _:
                raise ValueError(f"Unexpected character encountered at {loc}: '{c}'")

    if start_loc is None:
        raise ValueError("Could not locate robot's starting location")

    return walls, boxes, start_loc


def parse_instructions(raw_instructions: str) -> list[MoveDir]:
    """
    Parse the provided instructions into their components.

    Instructions are assumed to be provided as a string of `<`, `^`, `>`, and `v` characters,
    representing cardinal movement directions. Any newline characters, if present, are ignored.
    """
    # Newlines within move sequence are ignored
    raw_instructions = "".join(raw_instructions.splitlines())

    instructions = []
    for c in raw_instructions:
        match c:
            case "<":
                instructions.append(MoveDir.WEST)
            case "^":
                instructions.append(MoveDir.NORTH)
            case ">":
                instructions.append(MoveDir.EAST)
            case "v":
                instructions.append(MoveDir.SOUTH)
            case _:
                raise ValueError(f"Unexpected character encountered: '{c}'")

    return instructions


@dataclass(slots=True)
class Warehouse:  # noqa: D101
    walls: set[Coord2D]
    boxes: set[Coord2D]
    robot_loc: Coord2D
    instructions: list[MoveDir]

    _bbox: BoundingBox = field(init=False)
    _widened: bool = False

    def __post_init__(self) -> None:
        # Build the warehouse's bounding box, assuming that the walls fully enclose the area
        self._bbox = BoundingBox(self.walls)

    def render(self) -> str:  # noqa: D102
        rows = []
        for y in self._bbox.y_bound:
            cols = []
            for x in self._bbox.x_bound:
                if (x, y) in self.walls:
                    cols.append("#")
                elif (x, y) == self.robot_loc:
                    cols.append("@")
                elif (x, y) in self.boxes:
                    if not self._widened:
                        cols.append("O")
                    else:
                        cols.append("[")
                elif self._widened and (x - 1, y) in self.boxes:
                    cols.append("]")
                else:
                    cols.append(".")

            rows.append("".join(cols))

        return "\n".join(rows)

    def _box_cells(self, left_edge: Coord2D) -> set[Coord2D]:
        if not self._widened:
            return {left_edge}

        return {left_edge, left_edge.shift(dx=1)}

    def _box_at(self, coord: Coord2D) -> Coord2D | None:
        if coord in self.boxes:
            return coord

        if not self._widened:
            return None

        check_left = coord.shift(dx=-1)
        if check_left in self.boxes:
            return check_left

        return None

    def _pushed_boxes(self, start_box: Coord2D, move: MoveDir) -> set[Coord2D] | None:
        """
        Find every box moved if the robot pushes `start_box` in the provided direction.

        Returns `None` if any box in the push would be blocked by a wall.
        """
        seen = {start_box}
        queue = [start_box]
        while queue:
            box = queue.pop()
            cells = self._box_cells(box)
            shifted = {move.shift(cell) for cell in cells} - cells

            for cell in shifted:
                if cell in self.walls:
                    return None

                other = self._box_at(cell)
                if (other is not None) and (other not in seen):
                    seen.add(other)
                    queue.append(other)

        return seen

    def execute_instructions(self) -> None:
        """
        Have the robot worker execute its provided instructions.

        For each instruction, the robot attempts to move in the specified direction:
            * If the target location is an empty space, the robot moves into that space
            * If the target location is a wall, the robot does not move
            * If the target location contains a box, the robot will attempt to push the box
                * If the space beyond the target box is a wall, neither the robot nor the box moves
                * If the space beyond the target box is empty, the box is pushed into that space by
                the robot, and the robot moves into the space vacated
                * If the space beyond the target box is one or more boxes, the robot will attempt to
                push the stack: If there is an empty space at the end of the stack, the boxes will
                all shift and the robot moves into the space vacated, otherwise if there is a wall
                then neither the robot nor the box stack moves
        """
        for move in self.instructions:
            target = move.shift(self.robot_loc)

            # See if we hit a wall
            if target in self.walls:
                continue

            # See if we are trying to push a box that may or not be pushing other boxes
            box = self._box_at(target)
            if box is not None:
                pushed = self._pushed_boxes(box, move)
                if pushed is None:
                    continue

                self.boxes -= pushed
                self.boxes |= {move.shift(b) for b in pushed}

            #  We either had an empty space already, or pushed boxes to make an empty space
            self.robot_loc = target

    def calculate_gps_score(self) -> int:
        """
        Calculate the total GPS score for the warehouse's box locations.

        The GPS score of each box is calculated as `100` times its distance from the top edge of the
        map plus its distance from the left edge of the map. Note that the exterior wall tiles are
        included in this calculation.

        For example, the following box has a GPS score of `100 * 1 + 4 = 104`:

        ```
        #######
        #...O..
        #......
        ```
        """
        gps_score = 0
        for box in self.boxes:
            x, y = box
            gps_score += 100 * y + x

        return gps_score

    @classmethod
    def from_raw(cls, raw_document: str, widen: bool = False) -> Warehouse:
        """
        Build a `Warehouse` instance from the provided documentation.

        Documentation is assumed to be provided as the warehouse map, then a blank line, then the
        robot worker's instructions, e.g.:

        ```
        ########
        #..O.O.#
        ##@.O..#
        #...O..#
        #.#.O..#
        #...O..#
        #......#
        ########

        <^^>>>vv<v>>v<<
        ```

        See the documentation for `parse_warehouse_map` and `parse_instructions` for assumptions on
        their respective forms and handling of a widened warehouse.
        """
        raw_map, raw_instructions = raw_document.split("\n\n")
        walls, boxes, start_loc = parse_warehouse_map(raw_map, widen=widen)
        instructions = parse_instructions(raw_instructions)

        return cls(
            walls=walls,
            boxes=boxes,
            robot_loc=start_loc,
            instructions=instructions,
            _widened=widen,
        )


if __name__ == "__main__":
    puzzle_input_file = Path(__file__).parent / "puzzle_input.txt"
    puzzle_input = puzzle_input_file.read_text().strip()

    warehouse = Warehouse.from_raw(puzzle_input, widen=False)
    warehouse.execute_instructions()
    print(f"Part One: {warehouse.calculate_gps_score()}")

    wide_warehouse = Warehouse.from_raw(puzzle_input, widen=True)
    wide_warehouse.execute_instructions()
    print(f"Part Two: {wide_warehouse.calculate_gps_score()}")
