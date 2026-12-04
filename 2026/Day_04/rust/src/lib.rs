use itertools::Itertools;

fn find_string_period(barcode: &str) -> usize {
    let bbytes = barcode.as_bytes();
    (1..bbytes.len())
        .find(|&p| {
            (0..p).all(|shift| {
                bbytes[shift..]
                    .iter()
                    .step_by(p)
                    .filter(|&&c| c != b'?')
                    .all_equal()
            })
        })
        .unwrap_or(bbytes.len())
}

pub fn part_one(puzzle_input: &str) -> usize {
    puzzle_input.lines().map(find_string_period).sum()
}

pub fn part_two(puzzle_input: &str) -> usize {
    find_string_period(&puzzle_input.lines().collect::<String>())
}

#[cfg(test)]
#[path = "test_day04.rs"]
mod tests;
