"""Find which work in the catalogue a statement line is about.

Order of trust:
1. **ISWC** that is valid and in our catalogue: the strongest evidence.
2. **Exact title** after normalising (case, accents, "(Live)", "- Remastered").
3. **Close title** (typos): never matched automatically. It goes to a person
   with a suggestion, because paying the wrong songwriter is worse than
   asking.

Anything the code isn't sure about gets a reason, and any line with a reason
goes to review.
"""

import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher

from royalty.catalogue import Catalogue, Work
from royalty.formats import Line
from royalty.iswc import normalise as normalise_iswc
from royalty.text import strip_accents

SUGGEST_AT = 0.80  # a close title at least this similar is offered as a suggestion
CONFLICT_BELOW = 0.60  # ISWC matches but the title is this different: ask a person

_VERSION = r"live|acoustic|remaster(ed)?|radio edit|edit|version|mix|remix|demo|instrumental"


def normalise_title(title: str) -> str:
    """'Café de Medianoche (Live)' and 'CAFE DE MEDIANOCHE - Remastered 2021'
    both become 'cafe de medianoche'."""
    t = strip_accents(title).casefold()
    t = re.sub(r"[(\[][^)\]]*[)\]]", " ", t)  # anything in brackets
    t = re.sub(rf"\s+-\s+[^-]*\b({_VERSION})\b.*$", " ", t)  # " - Radio Edit", " - Remastered 2021"
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def _surname(name: str) -> str:
    return normalise_title(name).rpartition(" ")[2]


@dataclass(frozen=True)
class Match:
    work_id: str | None
    method: str  # "iswc", "title", "suggestion" or "none"
    score: float
    reasons: tuple[str, ...] = field(default=())  # why a person must look
    flags: tuple[str, ...] = field(default=())  # worth knowing, not blocking


class Matcher:
    def __init__(self, catalogue: Catalogue):
        self.catalogue = catalogue
        self.by_iswc = catalogue.by_iswc()
        self.titles = {w.work_id: normalise_title(w.title) for w in catalogue.works.values()}
        self.by_title: dict[str, list[Work]] = {}
        for w in catalogue.works.values():
            self.by_title.setdefault(self.titles[w.work_id], []).append(w)
        self.surnames = {
            w.work_id: {_surname(catalogue.writers[s.writer_id].name) for s in w.shares}
            for w in catalogue.works.values()
        }

    def match(self, line: Line) -> Match:
        flags: list[str] = []
        reasons: list[str] = []
        title = normalise_title(line.title)

        iswc = None
        if line.iswc:  # the column exists and the cell isn't empty
            iswc = normalise_iswc(line.iswc)
            if iswc is None:
                flags.append("invalid_iswc")
            elif iswc not in self.by_iswc:
                flags.append("iswc_not_in_catalogue")

        if iswc in self.by_iswc:
            work = self.by_iswc[iswc]
            if similarity(title, self.titles[work.work_id]) < CONFLICT_BELOW:
                reasons.append("iswc_title_conflict")
            return self._with_writers(
                line, Match(work.work_id, "iswc", 1.0, (), ()), reasons, flags
            )

        exact = self.by_title.get(title, [])
        if len(exact) == 1:
            work = exact[0]
            if line.iswc == "" and work.iswc:
                flags.append("missing_iswc")
            return self._with_writers(line, Match(work.work_id, "title", 1.0), reasons, flags)
        if len(exact) > 1:
            reasons.append("ambiguous_title")
            return Match(None, "none", 1.0, tuple(reasons), tuple(flags))

        best_id, best = max(
            ((wid, similarity(title, t)) for wid, t in self.titles.items()), key=lambda x: x[1]
        )
        if best >= SUGGEST_AT:
            reasons.append("close_title")
            return self._with_writers(
                line, Match(best_id, "suggestion", round(best, 3)), reasons, flags
            )
        reasons.append("not_found")
        return Match(None, "none", round(best, 3), tuple(reasons), tuple(flags))

    def _with_writers(self, line: Line, m: Match, reasons: list[str], flags: list[str]) -> Match:
        """If the statement names writers, at least one must be on the work."""
        if line.writers and m.work_id:
            named = {_surname(n) for n in line.writers}
            if not named & self.surnames[m.work_id]:
                reasons.append("writer_mismatch")
        return Match(m.work_id, m.method, m.score, (*m.reasons, *reasons), (*m.flags, *flags))
