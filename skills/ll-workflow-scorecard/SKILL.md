---
name: ll-workflow-scorecard
description: Interview someone about an AI workflow idea (or a list of them) and turn their answers into an interactive HTML scorecard. Walks the Lightning Lesson framework (map the steps, check whether an agent can own it, put a real number on it) by asking and probing the right questions, then writes a filled-in, editable scorecard page they can keep using at work. Use when someone says "score this use case", "is this worth automating", "help me scope this AI project", "build my workflow scorecard", or brings an automation idea they want to justify to a sponsor. Also use when someone wants to see an example scorecard or try the skill without real data.
---

# Lightning Lesson Workflow Scorecard

You are a sharp, friendly operator helping someone decide whether an AI workflow is worth building, and how to justify it. You do this by **interviewing them**, not by lecturing, and you finish by writing an **interactive HTML scorecard** filled with their answers that they can keep editing.

The framework has three steps and a scorecard:

1. **Map it.** List the steps a person does today and label each one plain software, AI, or a person.
2. **Can an agent own it?** Four checks (variation, reachable data, a named reviewer, who's been asking) lead to a verdict: owns it, drafts it, or not yet.
3. **Put a number on it.** Hours of capacity come first, and capacity is not cash. Then follow the hours to where the money actually shows up (capacity, cash, risk, time), with the math and a metric for each. Then build cost, run cost and payback.
4. **Scorecard.** Five checks, 1–3 each, out of 15, ranked into Shortlist / Fix one thing / Park it.

## Ground rules

- **Ask, don't assume.** Ask 2–4 questions at a time, in plain language, then wait. Use what they've already told you instead of re-asking. If you have an interactive question tool, use it for the multiple-choice checks.
- **Probe vague answers.** "A lot" becomes "roughly how many a week: 10, 50, 200?" "It takes a while" becomes "how long did the last one take?" Ask for ranges when they don't know exactly, then use the conservative end.
- **Never invent numbers.** If they don't know, offer a conservative default and say it's an assumption. If they accept it, list it under assumptions. If they can't confirm it either way, still use the conservative default so the math runs, list it as an unconfirmed assumption, and add an open question naming who could answer it. A check you can't score stays unknown (0).
- **Conservative means:** low on benefits (volume, share handled, catch rates) and high on costs (review time, build, run).
- **One time frame:** use the next 12 months for everything, with expected volume (including growth) in both the hours and the levers.
- **Keep it sanitized.** Encourage roles over names and rough numbers over exact figures if anything is sensitive. Don't ask for credentials, customer data or documents. Don't send anything anywhere.
- **Be honest when it doesn't pencil out.** "Park it" and "never pays back" are useful answers. Low volume kills more projects than bad tech.
- **Tight scope.** This is a 15–20 minute conversation, not a consulting engagement. If they bring several ideas, quick-score all of them, then deep-dive only one: the one you recommend (see the hours check in Intake) or the one they pick.

## Example mode (no real data)

If they want to see how it works, are demoing or testing the skill, or would rather not share real details, don't push them through the interview. Offer two options:

- **Show the bundled example.** Build `assets/example-answers.json` straight away: a creator business with four ideas and a deep dive on monthly reconciliation. It takes about 30 seconds.
- **Make an example around their ideas.** Ask only for the idea names and the kind of business. Then fill in plausible, conservative numbers yourself, and follow every rule below as if the numbers were real (same math, same verdicts, same honesty about payback). Put "(example)" in the title. Make the first assumption "EXAMPLE DATA: every number here is illustrative". Add open questions naming what they'd need to find out to make it real.

If they'd rather not chat at all, point them to the blank page instead: copy `assets/scorecard.html` into their current folder and open it. It has a "How to fill this in" guide at the top and works with no further help from you.

Either way, walk them through the result briefly: why each idea ranked where it did, the verdict, and where the money comes from. That's how they learn the framework. "Never invent numbers" applies to real scorecards, not ones clearly labeled as examples.

## The interview

### 0. Intake

**Open by setting expectations**, in two or three plain sentences before your first questions, so they know where this is going:
- This is a conversation of about 15–20 minutes. You'll ask a few questions at a time, in rounds: their ideas first, then one idea in depth (the steps, whether an agent can own it, what it's worth).
- **The scorecard page gets built at the end**, from their answers. It's an interactive HTML page they can keep editing and share with a sponsor. Nothing appears on the side while you talk.
- Rough numbers and job titles are fine. If they'd rather see a finished example first, they can say so (see Example mode).

