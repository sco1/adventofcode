use std::collections::BTreeMap;

use helpers_rs::geometry::Coord2D;
use num_rational::Rational64;
use thiserror::Error;

use crate::{Spec, SpecParseError, parse_instruction_list};

#[derive(Debug, Clone, PartialEq, Eq)]
struct Equation {
    // column → coefficient, non-zero entries only
    // BTreeMap over HashMap just so we get a deterministic order for test/debug
    coeffs: BTreeMap<usize, Rational64>,
    rhs: Rational64,
}

impl Equation {
    /// Divide the whole equation by `divisor`.
    fn scale_down(&mut self, divisor: Rational64) {
        for coeff in self.coeffs.values_mut() {
            *coeff /= divisor;
        }
        self.rhs /= divisor;
    }

    /// Subtract `factor` times `other` from this equation, dropping any coefficient that cancels.
    fn subtract_scaled(&mut self, factor: Rational64, other: &Equation) {
        for (&col, &coeff) in &other.coeffs {
            let entry = self.coeffs.entry(col).or_insert(Rational64::ZERO);
            *entry -= factor * coeff;
            if *entry == Rational64::ZERO {
                self.coeffs.remove(&col);
            }
        }
        self.rhs -= factor * other.rhs;
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Axis {
    X,
    Y,
}

impl Axis {
    fn pick(self, x: i32, y: i32) -> i32 {
        match self {
            Axis::X => x,
            Axis::Y => y,
        }
    }
}

/// Build the linear equations relating every named location along a single axis.
///
/// Returns one equation per instruction, in input order, along with the location names sorted
/// alphabetically; a location's column in the equations is its index in the names.
fn build_system<'a>(specs: &[(&'a str, Spec<'a>)], axis: Axis) -> (Vec<Equation>, Vec<&'a str>) {
    // Every name gets a symbol, including names that are only ever referenced by another
    // instruction
    let mut names: Vec<&str> = specs
        .iter()
        .flat_map(|(loc, spec)| std::iter::once(*loc).chain(spec.deps().iter().copied()))
        .collect();
    names.sort_unstable(); // dedup drops consecutive items, so names needs to be sorted to work
    names.dedup();

    let col = |name: &str| {
        names
            .binary_search(&name)
            .expect("every name was collected")
    };

    let equations = specs
        .iter()
        .map(|&(loc, spec)| {
            // Use the BTree to accumulate any self-referencing terms
            let mut terms: BTreeMap<usize, i64> = BTreeMap::new();
            let mut add = |name: &str, coeff: i64| *terms.entry(col(name)).or_insert(0) += coeff;

            let rhs = match spec {
                // L = x  ->  L = x
                Spec::Location(coord) => {
                    add(loc, 1);
                    axis.pick(coord.x, coord.y)
                }
                // L = R + d  ->  L - R = d
                Spec::Offset { reference, dx, dy } => {
                    add(loc, 1);
                    add(reference, -1);
                    axis.pick(dx, dy)
                }
                // L = (A + B) / 2  ->  2L - A - B = 0
                Spec::Between([a, b]) => {
                    add(loc, 2);
                    add(a, -1);
                    add(b, -1);
                    0
                }
            };

            Equation {
                coeffs: terms
                    .into_iter()
                    .filter(|&(_, coeff)| coeff != 0)
                    .map(|(col, coeff)| (col, Rational64::from_integer(coeff)))
                    .collect(),
                rhs: Rational64::from_integer(rhs.into()),
            }
        })
        .collect();

    (equations, names)
}

/// Reduce the equations to reduced row echelon form using Gauss-Jordan elimination.
///
/// Returns, for each of the `n_cols` columns, the index of the row whose pivot is in that column,
/// or `None` for a free column. Each pivot row has a coefficient of 1 in its pivot column, and no
/// other row has a coefficient in that column.
fn eliminate(equations: &mut [Equation], n_cols: usize) -> Vec<Option<usize>> {
    let mut pivot_rows = vec![None; n_cols];
    let mut next_row = 0;

    for col in 0..n_cols {
        // Rows above `next_row` already hold pivots, so only search the rest
        let Some(found) =
            (next_row..equations.len()).find(|&row| equations[row].coeffs.contains_key(&col))
        else {
            continue;
        };
        equations.swap(next_row, found);

        let pivot = equations[next_row].coeffs[&col];
        equations[next_row].scale_down(pivot);

        // Clone so the pivot row can be read while the other rows are modified
        let pivot_eq = equations[next_row].clone();
        for (row, eq) in equations.iter_mut().enumerate() {
            if row == next_row {
                continue;
            }
            if let Some(&factor) = eq.coeffs.get(&col) {
                eq.subtract_scaled(factor, &pivot_eq);
            }
        }

        pivot_rows[col] = Some(next_row);
        next_row += 1;
    }

    pivot_rows
}

/// Solve for the `target` location's coordinate component along the specified `axis`.
///
/// The full system of instructions is solved at once, so locations can be determined from any
/// combination of instructions. The system as a whole may be underdetermined; only the target is
/// required to be fully determined.
fn solve_axis(specs: &[(&str, Spec)], axis: Axis, target: &str) -> Result<i32, SolveError> {
    let (mut equations, names) = build_system(specs, axis);
    let target_col = names
        .binary_search(&target)
        .map_err(|_| SolveError::UnknownTarget(target.to_string()))?;

    let pivot_rows = eliminate(&mut equations, names.len());

    // Elimination leaves `0 = c` for any instruction that conflicts with the others
    if equations
        .iter()
        .any(|eq| eq.coeffs.is_empty() && eq.rhs != Rational64::ZERO)
    {
        return Err(SolveError::Contradiction { axis });
    }

    // Any column left in the target's row besides its own pivot is a free variable, and a target
    // without a pivot is free itself
    let Some(row) = pivot_rows[target_col].map(|row| &equations[row]) else {
        return Err(SolveError::Undetermined {
            target: target.to_string(),
            axis,
            free: vec![target.to_string()],
        });
    };
    if row.coeffs.len() > 1 {
        let free = row
            .coeffs
            .keys()
            .filter(|&&col| col != target_col)
            .map(|&col| names[col].to_string())
            .collect();
        return Err(SolveError::Undetermined {
            target: target.to_string(),
            axis,
            free,
        });
    }

    // Intermediate locations may land on half-coordinates, but the target itself must not
    let value = row.rhs;
    if !value.is_integer() {
        return Err(SolveError::Fractional {
            target: target.to_string(),
            axis,
            value,
        });
    }

    i32::try_from(value.to_integer()).map_err(|_| SolveError::OutOfRange {
        target: target.to_string(),
        axis,
        value: value.to_integer(),
    })
}

/// The error returned when a target location can't be solved for.
#[derive(Debug, Error, PartialEq, Eq)]
pub enum SolveError {
    /// The location instructions could not be parsed.
    #[error(transparent)]
    Parse(#[from] SpecParseError),

    /// The target does not appear in any instruction.
    #[error("target {0:?} does not appear in the location instructions")]
    UnknownTarget(String),

    /// The instructions contradict each other along `axis`.
    #[error("the location instructions contradict each other along the {axis:?} axis")]
    Contradiction { axis: Axis },

    /// The instructions do not uniquely determine the target along `axis`.
    #[error("target {target:?} is not determined along the {axis:?} axis; it depends on {free:?}")]
    Undetermined {
        target: String,
        axis: Axis,
        free: Vec<String>,
    },

    /// The target's coordinate along `axis` is not an integer.
    #[error("target {target:?} resolved to a fractional {axis:?} coordinate: {value}")]
    Fractional {
        target: String,
        axis: Axis,
        value: Rational64,
    },

    /// The target's coordinate along `axis` does not fit in an `i32`.
    #[error("target {target:?} resolved to an out of range {axis:?} coordinate: {value}")]
    OutOfRange {
        target: String,
        axis: Axis,
        value: i64,
    },
}

/// Locate the target using every instruction provided by `raw_instructions`.
///
/// Unlike [`find_target`](crate::find_target), all instructions are retained, including duplicate
/// definitions, and each is treated as a linear equation rather than a one-way assignment. The x
/// and y components are independent, so each is solved as a separate system.
pub fn resolve_target(raw_instructions: &str, target: &str) -> Result<Coord2D, SolveError> {
    let specs = parse_instruction_list(raw_instructions)?;

    Ok(Coord2D {
        x: solve_axis(&specs, Axis::X, target)?,
        y: solve_axis(&specs, Axis::Y, target)?,
    })
}

#[cfg(test)]
#[path = "linear_tests.rs"]
mod tests;
