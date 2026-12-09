use std::error::Error;

use rstest::rstest;

use super::*;

#[test]
fn test_coord_parse_valid() {
    let cases = [
        ("1,2", Coord2D { x: 1, y: 2 }),
        ("(1,2)", Coord2D { x: 1, y: 2 }),
        ("(1, 2)", Coord2D { x: 1, y: 2 }),
        (" 1 , 2 ", Coord2D { x: 1, y: 2 }),
        ("-3,4", Coord2D { x: -3, y: 4 }),
    ];

    for (s, expected) in cases {
        assert_eq!(s.parse::<Coord2D>(), Ok(expected), "input: {s:?}");
    }
}

#[test]
fn test_coord_parse_missing_separator() {
    let cases = ["1;2", ""];

    for s in cases {
        assert_eq!(
            s.parse::<Coord2D>(),
            Err(CoordParseError::MissingSeparator(s.to_string())),
            "input: {s:?}"
        );
    }
}

#[test]
fn test_coord_parse_invalid_component() {
    // `ParseIntError` can't be constructed directly, so match on the other fields
    let cases = [
        ("(1,2", 'x', "(1"),
        ("1,2)", 'y', "2)"),
        ("((1,2))", 'x', "(1"),
        ("1,2,3", 'y', "2,3"),
    ];

    for (s, expected_axis, expected_value) in cases {
        match s.parse::<Coord2D>() {
            Err(CoordParseError::InvalidComponent { axis, value, .. }) => {
                assert_eq!(axis, expected_axis, "input: {s:?}");
                assert_eq!(value, expected_value, "input: {s:?}");
            }
            other => panic!("input: {s:?}, expected InvalidComponent, got {other:?}"),
        }
    }
}

#[test]
fn test_coord_parse_error_display() {
    let cases = [
        ("1;2", r#"missing ',' separator in "1;2""#),
        ("1,x", r#"invalid y component "x""#),
    ];

    for (s, expected) in cases {
        let err = s.parse::<Coord2D>().unwrap_err();
        assert_eq!(err.to_string(), expected, "input: {s:?}");
    }
}

#[test]
fn test_coord_parse_error_source() {
    let missing = "1;2".parse::<Coord2D>().unwrap_err();
    assert!(missing.source().is_none());

    let invalid = "x,2".parse::<Coord2D>().unwrap_err();
    let source = invalid.source().expect("InvalidComponent has a source");
    assert!(source.is::<ParseIntError>());
}

fn c(x: i32, y: i32) -> Coord2D {
    Coord2D { x, y }
}

#[rstest]
#[case::no_shift(c(1, 2), 0, 0, c(1, 2))]
#[case::x_only(c(1, 2), 3, 0, c(4, 2))]
#[case::y_only(c(1, 2), 0, -4, c(1, -2))]
#[case::both(c(-1, -2), 3, 4, c(2, 2))]
fn test_shift(#[case] coord: Coord2D, #[case] dx: i32, #[case] dy: i32, #[case] expected: Coord2D) {
    assert_eq!(coord.shift(dx, dy), expected);
}

#[rstest]
#[case::origin(c(0, 0), c(0, 0))]
#[case::right_to_down(c(1, 0), c(0, 1))]
#[case::down_to_left(c(0, 1), c(-1, 0))]
#[case::left_to_up(c(-1, 0), c(0, -1))]
#[case::up_to_right(c(0, -1), c(1, 0))]
#[case::off_axis(c(2, 3), c(-3, 2))]
fn test_rot_cw(#[case] coord: Coord2D, #[case] expected: Coord2D) {
    assert_eq!(coord.rot_cw(), expected);
}

#[rstest]
#[case::origin(c(0, 0), c(0, 0))]
#[case::right_to_up(c(1, 0), c(0, -1))]
#[case::up_to_left(c(0, -1), c(-1, 0))]
#[case::left_to_down(c(-1, 0), c(0, 1))]
#[case::down_to_right(c(0, 1), c(1, 0))]
#[case::off_axis(c(2, 3), c(3, -2))]
fn test_rot_ccw(#[case] coord: Coord2D, #[case] expected: Coord2D) {
    assert_eq!(coord.rot_ccw(), expected);
}

#[rstest]
#[case::origin(c(0, 0))]
#[case::axis(c(1, 0))]
#[case::off_axis(c(2, -3))]
fn test_rotation_round_trips(#[case] coord: Coord2D) {
    assert_eq!(coord.rot_cw().rot_ccw(), coord);
    assert_eq!(coord.rot_cw().rot_cw().rot_cw().rot_cw(), coord);
    assert_eq!(coord.rot_cw().rot_cw(), coord.rot_ccw().rot_ccw());
}

#[rstest]
#[case::origin(c(0, 0), c(0, 0))]
#[case::diagonal(c(2, 2), c(2, 2))]
#[case::off_diagonal(c(1, -2), c(-2, 1))]
fn test_transpose(#[case] coord: Coord2D, #[case] expected: Coord2D) {
    assert_eq!(coord.transpose(), expected);
    assert_eq!(expected.transpose(), coord);
}

#[rstest]
#[case::same_point(c(1, 2), c(1, 2), 0)]
#[case::horizontal(c(1, 2), c(4, 2), 3)]
#[case::vertical(c(1, 2), c(1, -2), 4)]
#[case::both_axes(c(1, 2), c(-2, 6), 7)]
fn test_manhattan(#[case] a: Coord2D, #[case] b: Coord2D, #[case] expected: i32) {
    assert_eq!(a.manhattan(b), expected);
    assert_eq!(b.manhattan(a), expected);
}

#[rstest]
#[case::same_point(c(1, 2), c(1, 2), (0, 0))]
#[case::positive(c(1, 2), c(4, 5), (3, 3))]
#[case::negative(c(1, 2), c(-2, -1), (-3, -3))]
#[case::mixed(c(1, 2), c(4, -2), (3, -4))]
fn test_slope(#[case] a: Coord2D, #[case] b: Coord2D, #[case] expected: (i32, i32)) {
    assert_eq!(slope(a, b), expected);

    let (dx, dy) = expected;
    assert_eq!(a.shift(dx, dy), b);
}

#[rstest]
#[case::same_point(c(1, 2), c(1, 2), c(1, 2))]
#[case::from_origin(c(0, 0), c(4, 6), c(2, 3))]
#[case::off_origin(c(2, -1), c(6, 5), c(4, 2))]
#[case::negative(c(-5, -2), c(-1, -8), c(-3, -5))]
#[case::straddles_origin(c(-3, 4), c(3, -4), c(0, 0))]
fn test_midpoint(#[case] a: Coord2D, #[case] b: Coord2D, #[case] expected: Coord2D) {
    assert_eq!(midpoint(a, b), Ok(expected));
    assert_eq!(midpoint(b, a), Ok(expected));
}

#[rstest]
#[case::odd_x(c(0, 0), c(1, 2))]
#[case::odd_y(c(0, 0), c(2, 1))]
#[case::odd_both(c(0, 0), c(1, 1))]
#[case::negative_odd(c(-2, 0), c(-1, 0))]
fn test_midpoint_non_integer(#[case] a: Coord2D, #[case] b: Coord2D) {
    assert_eq!(midpoint(a, b), Err(NonIntegerMidpoint { a, b }));
}

#[test]
fn test_midpoint_error_display() {
    let err = midpoint(c(0, 0), c(1, 2)).unwrap_err();
    assert_eq!(
        err.to_string(),
        "midpoint of (0, 0) and (1, 2) is not on the integer grid"
    );
}
