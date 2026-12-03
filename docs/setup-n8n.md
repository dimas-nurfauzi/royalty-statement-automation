# Running the workflow (n8n + Google Sheets)

> Bahasa Indonesia: [setup-n8n.id.md](setup-n8n.id.md).

About 20 minutes the first time. Everything runs on your machine except the
spreadsheet, which lives in your Google account.

## 1. Start the stack

```bash
make up        # builds the service, starts it and n8n
make import    # once: puts the workflow into n8n
```

Run `make import` again only to reset the workflow: it overwrites what you
changed in n8n (the spreadsheet ID and the credentials).

- Service: http://localhost:8000/health
- n8n: http://localhost:5678

Both listen on `127.0.0.1` only. The first time, n8n asks you to create its
owner account (local to this n8n, not a cloud account).

## 2. The spreadsheet

Create a Google spreadsheet with three tabs named exactly **Statements**,
**Review** and **Payouts**. Paste each header row into row 1 of its tab
(copied as one line, Sheets splits it into columns):

| Tab | Row 1 |
|---|---|
| Statements | `received_at	file	format	currency	lines	auto	review	stated_total	computed_total	payable	issues` |
| Review | `received_at	file	row	title	amount	currency	suggestion	method	score	reasons	flags	note	decision	decided_by` |
| Payouts | `received_at	file	currency	writer_id	name	amount` |

The separators are tabs. If they paste into one cell, use
*Data → Split text to columns → Tab*.

Copy the spreadsheet's ID from its URL:
`https://docs.google.com/spreadsheets/d/<THIS PART>/edit`.

## 3. A Google credential for n8n

n8n needs your permission to write to that spreadsheet. Google calls this an
OAuth client. It's yours; nobody else's app is involved.

1. https://console.cloud.google.com → create a project (any name).
2. **APIs & Services → Library**: enable **Google Sheets API** and **Google
   Drive API**.
3. **Google Auth Platform** (the OAuth consent screen): *Get started*, any app
   name, your email, audience **External**. Then **Audience → Test users**:
   add your own Google address.
4. **Clients → Create client**: type **Web application**. Under *Authorized
   redirect URIs* add `http://localhost:5678/rest/oauth2-credential/callback`
   (n8n shows the same URL on its credential form). Create, and keep the
   window with the client ID and secret open.
5. In n8n: **Credentials → Add → Google Sheets OAuth2 API**. Paste the client
   ID and secret, click **Sign in with Google**, choose your account. Google
   warns the app isn't verified; that's expected for your own app in testing
   mode, continue.

While the app is in testing mode Google expires the sign-in after 7 days;
reconnect the credential when that happens.

## 4. Connect the workflow

Open **Statement intake** in n8n:

1. In **Prepare file**, replace `PASTE_YOUR_SPREADSHEET_ID_HERE` with your ID.
2. In each of **Add to Statements / Review / Payouts**, pick the credential
   from step 3.
3. Save, then activate (publish) the workflow.

## 5. Try it

Open the form URL from the **Upload statement** node (production URL), and
upload a file from `data/statements/`:

| File | What you should see |
|---|---|
| `harbour_2026Q2.csv` | 14/14 automatic, payouts added |
| `harbour_2026Q3.csv` | 14/14 automatic, but **HELD**: the stated total is off by 25.00; no payouts |
| `stream_north_2026-09.csv` | 14 automatic, 11 in Review (typos with suggestions, songs that aren't ours, a duplicate) |
| `pacific_2026H1.csv` | 11 automatic, the negative adjustment in Review |
| any other CSV | "Could not process this file" |

## What leaves your machine

Only what the workflow writes to the spreadsheet: file names, song titles,
amounts, suggestions and payout totals (all synthetic here). The statement
files themselves and the catalogue stay local. With real data, this is the
point to check against the company's data rules before connecting.
