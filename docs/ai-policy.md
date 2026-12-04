# AI use policy

How a small company uses AI in its products and internal automations: what
data may go where, what AI may decide, how a feature is tested before it's
used, and how it's switched off. Written for a team of around twenty people
starting an AI and automation function, so it's short on purpose. **It's a
template, not an adopted policy**: the last section shows how this repository
and [invoicing-saas](https://github.com/dimas-nurfauzi/invoicing-saas)
follow it, and where they don't yet.

## Scope

- **In scope:** AI inside our software and automations (LLM calls in a
  service or a workflow), and AI coding assistants used to build them.
- **Out of scope:** general-purpose chat tools people use for their own
  writing. They follow the data rules below and nothing else.

## Principles

1. **AI suggests; people decide anything that moves money or rights.**
2. **Data goes to the smallest place that does the job.** Local before
   hosted, hosted with business terms before consumer tools.
3. **Measured before used.** A feature is compared with the no-AI version on
   known answers before anyone relies on it.
4. **Every AI feature can be switched off** without losing work, and the
   system still does its job without it, only slower.
5. **What the model sees is data, never instructions**, and what it returns
   is checked by code before it's used.

## Data classes: what may go where

| Class | Examples | Local model (our machines) | Hosted model, business terms¹ | Consumer chat tools |
|---|---|---|---|---|
| **Public** | Published song titles, public docs | Yes | Yes | Yes |
| **Internal** | Process notes, code without secrets, synthetic data | Yes | Yes | Yes, without client names |
| **Confidential** | Statements, contracts, catalogue with shares, financials | Yes | Only with a named owner's approval, per feature | **No** |
| **Personal** | Names with amounts, emails, addresses, bank details, IDs | Yes, if the feature needs it | Only if the feature can't work without it, minimised, with approval | **No** |
| **Secrets** | API keys, passwords, tokens | **No** | **No** | **No** |

¹ A provider whose terms say inputs aren't used for training, with a data
processing agreement and a stated retention period.

Rules that apply to every class:

- **Send the least.** Only the fields the feature needs (titles, not
  amounts, when matching songs).
- **No secrets in prompts, logs or eval files.** Keys live in the
  environment or the workflow tool's credential store, never in code.
- **Synthetic data for development and public repositories.** Real data
  stays on company machines.
- **Write it down:** each feature's README states what leaves the machine.

## Access

- One API key per feature and environment, held by the service, never by a
  person's laptop. Rotated when someone with access leaves.
- Models and tools get the least access that works: no tools (web, files,
  email) unless the feature needs them, read-only where possible.
- AI coding assistants work on branches. Every change goes through a pull
  request a person reviews; security-sensitive code is reviewed line by line.

## What AI may decide

| Level | What AI may do | Allowed for |
|---|---|---|
| **1. Suggest** | Propose; a person decides each case | Anything, including money and rights |
| **2. Act with review** | Act, a person reviews a sample or a summary before it counts | Low-impact, reversible work (drafts, tagging, internal summaries) |
| **3. Act alone** | Act without a person | Only where a wrong result is cheap, visible and reversible, **and** measured error on known answers is zero for the failure that matters |

**Payments, splits, contract terms and anything sent to songwriters or
clients stay at level 1.** Moving a feature up a level needs evaluation
results and the owner's sign-off, recorded in a decision document.

## Before a feature is used

1. **Known answers.** A test set with the right answer for every case,
   including the hard and adversarial ones (look-alikes, injection attempts).
2. **A holdout set** written after the feature, so it isn't tuned to its own
   test.
3. **Compared with no AI.** Report the rules-only result next to the AI
   result. If AI doesn't beat it, it isn't used.
4. **Name the failure that must stay at zero** (e.g. "paid to the wrong
   person") and measure it separately.
5. **Write down the failures**, not only the score: what went wrong, on which
   cases, and what the feature does about it.
6. **Reproducible:** the command, model version, prompt version and settings
   are in the write-up.

## Logging and audit

For every AI call that affects a decision, keep:

- which feature, model and prompt version;
- a reference to the input (an ID, not a copy, for confidential or personal
  data);
- the output, and whether code accepted it;
- who decided, what they decided, and when.

Keep these as long as the business record they belong to (e.g. the payout).
Logs never contain secrets, and personal data only where the record needs it.

## Rollout and rollback

- **Behind a switch:** each AI feature has a setting that turns it off
  (e.g. `LLM_PROVIDER=none`). Off is the default until evaluation passes.
- **A fallback that works:** with AI off or failing, the system does the job
  the old way (rules, or a person) and says so. A model outage never stops
  payments or loses data.
- **Pinned versions:** model and prompt versions change only through a pull
  request with a new evaluation run.
- **Rollback is the switch,** not a redeploy.

## Security

- Treat every input to a model as untrusted: wrap it as data, tell the model
  so, and never let model output run code or call tools it wasn't given.
- Constrain the output (a JSON schema, a fixed list of choices) and validate
  it in code as if a person had typed it.
- Test with injection attempts in the known-answers set.

## When not to use AI

- When a rule does the job: exact matching, arithmetic, totals, rounding.
- When nobody can check the answer, or checking takes as long as doing it.
- When the data class doesn't allow it (see the table above).
- When a wrong answer is expensive and invisible (paying the wrong person,
  changing a contract term) and a person can't review each case.
- When we can't explain the result to the person it affects.

## Incidents

An incident is a wrong decision that reached someone, data sent where this
policy doesn't allow, or a leaked key. Switch the feature off, tell the owner
the same day, fix the data, write down what happened and what changed so it
can't happen the same way again. No blame for reporting.

## Ownership

One named owner per AI feature (who answers for it) and one for this policy,
reviewed every six months or when a feature changes level.

---

## How the two projects follow it

| Rule | royalty-statement-automation | invoicing-saas |
|---|---|---|
| Data classes | LLM local only (Ollama); sees titles and writers, never amounts ([0004](decisions/0004-llm-assist.md)). Only the review sheet leaves the machine, stated in the README | `ollama` mode keeps everything local. **`claude` mode (the default) sends the billing request text, which can contain a customer's name (Personal), to a hosted model.** Allowed under business terms with approval; stated in its README |
| What AI may decide | Level 1: suggestions only; lines stay in review, new formats held until confirmed | Level 1: a draft is never saved without a person reviewing it |
| Before use | Known answers, holdout set, compared with rules only, "wrong payment" measured separately ([evaluation](evaluation.md)) | 30 known-answer cases with an injection attempt, compared across models ([evaluation](https://github.com/dimas-nurfauzi/invoicing-saas/blob/main/docs/ai-evaluation.md)). **No holdout set** |
| Output checked by code | JSON schema with a fixed list of choices; format proposals checked against the file | JSON schema plus the same validation as manual entry, with retries |
| Switch and fallback | `LLM_PROVIDER=none` (default); any LLM failure falls back to the rules' result | `AI_PROVIDER` chooses the model; no key means the endpoint answers 503 and manual entry still works |
| Logging and audit | Review sheet records the suggestion, its source (`[LLM]`) and `decided_by`. **Model and prompt version aren't recorded per line** | Attempts and rejections are logged. **No stored record of AI drafts and who accepted them** |
| Pinned versions | Model and Ollama image pinned in compose; prompt changes go through PRs | Model set in config; prompt changes go through PRs |

The gaps in bold are the next fixes, before either feature is used on real
data.
