"""Statement formats, described as data, and a parser that reads any of them.

A format is a small description (separator, header row, which column holds
what, number style). Adding a source means adding a description, not code.
B4 uses the same shape: the LLM proposes a description for an unknown file,
and the code checks it before anything is read with it.
"""

import csv
import io
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from royalty.money import parse_amount


@dataclass(frozen=True)
class FormatSpec:
    name: str
    delimiter: str
    header: tuple[str, ...]  # the exact header row that identifies the format
    title: str  # column names below must be in `header`
    amount: str
    currency: str
    iswc: str | None = None
    writers: str | None = None
    note: str | None = None
    decimal_comma: bool = False
    total_label: str | None = None  # a row whose title cell is this holds the stated total
    writers_last_first: bool = False  # "Berg, Jonas; Tan, Mei Lin"
    writers_separator: str = ";"  # between writers in one cell

    def check(self) -> None:
        """Every column the spec uses must exist in its header."""
        used = [self.title, self.amount, self.iswc, self.writers, self.note]
        missing = [c for c in used if c is not None and c not in self.header]
        if missing:
            raise ValueError(f"{self.name}: columns not in header: {missing}")


KNOWN = (
    FormatSpec(
        name="harbour",
        delimiter=";",
        header=("Title", "ISWC", "Territory", "Use", "Amount EUR"),
        title="Title",
        amount="Amount EUR",
        currency="EUR",
        iswc="ISWC",
        decimal_comma=True,
        total_label="Total",
    ),
    FormatSpec(
        name="stream_north",
        delimiter=",",
        header=("track_title", "performer", "isrc", "streams", "revenue_usd"),
        title="track_title",
        amount="revenue_usd",
        currency="USD",
    ),
    FormatSpec(
        name="pacific",
        delimiter=",",
        header=("Song", "Writers", "Your Share %", "Gross", "Net", "Note"),
        title="Song",
        amount="Net",
        currency="AUD",
        writers="Writers",
        note="Note",
        writers_last_first=True,
    ),
)


@dataclass(frozen=True)
class Line:
    row: int  # 1-based, counting data rows only
    title: str
    amount: Decimal
    iswc: str | None  # None: the format has no ISWC column; "": the cell is empty
    writers: tuple[str, ...]  # "First Last"
    note: str
    cells: tuple[str, ...]  # the raw row, for duplicate checks and the review queue


@dataclass(frozen=True)
class Statement:
    file: str
    format: str
    currency: str
    stated_total: Decimal | None
    lines: tuple[Line, ...]


class UnknownFormat(Exception):
    """No known format matches this file."""


def _rows(text: str, delimiter: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text), delimiter=delimiter))


def detect(text: str, specs: tuple[FormatSpec, ...] = KNOWN) -> tuple[FormatSpec, int]:
    """Find the format whose header row appears in the file. Returns it and the header's index."""
    for spec in specs:
        for i, row in enumerate(_rows(text, spec.delimiter)):
            if tuple(c.strip() for c in row) == spec.header:
                return spec, i
    raise UnknownFormat("no known header row found")


def _writer_names(cell: str, last_first: bool, separator: str = ";") -> tuple[str, ...]:
    names = [n.strip() for n in cell.split(separator) if n.strip()]
    if last_first:
        names = [" ".join(reversed([p.strip() for p in n.split(",", 1)])) for n in names]
    return tuple(names)


def parse_text(
    text: str, file: str, specs: tuple[FormatSpec, ...] = KNOWN
) -> tuple[Statement, FormatSpec]:
    spec, header_at = detect(text, specs)
    spec.check()
    col = {name: i for i, name in enumerate(spec.header)}

    def cell(row: list[str], name: str | None) -> str | None:
        if name is None:
            return None
        i = col[name]
        return row[i].strip() if i < len(row) else ""

    lines, stated_total, n = [], None, 0
    for row in _rows(text, spec.delimiter)[header_at + 1 :]:
        if not any(c.strip() for c in row) or row[0].lstrip().startswith("#"):
            continue
        title = cell(row, spec.title) or ""
        amount = parse_amount(cell(row, spec.amount) or "", spec.decimal_comma)
        if spec.total_label and title == spec.total_label:
            stated_total = amount
            continue
        n += 1
        lines.append(
            Line(
                row=n,
                title=title,
                amount=amount,
                iswc=cell(row, spec.iswc),
                writers=_writer_names(
                    cell(row, spec.writers) or "", spec.writers_last_first, spec.writers_separator
                ),
                note=cell(row, spec.note) or "",
                cells=tuple(c.strip() for c in row),
            )
        )
    return Statement(file, spec.name, spec.currency, stated_total, tuple(lines)), spec


def parse(path: Path, specs: tuple[FormatSpec, ...] = KNOWN) -> Statement:
    return parse_text(path.read_text(encoding="utf-8"), path.name, specs)[0]
