use std::collections::HashSet;

use helpers_rs::geometry::Coord2D;
use itertools::Itertools;

fn corner_candidates(a: Coord2D, c: Coord2D, grid_aligned: bool) -> Option<(Coord2D, Coord2D)> {
    if grid_aligned {
        let width = (c.x - a.x).abs();
        let height = (c.y - a.y).abs();

        if width != height {
            return None;
        }

        let b = Coord2D { x: a.x, y: c.y };
        let d = Coord2D { x: c.x, y: a.y };
        Some((b, d))
    } else {
        let b_x = (a.x + c.x) - (c.y - a.y);
        let b_y = (a.y + c.y) + (c.x - a.x);

        let d_x = (a.x + c.x) + (c.y - a.y);
        let d_y = (a.y + c.y) - (c.x - a.x);

        if [b_x, b_y, d_x, d_y].iter().any(|n| n % 2 != 0) {
            return None;
        }

        let b = Coord2D {
            x: b_x / 2,
            y: b_y / 2,
        };
        let d = Coord2D {
            x: d_x / 2,
            y: d_y / 2,
        };
        Some((b, d))
    }
}

fn count_squares(coords: &HashSet<Coord2D>, grid_aligned: bool) -> usize {
    let mut seen: HashSet<[Coord2D; 4]> = HashSet::new();
    for [a, c] in coords.iter().copied().array_combinations() {
        let Some((b, d)) = corner_candidates(a, c, grid_aligned) else {
            continue;
        };

        if coords.contains(&b) && coords.contains(&d) {
            let mut square = [a, b, c, d];
            square.sort_unstable();
            seen.insert(square);
        }
    }

    seen.len()
}

pub fn part_one(coords: &HashSet<Coord2D>) -> usize {
    count_squares(coords, true)
}

pub fn part_two(coords: &HashSet<Coord2D>) -> usize {
    count_squares(coords, false)
}

#[cfg(test)]
#[path = "test_day03.rs"]
mod tests;
