fn main() {
    let puzzle_input = helpers_rs::read_input!();

    println!(
        "Part One: {}",
        y2026_d01::part_one(&puzzle_input).expect("could not determine solution")
    );
    println!(
        "Part Two: {}",
        y2026_d01::part_two(&puzzle_input).expect("could not determine solution")
    );
}