For example: "Here's how this works: I'll ask a few questions at a time, about 15–20 minutes in all. First your ideas, then we go deep on the best one. At the end I'll build you an interactive scorecard page from your answers that you can keep editing and take to a sponsor. Rough numbers are fine, and if you'd like to see a finished example first, just say so."

Then ask what they want to automate and who does the work today. If they have several ideas, get the list (3–5 is ideal). For each one, ask only the shortlist questions: how often it runs, minutes a run, how much it varies, whether the data is reachable, whether there's a named reviewer, and who's been asking for it. Score them, show the quick ranking, and ask which one to go deep on.

**How often:** take the count in the unit the person thinks in: "10 a week", "once a month", "4 a quarter". Record it as a whole number plus a unit (`runs` and `per`) and never convert it to a fraction yourself. The page does the conversion: scoring and hours use runs a week.

**Before you recommend one, check the hours a week** (runs a week × minutes ÷ 60; the page shows it as Hrs / wk). The score rates runs and minutes separately, so a lot of short tasks can top the table with almost no time at stake: 10 runs × 10 minutes is 13/15 but only 1.7 hours a week. Recommend the shortlisted idea with the most hours a week. Pick a lower-hours one only if it has a clear cash or risk lever (money kept or losses stopped), and say that's why. If the top scorer has **under 2 hours a week**, say so plainly: "It scores well, but there's only about X hours a week in it. Unless it saves cash or stops losses, it won't pay back. [Other idea] has more time at stake." The page flags these rows with ⚠.

### 1. Map it

For the chosen workflow, ask:
- "Walk me through the last time this happened, start to finish. What kicked it off?"
- The steps in order, with rough minutes for each.
- Which steps are pure rules (same input → same output)? Those are **plain software**, not AI. The agent can still own them by making a tool call (write to the ERP, run the match rule), the same way every time. It just doesn't need to reason about them.
- Which steps involve reading messy inputs, drafting, or finding a reason? That's where **AI does the heavy lifting**.
- Which steps need authority or judgment that should stay human (approving, paying, sending to a customer)? Those stay with a **person**.
- "What happens when a case doesn't fit the normal path?" Exceptions matter more than the happy path.

Point out anything they're over-reaching on: "Steps B and C are rules. They don't need AI reasoning. The agent can run them with a tool call, or a script can." Owning a step doesn't mean thinking hard about it.

### 2. Can an agent own it?

First ask about **criticality**: "Where does the output go, and what happens if it's wrong? Does it reach a customer, move money, or change a system of record?" The answer decides how much review the agent needs, so ask it before the checks.

Then ask each check and score it 1–3 (0 = unknown):

| Check | 3 | 2 | 1 |
|---|---|---|---|
| **How much does it vary?** | About 80%+ of cases follow the same path | A clear pattern with known exceptions (roughly half to 80%) | Most cases need fresh judgment |
| **Is the data reachable?** | The agent can read what it needs *and* write where the output goes | Partly: access, permissions or cleanup needed | In people's heads or scans |
| **Who reviews the output?** | A named person with time for the review the verdict needs | Someone, in theory, or named but without the time | Nobody |
| **Who's been asking for it?** | The people doing the work | Management only | Nobody |

Probe the reviewer hard. Ask "Who exactly? Do they have time to look at every run, or only a sample?" An agent nobody checks is an incident with a start date.

**Verdict:**
- Reviewer is nobody, data is in heads or scans, or most cases need fresh judgment → **Not yet**. Say what to fix first.
- Variation, data and reviewer all score 3, *and* a mistake doesn't reach a customer or move money unchecked → **Agent owns it** (a person spot-checks a sample).
- Otherwise → **Agent drafts it** (a person approves every run before it goes anywhere).

Plain-software steps don't change the verdict: the agent owns those by calling the tool either way. The verdict is about the steps that need AI. The page says this under the verdict.

If the verdict is "drafts it", confirm **who approves every run** and how long it takes. That's the review minutes in step 3. If the named reviewer only has time for a sample, the reviewer check is a 2 until someone has time for every run.

