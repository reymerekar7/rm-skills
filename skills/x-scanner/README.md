# X/Twitter Scanner

Scan X/Twitter for recent posts from a curated list of AI creators and news accounts using xAI's Grok API.

## What It Does

- Monitors a configurable list of AI-focused X/Twitter accounts for noteworthy posts
- Produces a structured digest: FLAGGED launches, TRY THIS tools, LEARN NEXT, build ideas, content angles
- Guarantees coverage of your must-watch accounts (auto re-scans any that get missed) and appends a coverage check
- Supports freeform topic search across all of X
- Includes a cron-ready script for automated daily scans

## Prerequisites

- **XAI_API_KEY** — get one from [x.ai/api](https://x.ai/api)
- Python 3.9+ (no external packages needed — uses stdlib only)

## Usage

```bash
# Default scan — all accounts, last 48 hours
python scripts/scan_x.py

# Last 6 hours, summary only
python scripts/scan_x.py --hours 6 --summary-only

# Specific accounts (scans exactly what you pass, no fallback)
python scripts/scan_x.py --handles karpathy sama AnthropicAI

# Freeform topic search
python scripts/scan_x.py --query "Claude Code update"
```

## Configure Who You Track

Edit `watchlist.json` (next to the `scripts/` folder) — not the script. Put your can't-miss
accounts in `must_surface_handles`, and organize the rest into named `groups`. Handles can be
plain strings or `{ "handle": "...", "note": "..." }` objects. If the file is missing or
invalid, the script falls back to baked-in defaults. See `SKILL.md` for the full breakdown.

## Automated Scanning

Use `scripts/scheduled_scan.sh` with cron for automated daily digests (writes to a `digests/`
folder next to the script):

```bash
# Add to crontab — scan twice a day at 8am and 8pm
0 8,20 * * * /path/to/skills/x-scanner/scripts/scheduled_scan.sh
```

## API Key Setup

Set it in the environment, or add it to a `.env` file (the script walks up the directory tree
to find one):
```
XAI_API_KEY=your_key_here
```
