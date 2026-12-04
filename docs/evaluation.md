# Evaluation

Measured against the expected answers. Reproduce with `make eval` (writes
`out/evaluation.md`).

- [Rules only, first set (B2)](#rules-only-first-set-b2)
- [Rules only, holdout set (B4)](#rules-only-holdout-set-b4)
- [Rules + local LLM (B4)](#rules--local-llm-b4)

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

## Rules + local LLM (B4)

The same two sets, with a local model helping where the rules give up
([decision 0004](decisions/0004-llm-assist.md)): it suggests a song for lines
already in review, and describes formats the code doesn't know. It never
matches automatically. Reproduce with:

```bash
docker run -d --name ollama -p 127.0.0.1:11434:11434 ollama/ollama:0.40.18
docker exec ollama ollama pull qwen2.5:7b   # and 1.5b, 3b
make eval-llm MODELS=qwen2.5:1.5b,qwen2.5:3b,qwen2.5:7b
```

Measured on 2026-12-04: laptop, AMD Ryzen 7 (16 threads), CPU only, 14 GB
RAM, Ollama 0.40.18, temperature 0, fixed seed.

| Set | Matcher | Auto right | **Auto wrong** | Review, right suggestion | Review, no right suggestion | Not read | Would-be auto: right / **wrong** | LLM calls | p50 | p95 |
|---|---|---|---|---|---|---|---|---|---|---|
| first | rules only | 53 | **0** | 12 | 0 | 0 | - | - | - | - |
| first | qwen2.5:1.5b | 53 | **0** | 10 | 2 | 0 | 5 / **1** | 10 | 1.8 s | 4.6 s |
| first | qwen2.5:3b | 53 | **0** | 8 | 4 | 0 | 4 / **2** | 10 | 4.2 s | 10.0 s |
| first | qwen2.5:7b | 53 | **0** | 9 | 3 | 0 | 6 / **3** | 10 | 7.7 s | 21.3 s |
| holdout | rules only | 12 | **0** | 11 | 5 | 20 | - | - | - | - |
| holdout | qwen2.5:1.5b | 12 | **0** | 12 | 4 | 20 | 8 / **2** | 18 | 2.0 s | 6.0 s |
| holdout | qwen2.5:3b | 12 | **0** | 11 | 5 | 20 | 10 / **3** | 18 | 4.1 s | 9.6 s |
| **holdout** | **qwen2.5:7b** | **19** | **0** | **16** | **3** | **10** | 14 / **3** | 21 | 8.4 s | 24.5 s |

"Would-be auto" is what would have happened if lines the LLM named a song for
(and that were in review only because of their title) had been paid
automatically. We don't do that; the column is there to show why. No call
failed in this run. Latency is per call, model already loaded.

### What happened

- **Unknown formats: the 7B model reads one of two, and the checks stop the
  other.** For the Indonesian statement it named every column, the decimal
  comma, the comma between writers and the `TOTAL` row: all 10 amounts read
  exactly, held as `unconfirmed_format` for a person to confirm. For the
  tab-separated report it claimed decimal commas, which would have turned
  `191.8422` into `1918422`; the number-style check refused it and the file
  stayed unread. The 1.5B and 3B models read neither: their proposals failed
  the checks (an empty line as the header, a column that doesn't exist, a
  total row read as a song, decimal commas on point numbers).
- **That's where the time goes:** on the holdout set the 7B model takes lines
  nobody can start on from 20 to 10, and lines a person must search by hand
  (no right suggestion, or not read) from 25 to 13.
- **Title suggestions: only the 7B model helps, and only on the holdout set.**
  It gives the right suggestion for every new kind of title problem (suffixes
  the rules don't know, `feat.`, the ISWC of another song). On the first set
  every model makes suggestions worse than the rules: the rules were already
  right there, and the models suggest a song for lines that aren't ours.
- **Songs that aren't ours are where the models fail.** With the 7B model all
  three look-alikes in the holdout set get a song suggested (`Salt in the
  Window` as `Salt in the Wind`, `Kota Tanpa Cahaya` twice as `Kota Tanpa
  Hujan`). A person rejects those in review, but paid automatically they
  would be wrong payments: 1 to 3 per set for every model. That's the evidence for decision 0004's "never automatic",
  even when the LLM agrees with the rules' own best guess (1 wrong on the
  holdout set for the 3B and 7B models).
- **Bigger is slower:** p95 of 24.5 s per call on CPU for 7B. Fine for a
  statement processed in the background (n8n waits), not for anything
  interactive.

### Honest limits

- **The prompt was written after the holdout cases.** It names kinds of
  differences ("feat.", a version suffix, "ae" for "ä") that the holdout set
  contains. The holdout set is a fair test of the rules, less so of the
  prompt. Real statements are the test that counts.
- **One prompt change was made after a first run** with `qwen2.5:3b`: the
  reason comes before the answer, and "if the statement names no writers,
  decide on the title alone" was added (it had answered "none" for any line
  without writers). It didn't change the 3B model's results much; the table
  above is after that change, for all models.
- **Small sets:** 48 and 65 lines. One line is 2 percentage points. Treat
  differences of a line or two as noise.
- **Two real bugs were found by running real models**, not by the tests with
  a fake model: an empty header line crashed the format check, and a missing
  total row would have counted the money twice. Both are now refused, with a
  test each.
