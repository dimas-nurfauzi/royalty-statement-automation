# One-page summary

*For readers who don't write code. All data in this project is made up.*

## The problem

A music publisher collects royalties for its songwriters. Money arrives as
statements from many sources (collecting societies, streaming services,
partners abroad), each in its own format. For every line, someone has to
work out which song it's about, who wrote it and what share each writer
gets, then check that the numbers add up. Done by hand, that's slow, and a
mistake can pay the wrong songwriter without anyone noticing.

## What this does

You upload a statement in a browser. The system:

1. **Reads it**, whatever the source's layout. For a source it hasn't seen
   before, a local AI suggests how to read it, the system checks the
   suggestion, and a person confirms it once.
2. **Matches every line to a song** using the song's ID or exact title.
3. **Sends anything it isn't sure about to a person**, in a Google Sheet,
   with a suggested song and the reason it's unsure.
4. **Checks the totals and splits the money** between the writers, exactly,
   to the cent. If a statement doesn't add up, nothing from it is paid until
   a person has looked.

## What it saves (measured on test data, timings assumed)

- On statements from sources it knows: **about 94% less manual time**; a
  person looks at 12 lines out of 65.
- On statements with new formats and new kinds of problems: **about 52–65%
  less**; a person looks at 29–36 lines out of 48.
- **Zero lines paid to the wrong songwriter** in all tests.

The time figures use assumed minutes per line, which are stated and easy to
replace. The first step with a real team is to time the real work.

## What it doesn't do

- **The AI never decides who gets paid.** It only suggests; a person
  decides. In testing, letting it decide on its own would have paid the
  wrong songwriter on a few lines, so it isn't allowed to.
- **Nothing leaves the company's machines** except what's written to the
  review spreadsheet. The AI runs locally, not on an outside service.
- It doesn't read PDF statements yet, and review decisions don't yet flow
  back into payouts automatically. Those are next on the
  [roadmap](roadmap.md).

## More detail

[Discovery](discovery.md) · [Roadmap](roadmap.md) ·
[Impact report](impact.md) · [Evaluation](evaluation.md) ·
[Decisions](decisions/)
