use std::{collections::HashMap, iter::repeat_n};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Waypoint {
    Red = 0,
    Orange,
    Yellow,
    Green,
    Blue,
    Violet,
}

impl TryFrom<char> for Waypoint {
    type Error = char;

    fn try_from(c: char) -> Result<Self, Self::Error> {
        match c {
            'r' => Ok(Self::Red),
            'o' => Ok(Self::Orange),
            'y' => Ok(Self::Yellow),
            'g' => Ok(Self::Green),
            'b' => Ok(Self::Blue),
            'v' => Ok(Self::Violet),
            other => Err(other),
        }
    }
}

impl Waypoint {
    fn dist_from(self, prev: Waypoint) -> u8 {
        let delta = (self as i8 - prev as i8).rem_euclid(6);
        if delta == 0 { 6 } else { delta as u8 }
    }
}

fn execute_program(program: &str) -> u32 {
    let mut curr = Waypoint::Red;
    let mut dist = 0;
    for c in program.chars() {
        let wp = Waypoint::try_from(c).unwrap_or_else(|c| panic!("Unknown waypoint: '{c}'"));
        dist += u32::from(wp.dist_from(curr));
        curr = wp;
    }
    dist
}

fn find_longest(program: &str) -> String {
    let mut frequency: HashMap<char, usize> = HashMap::new();
    for c in program.chars() {
        *frequency.entry(c).or_insert(0) += 1;
    }

    const MAX_ORDER: &str = "rvbgyo";
    let mut sorted_program = String::new();
    for c in MAX_ORDER.chars() {
        let count = frequency.get(&c).copied().unwrap_or(0);
        sorted_program.extend(repeat_n(c, count));
    }

    sorted_program
}

pub fn part_one(puzzle_input: &str) -> u32 {
    execute_program(puzzle_input)
}

pub fn part_two(puzzle_input: &str) -> u32 {
    part_one(&find_longest(puzzle_input))
}

#[cfg(test)]
#[path = "test_day02.rs"]
mod tests;
