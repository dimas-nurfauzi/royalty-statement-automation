"""Estimate the time saved, from measured outcomes and stated assumptions.

The outcomes (how many lines are matched automatically, sent to review with or
without the right suggestion, or not read) are **measured** by
``royalty.evaluate`` against the expected answers. How long each of those
takes a person is **assumed**: we have no timings from a real team. The
assumptions are all in ``MINUTES`` below, so anyone can replace them with
their own and rerun:

    python -m royalty.impact                      # rules only
    python -m royalty.impact --models qwen2.5:7b  # rules + local LLM (needs Ollama)

Writes ``out/impact.md``.
"""

import argparse
from dataclasses import dataclass

from royalty import catalogue as catalogue_mod
from royalty.evaluate import CATALOGUE, DATA, HOLDOUT, OUT, evaluate
from royalty.format_help import FormatHelper
from royalty.llm import Ollama
from royalty.title_help import TitleHelper

# ASSUMPTIONS, in minutes of a person's time. Replace with real timings.
MINUTES = {
    # Today, by hand: find the song in the catalogue, look up its shares,
    # split the amount, type it into the payout sheet.
    "line_by_hand": 3.0,
    # Today, by hand: add up the statement and compare with its stated total.
    "statement_check_by_hand": 10.0,
    # With the system: a line in review with the right suggestion. Read it,
    # confirm with one click.
    "review_right_suggestion": 0.5,
    # With the system: a line in review without the right suggestion. Search
    # the catalogue by hand, as today.
    "review_no_suggestion": 3.0,
    # With the system: look at the statement's summary row before paying.
    "statement_glance": 2.0,
    # With the system: check a format the LLM proposed, once per new source.
    "confirm_new_format": 10.0,
}


@dataclass(frozen=True)
class Estimate:
    statements: int
    lines: int
    by_hand: float  # minutes, everything done by hand
    with_system: float  # minutes, with the system
    lines_touched: int  # lines a person still has to look at

    @property
    def saved_share(self) -> float:
        return 1 - self.with_system / self.by_hand


def estimate(r: dict, m: dict = MINUTES) -> Estimate:
    """Minutes by hand vs with the system, for one ``evaluate()`` result."""
    o, lines, statements = r["outcomes"], r["lines"], r["statements"]
    by_hand = lines * m["line_by_hand"] + statements * m["statement_check_by_hand"]
    with_system = (
        o.get("review_right", 0) * m["review_right_suggestion"]
        + o.get("review_wrong", 0) * m["review_no_suggestion"]
        # Lines of a statement nobody could read are done by hand, as today.
        + o.get("not_read", 0) * m["line_by_hand"]
        + statements * m["statement_glance"]
        + r["new_formats_read"] * m["confirm_new_format"]
    )
    touched = lines - o.get("auto_right", 0) - o.get("auto_wrong", 0)
    return Estimate(statements, lines, by_hand, with_system, touched)


def run(models: list[str], url: str) -> str:
    cat = catalogue_mod.load(CATALOGUE)
    md = [
        "| Set | Matcher | Lines | Lines a person looks at | By hand | With the system | Saved |",
        "|---|---|---|---|---|---|---|",
    ]
    for set_name, data in [("first", DATA), ("holdout", HOLDOUT)]:
        for model in [None, *models]:
            llm = Ollama(model=model, url=url) if model else None
            r = evaluate(
                data,
                helper=TitleHelper(llm, cat) if llm else None,
                formats=FormatHelper(llm) if llm else None,
            )
            e = estimate(r)
            md.append(
                f"| {set_name} | {model or 'rules only'} | {e.lines} | {e.lines_touched} "
                f"| {e.by_hand:.0f} min | {e.with_system:.0f} min | {e.saved_share:.0%} |"
            )
    assumptions = "\n".join(f"| `{k}` | {v:g} |" for k, v in MINUTES.items())
    return (
        "\n".join(md)
        + "\n\nAssumed minutes (replace with real timings in `src/royalty/impact.py`):\n\n"
        + "| Assumption | Minutes |\n|---|---|\n"
        + assumptions
        + "\n"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--models", default="", help="also estimate with these Ollama models")
    ap.add_argument("--ollama-url", default="http://localhost:11434")
    args = ap.parse_args()
    text = run([m.strip() for m in args.models.split(",") if m.strip()], args.ollama_url)
    OUT.mkdir(exist_ok=True)
    (OUT / "impact.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
