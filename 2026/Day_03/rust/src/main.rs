use helpers_rs::{geometry::Coord2D, parsing::parse_hashed_map};

fn main() {
    let puzzle_input = helpers_rs::read_input!();
    let coords = parse_hashed_map(&puzzle_input, '#', Coord2D::default());

    println!("Part One: {}", y2026_d03::part_one(&coords));
    println!("Part Two: {}", y2026_d03::part_two(&coords));
}
