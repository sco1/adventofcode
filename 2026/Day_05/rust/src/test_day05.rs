use rstest::rstest;

use super::*;

const SAMPLE_INPUT: &str = "[9] [*9] [/2] [1->9] [oct] [bksp]";

#[test]
fn test_button_parse() {
    let truth = vec![
        Button::Append("9".to_string()),
        Button::Multiply(9),
        Button::Divide(NonZeroU64::new(2).unwrap()),
        Button::Replace {
            old: "1".to_string(),
            new: "9".to_string(),
        },
        Button::Octal,
        Button::Backspace,
    ];
    assert_eq!(parse_buttons(SAMPLE_INPUT), Ok(truth));
}

#[rstest]
#[case::no_brackets("9")]
#[case::unpaired_bracket("[9")]
#[case::zero_divisor("[/0]")]
#[case::bad_factor("[*x]")]
#[case::empty_replacement("[1->]")]
#[case::unknown("[foo]")]
#[case::empty("[]")]
fn test_button_parse_invalid(#[case] raw: &str) {
    assert!(raw.parse::<Button>().is_err());
}

fn b(raw: &str) -> Button {
    raw.parse().unwrap()
}

#[rstest]
#[case::append("[3]", 0, "3")]
#[case::append_again("[3]", 3, "33")]
#[case::append_leading_zeros("[007]", 0, "007")]
#[case::mult_zero("[*11]", 0, "0")]
#[case::mult("[*11]", 123, "1353")]
#[case::div("[/7]", 118, "16")]
#[case::div_again("[/7]", 16, "2")]
#[case::repl_zero("[0->8]", 0, "8")]
#[case::repl_all("[1->8]", 101, "808")]
#[case::repl_leading_zero("[1->0]", 10, "00")]
#[case::oct("[oct]", 123, "173")]
#[case::oct_again("[oct]", 173, "255")]
#[case::oct_zero("[oct]", 0, "0")]
#[case::bksp("[bksp]", 26, "2")]
#[case::bksp_single("[bksp]", 2, "0")]
#[case::bksp_zero("[bksp]", 0, "0")]
fn test_apply(#[case] button: &str, #[case] value: u64, #[case] expected: &str) {
    assert_eq!(b(button).apply(value), expected);
}

#[test]
#[should_panic(expected = "overflowed")]
fn test_mult_overflow() {
    b("[*2]").apply(u64::MAX);
}

#[test]
fn test_sum_combinations() {
    assert_eq!(part_one(SAMPLE_INPUT), 4268);
}

#[test]
fn test_screen_truncation() {
    let fm = FancyMicrowave {
        buttons: vec![],
        screen_size: Some(4),
    };
    assert_eq!(fm.press(&b("[*2]"), 8192), None);
    assert_eq!(fm.press(&b("[*2]"), 4096), Some(8192));
}

#[test]
fn test_most_combinations() {
    assert_eq!(part_two(SAMPLE_INPUT), 35_332_647);
}
