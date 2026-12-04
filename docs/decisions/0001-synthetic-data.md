# 0001: Synthetic data with known answers

Status: accepted (B1)

## Context

To build and measure a statement pipeline we need statements, a catalogue,
and the right answer for every line. Real statements contain personal and
commercial data and belong to someone else, so they can't be used in a
public repository.

## Decision

A generator (`src/royalty/synth.py`, `make data`) writes everything with a
fixed seed:

- **Catalogue:** 12 songwriters, 40 works with split shares (100, 50/50,
  60/40, 50/25/25). 36 works have an ISWC with a valid check digit; 4 are
  "not registered yet".
- **Four statements from three made-up sources**, each with its own format:

  | Source | Format | Problems built in |
  |---|---|---|
  | Harbour Rights Society (collecting society), 2 quarters | `;` separated, `1.234,50`, upper-case titles without accents, total line | ISWC left out (2 per quarter), mistyped ISWC, stated total off by 25.00 in Q3 |
  | StreamNorth (digital service) | comma CSV, 4-decimal USD, no ISWC | 16 titles written differently (typos, "(Live)", lower case, no accents), 4 songs that aren't ours (two look like ours), one line sent twice |
  | Pacific Songs Agency (sub-publisher) | header lines before the table, writers as "Last, First", gross and net | a title variant, a negative adjustment |

- **Expected answers** (`data/expected/answers.json`): for every line, the
  right work (or none) and its amount; for every statement, the real total
  and any file-level problem.

Every file says it's synthetic, and a test fails if the committed files
differ from a fresh run.

## Why this shape

The problems are the ones that make the work slow by hand: formats that
differ per source, titles that don't match exactly, missing IDs, totals that
don't add up. Some are deliberately hard (`Static Orange` is not
`Orange Static`; `Langit Biru` is not `Langit Jingga`), because a matcher
that is too eager is worse than one that asks a person.

## Holdout set (added in B4)

After the rules were written, a second set was added (`src/royalty/holdout.py`,
`data/holdout/`), with problems the rules have no rule for and two formats the
code has never seen. Its cases are written out by hand so a reader can see
what is being tested; only amounts are random. It measures how the rules (and
later the LLM) do on data they weren't fitted to.

## Limits

One person wrote these patterns. Real statements will have problems this set
doesn't, so accuracy numbers from it are a starting point, not a promise.
