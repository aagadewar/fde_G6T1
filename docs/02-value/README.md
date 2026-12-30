# 02 Value

Increment 1.6 (process maps, value narrative and ROI model v1) is **drafted**. The token and cost model (1.7) is **not started yet**. This page holds the **problem statement (1.5)**, the **process maps, value narrative and ROI v1 (1.6)** and the **success criteria sheet (1.4)**.

> **SYNTHETIC DATA.** Built from the role-played interviews in [`../01-discovery/README.md`](../01-discovery/README.md). Northbridge is fictional, and every baseline is invented for the exercise.

---

## Problem statement (increment 1.5)

**Status:** draft v0.1, not yet confirmed · **Pen:** Client Lead · **Inputs:** Day 2 interview notes ([01-discovery](../01-discovery/README.md)) and the success criteria sheet below · **Template:** Day 3 deck, "The problem statement template"

Source tags are the same as in discovery: **S** said, **M** measured, **A** assumed. **⚠ to verify** means the number is still only what someone said; it hasn't been measured yet.

```
FOR        Settlement analysts at Northbridge Securities: about 60 across two shifts (S),
           handling about 1,200 breaks a day (S, ops dashboard), led by the day-shift
           ops team lead

WHO NEED   to resolve each break correctly and before T+2, keeping every outbound
           counterparty message and every Settlement Core instruction under four-eyes control

TODAY      Each break takes about 22 min (S, ticket timestamps; matches one timed walk-through),
           which is about 440 analyst-hours a day (M, our arithmetic). About 13 of those
           22 min go on finding the right SOP and chasing the counterparty, not on the fix
           (S, ⚠ to verify: based on one break). The 40+ pages of SOPs contradict each other
           in places (S). About 35% of breaks are escalated (S, ticket tags), and more than
           half of those may just be SOP questions (A, ⚠ to verify). The four-eyes check is
           "often a glance at 5:45 pm" (S), and 2-3 of every 25 sampled sent messages should
           not have gone out as written, about 8-12% (S, ⚠ to verify against the sample log)

CAUSING    About 6% of breaks still open after T+2 become fails (S, ageing report, ⚠ to verify):
           penalties and funding cost of about INR 1.8 cr last quarter (S, scope unclear ->
           finance), clients calling the sponsor before the desk has spotted the break, and
           exposure to payment-redirection fraud through SSI-change emails (S, incident)

WE WILL    cut the analyst time spent finding the answer and chasing on routine breaks.
           For each break, the analyst gets a proposed resolution that cites the SOP section
           or system record it relies on, and a draft counterparty message. A named analyst
           approves, edits or rejects every proposal before anything is sent or written

SCOPE IN   Break types: SSI mismatch (28%, S) and missing or wrong allocation (20%, S),
             together 48% of breaks (S, dashboard; ops lead says 55% -> recount)
           Systems: read-only lookups in Trade capture and the SSI database; reading
             confirmations and counterparty emails; the Ops wiki SOPs
           Actions: read, propose, cite, draft. Lines go into the Settlement Core
             batch file (in at 18:00 IST) only after a named human approves each one
           Users: one day-shift team, starting with the analyst the ops lead names in Sprint 2

SCOPE OUT  Sending any message or writing any Core line without a named approver
             ("full automation" is out: see the note below)
           Changing SSIs on the strength of an email alone; the call-back always stays
           Price/quantity mismatch, unmatched confirmation, corporate-action and
             insufficient-securities breaks (52%) in this pilot
           Funding and borrowing decisions; changes to Settlement Core (no API will be built);
             fixing reference data; rewriting or reconciling the SOP library; headcount decisions

ASSUMING   (each one has a check in "Assumptions" below)
           22 min is the true handling time; 13 min of it is chasing; SSI + allocation are
           48-55% of breaks; more than half of escalations are SOP questions; analysts will
           trust cited proposals; reviewing a proposal takes about 9 min; INR 12/min is the
           loaded analyst cost

WITHIN     Four-eyes on 100% of outbound messages, with a named approver, never a shared login.
           No autonomous writes to Settlement Core, which is batch only (in 18:00, back by 20:00 IST).
           SSI changes need a call-back. SSI and account data are confidential and stay in the
           approved AWS region, with no account numbers in logs. Every action is fully
           audited. Counterparty emails are untrusted input. Pilot result is due before the
           quarterly review (date unknown), and the budget cap is set after the cost model (1.7)

MEASURED   SC-03  Net minutes per break     22 (S)        -> ≤ 15 at Sprint 4, ≤ 11 at pilot end*   Weekly timed sample of 50
           SC-04  Find-SOP + chase minutes   13 (S, ⚠)     -> ≤ 6                                  Time study on 20, then weekly
           SC-01  Breaks open after T+2      6% (S, ⚠)     -> ≤ 3%                                 Daily ageing report, 4-week window
           SC-07  Proposals cited correctly  none          -> ≥ 95%, faithfulness ≥ 0.90           Golden Q&A + faithfulness eval
           HG-1   Unapproved writes/sends    -             -> 0, on every run                      Code-path tests + audit reconciliation
           (Full sheet, with owners and dates: SC-01 to SC-10, HG-1 to HG-4 below)

CONFIRMED  Not yet. Head of Settlement Ops (sponsor role-player) and compliance officer, Day 3 Lab 2
```

