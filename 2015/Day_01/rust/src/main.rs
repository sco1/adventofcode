fn main() {
    let directions = helpers_rs::read_input!();

    println!("Part One: Floor {}", y2015_d01::part_one(&directions));
    println!(
        "Part Two: Step {}",
        y2015_d01::part_two(&directions).unwrap()
    );
}
