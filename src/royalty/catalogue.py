"""The publisher's catalogue: songwriters, works (songs) and who owns what share."""

import csv
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Writer:
    writer_id: str
    name: str


@dataclass(frozen=True)
class Share:
    writer_id: str
    percent: Decimal


@dataclass(frozen=True)
class Work:
    work_id: str
    title: str
    iswc: str | None  # normalised (T1234567890); None if not registered yet
    shares: tuple[Share, ...] = field(default=())


@dataclass(frozen=True)
class Catalogue:
    writers: dict[str, Writer]
    works: dict[str, Work]

    def by_iswc(self) -> dict[str, Work]:
        return {w.iswc: w for w in self.works.values() if w.iswc}


def load(folder: Path) -> Catalogue:
    """Read ``writers.csv``, ``works.csv`` and ``shares.csv`` from a folder."""
    with open(folder / "writers.csv", newline="", encoding="utf-8") as f:
        writers = {r["writer_id"]: Writer(r["writer_id"], r["name"]) for r in csv.DictReader(f)}

    shares: dict[str, list[Share]] = {}
    with open(folder / "shares.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            shares.setdefault(r["work_id"], []).append(
                Share(r["writer_id"], Decimal(r["share_percent"]))
            )

    works = {}
    with open(folder / "works.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            works[r["work_id"]] = Work(
                r["work_id"],
                r["title"],
                r["iswc"] or None,
                tuple(shares.get(r["work_id"], [])),
            )
    return Catalogue(writers, works)
