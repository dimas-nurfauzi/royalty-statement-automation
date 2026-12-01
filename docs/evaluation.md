# Evaluation: rules only (B2)

What the rules do on the synthetic statements, measured against the
expected answers (`data/expected/answers.json`). Reproduce with `make eval`.

## Result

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

## What this does and doesn't show

- **It shows the rules are safe on the problems we know about:** no line
  was paid to the wrong songwriter, and every planted problem was caught.
- **It doesn't show they work on real statements.** The same person wrote
  the generator and the rules, so the rules fit the planted problems. The
  honest test is data the rules weren't written for: real statements, or
  at least a second synthetic set written separately. B4 adds that.
- **The cost is the review queue:** 18% of lines here. Half of it is typos
  a person fixes in one click. That's the part an LLM might shrink in B4,
  and it will only count if wrong automatic matches stay at zero.
