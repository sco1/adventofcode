fn main() {
    let word_list = helpers_rs::read_input!();

    println!("Part One: {}", y2015_d05::run_part_one(&word_list));
    println!("Part Two: {}", y2015_d05::run_part_two(&word_list));
}