\* See "Point to raise at confirmation" below: with this scope, the pilot-end target of 11 min can't be reached.

### Assumptions (each needs a check)

| # | Assumption | Tag | How we check it | Owner role | By |
|---|---|---|---|---|---|
| A1 | 22 min per break is the true handling time | S | Pull 3 months of ticket timestamps; time a sample of 50 | AI Builder | Day 8 |
| A2 | About 13 of the 22 min are SOP search and chasing | S, one break | Time study on 20 breaks (criteria open item 2) | AI Builder | Day 8 |
| A3 | SSI + allocation are 48% (dashboard) or 55% (ops lead) of breaks | S, conflict | Recount 300 historical tickets (open item 6) | AI Builder | Day 5 |
| A4 | More than half of the 35% escalations are SOP questions | A | Sample 50 escalated tickets (open item 3) | Trust and Eval | Day 8 |
| A5 | Analysts will trust cited proposals ("wrong twice and they stop") | A | Sprint 2 demo with the named analyst; track the SC-08 edit rate | Client Lead | Day 11 |
| A6 | Reviewing and approving a proposal takes about 9 min | A | Time the approvals in the Sprint 2 prototype | Trust and Eval | Day 11 |
| A7 | The loaded analyst cost is INR 12/min; INR 440/break may include penalties | S / A | Finance (open item 1) | Client Lead | Day 4 |

### Constraints (designed around, not tested)

| Constraint | From | What it means for the design |
|---|---|---|
| Four-eyes on 100% of outbound messages, with a named approver | Compliance (policy) | The approval step is required and can't be skipped; no shared logins (HG-1) |
| No autonomous writes to Settlement Core; batch file only, 18:00 in, 20:00 back | Compliance, ops lead, Core owner | Only approved lines go into the batch; work back from the 18:00 cut-off |
| SSI changes need a call-back, never an email alone | Compliance, `data/sops/sop_ssi_mismatch.md` | Never followed from email text (HG-4) |
| SSI data is confidential; account numbers stay out of logs; approved region only | Compliance, InfoSec | Redact before logging and tracing (HG-2) |
| Every action is reconstructable | Compliance | Record the drafter, approver, diff, cited source and timestamp (HG-3) |
| Counterparty emails are free-form and forwarded | Ops lead | Treat them as untrusted input; embedded instructions are ignored |

### Why "full automation" is out of scope (for Lab 2)

