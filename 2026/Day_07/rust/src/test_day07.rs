use rstest::rstest;

use super::*;
use crate::test_fixtures::{SAMPLE_INPUT, truth_spec};

#[rstest]
#[case::location(
    "A is at 10606,13707",
    "A",
    Spec::Location(Coord2D { x: 10606, y: 13707 })
)]
#[case::offset(
    "B is +17,-161 from A",
    "B",
    Spec::Offset { reference: "A", dx: 17, dy: -161 }
)]
#[case::between("SHOVEL is between F and C", "SHOVEL", Spec::Between(["F", "C"]))]
fn test_parse_spec(#[case] raw: &str, #[case] loc: &str, #[case] truth_spec: Spec) {
    assert_eq!(
        parse_location_instructions(raw).unwrap(),
        HashMap::from([(loc, truth_spec)])
    );
}

#[test]
fn test_parse_unknown_raises() {
    assert_eq!(
        parse_location_instructions("Beep bop boop").err(),
        Some(SpecParseError::UnknownSpec("Beep bop boop".to_string()))
    );
}

#[test]
fn test_parse_puzzle_input() {
    assert_eq!(
        parse_location_instructions(SAMPLE_INPUT).unwrap(),
        truth_spec()
    );
}
