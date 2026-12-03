from decimal import Decimal as D

import pytest

from royalty.money import parse_amount, split


@pytest.mark.parametrize(
    ("text", "comma", "value"),
    [
        ("1.234,50", True, "1234.50"),
        ("846,76", True, "846.76"),
        ("-12,00", True, "-12.00"),
        ("1,234.50", False, "1234.50"),
        ("242.1370", False, "242.1370"),
        (" 15 ", False, "15"),
    ],
)
def test_parse_amount(text, comma, value):
    assert parse_amount(text, comma) == D(value)


@pytest.mark.parametrize("text", ["", "abc", "12,3,4x", "NaN", "Infinity"])
def test_parse_amount_rejects_non_numbers(text):
    with pytest.raises(ValueError):
        parse_amount(text)


def test_three_way_split_adds_up_exactly():
    parts = split(D("100.00"), [("a", D(50)), ("b", D(25)), ("c", D(25))])
    assert parts == {"a": D("50.00"), "b": D("25.00"), "c": D("25.00")}
    odd = split(D("100.00"), [("a", D("33.34")), ("b", D("33.33")), ("c", D("33.33"))])
    assert sum(odd.values()) == D("100.00")


@pytest.mark.parametrize("amount", ["0.01", "0.05", "999.99", "-802.14", "242.1370", "0.0003"])
def test_split_never_loses_or_creates_money(amount):
    a = D(amount)
    parts = split(a, [("a", D(50)), ("b", D(25)), ("c", D(25))])
    assert sum(parts.values()) == a
    unit = D(1).scaleb(a.as_tuple().exponent)
    assert all(p % unit == 0 for p in parts.values())


def test_split_needs_shares_of_100():
    with pytest.raises(ValueError):
        split(D("10.00"), [("a", D(60)), ("b", D(30))])
