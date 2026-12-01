import pytest

from royalty.iswc import check_digit, format_iswc, normalise


def test_known_check_digit():
    # 1 + (1*1 + 2*2 + ... + 9*9) = 286 -> (10 - 6) % 10 = 4
    assert check_digit("123456789") == 4
    assert format_iswc("123456789") == "T-123.456.789-4"


@pytest.mark.parametrize(
    "raw", ["T-123.456.789-4", "T1234567894", "t 123 456 789 4", " T-123456789-4 "]
)
def test_normalises_common_spellings(raw):
    assert normalise(raw) == "T1234567894"


@pytest.mark.parametrize(
    "raw", [None, "", "T-123.456.789-5", "T12345678", "X1234567894", "TT1234567894"]
)
def test_rejects_empty_or_invalid(raw):
    assert normalise(raw) is None


def test_check_digit_needs_nine_digits():
    with pytest.raises(ValueError):
        check_digit("12345")
