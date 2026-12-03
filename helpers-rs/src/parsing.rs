//! Parsers for common puzzle input layouts.

use std::collections::HashSet;

use crate::geometry::Coord2D;

/// Yield every tile of a character map along with its coordinate.
///
/// The top-left tile of the map is at `origin`, with x increasing to the right and y increasing
/// downwards.
fn map_tiles(raw_map: &str, origin: Coord2D) -> impl Iterator<Item = (Coord2D, char)> {
    (origin.y..)
        .zip(raw_map.lines())
        .flat_map(move |(y, line)| {
            (origin.x..)
                .zip(line.chars())
                .map(move |(x, c)| (Coord2D { x, y }, c))
        })
}

/// Parse a character map, yielding a (coordinate, character) pair for each non-empty tile.
///
/// The top-left tile of the map is at `origin`, with x increasing to the right and y increasing
/// downwards. Tiles matching `empty_tile` are skipped.
///
/// # Panics
///
/// In debug builds, panics if a tile's coordinate would overflow `i32`, i.e. `origin` is within the
/// map's width or height of `i32::MAX`.
///
/// # Examples
///
/// ```
/// use helpers_rs::{geometry::Coord2D, parsing::parse_map_objects};
///
/// let objects: Vec<_> = parse_map_objects("#.\n.>", Coord2D::default(), '.').collect();
/// assert_eq!(
///     objects,
///     [(Coord2D { x: 0, y: 0 }, '#'), (Coord2D { x: 1, y: 1 }, '>')]
/// );
/// ```
pub fn parse_map_objects(
    raw_map: &str,
    origin: Coord2D,
    empty_tile: char,
) -> impl Iterator<Item = (Coord2D, char)> {
    map_tiles(raw_map, origin).filter(move |&(_, c)| c != empty_tile)
}

/// Parse a character map into the set of coordinates whose tile matches `marker`.
///
/// The top-left tile of the map is at `origin`, with x increasing to the right and y increasing
/// downwards.
///
/// # Panics
///
/// In debug builds, panics if a tile's coordinate would overflow `i32`, i.e. `origin` is within the
/// map's width or height of `i32::MAX`.
///
/// # Examples
///
/// ```
/// use std::collections::HashSet;
///
/// use helpers_rs::{geometry::Coord2D, parsing::parse_hashed_map};
///
/// let coords = parse_hashed_map(".#\n#.", '#', Coord2D::default());
/// assert_eq!(
///     coords,
///     HashSet::from([Coord2D { x: 1, y: 0 }, Coord2D { x: 0, y: 1 }])
/// );
/// ```
pub fn parse_hashed_map(raw_map: &str, marker: char, origin: Coord2D) -> HashSet<Coord2D> {
    map_tiles(raw_map, origin)
        .filter(|&(_, c)| c == marker)
        .map(|(coord, _)| coord)
        .collect()
}

#[cfg(test)]
#[path = "parsing_tests.rs"]
mod tests;
