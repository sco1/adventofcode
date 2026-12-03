//! Shared helpers for Rust puzzle solutions.
//!
//! Days depend on this crate through the workspace:
//!
//! ```toml
//! [dependencies]
//! helpers-rs.workspace = true
//! ```
//!
//! Refer to it in code as `helpers_rs`.

use std::{fs, path::Path};

pub mod geometry;
pub mod parsing;

/// Read the calling day's puzzle input, with surrounding whitespace trimmed.
///
/// The input is read from `puzzle_input.txt` in the folder that contains the calling crate's
/// `rust/` folder, e.g. `2015/Day_01/puzzle_input.txt` for the `2015/Day_01/rust/` crate.
///
/// This is a macro rather than a function so that `env!("CARGO_MANIFEST_DIR")` is evaluated in the
/// calling crate.
///
/// # Examples
///
/// ```no_run
/// let puzzle_input = helpers_rs::read_input!();
/// ```
///
/// # Panics
///
/// Panics if the puzzle input can't be read; see [`read_input_from`].
#[macro_export]
macro_rules! read_input {
    () => {
        $crate::read_input_from(env!("CARGO_MANIFEST_DIR"))
    };
}

/// Read the `puzzle_input.txt` beside a day's `rust/` folder, trimming surrounding whitespace.
///
/// `manifest_dir` is a day crate's manifest directory (e.g. `2015/Day_01/rust`), and the input is
/// read from its parent folder. Solutions should use [`read_input!`] rather than calling this
/// directly.
///
/// # Examples
///
/// ```no_run
/// let puzzle_input = helpers_rs::read_input_from(env!("CARGO_MANIFEST_DIR"));
/// ```
///
/// # Panics
///
/// Panics if `manifest_dir` has no parent or the puzzle input can't be read. The panic is reported
/// at the caller's location, so the failing day is identified.
#[track_caller]
pub fn read_input_from(manifest_dir: &str) -> String {
    let path = Path::new(manifest_dir)
        .parent()
        .expect("manifest dir has a parent")
        .join("puzzle_input.txt");

    // Match rather than unwrap so the panic stays in the `#[track_caller]` function
    match fs::read_to_string(&path) {
        Ok(puzzle_input) => puzzle_input.trim().to_string(),
        Err(e) => panic!("Could not read {}: {e}", path.display()),
    }
}
