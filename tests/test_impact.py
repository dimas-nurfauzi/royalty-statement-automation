from royalty.evaluate import HOLDOUT, evaluate
from royalty.impact import MINUTES, estimate


def test_estimate_uses_only_measured_outcomes_and_the_stated_minutes():
    r = {
        "lines": 10,
        "statements": 1,
        "new_formats_read": 1,
        "outcomes": {"auto_right": 6, "review_right": 2, "review_wrong": 1, "not_read": 1},
    }
    e = estimate(r)
    assert e.by_hand == 10 * MINUTES["line_by_hand"] + MINUTES["statement_check_by_hand"]
    assert e.with_system == (
        2 * MINUTES["review_right_suggestion"]
        + 1 * MINUTES["review_no_suggestion"]
        + 1 * MINUTES["line_by_hand"]
        + MINUTES["statement_glance"]
        + MINUTES["confirm_new_format"]
    )
    assert e.lines_touched == 4


def test_rules_only_on_the_holdout_set():
    r = evaluate(HOLDOUT)
    assert (r["statements"], r["new_formats_read"]) == (4, 0)
    e = estimate(r)
    assert e.lines_touched == 36 and 0 < e.saved_share < 1
