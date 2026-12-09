use std::{collections::HashMap, num::ParseIntError};

use helpers_rs::geometry::{Coord2D, slope};
use petgraph::{algo::dijkstra, graphmap::UnGraphMap};
use thiserror::Error;

pub type LightGrid = UnGraphMap<u32, ()>;
pub type DistMap = HashMap<u32, i32>;

/// The error returned when a lighting instruction manual can't be parsed.
#[derive(Debug, Error, PartialEq, Eq)]
pub enum ManualParseError {
    /// The line has no `-` separating the light from its connections.
    #[error("missing '-' separator in {0:?}")]
    MissingSeparator(String),

    /// A light ID could not be parsed as a `u32`.
    #[error("invalid light ID {val:?} in {line:?}")]
    InvalidLight {
        line: String,
        val: String,
        source: ParseIntError,
    },
}

pub fn parse_light_manual(instruction_manual: &str) -> Result<LightGrid, ManualParseError> {
    let mut lights = UnGraphMap::new();

    for line in instruction_manual.lines() {
        let (raw_source, raw_connections) = line
            .split_once('-')
            .ok_or_else(|| ManualParseError::MissingSeparator(line.to_string()))?;

        let parse_light = |val: &str| {
            val.trim()
                .parse::<u32>()
                .map_err(|source| ManualParseError::InvalidLight {
                    line: line.to_string(),
                    val: val.to_string(),
                    source,
                })
        };

        let source = parse_light(raw_source)?;
        for raw_dest in raw_connections.split(',') {
            lights.add_edge(source, parse_light(raw_dest)?, ());
        }
    }

    Ok(lights)
}

/// The error returned when a lighting grid does not match expectations.
#[derive(Debug, Error, PartialEq, Eq)]
pub enum GridError {
    #[error("could not locate 4 corners in the grid (found: {0})")]
    CornerCount(usize),
    #[error("could not identify two adjacent corners")]
    NoAdjacentCorner,
    #[error("grid center could not be identified")]
    NoCenter,
    #[error("provided grid is not a complete square")]
    NotSquare,
    #[error("could not locate light {0} in the grid")]
    UnknownLight(u32),
    #[error("could not find a valid grid transform that matches the specified target")]
    NoTransform,
    #[error("multiple valid transforms identified; targets may be in a straight line")]
    AmbiguousTransform,
}

fn grid_edge_length(grid: &LightGrid) -> i32 {
    i32::try_from(grid.node_count().isqrt()).expect("grid edge length overflowed i32") - 1
}

fn find_adjacent_corner_dists(grid: &LightGrid) -> Result<(DistMap, DistMap), GridError> {
    let corners: Vec<u32> = grid
        .nodes()
        .filter(|&n| grid.neighbors(n).count() == 2)
        .collect();
    if corners.len() != 4 {
        return Err(GridError::CornerCount(corners.len()));
    }

    let edge_length = grid_edge_length(grid);
    let start = corners[0];
    // Recollect into std::HashMap rather than using HashBrown's; our data is so small that the copy
    // should be pretty trivial
    let start_dists: DistMap = dijkstra(grid, start, None, |_| 1_i32).into_iter().collect();

    let adjacent_corner = corners[1..]
        .iter()
        .copied()
        .find(|c| start_dists.get(c) == Some(&edge_length))
        .ok_or(GridError::NoAdjacentCorner)?;
    let adjacent_corner_dists = dijkstra(grid, adjacent_corner, None, |_| 1_i32)
        .into_iter()
        .collect();

    Ok((start_dists, adjacent_corner_dists))
}

fn find_center_node(grid: &LightGrid) -> Result<u32, GridError> {
    let edge_length = grid_edge_length(grid);
    let (a_dists, b_dists) = find_adjacent_corner_dists(grid)?;

    grid.nodes()
        .find(|n| a_dists.get(n) == Some(&edge_length) && b_dists.get(n) == Some(&edge_length))
        .ok_or(GridError::NoCenter)
}

fn build_coordinates(grid: &LightGrid) -> Result<HashMap<u32, Coord2D>, GridError> {
    let edge_length = grid_edge_length(grid);
    let (a_dists, b_dists) = find_adjacent_corner_dists(grid)?;

    let mut coords = HashMap::with_capacity(grid.node_count());
    for node in grid.nodes() {
        let dist_a = a_dists.get(&node).copied().ok_or(GridError::NotSquare)?;
        let dist_b = b_dists.get(&node).copied().ok_or(GridError::NotSquare)?;

        if (dist_a + dist_b + edge_length) % 2 != 0 {
            return Err(GridError::NotSquare);
        }

        coords.insert(
            node,
            Coord2D {
                x: (dist_a + dist_b - edge_length) / 2,
                y: (dist_a - dist_b + edge_length) / 2,
            },
        );
    }

    Ok(coords)
}

fn orient(coord: Coord2D, reflect: bool, turns: u8) -> Coord2D {
    let start = if reflect { coord.transpose() } else { coord };
    (0..turns).fold(start, |c, _| c.rot_cw())
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Transform {
    reflect: bool,
    turns: u8,
    shift: (i32, i32),
}

impl Transform {
    fn apply(self, coord: Coord2D) -> Coord2D {
        let (dx, dy) = self.shift;
        orient(coord, self.reflect, self.turns).shift(dx, dy)
    }
}

fn find_transform(
    coords: &HashMap<u32, Coord2D>,
    targets: &[(u32, Coord2D)],
) -> Result<Transform, GridError> {
    // Match the target nodes to their untransformed coordinates
    let pairs = targets
        .iter()
        .map(|&(id, target)| {
            let source = coords
                .get(&id)
                .copied()
                .ok_or(GridError::UnknownLight(id))?;
            Ok((source, target))
        })
        .collect::<Result<Vec<(Coord2D, Coord2D)>, GridError>>()?;

    // Split off the first anchor, used to determine the shift for the rest
    let Some((&(anchor, anchor_target), rest)) = pairs.split_first() else {
        return Err(GridError::NoTransform);
    };

    let mut candidates = Vec::new();
    for reflect in [false, true] {
        for turns in 0..4 {
            let shift = slope(orient(anchor, reflect, turns), anchor_target);
            let transform = Transform {
                reflect,
                turns,
                shift,
            };

            if rest
                .iter()
                .all(|&(source, target)| transform.apply(source) == target)
            {
                candidates.push(transform)
            }
        }
    }

    match candidates.as_slice() {
        [single] => Ok(*single),
        [] => Err(GridError::NoTransform),
        _ => Err(GridError::AmbiguousTransform),
    }
}

fn locate_light(
    lights: &LightGrid,
    query_id: u32,
    targets: &[(u32, Coord2D)],
) -> Result<Coord2D, GridError> {
    let coords = build_coordinates(lights)?;
    let source = coords
        .get(&query_id)
        .copied()
        .ok_or(GridError::UnknownLight(query_id))?;

    let transform = find_transform(&coords, targets)?;
    Ok(transform.apply(source))
}

pub fn part_one(lights: &LightGrid) -> u32 {
    find_center_node(lights).expect("could not locate the center light")
}

pub fn part_two(lights: &LightGrid, query_id: u32, targets: &[(u32, Coord2D)]) -> Coord2D {
    locate_light(lights, query_id, targets).expect("could not resolve coordinate")
}

#[cfg(test)]
#[path = "test_day06.rs"]
mod tests;
