from decimal import Decimal as D
from pathlib import Path

import pytest

from royalty.formats import KNOWN, FormatSpec, UnknownFormat, parse, parse_text

STATEMENTS = Path(__file__).parent.parent / "data" / "statements"


def test_known_specs_only_use_their_own_columns():
    for spec in KNOWN:
        spec.check()


def test_bad_spec_is_rejected():
    spec = FormatSpec("x", ",", ("a", "b"), title="a", amount="missing", currency="EUR")
    with pytest.raises(ValueError, match="missing"):
        spec.check()


def test_harbour_decimal_commas_and_total_line():
    st = parse(STATEMENTS / "harbour_2026Q3.csv")
    assert (st.format, st.currency, len(st.lines)) == ("harbour", "EUR", 14)
    assert st.lines[0].amount == D("846.76")
    assert st.stated_total == D("7602.54")
    assert st.lines[0].iswc == ""  # column exists, cell empty


def test_stream_north_has_no_iswc_column():
    st = parse(STATEMENTS / "stream_north_2026-09.csv")
    assert (st.format, len(st.lines), st.stated_total) == ("stream_north", 25, None)
    assert st.lines[0].iswc is None
    assert st.lines[1].amount == D("478.3196")


def test_pacific_skips_preamble_and_reads_writers():
    st = parse(STATEMENTS / "pacific_2026H1.csv")
    assert (st.format, st.currency, len(st.lines)) == ("pacific", "AUD", 12)
    assert st.lines[1].writers == ("Tomás Ibarra", "Lena Hoffmann")
    assert any(ln.amount < 0 and ln.note for ln in st.lines)


def test_unknown_format_is_refused_not_guessed():
    with pytest.raises(UnknownFormat):
        parse_text("song;money\nA;1,00\n", "x.csv")
