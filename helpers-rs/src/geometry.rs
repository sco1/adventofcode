//! Geometry primitives shared across puzzle solutions.

use std::{num::ParseIntError, str::FromStr};

use thiserror::Error;

/// A point on an integer 2D grid.
///
/// Coordinates are signed, so points may lie on either side of the origin. The [`Default`] value is
/// the origin, `(0, 0)`.
///
/// A `Coord2D` can be parsed from an `x,y` string; see the [`FromStr`] implementation below for the
/// accepted formats.
///
/// # Examples
///
/// ```
/// use helpers_rs::geometry::Coord2D;
///
/// let coord: Coord2D = "3,-4".parse().unwrap();
/// assert_eq!(coord, Coord2D { x: 3, y: -4 });
/// ```
#[derive(Debug, PartialEq, Clone, Copy, Eq, Hash, Default, PartialOrd, Ord)]
pub struct Coord2D {
    /// The horizontal component.
    pub x: i32,
    /// The vertical component.
    pub y: i32,
}

/// The error returned when a string can't be parsed as a [`Coord2D`].
///
/// Each variant records the offending text, so the [`Display`](std::fmt::Display) message
/// identifies which part of the input was rejected. An [`InvalidComponent`] error also exposes the
/// underlying [`ParseIntError`] through [`Error::source`](std::error::Error::source).
///
/// [`InvalidComponent`]: CoordParseError::InvalidComponent
///
/// # Examples
///
/// ```
/// use helpers_rs::geometry::{Coord2D, CoordParseError};
///
/// let err = "1,x".parse::<Coord2D>().unwrap_err();
/// assert!(matches!(err, CoordParseError::InvalidComponent { axis: 'y', .. }));
/// assert_eq!(err.to_string(), r#"invalid y component "x""#);
/// ```
#[derive(Debug, Error, PartialEq, Eq)]
pub enum CoordParseError {
    /// The input has no `,` separating the two components.
    #[error("missing ',' separator in {0:?}")]
    MissingSeparator(
        /// The full input string.
        String,
    ),

    /// One of the components could not be parsed as an `i32`.
    #[error("invalid {axis} component {value:?}")]
    InvalidComponent {
        /// The component that failed to parse, either `'x'` or `'y'`.
        axis: char,
        /// The component's text, as it appeared in the input.
        value: String,
        /// The error returned by the integer parse.
        source: ParseIntError,
    },
}

impl FromStr for Coord2D {
    type Err = CoordParseError;

    /// Parse a coordinate from an `x,y` string.
    ///
    /// The coordinate may optionally be wrapped in a single pair of parentheses, e.g. `(x,y)`, and
    /// whitespace around each number is ignored, so `1,2`, `(1,2)`, and `(1, 2)` are equivalent.
    ///
    /// # Examples
    ///
    /// ```
    /// use helpers_rs::geometry::{Coord2D, CoordParseError};
    ///
    /// assert_eq!("(1, 2)".parse(), Ok(Coord2D { x: 1, y: 2 }));
    /// assert!(matches!(
    ///     "1;2".parse::<Coord2D>(),
    ///     Err(CoordParseError::MissingSeparator(_))
    /// ));
    /// ```
    ///
    /// # Errors
    ///
    /// * [`CoordParseError::MissingSeparator`] if there is no `,` separator, e.g. `1;2`
    /// * [`CoordParseError::InvalidComponent`] if either component is not a valid `i32`. This
    ///   includes unpaired or nested parentheses, which are left attached to a component (e.g.
    ///   `(1,2` or `((1,2))`), and extra components, which are left attached to `y` (e.g. `1,2,3`)
    fn from_str(s: &str) -> Result<Self, Self::Err> {
        // Brackets are optional, but must come as a pair
        let inner = s
            .strip_prefix('(')
            .and_then(|s| s.strip_suffix(')'))
            .unwrap_or(s);

        let (x, y) = inner
            .split_once(',')
            .ok_or_else(|| CoordParseError::MissingSeparator(s.to_string()))?;

        let x_fromstr =
            x.trim()
                .parse::<i32>()
                .map_err(|source| CoordParseError::InvalidComponent {
                    axis: 'x',
                    value: x.to_string(),
                    source,
                })?;
        let y_fromstr =
            y.trim()
                .parse::<i32>()
                .map_err(|source| CoordParseError::InvalidComponent {
                    axis: 'y',
                    value: y.to_string(),
                    source,
                })?;

        Ok(Self {
            x: x_fromstr,
            y: y_fromstr,
        })
    }
}

#[cfg(test)]
#[path = "geometry_tests.rs"]
mod tests;
