"""Process one statement: parse, match every line, check, and split the money.

Output is plain JSON-ready data, so n8n (B3) can route it: lines with
``status: review`` go to the review queue, the rest are paid out.

    python -m royalty.process data/statements/harbour_2026Q3.csv
"""

import json
import sys
from decimal import Decimal
from pathlib import Path

from royalty import catalogue as catalogue_mod
from royalty.catalogue import Catalogue
from royalty.format_help import FormatHelper, describe
from royalty.formats import KNOWN, FormatSpec, Statement, UnknownFormat, parse_text
from royalty.matching import Matcher
from royalty.money import split
from royalty.title_help import ASK_FOR, TitleHelper

CATALOGUE = Path(__file__).resolve().parents[2] / "data" / "catalogue"


def process_statement(st: Statement, cat: Catalogue, helper: TitleHelper | None = None) -> dict:
    """``helper``: ask the LLM for a better suggestion on hard lines (B4). It only
    changes what a person is shown; a line in review stays in review."""
    matcher = Matcher(cat)
    seen: set[tuple[str, ...]] = set()
    lines, payouts = [], {}
    for line in st.lines:
        m = matcher.match(line)
        reasons = list(m.reasons)
        if line.cells in seen:
            reasons.append("duplicate")
        seen.add(line.cells)
        if line.amount < 0:
            reasons.append("negative_amount")
        status = "review" if reasons else "auto"

        if status == "auto":
            work = cat.works[m.work_id]
            parts = split(line.amount, [(s.writer_id, s.percent) for s in work.shares])
            for writer_id, amount in parts.items():
                payouts[writer_id] = payouts.get(writer_id, Decimal(0)) + amount

        suggested, suggested_by, llm_reason = m.work_id, "rules", None
        if helper and status == "review" and ASK_FOR & set(m.reasons):
            conflict = m.work_id if "iswc_title_conflict" in m.reasons else None
            help_ = helper.ask(line, extra=conflict)
            if help_ is not None:
                suggested, suggested_by, llm_reason = help_.work_id, "llm", help_.why

        work = cat.works.get(suggested) if suggested else None
        lines.append(
            {
                "row": line.row,
                "title": line.title,
                "amount": str(line.amount),
                "work_id": suggested,
                "work_title": work.title if work else None,
                "method": m.method,
                "score": m.score,
                "status": status,
                "suggested_by": suggested_by,
                "rules_work_id": m.work_id,
                "llm_reason": llm_reason,
                "reasons": reasons,
                "flags": list(m.flags),
                "note": line.note,
            }
        )

    total = sum((ln.amount for ln in st.lines), Decimal(0))
    issues = []
    if st.stated_total is not None and st.stated_total != total:
        issues.append("total_mismatch")
    auto = sum((Decimal(x["amount"]) for x in lines if x["status"] == "auto"), Decimal(0))
    return {
        "file": st.file,
        "format": st.format,
        "currency": st.currency,
        "stated_total": None if st.stated_total is None else str(st.stated_total),
        "computed_total": str(total),
        "issues": issues,
        # A statement-level problem (e.g. the total doesn't add up) holds the whole
        # statement, auto lines included, until a person has looked.
        "payable": not issues,
        "summary": {
            "lines": len(lines),
            "auto": sum(1 for x in lines if x["status"] == "auto"),
            "review": sum(1 for x in lines if x["status"] == "review"),
            "auto_amount": str(auto),
            "review_amount": str(total - auto),
        },
        "lines": lines,
        "payouts": [
            {"writer_id": wid, "name": cat.writers[wid].name, "amount": str(amount)}
            for wid, amount in sorted(payouts.items())
        ],
    }


def process_text(
    text: str,
    file: str,
    cat: Catalogue,
    specs: tuple[FormatSpec, ...] = KNOWN,
    helper: TitleHelper | None = None,
    formats: FormatHelper | None = None,
) -> dict:
    """``formats``: if no known format fits, ask the LLM to describe one (B4). A
    statement read that way is held until a person confirms the format."""
    try:
        st, _ = parse_text(text, file, specs)
    except UnknownFormat:
        spec = formats.propose(text, file) if formats else None
        if spec is None:
            raise
        st, _ = parse_text(text, file, (spec,))
        result = process_statement(st, cat, helper)
        result["issues"].append("unconfirmed_format")
        result["payable"] = False
        result["proposed_format"] = describe(spec)
        return result
    return process_statement(st, cat, helper)


def main(argv: list[str]) -> None:
    cat = catalogue_mod.load(CATALOGUE)
    for name in argv:
        path = Path(name)
        result = process_text(path.read_text(encoding="utf-8"), path.name, cat)
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
