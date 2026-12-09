use std::collections::HashSet;

use super::*;
use crate::test_fixtures::{SAMPLE_INPUT, truth_spec};

#[test]
fn test_build_graph() {
    let g = build_graph(&truth_spec());

    let truth_nodes = HashSet::from(["A", "B", "C", "E", "G", "SHOVEL", "F", "D", "H"]);
    #[rustfmt::skip]
    let truth_edges = HashSet::from([
        ("A", "B"), ("B", "D"), ("C", "SHOVEL"), ("D", "C"), ("E", "D"), ("H", "G"), ("F", "SHOVEL"),
    ]);

    assert_eq!(g.nodes().collect::<HashSet<_>>(), truth_nodes);
    assert_eq!(
        g.all_edges()
            .map(|(a, b, ())| (a, b))
            .collect::<HashSet<_>>(),
        truth_edges
    );
}

#[test]
fn test_find_target() {
    assert_eq!(
        find_target(SAMPLE_INPUT, "SHOVEL"),
        Ok(Coord2D { x: 10185, y: 13797 })
    );
}
