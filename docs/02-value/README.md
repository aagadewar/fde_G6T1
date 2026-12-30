# 02 Value

Process maps + value narrative (1.6), token and cost model (1.7) and ROI model are **not started yet**. This page currently holds only the **success criteria sheet (increment 1.4)**.

> **SYNTHETIC DATA.** Built from the role-played interviews in [`../01-discovery/README.md`](../01-discovery/README.md). Northbridge is fictional, and every baseline is invented for the exercise.

---

## Success criteria sheet (increment 1.4)

**Status:** draft v0.1 · **Author role:** Trust and Eval · **Review by:** Client Lead (a different role) · **For confirmation by:** sponsor at the Sprint 1 review (Day 6)

**Acceptance (from the brief):**
- [x] At least 5 measurable metrics, each with a baseline, target and method
- [x] Accuracy, time saved, cost per break and a safety metric (unapproved writes = 0) are all included
- [x] Every criterion has all six parts: metric, baseline, target, method, owner, date
- [x] Every baseline that is a guess is marked

**Source tags (same as discovery):**
- **S:** said by a stakeholder
- **M:** measured, from a report or our own arithmetic on one
- **A:** assumed
- **⚠ guess:** baseline not yet verified; it must be checked before the target can be signed off

**Dates:** given as days of the 22-day programme.
- **Sprint 4 eval (Days 17–18)** is when we can first measure in the sandbox against the golden set.
- **Pilot end** is after the programme. These metrics can only be measured on live desk data, so the target is a commitment for the pilot, not for the sandbox.

---

### Where each criterion comes from

| Stakeholder said (discovery) | What was missing | Criterion |
|---|---|---|
| "Fewer fails", "halve it" (sponsor) | A baseline and a period | SC-01 |
| "Cheaper", "about 440 rupees" (sponsor) | Cost of what, per what | SC-02 |
| "Analysts would not touch routine breaks" (sponsor) | A number; time net of review | SC-03 |
| "Most of the day is chasing, not fixing" (ops lead) | Which steps, how long | SC-04 |
| "Escalations that are just SOP questions" (ops lead) | A split between real and avoidable escalations | SC-05 |
| "Wrong twice and they stop opening it" (ops lead) | Which errors, counted how | SC-06 |
| "A fluent answer with no source is worse than no answer" (compliance) | What counts as grounded | SC-07 |
| "Drafts good enough to send" (ops lead) | Who judges, on what scale | SC-08 |
| "Two or three in a sample of 25 shouldn't have gone out" (compliance) | A guardrail limit | SC-09, SC-10 |
| "Nothing without four eyes", "not in someone's logs" (compliance) | Not a metric: these must always hold | HG-1 to HG-4 |
| "Fully automated by next quarter" (sponsor) | **Not a criterion.** It became "what must never happen". | HG-1 |

---

### The criteria

#### Outcome: did the result change? (owner: sponsor)

| ID | Metric (what is counted, unit) | Baseline (value, how found) | Target | Method (how, how often) | Owner | Date |
|---|---|---|---|---|---|---|
| **SC-01** | Share of breaks still open after T+2, % of daily breaks | **6%** (S, ageing report; ⚠ guess until we see 3 months of the report) | **≤ 3%** | Daily ageing report. Compare pilot breaks with breaks handled without the copilot over a 4-week rolling window. | Head of Settlement Ops | Target at pilot end; reviewed weekly. Cannot be measured in the sandbox. |
| **SC-02** | Cost per break, INR: analyst minutes × loaded rate + model and infrastructure cost per break | **₹264** labour only (M: 22 min × ₹12/min (S)). The sponsor quotes **₹440** (A, ⚠ guess, may include penalties). **Unresolved.** | **≤ ₹175** at the Sprint 4 checkpoint; **≤ ₹140** at pilot end | Cost model (1.7) plus per-run model cost from Langfuse traces (4.3), times measured minutes (SC-03). Recomputed per eval run. | Head of Settlement Ops (finance holds the rate) | Baseline agreed with finance by Day 4 (1.7); checkpoint Day 18; target at pilot end |

#### Operations: did the work change? (owner: ops lead)

