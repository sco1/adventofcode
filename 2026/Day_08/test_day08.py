from .aoc_2026_day08 import PasswordSpec, build_password, build_password_differently

SAMPLE_INPUT = """\
Seed: abcde
Password start: 60
Password length: 8
"""

TRUTH_SPEC = PasswordSpec(seed="abcde", start=60, length=8)
TRUTH_SPEC_ENHANCED = PasswordSpec(seed="abcde", start=100_000_000_000_060, length=8)


def test_spec_parse() -> None:
    assert PasswordSpec.from_raw(SAMPLE_INPUT, enhanced_security=False) == TRUTH_SPEC
    assert PasswordSpec.from_raw(SAMPLE_INPUT, enhanced_security=True) == TRUTH_SPEC_ENHANCED


def test_build_password() -> None:
    assert build_password(TRUTH_SPEC) == "dceacbed"


def test_build_password_differently() -> None:
    assert build_password_differently(TRUTH_SPEC) == "dceacbed"
    assert build_password_differently(TRUTH_SPEC_ENHANCED) == "edebcaac"
