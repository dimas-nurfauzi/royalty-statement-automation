"""Measure the pipeline against the expected answers.

    python -m royalty.evaluate            # prints a table, writes out/evaluation.md

Per line, the outcome is one of:

- ``auto_right``: matched automatically to the right work (the goal);
- ``auto_wrong``: matched automatically to the wrong work, or to a work when
  the song isn't ours. **The one that must stay at zero:** money goes to the
  wrong songwriter and nobody looks;
- ``review_right``: sent to a person with the right suggestion (or correctly
  with no suggestion for a song that isn't ours): one click;
- ``review_wrong``: sent to a person without the right suggestion: they have
  to search;
- ``not_read``: the whole statement was refused because its format is
  unknown. Safe, but a person has to do every line of it by hand.

Two sets are measured: ``data/`` (written together with the rules) and
``data/holdout/`` (written after them, with problems the rules weren't built
for). See ``royalty.holdout``.
"""

import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from royalty import catalogue as catalogue_mod
from royalty.formats import UnknownFormat
from royalty.process import CATALOGUE, process_text

DATA = CATALOGUE.parent
HOLDOUT = DATA / "holdout"
OUT = Path("out")

# Expected issue tag -> how the pipeline signals it.
SIGNALS = {
    "invalid_iswc": lambda ln: "invalid_iswc" in ln["flags"],
    "no_iswc": lambda ln: "missing_iswc" in ln["flags"],
    "duplicate": lambda ln: "duplicate" in ln["reasons"],
    "negative_amount": lambda ln: "negative_amount" in ln["reasons"],
    "unknown_work": lambda ln: ln["work_id"] is None and ln["status"] == "review",
    "iswc_conflict": lambda ln: "iswc_title_conflict" in ln["reasons"],
}


def outcome(expected_id: str | None, got: dict) -> str:
    if got["status"] == "auto":
        return "auto_right" if got["work_id"] == expected_id else "auto_wrong"
    return "review_right" if got["work_id"] == expected_id else "review_wrong"


def evaluate(data: Path = DATA, catalogue_dir: Path = CATALOGUE) -> dict:
    cat = catalogue_mod.load(catalogue_dir)
    answers = json.loads((data / "expected" / "answers.json").read_text(encoding="utf-8"))
    outcomes: Counter = Counter()
    found: Counter = Counter()
    expected_count: Counter = Counter()
    false_alarms: Counter = Counter()
    by_variant: dict[str, Counter] = {}
    amounts_right = lines = 0
    statements = []
    for st in answers["statements"]:
        path = data / "statements" / st["file"]
        try:
            result = process_text(path.read_text(encoding="utf-8"), st["file"], cat)
        except UnknownFormat:
            # Refused whole: every line goes to a person with nothing filled in.
            for exp in st["lines"]:
                lines += 1
                outcomes["not_read"] += 1
                by_variant.setdefault(exp.get("variant", "-"), Counter())["not_read"] += 1
                for tag in SIGNALS:
                    expected_count[tag] += tag in exp["issues"]
            expected_count["total_mismatch"] += "total_mismatch" in st["issues"]
            continue
        got_by_row = {ln["row"]: ln for ln in result["lines"]}
        assert len(got_by_row) == len(st["lines"]), f"{st['file']}: line count differs"
        for exp in st["lines"]:
            got = got_by_row[exp["row"]]
            lines += 1
            got_outcome = outcome(exp["work_id"], got)
            outcomes[got_outcome] += 1
            by_variant.setdefault(exp.get("variant", "-"), Counter())[got_outcome] += 1
            amounts_right += Decimal(got["amount"]) == Decimal(exp["amount"])
            for tag, signalled in SIGNALS.items():
                if tag in exp["issues"]:
                    expected_count[tag] += 1
                    found[tag] += signalled(got)
                elif signalled(got):
                    false_alarms[tag] += 1
        expected_count["total_mismatch"] += "total_mismatch" in st["issues"]
        found["total_mismatch"] += (
            "total_mismatch" in st["issues"] and "total_mismatch" in result["issues"]
        )
        false_alarms["total_mismatch"] += (
            "total_mismatch" not in st["issues"] and "total_mismatch" in result["issues"]
        )
        statements.append(result)
    return {
        "lines": lines,
        "outcomes": dict(outcomes),
        "amounts_right": amounts_right,
        "by_variant": {k: dict(v) for k, v in sorted(by_variant.items())},
        "issues": {
            tag: {"expected": expected_count[tag], "found": found[tag], "false": false_alarms[tag]}
            for tag in [*SIGNALS, "total_mismatch"]
        },
    }


def pct(part: int, whole: int) -> str:
    return "-" if whole == 0 else f"{round(100 * part / whole)}%"


OUTCOMES = ["auto_right", "auto_wrong", "review_right", "review_wrong", "not_read"]


def report(r: dict) -> str:
    n, o = r["lines"], r["outcomes"]
    rows = [
        ("Matched automatically, right work", o.get("auto_right", 0)),
        ("**Matched automatically, wrong work**", o.get("auto_wrong", 0)),
        ("To review, right suggestion", o.get("review_right", 0)),
        ("To review, no right suggestion", o.get("review_wrong", 0)),
        ("Statement not read (unknown format)", o.get("not_read", 0)),
    ]
    read = n - o.get("not_read", 0)
    md = [f"Lines: {n}. Amounts read exactly: {r['amounts_right']}/{read} of the lines read.", ""]
    md += ["| Outcome | Lines | Share |", "|---|---|---|"]
    md += [f"| {label} | {count} | {pct(count, n)} |" for label, count in rows]
    md += ["", "| Problem | Expected | Found | False alarms |", "|---|---|---|---|"]
    md += [
        f"| {tag} | {v['expected']} | {v['found']} | {v['false']} |"
        for tag, v in r["issues"].items()
        if v["expected"] or v["found"] or v["false"]
    ]
    if set(r["by_variant"]) - {"-"}:
        md += ["", "| Title problem | " + " | ".join(OUTCOMES) + " |", "|---" * 6 + "|"]
        md += [
            f"| {kind} | " + " | ".join(str(c.get(k, 0)) for k in OUTCOMES) + " |"
            for kind, c in r["by_variant"].items()
        ]
    return "\n".join(md) + "\n"


def main() -> None:
    text = "## First set (data/)\n\n" + report(evaluate())
    text += "\n## Holdout set (data/holdout/)\n\n" + report(evaluate(HOLDOUT))
    OUT.mkdir(exist_ok=True)
    (OUT / "evaluation.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
