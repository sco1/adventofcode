use helpers_rs::geometry::Coord2D;

const LIGHT_TARGETS: [(u32, Coord2D); 3] = [
    (1, Coord2D { x: 47, y: 30 }),
    (2, Coord2D { x: 29, y: 59 }),
    (3, Coord2D { x: 56, y: 35 }),
];

fn main() {
    let puzzle_input = helpers_rs::read_input!();
    let lights =
        y2026_d06::parse_light_manual(&puzzle_input).expect("could not parse puzzle input");

    println!("Part One: {}", y2026_d06::part_one(&lights));
    println!(
        "Part Two: {}",
        y2026_d06::part_two(&lights, 2026, &LIGHT_TARGETS)
    );
}
