//! Geometry primitives shared across puzzle solutions.

use std::{fmt, num::ParseIntError, str::FromStr};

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

impl fmt::Display for Coord2D {
    /// Format the coordinate as `(x, y)`.
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "({}, {})", self.x, self.y)
    }
}

impl Coord2D {
    /// Shift the coordinate by the provided `(dx, dy)` deltas.
    ///
    /// # Examples
    ///
    /// ```
    /// use helpers_rs::geometry::Coord2D;
    ///
    /// let coord = Coord2D { x: 1, y: 2 };
    /// assert_eq!(coord.shift(3, -4), Coord2D { x: 4, y: -2 });
    /// ```
    ///
    /// # Panics
    ///
    /// In debug builds, panics if either component of the result would overflow `i32`.
    #[must_use]
    pub fn shift(self, dx: i32, dy: i32) -> Self {
        Self {
            x: self.x + dx,
            y: self.y + dy,
        }
    }

    /// Rotate the coordinate 90 degrees clockwise about the origin.
    ///
    /// The rotation direction assumes x increases to the right and y increases downwards, matching
    /// the coordinates produced by [`parsing`](crate::parsing).
    ///
    /// # Examples
    ///
    /// ```
    /// use helpers_rs::geometry::Coord2D;
    ///
    /// // Right rotates to down
    /// assert_eq!(Coord2D { x: 1, y: 0 }.rot_cw(), Coord2D { x: 0, y: 1 });
    /// ```
    ///
    /// # Panics
    ///
    /// In debug builds, panics if `y` is `i32::MIN`, which has no positive counterpart.
    #[must_use]
    pub fn rot_cw(self) -> Self {
        Self {
            x: -self.y,
            y: self.x,
        }
    }

    /// Rotate the coordinate 90 degrees counter-clockwise about the origin.
    ///
    /// The rotation direction assumes x increases to the right and y increases downwards, matching
    /// the coordinates produced by [`parsing`](crate::parsing).
    ///
    /// # Examples
    ///
    /// ```
    /// use helpers_rs::geometry::Coord2D;
    ///
    /// // Right rotates to up
    /// assert_eq!(Coord2D { x: 1, y: 0 }.rot_ccw(), Coord2D { x: 0, y: -1 });
    /// ```
    ///
    /// # Panics
    ///
    /// In debug builds, panics if `x` is `i32::MIN`, which has no positive counterpart.
    #[must_use]
    pub fn rot_ccw(self) -> Self {
        Self {
            x: self.y,
            y: -self.x,
        }
    }

    /// Swap the coordinate's components, reflecting it across the line `y = x`.
    ///
    /// # Examples
    ///
    /// ```
    /// use helpers_rs::geometry::Coord2D;
    ///
    /// assert_eq!(Coord2D { x: 1, y: 2 }.transpose(), Coord2D { x: 2, y: 1 });
    /// ```
    #[must_use]
    pub fn transpose(self) -> Self {
        Self {
            x: self.y,
            y: self.x,
        }
    }

    /// Calculate the Manhattan distance to the specified destination coordinate.
    ///
    /// # Examples
    ///
    /// ```
    /// use helpers_rs::geometry::Coord2D;
    ///
    /// let a = Coord2D { x: 1, y: 2 };
    /// assert_eq!(a.manhattan(Coord2D { x: -2, y: 6 }), 7);
    /// ```
    ///
    /// # Panics
    ///
    /// In debug builds, panics if the distance, or the difference along either axis, would
    /// overflow `i32`.
    pub fn manhattan(self, dest: Coord2D) -> i32 {
        (self.x - dest.x).abs() + (self.y - dest.y).abs()
    }
}

/// Calculate the slope of the line from `a` to `b` as a `(dx, dy)` tuple.
///
/// The result is the shift that moves `a` onto `b`, so `a.shift(dx, dy) == b`.
///
/// # Examples
///
/// ```
/// use helpers_rs::geometry::{Coord2D, slope};
///
/// let a = Coord2D { x: 1, y: 2 };
/// let b = Coord2D { x: 4, y: -2 };
/// assert_eq!(slope(a, b), (3, -4));
/// ```
///
/// # Panics
///
/// In debug builds, panics if the difference along either axis would overflow `i32`.
pub fn slope(a: Coord2D, b: Coord2D) -> (i32, i32) {
    let dx = b.x - a.x;
    let dy = b.y - a.y;

    (dx, dy)
}

/// The error returned when the midpoint of two coordinates is not on the integer grid.
///
/// # Examples
///
/// ```
/// use helpers_rs::geometry::{Coord2D, NonIntegerMidpoint, midpoint};
///
/// let a = Coord2D { x: 0, y: 0 };
/// let b = Coord2D { x: 1, y: 2 };
/// let err = midpoint(a, b).unwrap_err();
/// assert_eq!(err, NonIntegerMidpoint { a, b });
/// assert_eq!(
///     err.to_string(),
///     "midpoint of (0, 0) and (1, 2) is not on the integer grid"
/// );
/// ```
#[derive(Debug, Error, PartialEq, Eq)]
#[error("midpoint of {a} and {b} is not on the integer grid")]
pub struct NonIntegerMidpoint {
    /// The first coordinate passed to [`midpoint`].
    pub a: Coord2D,
    /// The second coordinate passed to [`midpoint`].
    pub b: Coord2D,
}

/// Calculate the midpoint of the line between `a` and `b`.
///
/// The midpoint must lie on the integer grid, so the components of `a` and `b` must have the same
/// parity along each axis.
///
/// # Examples
///
/// ```
/// use helpers_rs::geometry::{Coord2D, midpoint};
///
/// let a = Coord2D { x: 2, y: -1 };
/// let b = Coord2D { x: 6, y: 5 };
/// assert_eq!(midpoint(a, b).unwrap(), Coord2D { x: 4, y: 2 });
///
/// // (2 + 5) / 2 is not an integer
/// assert!(midpoint(a, Coord2D { x: 5, y: 5 }).is_err());
/// ```
///
/// # Errors
///
/// Returns [`NonIntegerMidpoint`] if the midpoint is not on the integer grid, i.e. if the sum of
/// the two components along either axis is odd.
///
/// # Panics
///
/// In debug builds, panics if the sum along either axis would overflow `i32`.
pub fn midpoint(a: Coord2D, b: Coord2D) -> Result<Coord2D, NonIntegerMidpoint> {
    let dx = a.x + b.x;
    let dy = a.y + b.y;
    if (dx % 2 != 0) || (dy % 2 != 0) {
        return Err(NonIntegerMidpoint { a, b });
    }

    Ok(Coord2D {
        x: dx / 2,
        y: dy / 2,
    })
}

#[cfg(test)]
#[path = "geometry_tests.rs"]
mod tests;
