from decimal import Decimal as D
from pathlib import Path

from royalty import catalogue
from royalty.evaluate import HOLDOUT, evaluate
from royalty.process import process_text

DATA = Path(__file__).parent.parent / "data"
CAT = catalogue.load(DATA / "catalogue")


def run(name):
    path = DATA / "statements" / name
    return process_text(path.read_text(encoding="utf-8"), name, CAT)


def test_wrong_total_holds_the_statement():
    r = run("harbour_2026Q3.csv")
    assert r["issues"] == ["total_mismatch"]
    assert r["payable"] is False
    assert run("harbour_2026Q2.csv")["payable"] is True


def test_payouts_equal_the_automatic_lines():
    for name in ["harbour_2026Q2.csv", "stream_north_2026-09.csv", "pacific_2026H1.csv"]:
        r = run(name)
        paid = sum(D(p["amount"]) for p in r["payouts"])
        assert paid == D(r["summary"]["auto_amount"]), name


def test_duplicate_and_negative_lines_go_to_review():
    stream = run("stream_north_2026-09.csv")
    assert any("duplicate" in ln["reasons"] for ln in stream["lines"])
    pacific = run("pacific_2026H1.csv")
    negative = [ln for ln in pacific["lines"] if D(ln["amount"]) < 0]
    assert negative and all(ln["status"] == "review" for ln in negative)


def test_evaluation_never_pays_the_wrong_songwriter():
    """Regression guard: rules alone must keep wrong automatic matches at zero."""
    r = evaluate()
    assert r["outcomes"].get("auto_wrong", 0) == 0
    assert r["amounts_right"] == r["lines"]
    for tag, v in r["issues"].items():
        assert v["found"] == v["expected"], tag


def test_rules_stay_safe_on_the_holdout_set():
    """Data the rules weren't written for: they may ask a person more often,
    but they must still never pay the wrong songwriter."""
    r = evaluate(HOLDOUT)
    assert r["outcomes"].get("auto_wrong", 0) == 0
    assert r["outcomes"]["not_read"] == 20  # the two unknown formats, refused whole
