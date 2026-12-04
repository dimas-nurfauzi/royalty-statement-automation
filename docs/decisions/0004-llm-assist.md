# 0004: Where the local LLM helps, and what it may not do

Status: accepted (B4)

## Context

On the holdout set (data the rules weren't written for) the rules match 25%
of lines automatically, refuse two statements whose format they don't know
(42% of lines), and give no useful suggestion for 5 lines
([evaluation](../evaluation.md)). Those are the two jobs rules can't do well:
reading a layout they've never seen, and recognising a title written in a way
nobody wrote a rule for.

A wrong automatic match pays the wrong songwriter, and nobody notices. So
the question isn't only "is the LLM right more often", but "what happens when
it's wrong".

## Decisions

1. **Local only.** The LLM runs on Ollama on the same machine
   (`LLM_PROVIDER=ollama`, `make up-llm`). Statements and the catalogue never
   go to an outside model. `LLM_PROVIDER=none` (the default) keeps the rules-only
   behaviour exactly.
2. **Two jobs, both narrow:**
   - **Unknown format** (`src/royalty/format_help.py`): the LLM reads the
     first 20 lines and describes the layout as a `FormatSpec`, the same
     description a person would write. It doesn't read amounts.
   - **Hard titles** (`src/royalty/title_help.py`): for lines the rules
     already sent to review because of their title, the LLM picks one of at
     most five candidates the code chose, or "none".
3. **Answers are constrained, then checked.** Ollama's JSON-schema `format`
   limits the answer's shape; for titles the schema only allows the
   candidates' ids or "none". The code still checks everything: a format must
   name columns that exist, read every amount in the number style it claims,
   and not read a total row as a song; a title answer outside the candidates
   is ignored. If the model fails or is unreachable, the result is exactly the
   rules-only result.
4. **The LLM never pays anyone.**
   - A title suggestion from the LLM only changes what the reviewer sees
     (marked `[LLM]` in the review sheet). The line stays in review.
   - A statement read with a proposed format is held (`payable: false`, issue
     `unconfirmed_format`) until a person confirms the format and it's added
     to `formats.py`. One confirmation covers that source from then on.
5. **The model sees no amounts** for titles: only the line's title, the
   writers the statement names, and the candidates' titles and writers.
   Statement text is passed as data, and the answer's shape is fixed, which
   limits what a hostile file could make it do.

## Alternatives we rejected

- **Letting the LLM match automatically when it's confident.** The
  evaluation measures what that would have done ("would-be auto"): every
  model we tried would have paid the wrong songwriter on 1 to 3 lines per
  set, mostly songs that aren't ours but look like ours. The
  saving is a click per line in review; the cost is a wrong payment nobody
  sees. Revisit only with evidence from real reviews.
- **A hosted model (Claude, GPT).** Better answers, but statements would
  leave the machine, and every statement would cost money. The local model is
  enough for a suggestion a person checks.
- **Asking the LLM first, for every line.** Rules are exact, free and
  explainable for most lines; the LLM is only asked where they give up.
