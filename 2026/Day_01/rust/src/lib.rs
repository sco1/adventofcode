//! Advent of Code 2026, Day 1.

use std::collections::HashMap;

/// Distinct gizmo IDs, ranked by how often each appears.
#[derive(Debug, Clone)]
struct GizmoList {
    /// Distinct `(ID, frequency)` pairs, sorted by ascending frequency, then ascending ID.
    ranked: Vec<(u32, usize)>,
}

impl GizmoList {
    /// Build a `GizmoList` by counting each ID and ranking by frequency.
    fn new(ids: Vec<u32>) -> Self {
        let mut frequencies = HashMap::new();

        for &id in &ids {
            *frequencies.entry(id).or_insert(0) += 1;
        }

        let mut ranked: Vec<(u32, usize)> = frequencies
            .iter()
            .map(|(&id, &count)| (id, count))
            .collect();

        ranked.sort_by(|(id_a, count_a), (id_b, count_b)| {
            count_a.cmp(count_b).then_with(|| id_a.cmp(id_b))
        });

        Self { ranked }
    }

    /// Parse the provided raw gizmo IDs into a new GizmoList.
    ///
    /// Raw IDs are assumed to be a string of newline-delimited integers. Surrounding whitespace
    /// is trimmed and blank lines are skipped.
    ///
    /// # Errors
    /// Returns an error naming the 1-based line number if a non-blank line is not a valid `u32`.
    fn parse(raw_ids: &str) -> Result<Self, String> {
        let ids = raw_ids
            .lines()
            .enumerate()
            .filter_map(|(idx, line)| {
                let line = line.trim();
                if line.is_empty() {
                    None
                } else {
                    Some(
                        line.parse::<u32>()
                            .map_err(|e| format!("invalid integer on line {}: {e}", idx + 1)),
                    )
                }
            })
            .collect::<Result<Vec<_>, _>>()?;

        Ok(Self::new(ids))
    }

    /// Check that `n` IDs can be taken from the ranked list.
    ///
    /// # Errors
    /// Returns an error if `n` is zero or exceeds the number of distinct IDs.
    fn validate_n(&self, n: usize) -> Result<(), String> {
        if n == 0 {
            return Err("n must be greater than zero".to_string());
        }

        if n > self.ranked.len() {
            return Err(format!(
                "requested {n} values, but there are only {} distinct IDs",
                self.ranked.len()
            ));
        }

        Ok(())
    }

    /// Return the n least-common IDs as (ID, frequency) pairs.
    ///
    /// Pairs are ordered from least to most common. Ties in frequency are broken by smaller ID
    /// first.
    ///
    /// # Errors
    /// Returns an error if `n` is zero or exceeds the number of distinct IDs.
    fn least_common(&self, n: usize) -> Result<Vec<(u32, usize)>, String> {
        self.validate_n(n)?;

        Ok(self.ranked.iter().take(n).copied().collect())
    }

    /// Return the n most-common IDs as (ID, frequency) pairs.
    ///
    /// Pairs are ordered from most to least common. Ties in frequency are broken by larger ID
    /// first.
    ///
    /// # Errors
    /// Returns an error if `n` is zero or exceeds the number of distinct IDs.
    fn most_common(&self, n: usize) -> Result<Vec<(u32, usize)>, String> {
        self.validate_n(n)?;

        Ok(self.ranked.iter().rev().take(n).copied().collect())
    }
}

/// Multiply together the IDs of the provided (ID, frequency) pairs.
///
/// NOTE: An empty slice yields `1`;
///
/// # Errors
/// Returns an error if the product overflows `u32`.
fn id_prod(entries: &[(u32, usize)]) -> Result<u32, String> {
    entries.iter().try_fold(1_u32, |prod, &(id, _)| {
        prod.checked_mul(id)
            .ok_or_else(|| "product overflowed u32".to_string())
    })
}

/// Return the product of the three most common gizmo IDs.
///
/// The input is a string of newline-delimited integer IDs. When frequencies tie, larger IDs are
/// treated as more common.
///
/// # Examples
/// ```
/// let ids = "1\n2\n2\n3\n3\n3\n4\n4\n4\n4\n";
/// assert_eq!(y2026_d01::part_one(ids), Ok(4 * 3 * 2));
/// ```
///
/// # Errors
/// Returns an error if:
/// * A non-blank line is not a valid `u32`
/// * There are fewer than three distinct IDs
/// * The product overflows `u32`
pub fn part_one(puzzle_input: &str) -> Result<u32, String> {
    let gizmo_ids = GizmoList::parse(puzzle_input)?;
    let most_common = gizmo_ids.most_common(3)?;

    id_prod(&most_common)
}

/// Return the product of the three least common gizmo IDs.
///
/// The input is a string of newline-delimited integer IDs. When frequencies tie, smaller IDs are
/// treated as less common.
///
/// # Examples
/// ```
/// let ids = "1\n2\n2\n3\n3\n3\n4\n4\n4\n4\n";
/// assert_eq!(y2026_d01::part_two(ids), Ok(1 * 2 * 3));
/// ```
///
/// # Errors
/// Returns an error if:
/// * A non-blank line is not a valid `u32`
/// * There are fewer than three distinct IDs
/// * The product overflows `u32`
pub fn part_two(puzzle_input: &str) -> Result<u32, String> {
    let gizmo_ids = GizmoList::parse(puzzle_input)?;
    let least_common = gizmo_ids.least_common(3)?;

    id_prod(&least_common)
}

#[cfg(test)]
#[path = "test_day01.rs"]
mod tests;
