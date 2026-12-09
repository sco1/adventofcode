use std::collections::HashSet;

use rstest::rstest;

use super::*;

const SAMPLE_INPUT: &str = "\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3";

fn edge_set(g: &UnGraphMap<u32, ()>) -> HashSet<(u32, u32)> {
    g.all_edges().map(|(a, b, ())| (a, b)).collect()
}

#[test]
fn test_manual_parse() {
    #[rustfmt::skip]
    let truth = UnGraphMap::<u32, ()>::from_edges([
        (7, 8),
        (6, 9), (6, 8),
        (1, 4), (1, 6),
        (5, 7), (5, 6), (5, 2),
        (9, 2), (9, 4),
        (3, 1),
        (8, 3),
    ]);
    let parsed = parse_light_manual(SAMPLE_INPUT).unwrap();
    assert_eq!(edge_set(&parsed), edge_set(&truth));
    assert_eq!(parsed.node_count(), 9);
}

#[rstest]
#[case::no_separator("7,8", "7,8")]
#[case::blank_line("7-8\n\n6-9", "")]
fn test_missing_separator(#[case] raw: &str, #[case] expected_line: &str) {
    assert_eq!(
        parse_light_manual(raw).err(),
        Some(ManualParseError::MissingSeparator(
            expected_line.to_string()
        ))
    );
}

#[rstest]
#[case::empty_connections("7-", "")]
#[case::trailing_comma("7-8,", "")]
#[case::non_numeric("x-8", "x")]
#[case::negative_source("-1-8", "")]
#[case::extra_separator("7-8-9", "8-9")]
fn test_invalid_light(#[case] raw: &str, #[case] expected_value: &str) {
    match parse_light_manual(raw).err() {
        Some(ManualParseError::InvalidLight { val, .. }) => assert_eq!(val, expected_value),
        other => panic!("expected InvalidLight, got {other:?}"),
    }
}

#[test]
fn test_part_one() {
    let grid = parse_light_manual(SAMPLE_INPUT).unwrap();
    assert_eq!(find_center_node(&grid).unwrap(), 6)
}