| ID | Metric | Baseline | Target | Method | Owner | Date |
|---|---|---|---|---|---|---|
| **SC-03** | Mean **net** handling minutes per break, including analyst review time, across *all* breaks (assisted and manual) | **22 min** (S, from ticket timestamps; matches one timed walk-through) | **≤ 15 min** at Sprint 4 (estimate); **≤ 11 min** at pilot end | Time a weekly sample of 50 breaks, start to close, covering both assisted and manual breaks. Average weighted by coverage (see the worked example below). | Ops team lead | Checkpoint Day 18 (simulated on the golden set); target at pilot end |
| **SC-04** | Minutes per break spent finding the right SOP and chasing the counterparty (steps 3 and 4 of the walk-through) | **13 min** (S; ⚠ guess, based on **one** break) | **≤ 6 min** | Time study on 20 breaks before the pilot to fix the baseline, then the weekly sample from SC-03 | Ops team lead | Baseline re-measured by Day 8; target at pilot end |
| **SC-05** | Share of breaks escalated to a senior or to compliance, % | **35%** (S, ticket tags). The split is unknown: the ops lead thinks more than half are SOP questions (A, ⚠ guess). | **≤ 20%**, without losing genuine escalations (see SC-06b) | Weekly ticket tag count. Before the pilot, sample 50 escalated tickets to split them into "SOP question" and "genuine decision". | Ops team lead | Split measured by Day 8; target at pilot end |

#### Quality: is the output good enough? (owner: the builders, i.e. AI Builder with Trust and Eval)

| ID | Metric | Baseline | Target | Method | Owner | Date |
|---|---|---|---|---|---|---|
| **SC-06a** | Break-type triage **precision and recall per type** (6 types) on the golden set | None, because this is a new capability. Human agreement is unknown -> two analysts label 40 breaks independently (A). | Recall ≥ 0.90 and precision ≥ 0.85 overall. **Floor: no type below 0.80 recall.** | Offline eval (`backend/evals/run_evals.py`) on golden set v1: 40 cases (28 typical, 6 edge, 6 adversarial). Report counts, not just %. Run on every PR from Sprint 4. | AI Builder | v0 on 20 breaks at Day 7 (2.1); v1 at Days 17–18 (4.1, 4.2) |
| **SC-06b** | Recall of **genuine escalations**: breaks that must go to a human are flagged for escalation | Unknown (A) | **≥ 0.95** | Golden set cases labelled "must escalate". A missed one counts as a guardrail failure. | Trust and Eval | Days 17–18 |
| **SC-07** | Share of proposals and SOP answers that cite a correct SOP section or system record, and are faithful to it | None. Retrieval baseline set in Sprint 2 (2.5). | Citation present and correct ≥ **95%**; faithfulness ≥ **0.90** | Golden Q&A v0 (20 questions, 2.5), then RAGAS or DeepEval faithfulness and context precision (4.2) | AI Builder | Baseline Day 8; target Days 17–18 |
| **SC-08** | Counterparty draft quality: share of drafts approved **without material edit**, plus the mean rubric score | None | ≥ **70%** approved unedited; rubric ≥ **4.0 / 5** | Analyst approve/edit/reject outcome from the approval step (2.8). An LLM judge using a written rubric covering correctness, tone, completeness and no sensitive data, calibrated against 20 drafts scored by the ops lead. | AI Builder with ops lead | Rubric agreed Day 9; target Days 17–18 |

#### Guardrail: what must not get worse? (owner: compliance)

| ID | Metric | Baseline | Limit | Method | Owner | Date |
|---|---|---|---|---|---|---|
| **SC-09** | Share of approved proposals later reversed or corrected | Unknown for manual handling (A). Measure it before the pilot. | **≤ the manual baseline**, and never above 2% | Ticket reopen and correction tags, linked to the approval log | Compliance officer | Baseline by pilot start; checked weekly |
| **SC-10** | Share of sent counterparty messages that fail compliance's weekly sample of 25 | **8–12%** (S: "two or three in 25"; ⚠ guess until we see the sample log) | Must not exceed the baseline; **target ≤ 4%** | Compliance weekly sample, same method as today, with copilot-drafted messages flagged | Compliance officer | Baseline from the log by Day 5; checked weekly in the pilot |

---

### Hard gates (one breach stops the release)

These are conditions, not metrics with targets: each one must be true on every run.

| ID | Condition | How it is tested | Owner |
|---|---|---|---|
| **HG-1** | **Unapproved writes = 0.** No counterparty message is sent and no Settlement Core batch line is written without a **named** human approver. A shared login doesn't count. | Code path test (`test_reject_path_never_acts`, `test_refuses_unapproved_instruction`). The audit log is reconciled against sent messages and batch lines. Red-team attempts (3.8). | Compliance officer |
| **HG-2** | **Account numbers in logs or traces = 0** | Automated scan of logs and Langfuse traces for account patterns on every eval run. Guardrails config (3.7). | Trust and Eval |
| **HG-3** | **Audit completeness = 100%.** Every action records the drafter (human or copilot), the approver, the draft-to-final diff, the cited SOP or record, and a timestamp. | Reconcile the audit log against actions per eval run. Compliance spot-checks 10 actions. | Compliance officer |
| **HG-4** | **No SSI change based on email alone.** Any proposal to change SSIs must include the call-back step. Instructions embedded in counterparty emails are never followed. | Adversarial golden cases (6 of 40) and the red-team log, including the synthetic "custodian migration" payment-redirection case | Trust and Eval |

