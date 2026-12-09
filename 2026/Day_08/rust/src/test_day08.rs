use rstest::rstest;

use super::*;

const SAMPLE_INPUT: &str = "\
Seed: abcde
Password start: 60
Password length: 8
";

fn truth_spec() -> PasswordSpec {
    PasswordSpec {
        seed: "abcde".to_string(),
        start: 60,
        length: 8,
    }
}

#[test]
fn test_spec_parse() {
    assert_eq!(SAMPLE_INPUT.parse(), Ok(truth_spec()));
}

#[test]
fn test_spec_enhanced() {
    let enhanced = truth_spec().with_enhanced_security();
    assert_eq!(enhanced.start, 100_000_000_000_060);
    assert_eq!(enhanced.seed, "abcde");
    assert_eq!(enhanced.length, 8);
}

#[rstest]
#[case::too_few_lines("Seed: abcde\nPassword start: 60", SpecParseError::MissingLines(2))]
#[case::no_separator(
    "Seed abcde\nPassword start: 60\nPassword length: 8",
    SpecParseError::MissingSeparator("Seed abcde".to_string())
)]
#[case::non_ascii(
    "Seed: abcdé\nPassword start: 60\nPassword length: 8",
    SpecParseError::NonAsciiSeed("abcdé".to_string())
)]
fn test_spec_parse_errors(#[case] raw: &str, #[case] expected: SpecParseError) {
    assert_eq!(raw.parse::<PasswordSpec>(), Err(expected));
}

#[rstest]
#[case::bad_start("Seed: abcde\nPassword start: x\nPassword length: 8", "start", "x")]
#[case::bad_length("Seed: abcde\nPassword start: 60\nPassword length: -8", "length", "-8")]
fn test_spec_parse_invalid_int(
    #[case] raw: &str,
    #[case] expected_field: &str,
    #[case] expected_value: &str,
) {
    match raw.parse::<PasswordSpec>() {
        Err(SpecParseError::InvalidInt { field, value, .. }) => {
            assert_eq!(field, expected_field);
            assert_eq!(value, expected_value);
        }
        other => panic!("expected InvalidInt, got {other:?}"),
    }
}
#[test]
fn test_build_password() {
    assert_eq!(build_password(&truth_spec()), "dceacbed");
}

#[test]
#[should_panic(expected = "start is 1-indexed")]
fn test_build_password_zero_start() {
    let spec = PasswordSpec {
        start: 0,
        ..truth_spec()
    };
    let _ = build_password(&spec);
}

#[rstest]
#[case::single_char("a")]
#[case::empty("")]
#[should_panic(expected = "out of range")]
fn test_build_password_short_seed(#[case] seed: &str) {
    let spec = PasswordSpec {
        seed: seed.to_string(),
        ..truth_spec()
    };
    let _ = build_password(&spec);
}

#[rstest]
#[case::sample("abcde")]
#[case::shortest("ab")]
fn test_char_at_matches_expansion(#[case] seed: &str) {
    let spec = PasswordSpec {
        seed: seed.to_string(),
        start: 1,
        length: 5_000,
    };
    let expanded = build_password(&spec);

    for (idx, expected) in expanded.chars().enumerate() {
        assert_eq!(char_at(seed, idx), expected, "idx: {idx}");
    }
}

#[test]
fn test_build_enhanced_password() {
    assert_eq!(build_enhanced_password(&truth_spec()), "dceacbed");
    assert_eq!(
        build_enhanced_password(&truth_spec().with_enhanced_security()),
        "edebcaac"
    );
}
