"""An LLM-proposed format is only used after the code has checked it, and holds the statement."""

from decimal import Decimal as D
from pathlib import Path

import pytest

from royalty import catalogue
from royalty.format_help import FormatHelper, excerpt
from royalty.formats import UnknownFormat
from royalty.process import process_text

DATA = Path(__file__).parent.parent / "data"
HOLDOUT = DATA / "holdout" / "statements"
CAT = catalogue.load(DATA / "catalogue")
NUSANTARA = (HOLDOUT / "nusantara_2026Q3.csv").read_text(encoding="utf-8")
LUMEN = (HOLDOUT / "lumen_2026-10.tsv").read_text(encoding="utf-8")

RIGHT = {
    "reason": "fake",
    "separator": ";",
    "header_line": 5,
    "title_column": "Judul Lagu",
    "amount_column": "Pendapatan (IDR)",
    "iswc_column": "",
    "writers_column": "Pencipta",
    "writers_separator": ",",
    "writers_last_first": False,
    "currency": "IDR",
    "decimal_comma": True,
    "total_label": "TOTAL",
}


class FakeLlm:
    name = "fake"

    def __init__(self, answer):
        self.answer, self.asked = answer, []

    def ask(self, system, user, schema):
        self.asked.append(user)
        return self.answer


def test_a_right_proposal_reads_the_file_but_holds_it():
    r = process_text(NUSANTARA, "n.csv", CAT, formats=FormatHelper(FakeLlm(RIGHT)))
    assert r["payable"] is False
    assert "unconfirmed_format" in r["issues"]
    assert r["proposed_format"]["header"][1] == "Judul Lagu"
    assert (r["summary"]["lines"], r["currency"]) == (10, "IDR")
    assert r["stated_total"] == r["computed_total"] == "85259000"
    assert r["lines"][0]["amount"] == "13315000"
    assert r["lines"][0]["status"] == "auto"  # matched, but held with the statement


def test_without_a_helper_an_unknown_format_is_still_refused():
    with pytest.raises(UnknownFormat):
        process_text(NUSANTARA, "n.csv", CAT)


@pytest.mark.parametrize(
    ("change", "why"),
    [
        ({"decimal_comma": False}, "can't be read"),  # 13.315.000 isn't a point-style number
        ({"amount_column": "Amount"}, "not in header"),
        ({"header_line": 2}, "header"),
        ({"separator": ","}, "header"),
        ({"header_line": 99}, "outside"),
        ({"header_line": 4}, "header"),  # an empty line (a real model's answer)
        ({"writers_last_first": True}, "Last, First"),
        ({"total_label": ""}, "total row"),  # qwen2.5:3b missed it on a real run
    ],
)
def test_a_wrong_proposal_is_refused(change, why):
    helper = FormatHelper(FakeLlm(RIGHT | change))
    with pytest.raises(UnknownFormat):
        process_text(NUSANTARA, "n.csv", CAT, formats=helper)
    assert why in helper.rejected[0]


def test_decimal_commas_on_point_numbers_are_refused():
    """191.8422 read with decimal commas would be 1918422: the style check stops it."""
    answer = RIGHT | {
        "separator": "<TAB>",
        "header_line": 2,
        "title_column": "Work Title",
        "amount_column": "Royalty (EUR)",
        "iswc_column": "ISWC",
        "writers_column": "",
        "currency": "EUR",
        "decimal_comma": True,
        "total_label": "",
    }
    helper = FormatHelper(FakeLlm(answer))
    with pytest.raises(UnknownFormat):
        process_text(LUMEN, "l.tsv", CAT, formats=helper)
    assert "number style" in helper.rejected[0]
    ok = process_text(
        LUMEN, "l.tsv", CAT, formats=FormatHelper(FakeLlm(answer | {"decimal_comma": False}))
    )
    assert D(ok["lines"][0]["amount"]) == D("191.8422")


def test_the_model_sees_only_the_first_lines():
    text = "\n".join(f"line {i}" for i in range(100))
    shown = excerpt(text).splitlines()
    assert len(shown) == 20 and shown[0] == "1| line 0"
    assert "<TAB>" in excerpt("a\tb")
