use helpers_rs::parsing::parse_hashed_map;
use rstest::rstest;

use super::*;

const ONE_GRID_ALIGNED_SQUARE_A: &str = "\
#...#
.....
.....
.....
#...#";

const ONE_GRID_ALIGNED_SQUARE_B: &str = "\
.#..#
.....
.....
.#..#
.....";

const ONE_GRID_ALIGNED_SQUARE_C: &str = "\
.....
.....
.##..
.##..
.....";

const ONE_GRID_ALIGNED_SQUARE_D: &str = "\
#.###
.##.#
##.##
.#.#.
.##.#";

const TWO_GRID_ALIGNED_SQUARES_A: &str = "\
#..#
.##.
.##.
#..#";

const TWO_GRID_ALIGNED_SQUARES_B: &str = "\
#...#
.....
..#.#
.....
#.#.#";

const TWO_GRID_ALIGNED_SQUARES_C: &str = "\
#...#..
.......
..#...#
.......
#...#..
.......
..#...#";

const TWO_GRID_ALIGNED_SQUARES_D: &str = "\
.##..
.##.#
.....
#.##.
..##.";

const FIVE_GRID_ALIGNED_SQUARES: &str = "\
#.#.#
.....
#.#.#
.....
#.#.#";

const THIRTY_GRID_ALIGNED_SQUARES: &str = "\
#####
#####
#####
#####
#####";

#[rstest]
#[case::one_grid_aligned_square_a(ONE_GRID_ALIGNED_SQUARE_A, 1)]
#[case::one_grid_aligned_square_b(ONE_GRID_ALIGNED_SQUARE_B, 1)]
#[case::one_grid_aligned_square_c(ONE_GRID_ALIGNED_SQUARE_C, 1)]
#[case::one_grid_aligned_square_d(ONE_GRID_ALIGNED_SQUARE_D, 1)]
#[case::two_grid_aligned_squares_a(TWO_GRID_ALIGNED_SQUARES_A, 2)]
#[case::two_grid_aligned_squares_b(TWO_GRID_ALIGNED_SQUARES_B, 2)]
#[case::two_grid_aligned_squares_c(TWO_GRID_ALIGNED_SQUARES_C, 2)]
#[case::two_grid_aligned_squares_d(TWO_GRID_ALIGNED_SQUARES_D, 2)]
#[case::five_grid_aligned_squares(FIVE_GRID_ALIGNED_SQUARES, 5)]
#[case::thirty_grid_aligned_squares(THIRTY_GRID_ALIGNED_SQUARES, 30)]
fn test_grid_aligned_square_count(#[case] tree_map: &str, #[case] truth_count: usize) {
    let tree_coords = parse_hashed_map(tree_map, '#', Coord2D::default());
    assert_eq!(count_squares(&tree_coords, true), truth_count);
}

const ONE_SQUARE_A: &str = "\
#...#
.....
.....
.....
#...#";

const ONE_SQUARE_B: &str = "\
.#...
....#
.....
#....
...#.";

const ONE_SQUARE_C: &str = "\
..#..
.....
#...#
.....
..#..";

const ONE_SQUARE_D: &str = "\
....#..
.......
#......
.......
......#
.......
..#....";

const FIVE_SQUARES: &str = "\
#.###
.##.#
##.##
.#.#.
.##.#";

const SIX_SQUARES_A: &str = "\
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#";

const SIX_SQUARES_B: &str = "\
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..";

const ONENINESIX_SQUARES: &str = "\
#######
#######
#######
#######
#######
#######
#######";

#[rstest]
#[case::one_square_a(ONE_SQUARE_A, 1)]
#[case::one_square_b(ONE_SQUARE_B, 1)]
#[case::one_square_c(ONE_SQUARE_C, 1)]
#[case::one_square_d(ONE_SQUARE_D, 1)]
#[case::five_squares(FIVE_SQUARES, 5)]
#[case::six_squares_a(SIX_SQUARES_A, 6)]
#[case::six_squares_b(SIX_SQUARES_B, 6)]
#[case::oneninesix_squares(ONENINESIX_SQUARES, 196)]
fn test_square_count(#[case] tree_map: &str, #[case] truth_count: usize) {
    let tree_coords = parse_hashed_map(tree_map, '#', Coord2D::default());
    assert_eq!(count_squares(&tree_coords, false), truth_count);
}
