fn main() {
    let secret_key = helpers_rs::read_input!();

    println!("Part One: {}", y2015_d04::run_part_one(&secret_key));
    println!("Part Two: {}", y2015_d04::run_part_two(&secret_key));
}
