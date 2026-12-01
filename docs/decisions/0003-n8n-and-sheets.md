# 0003: n8n orchestrates, the service decides, Sheets is the review queue

Status: accepted (B3)

## Decisions

1. **The service decides, n8n routes.** Everything that must be exactly
   right (parsing, money, matching, what needs review) is in the Python
   service with tests. n8n only moves data: form upload → service → three
   tabs. Its Code nodes reshape JSON into rows and contain no business rules.
   A non-developer can follow the workflow on screen; a developer can test
   the rules without n8n.
2. **An n8n form as the way in.** Someone uploads a CSV in a browser and
   gets an answer on the next page ("14 automatic, 11 to review", or "HELD").
   No shared folder to watch, no email parsing yet.
3. **Google Sheets as the review queue**, because that's where people in
   small teams already work. Three tabs: one row per statement, one per line
   to review (with the suggestion and the reasons, and empty `decision` /
   `decided_by` columns), one per payout.
4. **A held statement pays nothing.** If the stated total doesn't add up,
   no payout rows are written; the statement row says why.
5. **The service is only reachable inside the stack** (and on 127.0.0.1 for
   development). n8n calls it at `http://api:8000`.
6. **n8n keeps its own data in SQLite locally.** On the server
   (server-from-scratch) it uses Postgres; locally one container less.

## Alternatives we rejected

- **All logic in n8n Code nodes.** Fewer parts, but untestable and hard to
  review, and the money rules would live in a UI.
- **Postgres + a small web page as the review queue.** More control, but a
  new tool for reviewers to learn. Sheets can be swapped later; the service
  doesn't know it exists.
- **Writing review decisions back automatically.** Next step: a second
  workflow that reads `decision` and adds approved lines to payouts. Kept
  out of B3 so the first loop stays small.