The sponsor opened with *"fully automated by next quarter"*. When probed, she accepted a human approver: *"If a human clicking approve still cuts handling time and fails, I can live with that."* Compliance will only approve *"a draft-and-approve flow with a full audit trail"*. The ops lead says *"If it sends anything without one of my people reading it, we're done."* So full automation would fail compliance, adoption and the Settlement Core owner at once. Propose-and-approve is the version all three said they could support.

### Point to raise at confirmation: scope and the 11-minute target

Use the coverage formula from the worked example below (average = c × r + (1 − c) × 22), with coverage c = 0.48 (SSI + allocation only):

```
r = 9 min review   ->  0.48 x 9 + 0.52 x 22 = 4.3 + 11.4 = 15.8 min   (misses ≤ 15, only just under STOP-3 at 16)
r = 6 min review   ->  0.48 x 6 + 0.52 x 22 = 2.9 + 11.4 = 14.3 min   (meets the Sprint 4 checkpoint)
r = 0 (best case)  ->  0.52 x 22 = 11.4 min                         (11 min can't be reached in this scope)
```

**Ask the sponsor to choose one:**
- (a) Keep the narrow scope and restate the SC-03 pilot target as **net minutes on in-scope breaks** (22 → ≤ 9), with desk-wide 11 min as the scale-up goal.
- (b) Add a third break type after Sprint 4. Unmatched confirmation (15%) is the next most chase-heavy type, and adding it raises coverage to 63%.

The Sprint 4 checkpoint (≤ 15 min) also needs review time of about **7.4 min or less** on in-scope breaks. That makes SC-07 (citations) and SC-08 (drafts approved unedited) the levers that decide whether we pass.

### Weak and strong checks (Day 3 deck)

- [x] No solution or technology is named in the problem or the change (no "agent", "LLM", "Bedrock" or "RAG")
- [x] Every number has a source marker (S, M or A), and the ones still to check say ⚠ to verify
- [x] Scope out is stated plainly, including full automation and the four other break types
- [x] Assumptions and constraints are listed separately
- [x] The measures include unapproved writes = 0 (HG-1)
- [x] Scope is narrow: two named break types, read-only lookups, and drafts an analyst approves
- [ ] Confirmed by the client role-player (Lab 2)

### Confirmation record (fill in during Lab 2)

| Date | Client role-player | Outcome (confirmed / changed / rework) | Changes requested | Revised in commit |
|---|---|---|---|---|
| Day 3 | | | | |

---

## Process maps: as-is and to-be (increment 1.6, part 1)

**Status:** draft v0.1 · **Author role:** Solution Architect · **Review by:** Client Lead · **Sources:** the ops lead's timed walk-through (Interview 2), compliance controls (Interview 3), sponsor quantities (Interview 1), and the systems inventory in [01-discovery](../01-discovery/README.md)

**Why map it (Day 3 deck):** the as-is map shows where time and errors pile up. The to-be map shows what changes and what doesn't. The gap between them is the value story and the build list, and it feeds ROI model v1.

### As-is map: handling an SSI mismatch break today

The map follows the ops lead's real walk-through of break `B-0001` / trade `T-000101` / counterparty `CP-0042`, step by step. Analysts check the records **before** they read the SOP, so the order differs from the generic five steps in the deck. Three swimlanes: **analyst**, **senior / four-eyes reviewer**, and **systems and counterparty**. ⚠ marks a pain point: a pile-up of time, a wait or a handoff.

