use std::collections::HashMap;

use helpers_rs::geometry::Coord2D;

use crate::Spec;

pub(crate) const SAMPLE_INPUT: &str = "\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B";

/// The specs described by `SAMPLE_INPUT`.
pub(crate) fn truth_spec() -> HashMap<&'static str, Spec<'static>> {
    #[rustfmt::skip]
    let specs = HashMap::from([
        ("A", Spec::Location(Coord2D { x: 10606, y: 13707 })),
        ("B", Spec::Offset { reference: "A", dx: 17, dy: -161 }),
        ("C", Spec::Offset { reference: "D", dx: -91, dy: 60 }),
        ("E", Spec::Location(Coord2D { x: 10379, y: 13888 })),
        ("G", Spec::Offset { reference: "H", dx: 0, dy: 0 }),
        ("SHOVEL", Spec::Between(["F", "C"])),
        ("F", Spec::Location(Coord2D { x: 9960, y: 13817 })),
        ("D", Spec::Between(["E", "B"])),
    ]);

    specs
}
