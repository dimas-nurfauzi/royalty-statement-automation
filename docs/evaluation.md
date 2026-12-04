# Evaluation

Measured against the expected answers. Reproduce with `make eval` (writes
`out/evaluation.md`).

- [Rules only, first set (B2)](#rules-only-first-set-b2)
- [Rules only, holdout set (B4)](#rules-only-holdout-set-b4)

## Rules only, first set (B2)

The statements in `data/`, written together with the rules.

65 lines from four statements, three formats. Amounts read exactly: 65/65.

| Outcome | Lines | Share |
|---|---|---|
| Matched automatically, right work | 53 | 82% |
| **Matched automatically, wrong work** | **0** | 0% |
| To review, right suggestion | 12 | 18% |
| To review, no right suggestion | 0 | 0% |

| Problem | Expected | Found | False alarms |
|---|---|---|---|
| ISWC mistyped | 1 | 1 | 0 |
| ISWC left out | 4 | 4 | 0 |
| Same line twice | 1 | 1 | 0 |
| Negative amount | 1 | 1 | 0 |
| Song not in our catalogue | 4 | 4 | 0 |
| Stated total doesn't add up | 1 | 1 | 0 |

The 12 lines for review: 6 title typos (each with the right suggestion), 4
songs that aren't ours (no suggestion, correctly; including the two
look-alikes `Static Orange` and `Langit Biru`), the duplicate and the
negative adjustment.

### What this does and doesn't show

- **It shows the rules are safe on the problems we know about:** no line
  was paid to the wrong songwriter, and every planted problem was caught.
- **It doesn't show they work on real statements.** The same person wrote
  the generator and the rules, so the rules fit the planted problems. The
  honest test is data the rules weren't written for: real statements, or
  at least a second synthetic set written separately. B4 adds that.
- **The cost is the review queue:** 18% of lines here. Half of it is typos
  a person fixes in one click. That's the part an LLM might shrink in B4,
  and it will only count if wrong automatic matches stay at zero.

## Rules only, holdout set (B4)

The statements in `data/holdout/`, written after the rules
([`royalty.holdout`](../src/royalty/holdout.py)), with problems the rules have
no rule for. Every case is written out by hand in that file. Same catalogue.

48 lines from four statements. Two statements are in formats the code has
never seen (an Indonesian sub-publisher in IDR, a tab-separated distributor
report). Amounts read exactly: 28/28 of the lines that were read.

| Outcome | Lines | Share |
|---|---|---|
| Matched automatically, right work | 12 | 25% |
| **Matched automatically, wrong work** | **0** | 0% |
| To review, right suggestion | 11 | 23% |
| To review, no right suggestion | 5 | 10% |
| Statement not read (unknown format) | 20 | 42% |

By kind of title problem, on the two statements that were read:

| Title problem | Auto, right | To review, right suggestion | To review, no right suggestion |
|---|---|---|---|
| none (`plain`) | 12 | 0 | 0 |
| typo-like: two typos, run-together words, dropped word, `ae` for `ä`, track number, `7` for `Seven` | 0 | 7 | 0 |
| unknown suffix (`- Extended`, `- Sped Up`, `- Lagu Tema Film`) | 0 | 1 | 2 |
| `feat.` without brackets | 0 | 0 | 1 |
| ISWC of another song on the line | 0 | 0 | 1 |
| not ours (2 plain, 2 look-alikes) | 0 | 3 | 1 |

### What this shows

- **Still safe:** nothing was paid to the wrong songwriter, including the two
  look-alikes (`Salt in the Window`, `Kota Tanpa Cahaya`) and the line whose
  ISWC belongs to another song.
- **Much less automatic:** 25% of lines matched automatically, against 82% on
  the first set. The first set flattered the rules.
- **The biggest cost is unknown formats:** 42% of lines were never read,
  because the code refuses a file it doesn't recognise. A person has to add
  the format before anything happens. That's the first job for the LLM.
- **Second cost: lines with no useful suggestion** (5). Three are ours with a
  suffix or `feat.` the rules don't strip; the rules call them "not found",
  so the review queue mixes "not ours" with "ours, but written oddly" (the 3
  false alarms in `make eval`'s `unknown_work` row). One is the ISWC
  conflict: the rules suggest the ISWC's song, but the title is right. One is
  the look-alike `Salt in the Window`, suggested as `Salt in the Wind`; a
  person rejects it, but it shows why close titles are never automatic.
- **Easy for a person:** 7 typo-like lines come with the right suggestion,
  one click each.

These are written by the same person as the rules, after the rules. They are
less flattering than the first set but still not real statements.