```mermaid
flowchart LR
  subgraph L1["Analyst"]
    A1["1 Break flagged<br/>pick ticket, open trade<br/>3 min"]
    A2["2 Check records<br/>SSI db vs confirmation PDF<br/>4 min"]
    A3["3 Read the SOP ⚠<br/>40+ pages, two disagree<br/>6 min"]
    A4["4 Draft email + chase ⚠<br/>no reply in 1 hour<br/>7 min"]
    A5["5 Resolve or escalate<br/>update and close ticket<br/>2 min"]
  end
  subgraph L2["Senior / four-eyes reviewer"]
    S1["Answers SOP question ⚠<br/>handoff, part of the 35% escalated"]
    S2["Four-eyes check ⚠<br/>often a glance at 5:45 pm"]
    S3["Genuine escalation<br/>about 10% of breaks"]
  end
  subgraph L3["Systems and counterparty"]
    X1[("Ticketing / dashboard<br/>about 1,200 breaks a day")]
    X2[("Trade capture + SSI db<br/>read-only, separate logins")]
    X3[("Ops wiki + shared mailbox<br/>stale, tribal knowledge")]
    X4["Counterparty ⚠<br/>free-form, forwarded emails"]
    X5[("Settlement Core ⚠<br/>batch in 18:00, back by 20:00 IST")]
  end
  X1 --> A1 --> A2
  X2 -.-> A2
  A2 --> A3
  X3 -.-> A3
  A3 -- "SOPs conflict" --> S1 --> A4
  A3 --> A4
  A4 --> S2 -- "send" --> X4
  X4 -- "reply hours later" --> A4
  A4 --> A5
  A5 -- "needs a decision" --> S3
  A5 -- "instruction line" --> X5
```

**Marks on the map (each step has a source):**

| Step | Analyst time | What piles up | Source |
|---|---|---|---|
| 1 Break flagged | 3 min | About 1,200 breaks a day, up since the shorter settlement cycle | S, ops dashboard; walk-through |
| 2 Check records | 4 min | Trade capture, the SSI db and the confirmation PDF are separate systems; the SSI db is wrong "a few times a week" | S, walk-through; systems inventory |
| 3 Read the SOP ⚠ | 6 min | 40+ pages, some stale; two SOPs disagree on SSI changes, so the analyst **hands off** to a senior | S, walk-through; ops wiki |
| 4 Draft email and chase ⚠ | 7 min | **Waits** on the counterparty (no reply within an hour). The four-eyes check is **rushed** near the 18:00 cut-off, and 8–12% of sampled sent messages are flawed. | S, walk-through; compliance (⚠ to verify against the sample log) |
| 5 Resolve or escalate | 2 min | About 35% of breaks are escalated, but only about 10% need a real senior or compliance decision | S, ticket tags; A, ops lead (⚠ to verify) |
| Settlement Core | – | No API. One batch window a day, so a break that misses 18:00 loses a day toward T+2. | S, ops lead (-> Core owner to confirm) |
| **Total** | **22 min** | **13 min (steps 3 and 4) is "chasing, not fixing"** | S, matches ticket timestamps; 13 min is ⚠ one break |

**Where time and risk pile up:** the expensive part is steps 3 and 4, finding the right answer and waiting for the other side, not the fix itself. The two controls that matter most are both under pressure today: the four-eyes check is rushed near the cut-off, and SSI changes can arrive by email (the "custodian migration" payment-redirection attempt was caught only at the call-back).

### To-be map: same break, with the change (leaning towards option B)

**Option we lean towards:** **B, deterministic workflow**, for the pilot slice. Discovery tagged SSI mismatch as "workflow + drafting + human approval" and allocation as "rule", so neither needs an agent choosing its own steps. Option C (agent with approval gate) stays a candidate for corporate-action breaks later. Day 5 (1.8) compares A, B and C formally.

**Rule from the deck:** a person stays in the loop at the approval of **every** outbound message and **every** write. A person doesn't need to check every lookup.

