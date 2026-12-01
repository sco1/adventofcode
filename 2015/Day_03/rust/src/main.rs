fn main() {
    let directions = helpers_rs::read_input!();

    println!("Part One: {}", y2015_d03::run_part_one(&directions));
    println!("Part Two: {}", y2015_d03::run_part_two(&directions));
}
