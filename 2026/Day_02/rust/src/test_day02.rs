use super::*;

#[test]
fn test_waypoint_try_from() {
    let cases = [
        ('r', Waypoint::Red),
        ('o', Waypoint::Orange),
        ('y', Waypoint::Yellow),
        ('g', Waypoint::Green),
        ('b', Waypoint::Blue),
        ('v', Waypoint::Violet),
    ];
    for (c, expected) in cases {
        assert_eq!(Waypoint::try_from(c), Ok(expected), "char: {c:?}");
    }
}

#[test]
fn test_waypoint_try_from_invalid() {
    assert_eq!(Waypoint::try_from('z'), Err('z'));
}

#[test]
#[should_panic(expected = "Unknown waypoint")]
fn test_part_one_invalid_panics() {
    part_one("z");
}

const PART_ONE_CASES: &[(&str, u32)] = &[
    ("o", 1),
    ("ob", 4),
    ("obb", 10),
    ("obbv", 11),
    ("obbvb", 16),
    ("roygbv", 11),
    ("vbgyor", 30),
    ("vvvvvv", 35),
];

#[test]
fn test_part_one() {
    for &(program, truth_dist) in PART_ONE_CASES {
        assert_eq!(part_one(program), truth_dist, "program: {program:?}");
    }
}

const PART_TWO_CASES: &[(&str, u32)] = &[
    ("rybryb", 32),
    ("vrvbvg", 33),
    ("groovyyoyo", 55),
    ("roygbvroygbvroygbv", 103),
];

#[test]
fn test_part_two() {
    for &(program, truth_dist) in PART_TWO_CASES {
        assert_eq!(part_two(program), truth_dist, "program: {program:?}");
    }
}