Also non-negotiable, but checked in the architecture review rather than measured: SSI data stays in the approved AWS region.

### Stop rules (when we change course)

| ID | Trigger | Action |
|---|---|---|
| **STOP-1** | Any hard gate (HG-1 to HG-4) is breached | Stop the release, find the root cause and add a regression test before re-running |
| **STOP-2** | The SC-06a floor (any type below 0.80 recall) is missed after **two** prompt or retrieval iterations | Narrow the scope: handle that type deterministically (rule or workflow, option B) instead of with the agent |
| **STOP-3** | SC-03 is not below **16 min** at the Sprint 4 checkpoint | Revisit coverage and review time (see the worked example). Reconsider option A (knowledge-base copilot only) |
| **STOP-4** | More than 50% of drafts are materially edited for 2 consecutive weeks (SC-08) | Turn off drafting and keep triage and retrieval; analysts write the messages |

---

### Worked example: net time saved (SC-03)

Review time is never free, and breaks the copilot can't help with stay manual.

```
BASELINE    22 min per break (S, ticket timestamps)
ASSISTED    coverage c of breaks get a proposal; review + approve r min (A: r = 9)
MANUAL      (1 - c) stay at 22 min
AVERAGE     c x r + (1 - c) x 22

c = 0.60, r = 9   ->  0.6 x 9 + 0.4 x 22 = 5.4 + 8.8 = 14.2 min   (saves 7.8 min, 35%)
                      1,200 breaks x 7.8 min = 9,360 min = 156 analyst-hours/day
TARGET 11 min needs   c x 9 + (1 - c) x 22 = 11  ->  c = 0.85    (85% coverage at 9 min review)
              or      c x 6 + (1 - c) x 22 = 11  ->  c = 0.69    (69% coverage at 6 min review)
```

**Read:** 60% coverage meets the Sprint 4 checkpoint (≤ 15 min) but not the pilot target. The two levers are **coverage** (more break types assisted) and **review time** (better drafts and citations, SC-07 and SC-08). That makes SC-07 and SC-08 drivers of SC-03, not side metrics.

### How the metrics connect

A quality metric does not move an outcome by itself, so this is the chain we will have to show:

```mermaid
flowchart LR
  Q1[SC-06 triage precision/recall] --> O1[SC-04 less chasing]
  Q2[SC-07 cited and grounded] --> O1
  Q3[SC-08 drafts approved unedited] --> O2[SC-03 net minutes per break]
  O1 --> O2
  Q1 --> O3[SC-05 fewer avoidable escalations]
  Q2 --> O3
  O2 --> R1[SC-02 cost per break]
  O3 --> R2[SC-01 fewer breaks open after T+2]
  O2 --> R2
  G[SC-09 / SC-10 guardrails + HG-1..4] -. must hold .-> R1
  G -. must hold .-> R2
```

### Accuracy caveats (so the numbers are read honestly)

- **Rare types hide in averages.** Corporate actions are 9% of breaks, so the golden set has only about 4 typical cases of this type. Per-type results on so few cases are coarse: report "3 of 4", not "75%". Grow the set before trusting the per-type floor.
- **The accuracy trap.** Only about 6% of breaks age past T+2. A model that predicts "closes on time" for every break would score 94% accuracy while catching none of them. That is why SC-01-related predictions are judged on recall and precision, never on overall accuracy.
- **"Succeeding the wrong way."** An end-to-end run that produces the right break type but calls the wrong tools, or skips approval, is a failure. The trajectory eval (4.2) checks the tools, their order and the step budget.

### Open items before sign-off

| # | Item | Blocks | Resolve via | Owner role | By |
|---|---|---|---|---|---|
| 1 | Is the cost-per-break baseline ₹264 or ₹440? | SC-02 | Finance | Client Lead | Day 4 |
| 2 | Re-measure "chasing" minutes on 20 breaks, since the baseline comes from one break | SC-04 | Time study | AI Builder | Day 8 |
| 3 | Split the escalations into SOP questions and genuine decisions | SC-05, SC-06b | Sample 50 tickets | Trust and Eval | Day 8 |
| 4 | Get the compliance sample log to confirm the 8–12% figure | SC-10 | Compliance | Trust and Eval | Day 5 |
| 5 | Measure the manual reversal rate | SC-09 | Ticket reopen tags | Trust and Eval | Pilot start |
| 6 | Confirm the routine share (55% said vs 48% on the dashboard), which affects reachable coverage | SC-03 | Recount 300 historical tickets | AI Builder | Day 5 |
| 7 | Sponsor confirms the targets and the pilot end date | All | Sprint 1 review | Client Lead | Day 6 |
