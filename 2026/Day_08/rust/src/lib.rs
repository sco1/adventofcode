use std::{num::ParseIntError, str::FromStr};

use thiserror::Error;

/// Added to a password's start position when enhanced security is enabled.
pub const ENHANCED_OFFSET: u64 = 100_000_000_000_000;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PasswordSpec {
    pub seed: String,
    /// 1-indexed
    pub start: u64,
    pub length: usize,
}

/// The error returned when a password specification can't be parsed.
#[derive(Debug, Error, PartialEq, Eq)]
pub enum SpecParseError {
    /// The specification has fewer than the 3 required lines.
    #[error("expected at least 3 lines, found {0}")]
    MissingLines(usize),

    /// A line has no `:` separating its label from its value.
    #[error("missing ':' separator in {0:?}")]
    MissingSeparator(String),

    /// The start or length could not be parsed as an integer.
    #[error("invalid {field} {value:?}")]
    InvalidInt {
        field: &'static str,
        value: String,
        source: ParseIntError,
    },

    /// The seed contains non-ASCII characters, so it can't be indexed by byte.
    #[error("seed {0:?} is not ASCII")]
    NonAsciiSeed(String),
}

/// Parse a specification value as an integer, recording which field it came from on failure.
fn parse_int<T>(field: &'static str, value: &str) -> Result<T, SpecParseError>
where
    T: FromStr<Err = ParseIntError>,
{
    value.parse().map_err(|source| SpecParseError::InvalidInt {
        field,
        value: value.to_string(),
        source,
    })
}

impl FromStr for PasswordSpec {
    type Err = SpecParseError;

    /// Parse a password specification of the form:
    ///
    /// ```text
    /// Seed: <seed>
    /// Password start: <start>
    /// Password length: <length>
    /// ```
    ///
    /// Where seed is a `str` and <start>, <length> are both `int`.
    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let fields = s
            .lines()
            .map(|line| {
                line.split_once(':')
                    .map(|(_, value)| value.trim())
                    .ok_or_else(|| SpecParseError::MissingSeparator(line.to_string()))
            })
            .collect::<Result<Vec<_>, _>>()?;

        let [seed, raw_start, raw_length, ..] = fields.as_slice() else {
            return Err(SpecParseError::MissingLines(fields.len()));
        };

        if !seed.is_ascii() {
            return Err(SpecParseError::NonAsciiSeed(seed.to_string()));
        }

        Ok(Self {
            seed: seed.to_string(),
            start: parse_int("start", raw_start)?,
            length: parse_int("length", raw_length)?,
        })
    }
}

impl PasswordSpec {
    /// Return a copy of the specification with its start shifted by [`ENHANCED_OFFSET`].
    #[must_use]
    pub fn with_enhanced_security(self) -> Self {
        Self {
            start: self.start + ENHANCED_OFFSET,
            ..self
        }
    }

    /// The password's 0-based start index.
    ///
    /// # Panics
    ///
    /// Panics if `start` is 0, since it is 1-indexed, or if it does not fit in `usize`.
    fn start_idx(&self) -> usize {
        let start_idx = self.start.checked_sub(1).expect("start is 1-indexed, >= 1");
        usize::try_from(start_idx).expect("start fits in usize")
    }
}

fn build_password(spec: &PasswordSpec) -> String {
    let start_idx = spec.start_idx();

    let min_length = start_idx + 1 + spec.length;
    let mut seed = Vec::with_capacity(min_length);
    seed.extend_from_slice(spec.seed.as_bytes());
    for n in 0.. {
        // Append the chunk in place, then reverse the appended tail
        seed.extend_from_within(n..=2 * n);
        let len = seed.len();
        seed[len - (n + 1)..].reverse();

        if seed.len() > min_length {
            break;
        }
    }

    seed[start_idx..start_idx + spec.length]
        .iter()
        .map(|&b| char::from(b))
        .collect()
}

fn char_at(seed: &str, mut idx: usize) -> char {
    let seed = seed.as_bytes();
    let seed_len = seed.len();

    while idx >= seed_len {
        let offset = idx - seed_len;
        let step = ((8 * offset + 1).isqrt() - 1) / 2 + 1;
        let block_idx = offset - (step - 1) * step / 2;
        idx = (2 * step - 2) - block_idx;
    }

    char::from(seed[idx])
}

fn build_enhanced_password(spec: &PasswordSpec) -> String {
    let start_idx = spec.start_idx();

    (start_idx..(start_idx + spec.length))
        .map(|idx| char_at(&spec.seed, idx))
        .collect()
}

pub fn part_one(puzzle_input: &str) -> String {
    let spec: PasswordSpec = puzzle_input.parse().expect("valid password spec");
    build_password(&spec)
}

pub fn part_two(puzzle_input: &str) -> String {
    let spec = puzzle_input
        .parse::<PasswordSpec>()
        .expect("valid password spec")
        .with_enhanced_security();

    build_enhanced_password(&spec)
}

#[cfg(test)]
#[path = "test_day08.rs"]
mod tests;
