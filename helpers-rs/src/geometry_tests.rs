use std::error::Error;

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
