# CLAUDE.md

Guidance for AI coding agents working in this repository.

## Project

A portfolio case study: automating royalty statement processing for a small
music publisher. n8n orchestrates, a small Python service does the exact
work (parsing, money, matching, checks), a local LLM helps only where rules
run out, and a person reviews anything uncertain in Google Sheets.

## Rules

- **Synthetic data only.** Every name, song, source and amount is generated.
  Never add real statements, real songwriters, real songs or anything from
  an employer. Label synthetic files as synthetic.
- **Money is exact.** `Decimal` everywhere, never `float`. Rounding is
  explicit and documented.
- **The LLM never decides amounts.** It may suggest a column mapping or a
  title match; code validates it, and a person reviews what's uncertain.
- **Data stays local by default.** The LLM runs on Ollama. Anything sent to
  an outside service (Google Sheets) is stated in the README.
- **No secrets in git.** Credentials live in `.env` or n8n's credential
  store, both ignored.
- **Measured, not claimed.** Accuracy and time numbers come from running the
  code against the expected answers, with the command to reproduce them.
- **Keep it boring.** Standard library first; add a dependency only with a
  reason in the PR.

## Workflow

- One step = one branch = one PR. Branches: `feat/<name>`, `fix/<name>`,
  `docs/<name>`. Never commit directly to `main` after the initial commit.
- Conventional Commits.
- Write the plan first; the human approves or corrects it before code.
- Ask before pushing or creating anything outside this repo (accounts,
  cloud projects, credentials).
- Run `make test` and `make lint` before every commit.
