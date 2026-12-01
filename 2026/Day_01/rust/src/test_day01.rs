use std::collections::HashSet;

use super::*;

const SAMPLE_INPUT: &str = "\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
";

/// Reduce (ID, frequency) pairs to an unordered set of IDs.
fn id_set(entries: &[(u32, usize)]) -> HashSet<u32> {
    entries.iter().map(|&(id, _)| id).collect()
}

#[test]
fn test_most_common() {
    let gizmo_ids = GizmoList::parse(SAMPLE_INPUT).unwrap();
    let most_common = gizmo_ids.most_common(3).unwrap();

    assert_eq!(id_set(&most_common), HashSet::from([43, 57, 76]));
}

#[test]
fn test_least_common() {
    let gizmo_ids = GizmoList::parse(SAMPLE_INPUT).unwrap();
    let least_common = gizmo_ids.least_common(3).unwrap();

    assert_eq!(id_set(&least_common), HashSet::from([45, 55, 78]));
}

#[test]
fn test_part_one() {
    assert_eq!(part_one(SAMPLE_INPUT), Ok(186_276));
}

#[test]
fn test_part_two() {
    assert_eq!(part_two(SAMPLE_INPUT), Ok(193_050));
}
