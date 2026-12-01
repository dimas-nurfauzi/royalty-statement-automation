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
from royalty.formats import KNOWN, FormatSpec, Statement, parse_text
from royalty.matching import Matcher
from royalty.money import split

CATALOGUE = Path(__file__).resolve().parents[2] / "data" / "catalogue"


def process_statement(st: Statement, cat: Catalogue) -> dict:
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

        work = cat.works.get(m.work_id) if m.work_id else None
        lines.append(
            {
                "row": line.row,
                "title": line.title,
                "amount": str(line.amount),
                "work_id": m.work_id,
                "work_title": work.title if work else None,
                "method": m.method,
                "score": m.score,
                "status": status,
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
    text: str, file: str, cat: Catalogue, specs: tuple[FormatSpec, ...] = KNOWN
) -> dict:
    st, _ = parse_text(text, file, specs)
    return process_statement(st, cat)


def main(argv: list[str]) -> None:
    cat = catalogue_mod.load(CATALOGUE)
    for name in argv:
        path = Path(name)
        result = process_text(path.read_text(encoding="utf-8"), path.name, cat)
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
