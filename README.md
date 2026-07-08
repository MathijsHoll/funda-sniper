# Funda Sniper

Scans Funda every 5 minutes for new "koop" (buy) listings near Nesselande matching:

- Within 30km of Nesselande
- Max price €360,000
- Min living area 55m²
- House or apartment
- Garden required
- Min 2 bedrooms

Sends a Telegram message the moment a new matching listing appears.

Price, area and property type are pre-filtered by the Funda search URL you build yourself
(see step 2). Garden and bedroom count are re-checked precisely from each listing's own
page by the scraper, since Funda's simple search UI doesn't expose a bedrooms filter.

## Setup

### 1. Get your Telegram chat ID

You already have a bot token from @BotFather. Send your bot any message on Telegram, then
open this URL in your browser (replace `<TOKEN>`):

```
https://api.telegram.org/bot<TOKEN>/getUpdates
```

Look for `"chat":{"id":...}` in the response — that number is your chat ID.

### 2. Build your Funda search URL

Go to [funda.nl](https://www.funda.nl), search **koop**, set location to Nesselande with a
30km radius, max price €360,000, property type house + apartment, living area min 55m², and
turn on the garden filter. **Also set the sort order to "Datum - nieuw naar oud" (newest
first)** — Funda's default "Relevantie" sort reshuffles between identical requests, which
makes the scanner think old listings are "new" every run. Copy the final URL from your
browser's address bar — you'll paste it in as a secret below.

### 3. Create the GitHub repo and secrets

Make the repo **public** (running every 5 minutes uses ~8,600 Actions minutes/month, which
exceeds the 2,000 free minutes private repos get — public repos have unlimited free minutes).

Add these repository secrets (Settings → Secrets and variables → Actions):

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`
- `FUNDA_SEARCH_URL` — the URL from step 2

### 4. First run (bootstrap)

Go to the Actions tab, run the "Funda Sniper Scan" workflow manually once
(`workflow_dispatch`). This first run records every currently-matching listing as "already
seen" without sending any Telegram messages — otherwise you'd get spammed with every
existing match at once. Check the run log to confirm it found listings and committed
`seen_ids.json`.

### 5. Let it run

After a clean first run, the `*/5 * * * *` cron schedule takes over automatically. You'll
get a Telegram message only for listings that are new since the last scan.

## Local testing

```
pip install -r requirements.txt
playwright install --with-deps chromium

export FUNDA_SEARCH_URL="..."
export TELEGRAM_BOT_TOKEN="..."
export TELEGRAM_CHAT_ID="..."
export DRY_RUN=1   # prints what would be sent instead of calling Telegram

python main.py
```

Run it twice: the first run bootstraps `seen_ids.json`, the second run should report "0 new"
unless a listing actually appeared in between.

## If Funda blocks the scraper

Funda's anti-bot protection is known to be stricter toward cloud/datacenter IPs (like GitHub
Actions runners) than toward home IPs. If the scan run's log shows a "Blocked by Funda"
error (and you get a Telegram warning about it), the GitHub Actions approach may not be
viable long-term — the fallback options are a residential proxy service, or running
`main.py` on a schedule from your own PC/NAS instead.
