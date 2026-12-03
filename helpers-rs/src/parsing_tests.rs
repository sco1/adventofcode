use std::collections::HashSet;

use super::*;

const SAMPLE_MAP: &str = "\
#.>
...
.#.";

#[test]
fn test_parse_map_objects() {
    let objects: Vec<_> = parse_map_objects(SAMPLE_MAP, Coord2D::default(), '.').collect();
    let expected = [
        (Coord2D { x: 0, y: 0 }, '#'),
        (Coord2D { x: 2, y: 0 }, '>'),
        (Coord2D { x: 1, y: 2 }, '#'),
    ];

    assert_eq!(objects, expected);
}

#[test]
fn test_parse_map_objects_offset_origin() {
    let objects: Vec<_> = parse_map_objects(SAMPLE_MAP, Coord2D { x: 1, y: -1 }, '.').collect();
    let expected = [
        (Coord2D { x: 1, y: -1 }, '#'),
        (Coord2D { x: 3, y: -1 }, '>'),
        (Coord2D { x: 2, y: 1 }, '#'),
    ];

    assert_eq!(objects, expected);
}

#[test]
fn test_parse_map_objects_crlf() {
    let objects: Vec<_> = parse_map_objects("#.\r\n.#", Coord2D::default(), '.').collect();
    let expected = [(Coord2D { x: 0, y: 0 }, '#'), (Coord2D { x: 1, y: 1 }, '#')];

    assert_eq!(objects, expected);
}

#[test]
fn test_parse_hashed_map() {
    let coords = parse_hashed_map(SAMPLE_MAP, '#', Coord2D::default());
    let expected = HashSet::from([Coord2D { x: 0, y: 0 }, Coord2D { x: 1, y: 2 }]);

    assert_eq!(coords, expected);
}

#[test]
fn test_parse_hashed_map_offset_origin() {
    let coords = parse_hashed_map(SAMPLE_MAP, '#', Coord2D { x: -2, y: 3 });
    let expected = HashSet::from([Coord2D { x: -2, y: 3 }, Coord2D { x: -1, y: 5 }]);

    assert_eq!(coords, expected);
}

#[test]
fn test_parse_hashed_map_custom_marker() {
    let coords = parse_hashed_map(SAMPLE_MAP, '.', Coord2D::default());

    assert_eq!(coords.len(), 6);
    assert!(coords.contains(&Coord2D { x: 1, y: 0 }));
    assert!(!coords.contains(&Coord2D { x: 0, y: 0 }));
}

#[test]
fn test_parse_hashed_map_empty() {
    assert!(parse_hashed_map("", '#', Coord2D::default()).is_empty());
}
