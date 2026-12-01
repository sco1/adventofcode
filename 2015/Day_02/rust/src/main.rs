fn main() {
    let present_dimensions = helpers_rs::read_input!();

    println!(
        "Part One: {} square feet",
        y2015_d02::find_total_wrapping(&present_dimensions)
    );
    println!(
        "Part Two: {} feet",
        y2015_d02::find_total_ribbon(&present_dimensions)
    );
}
