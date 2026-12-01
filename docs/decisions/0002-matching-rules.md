# 0002: Matching rules, and when to ask a person

Status: accepted (B2)

## Context

Every statement line has to be tied to one work in the catalogue, so its
money can be split between that work's songwriters. A wrong match pays the
wrong person, and nobody notices until a songwriter complains. A line sent
to a person costs a minute. So the rules are built to never guess.

## Decisions

1. **Formats are data, not code** (`src/royalty/formats.py`). Each source is
   a description: separator, header row, which column holds title, amount,
   ISWC, writers; decimal comma or not; the label of a total line. A file
   whose header matches no description is refused (`UnknownFormat`), never
   read with a guessed layout. B4 lets an LLM propose a description for an
   unknown file; code checks it the same way.
2. **Order of trust** (`src/royalty/matching.py`):
   1. a valid ISWC that is in our catalogue;
   2. the exact title after normalising: case, accents, anything in
      brackets, and version suffixes like " - Remastered 2021";
   3. a close title (similarity ≥ 0.80): **a suggestion for a person, never
      automatic**;
   4. otherwise: not found, for a person to check (it may be a song that's
      missing from the catalogue, or not ours).
3. **Cross-checks send a line to review even when it matched:** an ISWC
   whose title looks nothing like ours, writers on the statement who aren't
   on the work, the same row twice in one file, a negative amount.
4. **Flags that don't block:** a mistyped ISWC (the title still matched), an
   ISWC the source left out. They're worth fixing at the source, not worth
   stopping a payment.
5. **A statement whose stated total doesn't add up is held whole** (`payable:
   false`), automatic lines included, until a person has looked.
6. **Money is split exactly** (`src/royalty/money.py`): each share rounded
   down to the amount's own precision, the leftover units given to the
   shares that lost most. The parts always add up to the line.

## Alternatives we rejected

- **Automatic fuzzy matches above a high threshold.** It would cut the
  review queue (6 of 12 review lines are typos), but "similar enough" is how
  `Static Orange` becomes `Orange Static`. A threshold is a business
  decision about risk, so it starts at "never" and can be loosened with
  evidence from real reviews.
- **A fuzzy-matching library** (rapidfuzz). Python's `difflib` is good
  enough for 40 works; revisit if the catalogue grows to thousands.
- **Asking the LLM first.** Rules are free, fast, explainable and right for
  most lines. The LLM is for what rules can't do (B4).
