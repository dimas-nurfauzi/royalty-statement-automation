# royalty-statement-automation

A case study in automating royalty statement processing for a small music
publisher: statements arrive from many sources in different formats, every
line has to be matched to the right song and songwriter, and every number has
to add up before anyone gets paid.

> **All data in this repository is synthetic.** Songwriters, songs, sources
> and amounts are made up by a generator script. No real company, person or
> statement is used.

**Status:** B1–B5 done. For a non-technical overview, start with the [one-page summary](docs/summary.md).

## The problem

A publisher collects royalties for its songwriters from collecting societies,
digital services and sub-publishers. Each source sends periodic statements in
its own format: different columns, number formats, currencies and ways of
writing a song title. Someone has to:

1. read each statement and bring it into one format,
2. find which song in the catalogue each line is about,
3. check the totals and spot anything odd (unknown songs, duplicates,
   amounts that don't add up),
4. split the money per songwriter by their share.

Done by hand in spreadsheets, that's slow and error-prone, and it gets worse
as the catalogue grows.

## The approach

```
statement file ──► n8n ──► Python service ──────────────► Google Sheets
                    │       parse · normalise · match       review queue
                    │       · check totals · flag           (a person decides)
                    │            │
                    │            └─ local LLM (Ollama), only for
                    │               unknown formats and hard title matches
                    └──► summary per songwriter
```

- **n8n** orchestrates: picks up a statement, calls the service, routes
  results.
- **A small Python service** does everything that must be exactly right
  (parsing, money, matching, checks), with tests.
- **A local LLM** helps only where rules run out, and never touches amounts.
- **A person reviews** every line the system isn't sure about, in Google
  Sheets.

## Plan

| Step | What | Done when |
|---|---|---|
| B1 | Repo, synthetic catalogue and statements with known answers | `make data` regenerates the same files; tests pass |
| B2 | Service: parse each format, normalise, match to the catalogue, check totals | Every synthetic line is matched or flagged; accuracy measured |
| B3 | n8n workflow: statement in → service → review queue in Google Sheets | One statement goes through end to end |
| B4 | LLM for unknown formats and hard title matches, with evaluation | Measured against the known answers, compared with rules only |
| B5 | Discovery, prioritisation, impact report, one-page summary | A non-technical reader understands what it does and what it saves |

## Try it

Needs Python 3.12 and make.

```bash
make test   # creates .venv on first run
make data   # regenerate the synthetic data (same seed, same files)
make eval   # measure matching against the expected answers
make process FILE=data/statements/harbour_2026Q3.csv   # one statement as JSON
make up     # service + n8n in Docker (see docs/setup-n8n.md)
make up-llm # the same, plus a local LLM (Ollama, qwen2.5:7b, ~5 GB)
make eval-llm MODELS=qwen2.5:7b   # rules only vs the model (needs Ollama)
make help
```

- The synthetic data and the problems built into it:
  [docs/decisions/0001-synthetic-data.md](docs/decisions/0001-synthetic-data.md)
- What data may go to an AI model, and what AI may decide:
  [docs/ai-policy.md](docs/ai-policy.md)
- How lines are matched and when a person is asked:
  [docs/decisions/0002-matching-rules.md](docs/decisions/0002-matching-rules.md)
- What the LLM may and may not do:
  [docs/decisions/0004-llm-assist.md](docs/decisions/0004-llm-assist.md)
- Results: [docs/evaluation.md](docs/evaluation.md)
- What it saves, and what's assumed: [docs/impact.md](docs/impact.md)
  (`make impact`)
- The process today and with the system: [docs/discovery.md](docs/discovery.md);
  what's next: [docs/roadmap.md](docs/roadmap.md)
- Running the n8n workflow with Google Sheets:
  [docs/setup-n8n.md](docs/setup-n8n.md)
  (Bahasa Indonesia: [docs/setup-n8n.id.md](docs/setup-n8n.id.md))

**What leaves your machine:** only what the workflow writes to Google Sheets
(titles, amounts, suggestions, payout totals). Statements and the catalogue
stay local, and the LLM runs locally on Ollama; nothing is sent to an
outside model.

## Layout

```
src/royalty/   Python package (service code, HTTP API)
n8n/           the n8n workflow (importable JSON)
data/          synthetic catalogue, statements and expected answers
tests/         pytest
docs/          decisions and write-ups
```
