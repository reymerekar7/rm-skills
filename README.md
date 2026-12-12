# rm-skills

A collection of Claude Code skills I built and use daily. More coming soon.

## Skills

| Skill | Description | API Key Required |
|-------|-------------|-----------------|
| [ll-workflow-scorecard](skills/ll-workflow-scorecard/) | Interviews you about an AI workflow idea and builds an interactive scorecard: map it, check if an agent can own it, put a real number on it | Python 3 (stdlib only) |
| [workflow-scorecard](skills/workflow-scorecard/) | Compare AI workflow candidates, map the work, and scope a measurable first release | None |
| [infographic-generator](skills/infographic-generator/) | Build infographic PNGs from any topic — bring your brand book and reference images | Node.js + Playwright only |
| [video-performance-analyzer](skills/video-performance-analyzer/) | Analyze short-form videos for transcript, performance scoring, and repurposing ideas | `GEMINI_API_KEY` |
| [x-scanner](skills/x-scanner/) | Scan X/Twitter for AI news from a configurable watchlist of accounts via xAI Grok API | `XAI_API_KEY` |
| [gmail-triage](skills/gmail-triage/) | Triage Gmail inbox — flag important, summarize newsletters, clean up noise | Google Workspace CLI |
| [linkedin-asset-analyzer](skills/linkedin-asset-analyzer/) | Analyze LinkedIn carousels and infographics — visual design, engagement mechanics, and why it worked | None |
| [twitter-reader](skills/twitter-reader/) | Fetch tweet content by URL using Jina.ai reader API | `JINA_API_KEY` |

## Install

```bash
# List available skills
npx skills add reymerekar7/rm-skills --list

# Install a specific skill
npx skills add reymerekar7/rm-skills --skill workflow-scorecard

# Install all skills
npx skills add reymerekar7/rm-skills --all
```

## Setup

Each skill needs its own API key or tool. Add keys to a `.env` file at your project root:

```bash
# Video Performance Analyzer
GEMINI_API_KEY=your_gemini_key

# X Scanner — get a key at https://x.ai/api
XAI_API_KEY=your_xai_key

# Twitter Reader
JINA_API_KEY=your_jina_key

# Gmail Triage — uses Google Workspace CLI instead of API key
# npm install -g @googleworkspace/cli && gws auth setup
```

## Per-Skill Details

### Lightning Lesson Workflow Scorecard

Bring an AI workflow idea (or a list of them) and the skill interviews you through the framework from the *Choose AI Workflows Worth Automating* lightning lesson: map the steps, check whether an agent can own it, then put a real number on it (capacity, cash, risk, time; cost to build and run; payback). It finishes by writing an interactive HTML scorecard filled with your answers that you can keep editing, print, or paste into a sponsor update. Run `/ll-workflow-scorecard` or ask your agent: "Help me score this use case." See the [skill's README](skills/ll-workflow-scorecard/README.md) for install options and a walkthrough, or [download the blank scorecard](skills/ll-workflow-scorecard/assets/scorecard.html) to fill in without chat.

```bash
npx skills add reymerekar7/rm-skills --skill ll-workflow-scorecard
```

### Workflow Scorecard

Compare candidate workflows by value and feasibility, map the leading process, and identify a practical first release. Ask your agent: “Use the workflow scorecard to compare these processes.” No API key or additional software is required by the skill.

### Infographic Generator

Builds multi-section HTML infographics and exports them to PNG via Playwright. Accepts brand context in any form — paste it inline, drop a file, or describe it — and/or reference images to match a layout style. Built-in default design system included — no setup needed beyond Playwright.

```bash
# Install Playwright (one-time)
cd /tmp && npm install playwright
```

Then just ask Claude:
```
Create an infographic about [topic]
Create an infographic about [topic]. My brand colors are #1A2744 and #6BA3D6, font is Inter.
Create an infographic about [topic]. Match this layout: [drop image]
```

**Requires:** Node.js only — no API key

### Video Performance Analyzer

Uses Google Gemini to extract transcripts and analyze short-form videos across 6 dimensions: hook strength, progressive intrigue, credibility signals, viewer-first framing, visual pattern interrupts, and CTA quality. Generates 4-8 repurposing ideas per video.

```bash
python scripts/analyze_video.py /path/to/video.mp4
python scripts/analyze_video.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

**Requires:** `pip install google-genai`

### X Scanner

Monitors a configurable watchlist of AI X/Twitter accounts using xAI's Grok API with native `x_search`. Produces a structured digest — FLAGGED launches, TRY THIS tools, LEARN NEXT, build ideas, content angles — and guarantees coverage of your must-watch accounts (auto re-scans any that get missed). Configure who you track in `watchlist.json`; includes a cron-ready script for automated daily digests.

```bash
python scripts/scan_x.py --summary-only
python scripts/scan_x.py --hours 6
python scripts/scan_x.py --query "Claude Code update"
```

**Requires:** an xAI API key (`XAI_API_KEY`) — get one at [x.ai/api](https://x.ai/api). No Python packages needed (stdlib only).

### LinkedIn Asset Analyzer

Analyzes LinkedIn carousels and infographics through 4 lenses: Format & Layout, Visual Design, Engagement Mechanics, and Why It Worked. Drop an image or PDF and get specific insights about what drove performance.

```
Analyze this carousel [drop image]
Why did this infographic perform? [drop image]
```

**Requires:** Nothing — works with Claude's built-in image reading

### Gmail Triage

Read-only inbox triage using Google Workspace CLI. Categorizes emails into Action Required, Newsletter, and Low Priority. Summarizes newsletters by topic and marks noise as read.

**Requires:** `npm install -g @googleworkspace/cli`

### Twitter Reader

Fetches tweet content from any public X/Twitter URL using Jina.ai's reader API. Returns clean Markdown with author info, timestamps, and media descriptions.

```bash
python scripts/fetch_tweet.py https://x.com/user/status/123456
scripts/fetch_tweets.sh url1 url2 url3
```

**Requires:** No Python packages (uses curl)

## License

MIT
