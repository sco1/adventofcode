use std::collections::HashMap;

use helpers_rs::geometry::{Coord2D, NonIntegerMidpoint, midpoint};
use petgraph::{
    graphmap::DiGraphMap,
    visit::{DfsPostOrder, Reversed},
};
use thiserror::Error;

use crate::{Spec, SpecParseError, parse_location_instructions};

fn build_graph<'a>(specs: &HashMap<&'a str, Spec<'a>>) -> DiGraphMap<&'a str, ()> {
    let mut g = DiGraphMap::new();
    for (&node, spec) in specs {
        // Explicitly add so nodes are present if they don't have incoming edges
        g.add_node(node);
        g.extend(spec.deps().iter().map(|&dep| (dep, node)));
    }

    g
}

/// The error returned when a target location can't be resolved.
#[derive(Debug, Error, PartialEq, Eq)]
pub enum ResolveError {
    /// The location instructions could not be parsed.
    #[error(transparent)]
    Parse(#[from] SpecParseError),

    /// The target has no instruction of its own.
    #[error("target {0:?} does not appear in the location instructions")]
    UnknownTarget(String),

    /// A location the target depends on is referenced but never defined.
    #[error("location {0:?} is referenced but never defined")]
    UndefinedNode(String),

    /// A dependency was needed before it was resolved, which implies a dependency cycle.
    #[error("location {0:?} was needed before it was resolved; the instructions may be cyclic")]
    Unresolved(String),

    /// A `between` instruction resolved to a point off the integer grid.
    #[error(transparent)]
    Midpoint(#[from] NonIntegerMidpoint),
}

/// Locate the target based on the location instructions provided by `raw_instructions`.
///
/// Only the instructions the target depends on are resolved. Where a location is defined more
/// than once, the last definition is used.
pub fn find_target(raw_instructions: &str, target: &str) -> Result<Coord2D, ResolveError> {
    let specs = parse_location_instructions(raw_instructions)?;
    if !specs.contains_key(target) {
        return Err(ResolveError::UnknownTarget(target.to_string()));
    }

    // Walking the reversed graph from the target visits only the target's dependencies, so it can
    // function as an ancestor walk
    // post-order emits its node after all of its decendents have been emitted
    let g = build_graph(&specs);
    let mut dfs = DfsPostOrder::new(Reversed(&g), target);

    let mut resolved: HashMap<&str, Coord2D> = HashMap::new();
    while let Some(node) = dfs.next(Reversed(&g)) {
        let spec = *specs
            .get(node)
            .ok_or_else(|| ResolveError::UndefinedNode(node.to_string()))?;

        let lookup = |node: &str| {
            resolved
                .get(node)
                .copied()
                .ok_or_else(|| ResolveError::Unresolved(node.to_string()))
        };

        let coord = match spec {
            Spec::Location(coord) => coord,
            Spec::Offset { reference, dx, dy } => lookup(reference)?.shift(dx, dy),
            Spec::Between([a, b]) => midpoint(lookup(a)?, lookup(b)?)?,
        };
        resolved.insert(node, coord);
    }

    Ok(resolved[target])
}

#[cfg(test)]
#[path = "graph_tests.rs"]
mod tests;