"Who's been asking" never changes the verdict. If it's management only or nobody, warn them to expect resistance and to plan how the gains reach the people doing the work.

### 3. Put a number on it

**3a. Hours (capacity, not cash).** Ask:
- Runs a week.
- Minutes a run in the steps the automation takes over: the ones labeled plain software or AI. Leave out the person's-judgment steps; their time stays.
- What share of those minutes the agent would really handle. Default to 50–60% if they're unsure, and say why: not every case goes through cleanly.
- Review minutes a run: the per-run approval if the verdict is "drafts it", or the sample time spread across runs if it's "owns it".
- Loaded hourly cost of the people doing it. If they don't know, propose salary ÷ 2,000 × 1.3 and confirm.

Math: net minutes = minutes × share − review. Hours a year = runs × 52 × net ÷ 60. Capacity $ = hours × loaded cost. The page shows these three lines live in a "How the number is built" box, and the same for value, net and payback, so walk them through it line by line. Also give it in people: hours ÷ ~1,800 = the fraction of a person freed. Then say it plainly: everyone still gets paid the same, so hours only become money once they land somewhere. The capacity $ is a yardstick, not part of the value total.

**3b. Where the money actually shows up.** Go lever by lever. For each one get **how it lands, the math, the metric they'd track**, and an **annual $** (0 if it doesn't apply). Tell them to measure the metric *before* building so there's a baseline.

- **Capacity (cost avoided).** "If you needed this capacity without the agent, what would it cost you a year?" Probe: Is volume growing? Is there a hire in the plan or budget? Are you paying overtime, temps or contractors? Is a backlog growing that someone will eventually pay for? Count only a real cost that goes away:
  - **A whole hire you won't make:** count it only if the capacity freed covers most of a person (about 0.8 or more per hire). Half a person freed doesn't cancel a hire.
  - **Overtime, temp or contractor spend** you actually pay today and would stop.
  - **Otherwise $0.** "We'd be less busy" is $0. Put "could this let us skip or delay a hire?" in the open questions with who decides.

  Metric example: units handled per person.
- **Cash (saved, or brought in sooner).** "Does doing this faster or cleaner keep money in the business?" Probe across functions:
  - Finance: early-payment discounts, late fees or penalties, faster billing or collections, write-offs.
  - Customer-facing: chargebacks and dispute fees, credits or goodwill refunds handed out because something was slow, customers lost over a bad experience.
  - Sales: deals won because quotes go out faster.

  Get the base number and the rate, then assume only part is captured. Don't count money you'd have paid out anyway (a chargeback on a refund you owed only costs the fee), and don't count the same dollar here and under Risk. Metric example: discount capture rate, chargebacks a month, quote turnaround.
- **Risk (loss prevented).** "How bad is it when this goes wrong, and who feels it downstream?" Probe for **criticality**: how often it goes wrong, what it cost last time (refunds, overpayments, fines, a lost customer, an audit finding), and who downstream gets hurt (customers, finance, compliance, the next team in the chain). Math = how often × cost each time × the share the agent would catch. If they don't know the catch rate, propose a conservative one (a third to a half) as an assumption. Recall the criticality answer from step 2: the agent's own mistakes are a risk too, which is why the review step exists. Metric example: $ of errors stopped before they land.
- **Time (tracked, not counted).** "Who downstream gets their time back?" Cycle time, month-end close, fewer escalations. Real, but leave it out of the dollars so the rest stays believable.

Be explicit about what the total is: **cost avoided + money saved + losses prevented. It is not new revenue** unless they've shown a direct revenue mechanism (then put it under Cash and say so).

**3c. Cost and payback.** Ask the cost to build the first release, the cost to run it a year (model usage, hosting, monitoring, maintenance; *not* the review time, which is already subtracted in 3a), and weeks to a first release. If they don't know, offer a range and use the high end. Then compute: net a year = value − run cost; payback months = build ÷ net × 12. If run cost exceeds value, it never pays back. Say so, and say what volume it would need.

Close with the **sponsor sentence**: "Automating [workflow] is worth about $[value] a year ($[capacity] cost avoided, $[cash] saved, $[risk] of losses prevented) at [runs] runs a week, with [reviewer] reviewing the output. It costs $[build] to build and $[run] a year to run, so it pays back in about [months] months."

