use super::*;
use crate::test_fixtures::SAMPLE_INPUT;

#[test]
fn test_resolve_target() {
    assert_eq!(
        resolve_target(SAMPLE_INPUT, "SHOVEL"),
        Ok(Coord2D { x: 10185, y: 13797 })
    );
}
