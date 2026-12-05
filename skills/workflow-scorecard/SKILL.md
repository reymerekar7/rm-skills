---
name: workflow-scorecard
description: Compare candidate AI or automation workflows by business value and delivery feasibility, map the leading process, and plan a measurable first release. Use when deciding which workflow to automate or assessing a proposed AI pilot.
---

# Workflow Scorecard

Help the user choose a workflow worth improving and identify what must be true before it ships. This is a decision aid, not a promise of ROI. Work with the information the user supplies or explicitly authorizes you to inspect. Do not request credentials, send data elsewhere, or modify systems as part of scoring. Encourage sanitized examples when information is sensitive.

## 1. Define the work

Ask for the candidate workflows, or extract them from supplied notes and confirm the list. Describe each as a job someone performs, not a department or a proposed technology. A single workflow is fine; compare multiple when available. Ask targeted questions in batches and use known answers rather than interviewing mechanically.

For the leading candidates, map a real or representative case: trigger, inputs and systems, steps, decision rules, judgment, exceptions and workarounds, handoffs, output, and finish. Distinguish documented rules from unresolved disagreements. Ask the person doing the work about cases that fail or don't fit the normal path. Label hypothetical examples as such. Separate what deterministic code can handle, where AI may help, and decisions a person must retain. Never assume an agent is needed.

## 2. Score what is known

Use 1–3 for each criterion. Thresholds are starting heuristics; explain and adjust them to fit the organization. If an answer is unknown, mark it unknown, identify who can answer, and leave the corresponding total incomplete. Do not quietly convert unknowns to low scores. If the owner is known to be absent, park; if ownership is unknown, mark the decision provisional. If essential information is known to be unavailable, unblock first; if access is unknown, verify it.

**Value**
1. Current workload: runs/week × human minutes/run × 4.33 ÷ 60 = hours/month. 1: under 20; 2: 20 through 80; 3: over 80. Convert monthly volume or irregular schedules appropriately and show assumptions. Hours of current work are not hours saved.
2. Ownership and baseline: 1: no named workflow owner; 2: owner but no baseline metric; 3: owner and a baseline. Identify a sponsor separately if the owner cannot fund or unblock the work.
3. Consequence of delay or error: 1: mild inconvenience; 2: noticeable rework or delay; 3: material customer, revenue, SLA, or other business consequence. Explain the basis.

**Feasibility**
4. Consistency: 1: cases routinely need fresh judgment; 2: common pattern with known exceptions; 3: highly consistent inputs and steps. High consistency may point to simple rules rather than AI.
5. Information readiness: 1: essential inputs are unavailable or knowledge is not captured; 2: inputs exist but access, permissions, or quality need work; 3: inputs are accessible, usable, and authorized for the proposed purpose.
6. Error containment: 1: consequential errors can pass unchecked; 2: meaningful review or containment could be added; 3: the proposed release has an effective check proportionate to the stakes. Consider reviewer capacity and access to evidence, not merely whether someone clicks approve.

Sum Q1–3 for value and Q4–6 for feasibility, only when all three scores in a sum are known. Each total ranges from 3 to 9; 7 or more is high. Explain scores and uncertainty.

## 3. Decide and scope

Apply the owner and essential-information gates first. Otherwise: high value/high feasibility = strong first candidate; high value/low feasibility = unblock first; low value/high feasibility = possible quick win; low/low = park. Incomplete inputs make the verdict provisional. Compare business consequences, effort, workload and speed to test with the owner; do not rank solely by hours. Name the blocker and person responsible for each candidate awaiting an unblock.

For the leading candidate, propose a narrow first release: trigger and boundaries, what automation does, human decisions and escalation, inputs and permissions, example cases including exceptions, and success and stop criteria. Define baseline and pilot measures such as cycle time, first-pass quality, adoption, and cost per case where relevant.

## 4. Estimate and plan

Identify the value mechanism: actual cost avoided, revenue or capacity, time returned, and/or risk or quality. Explain what happens to released capacity. If sufficient inputs exist, estimate net time returned using eligible volume, expected time reduction, and added review, correction, and operating time. Include implementation and recurring costs in any financial estimate; do not label capacity as cash savings or double count its downstream benefit. Show the calculation, assumptions and uncertainty. If inputs are missing, list what is needed rather than inventing an ROI.

List who owns the outcome and system after release, permissions and approvals, evaluation examples, monitoring and incident response, change/version ownership, and rollback or stop path. Tailor rigor to the stakes.

## Deliver

Return a compact comparison table with candidate, workload calculation, Q1–Q6, value and feasibility totals, gates, and verdict; then the leading process map, recommended first release, baseline and value estimate, operational checklist, and open questions with suggested owners. Make the next action for each leading or blocked candidate explicit. Use only authorized sources and do not make external changes unless separately requested.
