use std::{collections::HashMap, num::ParseIntError};

use helpers_rs::geometry::Coord2D;
use regex::regex;
use thiserror::Error;

mod graph;
mod linear;

pub use graph::{ResolveError, find_target};
pub use linear::{Axis, SolveError, resolve_target};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Spec<'a> {
    /// `<loc> is at <x>,<y>`
    Location(Coord2D),
    /// `<loc> is <dx>,<dy> from <reference>`
    Offset {
        reference: &'a str,
        dx: i32,
        dy: i32,
    },
    /// `<loc> is between <a> and <b>`
    Between([&'a str; 2]),
}

impl<'a> Spec<'a> {
    /// Locations that must be resolved before resolving the spec's location
    pub fn deps(&self) -> &[&'a str] {
        match self {
            Spec::Location(_) => &[],
            Spec::Offset { reference, .. } => std::slice::from_ref(reference),
            Spec::Between(pair) => pair,
        }
    }
}

/// The error returned when a location instruction can't be parsed.
#[derive(Debug, Error, PartialEq, Eq)]
pub enum SpecParseError {
    /// The line matches none of the known instruction formats.
    #[error("unknown specification {0:?}")]
    UnknownSpec(String),

    /// A coordinate or delta component could not be parsed as an `i32`.
    #[error("invalid integer {value:?} in {line:?}")]
    InvalidInt {
        line: String,
        value: String,
        source: ParseIntError,
    },
}

fn parse_spec<'a>(line: &'a str) -> Result<(&'a str, Spec<'a>), SpecParseError> {
    let parse_int = |value: &str| {
        value
            .parse::<i32>()
            .map_err(|source| SpecParseError::InvalidInt {
                line: line.to_string(),
                value: value.to_string(),
                source,
            })
    };

    if let Some(caps) = regex!(r"^([A-Z]+) is at (-?\d+),(-?\d+)$").captures(line) {
        let (_, [loc, x, y]) = caps.extract();
        let coord = Coord2D {
            x: parse_int(x)?,
            y: parse_int(y)?,
        };
        Ok((loc, Spec::Location(coord)))
    } else if let Some(caps) =
        regex!(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$").captures(line)
    {
        let (_, [loc, dx, dy, reference]) = caps.extract();
        let spec = Spec::Offset {
            reference,
            dx: parse_int(dx)?,
            dy: parse_int(dy)?,
        };
        Ok((loc, spec))
    } else if let Some(caps) = regex!(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$").captures(line)
    {
        let (_, [loc, a, b]) = caps.extract();
        Ok((loc, Spec::Between([a, b])))
    } else {
        Err(SpecParseError::UnknownSpec(line.to_string()))
    }
}

/// Parse the newline-delimited instructions, keeping only the last definition of each location.
pub fn parse_location_instructions(
    raw_instructions: &str,
) -> Result<HashMap<&str, Spec<'_>>, SpecParseError> {
    raw_instructions.lines().map(parse_spec).collect()
}

/// Parse the newline-delimited instructions, keeping every instruction in input order.
pub fn parse_instruction_list(
    raw_instructions: &str,
) -> Result<Vec<(&str, Spec<'_>)>, SpecParseError> {
    raw_instructions.lines().map(parse_spec).collect()
}

pub fn part_one(puzzle_input: &str) -> Coord2D {
    find_target(puzzle_input, "SHOVEL").expect("could not locate the shovel")
}

pub fn part_two(puzzle_input: &str) -> Coord2D {
    resolve_target(puzzle_input, "X").expect("could not resolve X")
}

#[cfg(test)]
mod test_fixtures;

#[cfg(test)]
#[path = "test_day07.rs"]
mod tests;