```mermaid
flowchart LR
  subgraph L1["Analyst (named approver)"]
    B1["1 Open break<br/>type, trade and SSI records<br/>already side by side"]
    B3{{"APPROVAL 1<br/>approve / edit / reject<br/>proposal + cited SOP + draft"}}
    B5{{"APPROVAL 3<br/>approve chase draft"}}
    B6["5 Confirm close<br/>ticket pre-filled"]
  end
  subgraph L2["Senior / four-eyes reviewer"]
    R1{{"APPROVAL 2<br/>four-eyes on outbound message<br/>sees draft-to-final diff + citation"}}
    R2["Genuine escalations only<br/>flagged with reason"]
    R3["SSI call-back team<br/>any SSI change"]
  end
  subgraph L3["Copilot and systems"]
    C1["Classify break type<br/>SSI or allocation, else manual"]
    C2[("Read-only lookups<br/>Trade capture, SSI db")]
    C3["Find the SOP section<br/>cite it, never guess"]
    C4["Propose fix + draft message<br/>email text treated as untrusted"]
    C5["Chase timer<br/>prepares the follow-up draft"]
    C6[("Settlement Core batch<br/>approved lines only, 18:00")]
    C7[("Audit log<br/>drafter, approver, diff,<br/>source, timestamp")]
    X4["Counterparty"]
  end
  C1 --> C2 --> C3 --> C4 --> B1 --> B3
  C1 -- "out of scope or unsure" --> M["Manual, as-is path"]
  B3 --> R1 -- "send" --> X4
  X4 -- "no reply" --> C5 --> B5 --> X4
  B3 -- "SSI change proposed" --> R3
  B3 -- "needs a decision" --> R2
  B3 -- "approved line" --> C6
  X4 --> B6
  B3 -.-> C7
  R1 -.-> C7
  B5 -.-> C7
  C6 -.-> C7
```

**What changes and what doesn't:**

| Step | As-is | To-be | Changes? |
|---|---|---|---|
| 1 Break flagged | Analyst picks the ticket and opens the trade (3 min) | Break type is classified and the trade and SSI records are already side by side | Yes: lookup work removed |
| 2 Check records | Analyst compares the SSI db with the confirmation PDF (4 min) | Comparison is shown with the mismatching field highlighted; the analyst checks it inside approval 1 | Yes: the analyst checks the result instead of doing the comparison |
| 3 Read the SOP | Searches 40+ pages, asks a senior (6 min, handoff) | The relevant SOP section is cited in the proposal; no citation means no proposal | Yes: the handoff for SOP questions should mostly go away |
| 4 Email and chase | Writes the email, chases by hand (7 min) | Analyst edits and approves a draft; the chase draft is prepared on a timer | Yes: writing becomes reviewing; **the counterparty's wait doesn't change** |
| Four-eyes | Second reader, often rushed at 5:45 pm | Second reader sees the draft-to-final diff and the citation | **Control stays the same**; the evidence is better |
| SSI change | Call-back required (sometimes skipped) | Always routed to the call-back team; never actioned from an email | **Stays human**, and is now enforced (HG-4) |
| Settlement Core | Batch file, 18:00 | Same batch file, only lines a named person approved | **System doesn't change** (no API); approval is per line (HG-1) |
| Escalation | 35% go up, many just SOP questions | Only genuine decisions go up, each with a reason | Yes: target ≤ 20% (SC-05) |
| Audit | Partial; hard to say "why" | Every action records the drafter, approver, diff, source and timestamp | Yes: new (HG-3) |
| Other 52% of break types | As-is | **As-is** (manual path) | No: out of scope for the pilot |

**Estimated to-be time for an in-scope break** (A: every figure is assumed until it is timed in the Sprint 2 prototype, assumption A6):

| To-be step | Analyst min (A) | As-is min (S) |
|---|---|---|
| Open the break, check the record comparison | 3 | 7 (steps 1 and 2) |
| Check the cited SOP section | 2 | 6 (step 3) |
| Edit and approve the draft (approval 1) | 3 | 7 (step 4) |
| Approve the chase draft (approval 3) | 1 | included in step 4 |
| Confirm the pre-filled close | 0 to 1 | 2 (step 5) |
| **Total** | **about 9** (= r in the SC-03 worked example) | **22** |

The four-eyes reviewer's time (approval 2) is on top of this, as it is today. **Open question for compliance:** does a named analyst approving a copilot draft count as one of the "four eyes", or are a drafter, an approver *and* a reviewer all still needed? The answer changes the time saved and must be settled before ROI v1.

### The gap: what it feeds

