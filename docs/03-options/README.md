# 03 Options

Options trade-off matrix (1.8): A. KB copilot, B. deterministic workflow, C. agent with approval gate.

This page currently holds the **solution spectrum placement (Day 4, Try it 1)**, which feeds the Day 5 matrix. The matrix itself (1.8) is **not started yet**.

> **SYNTHETIC DATA.** Break-type shares and evidence come from the Day 2 interviews in [`../01-discovery/README.md`](../01-discovery/README.md). Tags: **S** said, **M** measured, **A** assumed.

---

## Solution spectrum: placing the six break types (Day 4, Try it 1)

**Status:** draft v0.1 · **Author role:** Solution Architect · **Review by:** AI Builder · **Feeds:** options matrix (1.8, Day 5)

**The five rungs (Day 4 deck):** 1 SaaS copilot · 2 Managed AWS (Knowledge Bases, Agents) · 3 Workflow (Step Functions, Flows) · 4 Agent framework on AgentCore · 5 Custom build

**Rules applied:**
- Move right only when the rung on the left cannot meet the success criteria ([02-value](../02-value/README.md#success-criteria-sheet-increment-14)).
- If the steps can be drawn in advance, a workflow beats an agent.
- Comparing structured fields is a rule, not a language task.

Every placement also has to respect the three facts from the deck:
- **The workload:** about 1,200 breaks a day, 22 minutes each.
- **The systems:** read-only lookups, and a Settlement Core that accepts batch files only.
- **The guardrail:** unapproved writes = 0.

### Placement table

| Break type | Share (S) | Input | Path | First thought (Day 2 tag) | **Lowest rung that could work** | Reason (one line) |
|---|---|---|---|---|---|---|
| SSI mismatch | 28% | **Structured** compare (SSI ref, custodian BIC), but read from **free-text** confirmations and forwarded emails | **Fixed**: the SOP has 4 steps, plus a branch to the call-back | Workflow + LLM drafting + approval | **3 Workflow** (model used only to extract fields and draft) | The compare is a rule and the SOP path is known in advance. The model is only needed to pull fields from messy emails and to draft the message. Any SSI change branches to the human call-back (HG-4). |
| Missing or wrong allocation | 20% | **Structured** (block quantity, fund splits from the investment manager's instruction) | **Fixed**: re-run the allocation, check totals, send | Rule | **3 Workflow, no model step** | Re-allocating and checking totals is arithmetic, and the corrected allocation can be sent from a template. A model adds cost and risk and buys nothing here. |
| Price or quantity mismatch | 17% | **Structured** (confirmed vs booked price and quantity) | **Fixed**: compare, check tolerance, route | Rule + LLM explanation | **3 Workflow, no model step** (↓ lower than first thought) | A tolerance check plus a templated explanation does the job. The model "explanation" from Day 2 isn't needed to meet any criterion, so we dropped it. Out of pilot scope. |
| Unmatched confirmation | 15% | **Structured** match keys; replies are free text | **Fixed**: match, wait, chase, escalate after N tries | RPA / workflow chase | **3 Workflow** (wait states and timers; model only classifies replies into fixed categories) | This is chasing on a timer, which is exactly what a state machine with wait and retry steps does. Classifying a reply into a fixed set of outcomes keeps the path fixed. |
| Corporate-action impact | 9% | **Free text** (notices, entitlement terms) | **Search**: which notice, which holding, what entitlement | RAG-heavy **agent** | **2 Managed AWS: knowledge base with citations** (↓ lower than first thought) | At about 108 breaks a day, errors are costly (the dividend break a client spotted first) and we'd have only about 4 golden cases, so an agent loop can't be proven. Cited answers with the analyst deciding meet SC-07 without taking any action. |
| Insufficient securities | 11% | **Structured** (positions vs settlement obligations) | **Fixed**: detect and alert; the decision is human | Deterministic alert + human decision | **3 Workflow, no model step** (or an existing position-report alert) | Funding and borrowing are human decisions (sponsor and compliance). The system only needs to raise the alert early, with the position attached. |

**Result:** 91% of break volume (SSI, allocation, price/quantity, unmatched confirmation and insufficient securities) sits at **rung 3**, and half of that needs **no model step at all**. The remaining 9% (corporate actions) sits at **rung 2**. **No break type needs rung 4 (agent)** to meet the success criteria today.

**Placed lower than we first thought:**
- **Corporate-action impact** moved from agent (4) to knowledge base (2).
- **Price or quantity mismatch** lost its model step.

### Pieces that cut across break types

| Piece | Rung | Why |
|---|---|---|
| SOP question answering, with citations, for all types | **2 Managed AWS** (knowledge base) | Answer-only, takes no action, needs citations (SC-07). This is option A, reused as a component inside B. |
| Settlement Core batch file built from approved lines only | **5 Custom** | No API, batch files only, and no product fits that. This is the deck's strongest reason to build (Quiz 2). |
| Approval step with a named approver, plus the audit log | **3 Workflow** (a human task that pauses the flow) + **5 Custom** (audit record, redaction) | A fixed pause before every send or write (HG-1). The audit fields compliance asked for are specific to Northbridge (HG-2, HG-3). |
| **Rung 1, SaaS copilot** | **Rejected** | No custom approval flow. We can't control where confidential SSI data goes or keep account numbers out of vendor logs. No connector for a batch-only core. |

### What this means for the Day 5 options matrix

| Option | Rung | Placement evidence |
|---|---|---|
| A. Knowledge-base copilot | 2 | Enough for corporate actions and SOP questions. On its own it doesn't remove the lookup, compare and drafting minutes (steps 1, 2 and 4 on the as-is map), so it is unlikely to hit SC-03. |
| **B. Deterministic workflow** | 3 | Fits 91% of volume and both pilot types (SSI and allocation). It is the cheapest per break (few or no model calls) and the easiest to audit. **Our lean going into Day 5**, using A as its SOP component. |
| C. Agent with approval | 4 | No break type needs it today. It would only earn its cost if B fails on messy, multi-system breaks (see below). |

**When we would move right (to C):**
- If SSI breaks often need open-ended investigation across systems, for example when the real instruction is buried in the third forwarded message.
- And B's fixed path then misses the SC-06a floor (recall below 0.80) after two iterations.

This is the reverse of STOP-2, which narrows scope from agent to workflow. We will check it on the 20-break golden set v0 (Day 7).

### The placement we are least sure of

**Corporate-action impact at rung 2.** A cited answer helps, but working out a break may mean reading the notice, checking holdings in Trade capture and recalculating the entitlement. That is a search across systems, which is where an agent earns its place.

- **What would change our mind:** if analysts still spend most of the 22 minutes on lookups after getting a cited answer, or if SC-03 for this type doesn't move.
- **How we test it:** time 10 corporate-action breaks with the knowledge base only, after the pilot slice is working.
- **Not urgent:** corporate actions are out of pilot scope, so this placement doesn't affect Sprint 2.

**Runner-up:** SSI mismatch at rung 3. Its "fixed path" depends on the model reliably pulling the right SSI out of messy, forwarded emails. That is exactly what option B has to prove: does it handle messy breaks well enough?