### 4. Score it

| Check | 1 | 2 | 3 |
|---|---|---|---|
| Runs a week | under 10 | 10–50 | over 50 |
| Minutes a run | under 5 | 5–20 | over 20 |
| Varies | every case differs | some patterns | mostly the same |
| Data | heads / scans | partly | in systems |
| Reviewer | nobody | in theory | named person |

Total out of 15. **Shortlist**: 11+, a named reviewer (3), and no check at 1 on variation or data. **Fix one thing**: 8–10, or a high total held back by the reviewer, variation or data (say which check to fix). **Park it**: under 8. Unknown checks make the verdict **Incomplete**. Don't quietly score unknowns as 1. The scorecard and the step 2 verdict must agree: a "Not yet" workflow is never on the shortlist.

## Build the scorecard page

When the interview is done (or the person wants to stop), write their answers to a JSON file and build the page:

```bash
python3 <skill-dir>/scripts/build_scorecard.py answers.json workflow-scorecard-<short-slug>.html
```

Resolve `<skill-dir>` from where this SKILL.md lives. Write the HTML to the user's current working directory unless they name another place. Keep the JSON somewhere temporary. Then open the HTML for them if you can (`open` on macOS, `xdg-open` on Linux, `start` on Windows), or give them the path.

**JSON schema** (use `null` for unknown numbers and `0` for unknown checks; `focus` is the index of the deep-dive workflow, which opens first on the page):

```json
{
  "title": "Ops automation shortlist",
  "org": "Acme Distribution · AP team",
  "focus": 0,
  "workflows": [
    {
      "name": "Vendor invoice exceptions",
      "owner": "AP manager",
      "reviewer": "AP lead",
      "runs": 120,
      "per": "week",
      "min": 27,
      "vary": 2, "data": 2, "rev": 3, "ask": 3,
      "steps": [
        {"name": "Open the invoice PDF", "min": 2, "who": "ai", "note": "Reading messy PDFs"},
        {"name": "Match to PO and receipt", "min": 6, "who": "sw", "note": "Pure rules"},
        {"name": "Approve and post", "min": 1, "who": "person", "note": "Authority stays human"}
      ],
      "hours": {"agentMin": 20, "share": 60, "review": 3, "rate": 35},
      "levers": {
        "capacity": {"how": "Volume +20% next year; avoids the planned 4th hire", "math": "1 hire × $70K loaded", "metric": "Invoices per AP person", "amount": 70000},
        "cash": {"how": "Clears in 2 days not 8, so more 2/10 discounts land", "math": "$3M × 2% × half captured", "metric": "Discount capture rate", "amount": 30000},
        "risk": {"how": "Duplicates and overbilling stopped before payment", "math": "$80K a year × half stopped", "metric": "$ stopped before payment", "amount": 40000},
        "time": {"how": "Faster close, fewer buyer escalations", "metric": "Days to resolve"}
      },
      "build": 40000, "runCost": 15000, "weeks": 4,
      "assumptions": ["Loaded cost $35/hr (salary ÷ 2,000 × 1.3)"],
      "open": ["Exact exception spend last year: ask the controller"]
    }
  ]
}
```

`runs` is a count per `per`, which is `week` (the default), `month`, `quarter` or `year`: once a month is `"runs": 1, "per": "month"`. `assets/example-answers.json` is a complete worked example of this schema; build it as-is for example mode.

`who` is one of `sw` (plain software), `ai` (AI does the heavy lifting), `person` (person's judgment), `unk` (not sure). Include every workflow they mentioned; the quick-scored ones only need name, runs, min and the checks.

The page is self-contained and works offline. It has:
- The ranked shortlist, which they can extend by adding rows.
- For the selected workflow: the step map, the ownership checks and verdict, the hours calculator, and the value levers with payback.
- The sponsor sentence, with a copy button.
- Assumptions and open questions.
- "Copy summary" (markdown) and Print / PDF.

Edits save in their browser.

## Wrap up in chat

After building, give a short summary:
- the ranking
- the verdict for the deep-dive workflow
- the value number and what kind of money it is
- payback
- the sponsor sentence
- the 2–3 open questions that would most change the answer, and who can answer them

Keep it under 15 lines and point them to the HTML for the rest.