**Into the value story and ROI v1** (labelled with the deck's three kinds of benefit):

```
IN-SCOPE SAVING   22 - 9 = 13 min per SSI/allocation break (A: to-be time not yet measured)
DESK-WIDE         0.48 coverage x 13 = 6.24 min per break -> desk average 15.76 min
                  (same figure as in the "point to raise at confirmation" note above)
CAPACITY          1,200 x 6.24 = 7,488 min = about 125 analyst-hours a day (M, arithmetic on S/A inputs)
                  -> capacity released, not cash, until it absorbs volume growth or replaces
                     overtime and contractor hours
LOSS AVOIDED      fewer breaks miss the 18:00 batch -> fewer open after T+2 (SC-01), and
                  SSI fraud attempts blocked at the call-back (HG-4). Not yet valued.
CASH SAVED        only if contractor or overtime hours stop -> ask the ops lead and finance
```

**Into the build list** (capabilities, not technology choices; the options matrix in 1.8 picks how to build each one):

| # | Capability the to-be needs | Why (from the gap) | Gate / criterion |
|---|---|---|---|
| 1 | Classify the break type; anything out of scope or uncertain goes to the manual path | Coverage is limited to the two in-scope types | SC-06a |
| 2 | Read-only lookups in Trade capture and the SSI db | Removes steps 1 and 2 | – |
| 3 | Find the SOP section and cite it, with no answer when no source exists | Removes the step 3 handoff | SC-07 |
| 4 | Draft the counterparty message and the chase message | Step 4 becomes a review | SC-08, SC-10 |
| 5 | Approval step with a named approver, which really pauses the flow | Four-eyes; no unapproved sends or writes | HG-1 |
| 6 | Route SSI changes to the call-back; ignore instructions inside emails | Payment-redirection risk | HG-4 |
| 7 | Settlement Core batch file built only from approved lines | No API; one batch window a day | HG-1 |
| 8 | Audit log with redaction of account numbers | Make every action reconstructable; keep account numbers out of logs | HG-2, HG-3 |

---

## Value narrative (increment 1.6, part 2)

**Status:** draft v0.1 · **Author role:** Client Lead · **Review by:** Trust and Eval · **Audience:** Head of Settlement Ops (sponsor), as a one-minute read. This is the first draft of the Day 19 executive readout.

Rule from the deck: lead with the client's own numbers, use plain words, name no model, and make a specific ask.

```
TODAY    Your desk handles about 1,200 breaks a day, at about 22 minutes each: about
         440 analyst-hours a day. Thirteen of those 22 minutes go on finding the right
         SOP and chasing the counterparty, not on the fix. About 35% of breaks are
         escalated, and many of those are only SOP questions.

COST     About 6% of breaks are still open after T+2 and become fails: about INR 1.8 crore
         in penalties and funding cost last quarter, and clients calling you before your
         team has spotted the break. Each break costs about INR 264 in analyst time alone.
         The four-eyes check is rushed near the 18:00 cut-off, and one SSI-change email
         this year was a payment-redirection attempt.

CHANGE   For SSI and allocation breaks, about half the desk's volume, each analyst gets
         the records already compared, the SOP section that applies, and a draft message.
         A named analyst approves, edits or rejects every action before anything is sent
         or written. Four-eyes, the SSI call-back and the 18:00 batch all stay; every
         action is recorded. In-scope breaks should drop from about 22 to about 9 minutes.

PROOF    We will report, weekly: net minutes per break (22 -> ≤ 15 desk-wide at Sprint 4),
         escalation rate (35% -> ≤ 20%), breaks open after T+2 (6% -> ≤ 3%), cost per break,
         and unapproved sends or writes, which must be zero on every run.

ASK      An 8-week pilot on SSI mismatch and allocation breaks for one day-shift team, with
         the analyst the ops lead names. Build about INR 12M (assumed; 1.7 will firm it up),
         run cost at most about INR 0.12M over the 8 weeks. Three decisions from you: the
         budget cap, the pilot end date, and how we treat the 11-minute target (see above).
```

**Outputs and outcomes** (sponsors fund outcomes; we report outputs only to explain them):

| Output (what we build) | Outcome (what changes for the desk) | Measure |
|---|---|---|
| Proposals with records already compared | Faster resolution | SC-03 net minutes per break |
| SOP answers with citations | Fewer escalations that are just SOP questions | SC-05 escalation rate |
| Drafts and chase drafts | Less chasing; fewer breaks miss the 18:00 batch | SC-04 chase minutes, SC-01 open after T+2 |
| Approval step and audit log | No unsafe writes; every action can be reconstructed | HG-1 = 0, HG-3 = 100% |

---

## ROI model v1 (increment 1.6, part 3)

**Status:** draft v0.1 · **Author role:** Client Lead, with Trust and Eval for the sensitivity line · **Confidence:** low. Most inputs are said (S), not measured; the to-be time and both costs are assumed (A). Treat the result as a direction, not a forecast.

### Inputs (every one has a source and a marker)

| # | Input | Value | Tag | Source / how to firm it up |
|---|---|---|---|---|
| I1 | Breaks a day | 1,200 | S | Sponsor, ops dashboard |
| I2 | Working days a year | 250 | A | Deck default -> confirm the desk calendar |
| I3 | As-is handling time | 22 min | S | Ticket timestamps; matches one walk-through |
| I4 | To-be analyst time on an in-scope break (r) | 9 min | A | To-be estimate above -> time in the Sprint 2 prototype (A6) |
| I5 | Coverage: share of breaks in scope (c) | 48% | S | Dashboard: SSI 28% + allocation 20% (ops lead says 55% -> recount, A3) |
| I6 | Loaded analyst cost | INR 12/min | S | Sponsor quoting finance -> confirm with finance (A7). The deck example uses INR 20. |
| I7 | Run cost per break (model + infrastructure) | INR 5 | A | Deck placeholder -> token and cost model (1.7). Charged on **all** 1,200 breaks, because every break is classified (conservative). |
| I8 | Build cost, one-time | INR 12M | A | Deck placeholder -> 1.7 and the options matrix (1.8) |
| I9 | Fail penalties + funding cost | INR 1.8 cr a quarter = INR 72M a year | S | Sponsor; scope unclear -> finance |
| I10 | Share of fails avoided | Half of the in-scope share: 0.48 × 0.5 | A | Sponsor wants "halved"; fail share by break type is unknown -> ageing report by type |

Not valued in v1: the senior analysts' time released by fewer escalations (180 fewer a day at 35% -> 20%, but time per escalation is unknown); four-eyes reviewer time (assumed unchanged); fraud avoided (one attempt, caught at the call-back; no basis for a frequency).

### The model

```
SAVING      in-scope: 22 - 9 = 13 min;  desk-wide: 0.48 x 13 = 6.24 min per break (22 -> 15.76)
BENEFIT     6.24 x 1,200 x 250 x INR 12        = INR 22.46M a year     [capacity released]
RUN COST    INR 5 x 1,200 x 250                = INR  1.50M a year
NET         22.46 - 1.50                       = INR 20.96M a year
BUILD       INR 12M one-time (A)
PAYBACK     12 / 20.96                         = 0.57 years, about 6.9 months
ROI YEAR 1  (20.96 - 12) / 12                  = 75%

UPSIDE      fewer fails: 72M x 0.48 x 0.5      = INR 17.28M a year     [loss avoided, ⚠ A]
WITH UPSIDE net 38.24M, payback 3.8 months, ROI year 1 219%
```

**The base case counts only released time, and time isn't cash.** About 125 analyst-hours a day (about 17 FTE at 7.5 hours) is capacity. It becomes money only if it absorbs the volume growth from the shorter settlement cycle, or if contractor and overtime hours stop. So a sponsor would only see this payback in cash if (a) the desk would otherwise hire for that growth, or (b) the loss-avoided line is confirmed by finance.

### Three kinds of benefit

| Kind | Line in the model | Value a year | Tag | What would make it real |
|---|---|---|---|---|
| **Capacity released** | 6.24 min × 1,200 breaks × 250 days | INR 22.46M (about 125 hours a day) | A on S inputs | A decision on what the time is used for: volume growth, fewer escalations, better four-eyes checks |
| **Loss avoided** | Half of fails on in-scope types | INR 17.28M (upside only) | ⚠ A | Ageing report by break type; finance to split penalties from funding cost |
| **Cash saved** | Contractor or overtime hours that stop | Not valued: INR 0 in v1 | – | Ask the ops lead how many of the 60 are contractors, and finance whether any hours would really stop |

### Cost per break: check against SC-02

```
AS-IS       22 min x INR 12                                   = INR 264  (labour only)
TO-BE       in-scope break: 9 x 12 + 5                        = INR 113
            desk average:   15.76 x 12 + 5                    = INR 194
SC-02       target ≤ INR 175 at Sprint 4  -> needs desk average ≤ 14.2 min -> r ≤ 5.7 min
            target ≤ INR 140 at pilot end -> needs ≤ 11.25 min -> not reachable at 48% coverage
```

**This is a second reason for the scope decision raised at confirmation.** At 48% coverage the base case misses both SC-02 targets as well as the 11-minute SC-03 target. Either restate them for in-scope breaks only (₹113 against ₹264 is a 57% cut), or widen coverage after Sprint 4.

### Sensitivity line

Change one input at a time from the base case (payback = build ÷ net benefit a month):

| Change | Base | Low case | Net / year (INR M) | Payback (months) | ROI year 1 |
|---|---|---|---|---|---|
| Base case | – | – | 20.96 | **6.9** | 75% |
| **To-be review time r** (shakiest: not yet measured) | 9 min | 13 min | 14.05 | **10.2** | 17% |
| To-be review time r (better case) | 9 min | 6 min | 26.15 | 5.5 | 118% |
| **Coverage c** (second shakiest: 48% vs 55% disputed) | 48% | 40% | 17.22 | **8.4** | 43% |
| Coverage c (ops lead's figure) | 48% | 55% | 24.24 | 5.9 | 102% |
| Analyst cost per minute | INR 12 | INR 10 | 17.22 | 8.4 | 43% |
| Run cost per break | INR 5 | INR 15 | 17.96 | 8.0 | 50% |
| Build cost | INR 12M | INR 20M | 20.96 | 11.4 | 5% |
| **Both shaky inputs low** (r = 13, c = 40%) | – | – | 11.46 | **12.6** | −4% |

**Read:** of the benefit inputs, **review time r** moves the answer most, and nobody has measured it yet. That makes SC-07 (citations) and SC-08 (drafts approved unedited) the value levers, not just quality checks. The build cost moves payback most of all, but it is our own estimate, which 1.7 and 1.8 will replace. If both shaky inputs come in low, year 1 doesn't pay back. **Check first:** time approvals in the Sprint 2 prototype (r), and recount 300 tickets (c) before Day 5.

### Before this goes to the sponsor

| # | Item | Changes | Owner role | By |
|---|---|---|---|---|
| 1 | Confirm INR 12/min, and whether INR 440 includes penalties | I6, SC-02 | Client Lead (finance) | Day 4 |
| 2 | Replace the run cost and build placeholders | I7, I8 | Solution Architect, Platform and DevOps | Day 4 (1.7) |
| 3 | Recount the routine share (48% or 55%) | I5 | AI Builder | Day 5 |
| 4 | Split fail penalties by break type | I9, I10 | Client Lead (finance, ageing report) | Day 6 |
| 5 | Find out whether released capacity can become cash (contractors, overtime) | Cash saved line | Client Lead (ops lead) | Day 6 |
| 6 | Time real approvals | I4 | Trust and Eval | Day 11 |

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
