# Impact report

What the system does to the time and risk of processing royalty statements,
**measured on synthetic data** and converted to time with **assumed**
minutes. Both parts are labelled. Reproduce with:

```bash
make impact                           # rules only, no LLM needed
make impact IMPACT_MODELS=qwen2.5:7b  # with the local LLM (needs Ollama, see evaluation.md)
```

## What is measured, and what is assumed

- **Measured** (by `make eval`, against the known right answers): for every
  line, whether it was matched automatically (right or wrong), sent to review
  with or without the right suggestion, or not read because its format was
  unknown. See the [evaluation](evaluation.md).
- **Assumed**: how long each of those takes a person. We have no timings
  from a real team. The numbers are in
  [`src/royalty/impact.py`](../src/royalty/impact.py) and in the table below;
  replace them with real timings and rerun.

| Assumption | Minutes |
|---|---|
| A line done by hand today (find the song, look up shares, split, type in) | 3 |
| Checking a statement's total by hand today | 10 |
| Confirming a line in review that has the right suggestion | 0.5 |
| A line in review without the right suggestion (search by hand) | 3 |
| Glancing at a statement's summary before paying | 2 |
| Confirming a format the LLM proposed (once per new source) | 10 |

## Result

Four statements per set. "By hand" is everything done by a person;
"with the system" is only what's left for a person.

| Set | Matcher | Lines | Lines a person looks at | By hand | With the system | Saved |
|---|---|---|---|---|---|---|
| first | rules only | 65 | 12 | 235 min | 14 min | 94% |
| first | rules + qwen2.5:7b | 65 | 12 | 235 min | 22 min | 91% |
| holdout | rules only | 48 | 36 | 184 min | 88 min | 52% |
| holdout | rules + qwen2.5:7b | 48 | 29 | 184 min | 65 min | 65% |

**Wrong automatic payments: zero in every row.** That isn't an assumption:
it's measured, and it's the number that matters most.

### If the assumptions are off

With confirming a suggestion three times slower (1.5 min) and lines by hand
faster (2 min), the saving drops to 85% (first set, rules only) and 42–48%
(holdout set). The direction holds; the size depends on the real timings.

## Reading the numbers

- **The first set is the optimistic case** (94%): its statements are from
  sources whose formats the system knows, with the problems the rules were
  built for. A publisher whose volume is mostly a few regular sources would
  look more like this once their formats are added.
- **The holdout set is the realistic case for a new source** (52–65%):
  unknown formats and new kinds of title problems. Here the local LLM helps:
  it read one of the two unknown formats and gave better suggestions, so a
  person looks at 29 lines instead of 36.
- **On the first set the LLM costs time** (22 vs 14 minutes): its
  suggestions there were worse than the rules'. That's why it's only asked
  about lines the rules already gave up on, and why its answer is only a
  suggestion.
- **Most of what's left is one-off work.** Confirming a format, or adding a
  title alias a reviewer confirmed, is done once per source or per song.
  The roadmap ([roadmap.md](roadmap.md)) saves those so the queue shrinks
  over time.

## Risk, not only time

| Risk | By hand | With the system |
|---|---|---|
| Line paid to the wrong songwriter | Possible on any line; found when someone complains | 0 on 113 test lines; anything uncertain goes to a person ([decision 0002](decisions/0002-matching-rules.md)) |
| Statement total doesn't add up | Found if someone checks | Always checked; the statement is held whole |
| Money lost in rounding when splitting | Depends on the spreadsheet | Never: parts always add up to the line, with a documented rule |
| New source's format misread | Possible | A proposed format is checked by code (e.g. a decimal-comma mistake that would have multiplied amounts by 10,000 was refused) and confirmed by a person |
| Statements sent to an outside AI service | n/a | Never: the LLM runs on the same machine |

## Limits

- Synthetic data, written by the same person who built the system. Real
  statements will have problems this data doesn't.
- 113 lines in eight statements. Each line is about 1–2 percentage points.
- Time per line is assumed. The first step on real data is to time it
  ([roadmap](roadmap.md), "Now").
