# Lightning Lesson Workflow Scorecard

Bring an AI workflow idea, or a list of them, and Claude interviews you through the framework from the *Choose AI Workflows Worth Automating* lightning lesson. At the end it builds an interactive scorecard page from your answers that you can keep editing and take to a sponsor.

Rather not chat? The same page also works on its own: [download the blank scorecard](#fill-it-in-yourself-no-chat), open it in a browser and fill it in.

The framework:

1. **Map it.** List the steps a person does today and label each one: plain software, AI, or a person's judgment.
2. **Can an agent own it?** Four checks (variation, reachable data, a named reviewer, who's been asking) give a verdict: the agent owns it, the agent drafts it, or not yet.
3. **Put a number on it.** Hours first (capacity, not cash), then where the money actually shows up (capacity, cash, risk, time), then build cost, run cost and payback.
4. **Score it.** Five checks out of 15, ranked into Shortlist, Fix one thing, or Park it.

## Install

You need [Claude Code](https://claude.com/claude-code) and Python 3; the build script uses only the standard library. The `npx` installer needs Node.js 22.20 or later.

**Just this skill, in the current project** (goes to `.claude/skills/`):

```bash
npx skills add reymerekar7/rm-skills --skill ll-workflow-scorecard -a claude-code
```

**Just this skill, for all your projects** (goes to `~/.claude/skills/`):

```bash
npx skills add reymerekar7/rm-skills --skill ll-workflow-scorecard -a claude-code -g
```

**Without npx:** copy the folder into your skills directory yourself.

```bash
git clone https://github.com/reymerekar7/rm-skills.git
```

```bash
cp -R rm-skills/skills/ll-workflow-scorecard ~/.claude/skills/
```

Restart Claude Code, or start a new session, so it picks up the skill.

## Use it

Run the slash command:

```
/ll-workflow-scorecard
```

You can add your ideas after the command so it skips the first question:

```
/ll-workflow-scorecard vendor invoice exceptions, monthly bank reconciliation, onboarding emails
```

Or just ask in plain words. Any of these will start it:

- "Is this worth automating?"
- "Help me score this use case."
- "Build my workflow scorecard."
- "Show me an example scorecard." (skips the interview, see below)

## How a session works

It's a conversation of about 15 to 20 minutes. Claude asks a few questions at a time and waits for your answers.

1. **Your ideas.** For each one: how often it happens (in whatever unit fits: 10 a week, once a month, 4 a quarter), minutes per run, how much it varies, whether the data is reachable, who would review the output, and who's been asking for it. Claude quick-scores them and recommends one to go deep on.
2. **The deep dive** on that one idea: the steps, whether an agent can own it, the hours it frees, where the money shows up, and what it costs to build and run.
3. **The page.** Claude builds the scorecard at the end, saves it as `workflow-scorecard-<name>.html` in your current folder and opens it. Nothing appears on the side while you talk.
4. **A short summary in chat:** the ranking, the verdict, the value and payback, a sentence for your sponsor, and the open questions that would most change the answer.

Rough numbers and job titles are fine. When you don't know something, Claude suggests a conservative default and lists it as an assumption. It won't invent numbers, and it will tell you plainly if an idea doesn't pay back.

### Just want to see it?

Say "show me an example" and Claude builds the bundled example straight away: a small creator business with four ideas and a deep dive on monthly revenue reconciliation. Or give it your idea names and type of business, and it will make a clearly labeled example around them without asking for real numbers.

## Fill it in yourself (no chat)

The scorecard is a single HTML file you can open in any browser and fill in yourself. You don't need Claude or an install.

Download the blank page:

```bash
curl -O https://raw.githubusercontent.com/reymerekar7/rm-skills/main/skills/ll-workflow-scorecard/assets/scorecard.html
```

Or, on GitHub, open [`assets/scorecard.html`](assets/scorecard.html) and click **Download raw file**. If you installed the skill, it's already at `.claude/skills/ll-workflow-scorecard/assets/scorecard.html`.

Open it in your browser. A **How to fill this in** panel at the top walks you through it:

1. Click the title to rename the page.
2. List your ideas in the table and pick one to go deep on.
3. Map its steps, answer the four checks, then put a number on it.
4. Share it with **Copy summary** or **Print / PDF**.

The scores, verdict, hours and payback update as you type. What you lose without the chat is the probing: nobody pushes back on optimistic numbers. Use the rules of thumb in the panel, and take the low end for benefits and the high end for costs.

Your edits save in your browser for that file. Keep one file per shortlist, and if you move or rename the file, it starts blank again, so print or copy the summary before you do.

## The scorecard page

One self-contained HTML file that works offline and sends nothing anywhere.

- **Ranked shortlist.** Score, verdict and hours a week for every idea. Rows under 2 hours a week get a ⚠, because the hours alone won't pay for them. Add rows for new ideas.
- **Step map** for the selected workflow, with minutes by software, AI and person.
- **Ownership checks and verdict.**
- **Hours calculator and value levers**, each showing its math, plus payback.
- **Sponsor sentence** with a copy button.
- **Assumptions and open questions.**
- **Copy summary** (Markdown) and **Print / PDF**.

Your edits save in your browser. **Reset** goes back to the version Claude built. If you continue the conversation and Claude rebuilds the page, the new version replaces your on-page edits, so make changes in chat until the interview is done.

## Build a page yourself

The page is built from a JSON file of answers. To see the format, or to rebuild after editing the JSON by hand:

```bash
python3 scripts/build_scorecard.py assets/example-answers.json my-scorecard.html
```

The schema is documented in `SKILL.md`, and `assets/example-answers.json` is a complete worked example.

## Files

| File | What it is |
|---|---|
| `SKILL.md` | The interview Claude follows |
| `scripts/build_scorecard.py` | Checks the answers JSON and fills in the page |
| `assets/scorecard.html` | The interactive page: blank on its own, filled in by the build script |
| `assets/example-answers.json` | The bundled example |
