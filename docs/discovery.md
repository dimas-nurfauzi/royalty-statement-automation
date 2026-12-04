# Discovery: royalty statements, today and with automation

What a small music publisher's statement work looks like, where the time and
the risk are, and what changes with this system. **Everything here is an
assumption about a typical small publisher**, not findings from a real
company. The questions at the end are what I'd ask a real team in the first
weeks, before building anything for them.

## Who is involved

- **Royalty / music data administrators**: receive statements, match lines
  to songs, split money, prepare payouts. They do the work this system
  changes.
- **Songwriters**: get paid, and notice (eventually) when something is
  missing or wrong.
- **Finance / management**: approve payouts, care about accuracy and how
  long a cycle takes.
- **Sources**: collecting societies, digital services, sub-publishers
  abroad. Each sends statements in its own format, on its own schedule.

## Today (as-is), assumed

```
statement arrives (email, portal download)
  → open in a spreadsheet, fix the format by hand
  → for each line: find the song in the catalogue
      (title written differently, ISWC missing or wrong, song not ours?)
  → look up the song's writers and their shares, split the amount
  → add up, compare with the statement's total
  → copy into the payout sheet
  → someone checks, payouts go out
```

Where the time goes:

1. **Matching lines to songs.** Most lines are easy, but every line has to be
   looked at, and the hard ones (typos, versions, missing ISWCs, songs that
   look like ours but aren't) take real searching.
2. **New and changed formats.** Every source has its own columns, number
   style and currency. A new source means working out its layout by hand.
3. **Checking totals and splits.** Adding up and splitting by hand, with
   rounding, for every statement.

Where the risk is:

- **A wrong match pays the wrong songwriter**, and nobody notices until
  someone complains. This is worse than being slow.
- **A missed line** (an unknown song nobody followed up) is money never
  claimed.
- **Knowledge in one person's head**: which source writes titles how, which
  look-alike songs aren't ours.

## With the system (to-be)

```
statement uploaded in a browser form (n8n)
  → service reads it (known format) or the local LLM proposes a format,
    which a person confirms once per source
  → every line matched by rules: ISWC, then exact title
  → lines the rules aren't sure about go to a review sheet,
    with a suggestion (from the rules or the local LLM) and the reason
  → totals checked, money split exactly; a statement whose total
    doesn't add up is held whole
  → payouts written for automatic lines; a person confirms the rest
```

What changes for the administrator: they look at **the lines the system isn't
sure about, and only those**, each with a suggestion and a reason, instead of
every line of every statement. What doesn't change: a person still decides
every uncertain line and confirms every new format. The system never guesses
on their behalf ([decision 0002](decisions/0002-matching-rules.md),
[decision 0004](decisions/0004-llm-assist.md)).

## Assumptions to check with a real team

| Assumption | Why it matters | How to check |
|---|---|---|
| Statements arrive as CSV/spreadsheets | PDFs need a different reader (B6+) | Count last quarter's statements by file type |
| ~3 minutes per line by hand, ~0.5 minutes to confirm a good suggestion | All time savings depend on it | Time one person doing one real statement, both ways |
| Most lines carry an ISWC or an exact title | Drives the automatic share | Run the rules over one real statement per source |
| A handful of sources make up most of the volume | One confirmed format then covers most lines | List sources by number of lines per year |
| The catalogue (songs, writers, shares) is up to date | Wrong shares mean wrong payouts, automatic or not | Spot-check 20 songs against contracts |
| Reviewers already work in Google Sheets | Sets the review tool | Ask; swap the review sheet if not ([decision 0003](decisions/0003-n8n-and-sheets.md)) |
| Statements may contain personal data (writers' names, amounts) | Where data may go; why the LLM is local | Agree a data classification before connecting anything |

## Questions for the first weeks

1. Which sources send the most lines, and in what formats?
2. How long does one statement take today, from arrival to payout? Who does
   it, and what do they find hardest?
3. How are mistakes found today, and how often? (A wrong payment found by a
   songwriter is the most expensive kind.)
4. Where does the catalogue live, and who keeps it right?
5. What may leave the company's machines, and what may not?
