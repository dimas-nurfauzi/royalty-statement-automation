# Opportunities, priorities and roadmap

What to build next, in what order, and why. Scores are judgements, stated so
they can be argued with. Built on the [discovery](discovery.md) and the
[evaluation](evaluation.md).

## How opportunities are scored

- **Value**: time saved or risk removed for the team (1 low – 3 high).
- **Effort**: work to build and run it (1 small – 3 large).
- **Risk**: what goes wrong if it's wrong (1 low – 3 high). High risk isn't a
  no; it means it needs a person in the loop.

Priority = value first, then low effort, then low risk.

## Opportunities

| # | Opportunity | Value | Effort | Risk | Status |
|---|---|---|---|---|---|
| 1 | Read known formats, match by ISWC and exact title, split money exactly | 3 | 2 | 2 | **Done (B2)** |
| 2 | Review queue in a sheet with suggestions and reasons; hold statements whose total is off | 3 | 1 | 1 | **Done (B3)** |
| 3 | Local LLM proposes formats for new sources, checked by code, confirmed by a person | 3 | 2 | 2 | **Done (B4)**: 1 of 2 new formats read on the holdout set |
| 4 | Local LLM suggests songs for hard lines (suggestion only) | 2 | 2 | 1 | **Done (B4)**: helps on new title problems, 7B model only |
| 5 | Write review decisions back: approved lines become payouts automatically | 3 | 1 | 2 | Next |
| 6 | Save confirmed formats and learned title aliases (`"Golden Hour Radio - Sped Up"` → WK017) so each fix is made once | 3 | 2 | 1 | Next |
| 7 | Measure on real statements: one per source, timed, with a person | 3 | 1 | 1 | Next, before anything else is claimed |
| 8 | PDF statements | 2 | 3 | 2 | Later, if discovery shows many PDFs |
| 9 | Pick up statements from email or a shared folder instead of a form | 1 | 2 | 1 | Later |
| 10 | Let the LLM match automatically above a threshold | 1 | 1 | 3 | **Not now**: every model tried would have paid the wrong songwriter on 1–3 lines per set |
| 11 | Songwriter-facing statements (PDF per writer) | 2 | 2 | 2 | Later, after payouts are trusted |

## Roadmap

**Now (weeks 1–2): prove it on real data.** Opportunity 7. Run the current
system next to the existing process on one real statement per main source,
timed. Replace the assumed minutes in [`impact.py`](../src/royalty/impact.py)
with the measured ones. Nothing below starts until these numbers exist.

**Next (weeks 3–6): close the loop.** Opportunities 5 and 6. Review decisions
flow back into payouts; every confirmed format and every confirmed title alias
is saved, so the same question is never asked twice. This is where the review
queue should shrink over time, without any model deciding anything.

**Later: only with evidence.** PDFs (8) if discovery shows they're common;
email pickup (9) once the volume justifies it; songwriter statements (11) once
payouts are trusted. Automatic LLM matching (10) stays off unless real review
data shows a class of lines where it's never wrong.

## What would change this order

- If real statements are mostly PDFs, 8 moves to "now".
- If the catalogue turns out to be unreliable, fixing it comes before
  everything: exact rules on wrong data still pay the wrong person.
- If confirming suggestions takes much longer than assumed, opportunity 4
  matters less and 6 (learning aliases) matters more.
