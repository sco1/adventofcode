use std::{
    collections::HashSet,
    num::{NonZeroU64, ParseIntError},
    str::FromStr,
};

use thiserror::Error;

/// A single microwave button, along with any operand(s) it carries.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Button {
    Append(String),
    Multiply(u64),
    Divide(NonZeroU64),
    Replace { old: String, new: String },
    Octal,
    Backspace,
}

/// The error returned when a string can't be parsed as a [`Button`].
#[derive(Debug, Error, PartialEq, Eq)]
pub enum ButtonParseError {
    /// The button is not wrapped in a single pair of square brackets.
    #[error("button {0:?} is not wrapped in '[' and ']'")]
    MissingBrackets(String),

    /// A `Multiply` or `Divide` operand is not a valid integer, or a `Divide` operand is zero.
    #[error("invalid operand in button {button:?}")]
    InvalidOperand {
        button: String,
        source: ParseIntError,
    },

    /// The button doesn't match any known specification.
    #[error("unknown button {0:?}")]
    Unknown(String),
}

/// Check that `s` is a non-empty run of ASCII digits.
fn is_digits(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit())
}

impl FromStr for Button {
    type Err = ButtonParseError;

    /// Parse a single button specification, where `A` and `B` are integers:
    ///
    /// * `[A]` -> [`Button::Append`]
    /// * `[*A]` -> [`Button::Multiply`]
    /// * `[/A]` -> [`Button::Divide`]
    /// * `[A->B]` -> [`Button::Replace`]
    /// * `[oct]` -> [`Button::Octal`]
    /// * `[bksp]` -> [`Button::Backspace`]
    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let inner = s
            .strip_prefix('[')
            .and_then(|s| s.strip_suffix(']'))
            .ok_or_else(|| ButtonParseError::MissingBrackets(s.to_string()))?;

        let invalid_operand = |source| ButtonParseError::InvalidOperand {
            button: s.to_string(),
            source,
        };

        match inner {
            "oct" => Ok(Self::Octal),
            "bksp" => Ok(Self::Backspace),
            _ => {
                if let Some(factor) = inner.strip_prefix('*') {
                    factor.parse().map(Self::Multiply).map_err(invalid_operand)
                } else if let Some(divisor) = inner.strip_prefix('/') {
                    divisor.parse().map(Self::Divide).map_err(invalid_operand)
                } else if let Some((old, new)) = inner.split_once("->")
                    && is_digits(old)
                    && is_digits(new)
                {
                    Ok(Self::Replace {
                        old: old.to_string(),
                        new: new.to_string(),
                    })
                } else if is_digits(inner) {
                    Ok(Self::Append(inner.to_string()))
                } else {
                    Err(ButtonParseError::Unknown(s.to_string()))
                }
            }
        }
    }
}

impl Button {
    pub fn apply(&self, display_val: u64) -> String {
        match self {
            Self::Append(digits) if display_val == 0 => digits.clone(),
            Self::Append(digits) => format!("{display_val}{digits}"),
            Self::Multiply(factor) => display_val
                .checked_mul(*factor)
                .expect("display value overflowed u64")
                .to_string(),
            Self::Divide(divisor) => (display_val / *divisor).to_string(),
            Self::Replace { old, new } => display_val.to_string().replace(old.as_str(), new),
            Self::Octal => format!("{display_val:o}"),
            Self::Backspace => (display_val / 10).to_string(),
        }
    }
}

/// Parse a whitespace-delimited list of button specifications.
pub fn parse_buttons(available_buttons: &str) -> Result<Vec<Button>, ButtonParseError> {
    available_buttons
        .split_whitespace()
        .map(str::parse)
        .collect()
}

pub struct FancyMicrowave {
    buttons: Vec<Button>,
    screen_size: Option<usize>,
}

impl FancyMicrowave {
    /// Press `button` with `display_val` shown, returning the new display value.
    ///
    /// Returns `None` if the result has more digits than the screen allows, in which case the
    /// display would be left unchanged.
    ///
    /// # Panics
    ///
    /// Panics if the result overflows `u64`.
    fn press(&self, button: &Button, display_val: u64) -> Option<u64> {
        let result = button.apply(display_val);
        if self.screen_size.is_some_and(|size| result.len() > size) {
            return None;
        }

        Some(result.parse().expect("display value overflowed u64"))
    }

    pub fn sum_reachable(&self, max_presses: Option<usize>) -> u64 {
        let mut seen = HashSet::from([0]);
        let mut curr = vec![0];

        for _ in 0..max_presses.unwrap_or(usize::MAX) {
            if curr.is_empty() {
                break;
            }

            let mut next_vals = Vec::new();
            for &val in &curr {
                for button in &self.buttons {
                    if let Some(next) = self.press(button, val)
                        && seen.insert(next)
                    {
                        next_vals.push(next);
                    }
                }
            }

            curr = next_vals;
        }

        seen.iter().sum()
    }
}

pub fn part_one(puzzle_input: &str) -> u64 {
    let fm = FancyMicrowave {
        buttons: parse_buttons(puzzle_input).expect("could not parse puzzle input"),
        screen_size: None,
    };

    fm.sum_reachable(Some(3))
}

pub fn part_two(puzzle_input: &str) -> u64 {
    let fm = FancyMicrowave {
        buttons: parse_buttons(puzzle_input).expect("could not parse puzzle input"),
        screen_size: Some(4),
    };

    fm.sum_reachable(None)
}

#[cfg(test)]
#[path = "test_day05.rs"]
mod tests;
