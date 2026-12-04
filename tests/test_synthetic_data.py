"""The committed data is reproducible, labelled synthetic, and its answers add up."""

import filecmp
import json
from decimal import Decimal
from pathlib import Path

from royalty import catalogue, holdout
from royalty.iswc import normalise
from royalty.synth import HEADER_NOTE, generate

DATA = Path(__file__).parent.parent / "data"


def test_generator_reproduces_committed_data(tmp_path):
    generate(tmp_path)
    fresh = {p.relative_to(tmp_path) for p in tmp_path.rglob("*") if p.is_file()}
    # Only data files count: an editor's lock file next to a CSV is not data.
    committed = {
        p.relative_to(DATA) for p in DATA.rglob("*") if p.suffix in {".csv", ".tsv", ".json"}
    }
    assert committed == fresh, "data/ has files the generator doesn't make, or misses some"
    for rel in fresh:
        assert filecmp.cmp(DATA / rel, tmp_path / rel, shallow=False), f"{rel} differs"


def test_every_statement_says_it_is_synthetic():
    for path in (DATA / "statements").glob("*.csv"):
        assert HEADER_NOTE in path.read_text(encoding="utf-8"), path.name
    holdout_files = list((DATA / "holdout" / "statements").glob("*.*sv"))
    assert len(holdout_files) == 4
    for path in holdout_files:
        assert holdout.HEADER_NOTE in path.read_text(encoding="utf-8"), path.name


def test_catalogue_shares_add_up_to_100():
    cat = catalogue.load(DATA / "catalogue")
    assert len(cat.works) == 40
    for work in cat.works.values():
        assert sum(s.percent for s in work.shares) == 100, work.work_id
        assert all(s.writer_id in cat.writers for s in work.shares)


def test_catalogue_iswcs_are_valid_and_unique():
    cat = catalogue.load(DATA / "catalogue")
    iswcs = [w.iswc for w in cat.works.values() if w.iswc]
    assert len(iswcs) == 36
    assert len(set(iswcs)) == len(iswcs)
    assert all(normalise(i) == i for i in iswcs)


def test_expected_answers_add_up():
    cat = catalogue.load(DATA / "catalogue")
    for folder in [DATA, DATA / "holdout"]:
        answers = json.loads((folder / "expected" / "answers.json").read_text(encoding="utf-8"))
        check_answers(answers, cat)


def check_answers(answers, cat):
    for st in answers["statements"]:
        total = sum(Decimal(line["amount"]) for line in st["lines"])
        assert total == Decimal(st["actual_total"]), st["file"]
        mismatch = st["stated_total"] is not None and Decimal(st["stated_total"]) != total
        assert mismatch == ("total_mismatch" in st["issues"]), st["file"]
        for line in st["lines"]:
            assert line["work_id"] is None or line["work_id"] in cat.works
            assert (line["work_id"] is None) == ("unknown_work" in line["issues"])


def test_data_covers_every_problem_we_want_to_measure():
    answers = json.loads((DATA / "expected" / "answers.json").read_text(encoding="utf-8"))
    line_issues = {i for st in answers["statements"] for ln in st["lines"] for i in ln["issues"]}
    file_issues = {i for st in answers["statements"] for i in st["issues"]}
    assert line_issues >= {
        "no_iswc",
        "invalid_iswc",
        "title_variant",
        "unknown_work",
        "duplicate",
        "negative_amount",
    }
    assert file_issues == {"total_mismatch"}


def test_holdout_has_new_problems_and_unknown_formats():
    answers = json.loads(
        (DATA / "holdout" / "expected" / "answers.json").read_text(encoding="utf-8")
    )
    variants = {ln["variant"] for st in answers["statements"] for ln in st["lines"]}
    assert {"feat_suffix", "unknown_suffix", "look_alike", "iswc_of_other_work"} <= variants
    assert sorted(st["source"] for st in answers["statements"] if not st["format_known"]) == [
        "lumen",
        "nusantara",
    ]
