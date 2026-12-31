# 03 Options

Options trade-off matrix (1.8): A. KB copilot, B. deterministic workflow, C. agent with approval gate.

This page currently holds the **solution spectrum placement (Day 4, Try it 1)** and the **token cost model for options A, B and C (1.7, Day 4 Try it 2 and 3)**, which both feed the Day 5 matrix. The matrix itself (1.8) is **not started yet**.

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

---

## Token cost model (increment 1.7, Day 4 Try it 2 and 3)

**Status:** draft v0.1 · **Author role:** Solution Architect, with Platform and DevOps · **Review by:** Client Lead · **Feeds:** options matrix (1.8), ROI input I7, SC-02
**Scope:** **model tokens only** (input, cache, output and reasoning tokens, plus embedding tokens for knowledge-base search). Vector store, Flows node transitions, Lambda, Textract and logging are out of scope for now; see [Not in this model](#not-in-this-model-yet).
**Rerun it:** `python3 docs/03-options/cost_model.py` prints every table below. All inputs sit at the top of that file with a source tag; change one, rerun, paste.

### How each option is built (and why that matters for tokens)

| Option | AWS service | What a break costs in model calls |
|---|---|---|
| **A. KB copilot** | **Bedrock Knowledge Bases**, `RetrieveAndGenerate`, Claude Sonnet 5.5 | Only when an analyst asks. Each question sends the KB's generation template, the retrieved SOP chunks, the question and, for follow-ups, the earlier turns of the session. Nothing is drafted or classified. |
| **B. Deterministic workflow** | **Bedrock Flows**: prompt nodes (from Prompt Management), a knowledge base node (Retrieve only), condition nodes, Lambda nodes for trade/SSI lookups | One small classify call on every break, then model calls **only on the branches that need them** (per the placement table: SSI, unmatched confirmations, corporate actions). Lookups and rules run in Lambda or condition nodes and cost no tokens. Each prompt node has a fixed instruction block that can be cached. |
| **C. Agent with approval** | **Bedrock Agents**, Claude Sonnet 5.5, action groups `get_trade`, `get_ssi`, `send_or_queue` (user confirmation on = approval gate), SOP knowledge base attached | Every break goes through the orchestration loop. **Each step re-sends the whole prompt**: orchestration template, agent instructions, action-group schemas, the break and the growing scratchpad of thoughts and tool results. Plus one KB response-generation call per knowledge-base search. |

### Assumptions

Tags: **M** measured · **S** said in discovery · **A** assumed (replace with a measurement).

**Volume**

| Input | Value | Tag | Source |
|---|---|---|---|
| Breaks a day | 1,200 | S | Ops dashboard |
| Days a month / a year | 22 / 250 | A | Day 4 deck / ROI input I2 |
| Break mix | SSI 28%, allocation 20%, price/qty 17%, unmatched 15%, corp. action 9%, insufficient 11% | S | Dashboard; same as `data/generation_report.json` |
| Breaks with a counterparty email | 33–45% by type (40% overall) | M | `data/tickets/breaks.json` |
| Breaks with an outbound message | SSI 88%, corp. action 41% (others are templated in B) | M | `data/tickets/breaks.json` |
| Breaks with an SOP question | 25% | M | 75 of 300 tickets escalated as `sop_question` |
| USD to INR | 85 | A | Planning rate |

**Payload sizes** (M: Bedrock `CountTokens` over all 300 synthetic tickets, on Claude Sonnet 4.5 because `CountTokens` doesn't support the 5.x models yet, then **× 1.35** for the 5.x tokenizer, its documented upper bound, so costs err high)

| Payload | Tokens | Note |
|---|---:|---|
| Break record (id, description, severity, details) | 189 | Description alone is 39 |
| Counterparty email body (where present) | 89 | Longest adversarial email: 149 |
| Trade row | 202 | |
| SSI row, account number masked | 188 | |
| Confirmation text after Textract | 300 | **A**: no confirmation PDFs in the pack yet |
| Corporate-action notice excerpt | 600 | **A** |
| SOP chunk | 300 | **A**: KB default fixed-size chunking. Today's 2 SOPs are 78 and 129 tokens; the real wiki has 40+ pages |
| Chunks retrieved | 5 for an open question, 3 when the break type is known | **A**: KB default `numberOfResults` is 5 |

**Prices** (M: AWS Price List API, `AmazonBedrockFoundationModels`, us-east-1, pulled 2026-12-31; USD per 1M tokens)

| Model | Input | Output (incl. reasoning) | Cache write (5 min) | Cache read | Used for |
|---|---:|---:|---:|---:|---|
| Claude Haiku 5.5 | 0.11 | 0.55 | 0.1375 | 0.011 | Classify, extract (B) |
| Claude Sonnet 5.5 | 2.20 | 11.00 | 2.75 | 0.11 | Answers, drafts (A, B); orchestration (C) |
| Claude Opus 5.5 | 4.40 | 22.00 | 5.50 | 0.22 | Sensitivity only |
| Claude Sonnet 4.5 | 3.30 | 16.50 | 4.125 | 0.33 | Fallback if a managed service doesn't support 5.5 yet |
| Titan Text Embeddings V2 | 0.02 | – | – | – | KB query embedding |

- **Regional, not Global, prices.** These are the `us.` inference-profile rates, 10% above Global. Compliance requires data to stay in the approved region, and the Global profile can route requests outside it.
- **Batch is not available for the 5.5 models** in the price list (it is for Sonnet 5.6 and Opus 5.6, at 50% off). That doesn't matter for live handling, since an analyst waits for every call, but it will matter for nightly evals.

**Reasoning tokens.** Claude's thinking is billed at the **output** price, so it is shown as its own column.

| Where | Reasoning tokens a call | Why |
|---|---:|---|
| Classify, extract, reply classification (Haiku 5.5) | 0 | Fixed labels and fields; thinking switched off (allowed on Haiku 5.5 at effort high or below) |
| SOP answer (A, and the B component) | 200 | **A**: adaptive thinking at low effort, passed through `additionalModelRequestFields` |
| Propose fix with citation (B, SSI) | 300 | **A**: medium effort; comparing records against the SOP needs care |
| Corporate-action answer (B) | 500 | **A**: reads a notice and works out an entitlement |
| Draft message (B) | 150 | **A**: low effort; tone and accuracy come from the prompt and examples |
| Each agent orchestration step (C) | 250 | **A**: medium effort; thinking from earlier steps is **not** re-sent (the agent keeps its own scratchpad) |

**Caching** (cache write costs 1.25× input; a read costs 0.05× input on Sonnet/Opus 5.5 and 0.1× on Haiku 5.5; prefixes under **512 tokens** don't cache)

| Option | Cached? | Reasoning |
|---|---|---|
| A | **No** | `RetrieveAndGenerate` gives no cache point, and its static part (the template, about 450 tokens) is under the 512-token minimum anyway. Everything else in the prompt changes per question. |
| B | **Yes**, on each prompt node's static block | Each node's instructions and examples come first and never change, which makes them ideal to cache. At 1,200 breaks a day (about 2 a minute) a 5-minute cache stays warm, so we assume **90% reads, 10% writes**. The reply classifier's 450-token prefix is too short and stays uncached. **A: confirm Flows prompt nodes accept cache points.** |
| C | **No in the base case** | We haven't confirmed that Bedrock Agents can cache the orchestration prompt, so the base case is conservative. Caching is a sensitivity line; it is the biggest saving available to C. |

### Steps per option

The tables give tokens for **one call**. "Calls / break" weights each call by the share of breaks that reach it.

#### A. KB copilot (Bedrock Knowledge Base)

| Step | Model | Calls / break | Static prefix (cached?) | Dynamic in | Output | Reasoning | USD / break |
|---|---|---:|---|---:|---:|---:|---:|
| Answer analyst question (RetrieveAndGenerate) | Sonnet 5.5 | 2.40 | 450 (not cached) | 2,308 | 350 | 200 | 0.02909 |
| **Total** | | | | | | | **0.0291** |


#### B. Deterministic workflow (Bedrock Flows)

| Step | Model | Calls / break | Static prefix (cached?) | Dynamic in | Output | Reasoning | USD / break |
|---|---|---:|---|---:|---:|---:|---:|
| 1 Classify break type (all breaks) | Haiku 5.5 | 1.00 | 1,200 (cached) | 225 | 60 | 0 | 0.00009 |
| 2 Extract SSI from confirmation/email (SSI) | Haiku 5.5 | 0.28 | 700 (cached) | 340 | 80 | 0 | 0.00003 |
| 3 Propose fix with cited SOP (SSI) | Sonnet 5.5 | 0.28 | 900 (cached) | 1,479 | 250 | 300 | 0.00270 |
| 4 Draft counterparty message (SSI) | Sonnet 5.5 | 0.25 | 1,000 (cached) | 479 | 220 | 150 | 0.00135 |
| 5 Classify counterparty reply (unmatched conf.) | Haiku 5.5 | 0.22 | 450 (too short to cache) | 89 | 30 | 0 | 0.00002 |
| 6 Cited answer on the notice (corp. action) | Sonnet 5.5 | 0.09 | 900 (cached) | 2,679 | 350 | 500 | 0.00140 |
| 7 Draft counterparty message (corp. action) | Sonnet 5.5 | 0.04 | 1,000 (cached) | 539 | 220 | 150 | 0.00021 |
| 8 Ad-hoc SOP question (option A component) | Sonnet 5.5 | 0.25 | 450 (not cached) | 1,729 | 350 | 200 | 0.00271 |
| **Total** | | | | | | | **0.0085** |


#### C. Agent with approval (Bedrock Agents)

| Step | Model | Calls / break | Static prefix (cached?) | Dynamic in | Output | Reasoning | USD / break |
|---|---|---:|---|---:|---:|---:|---:|
| Orchestration steps, typical break (5 steps) | Sonnet 5.5 | 4.00 | 2,350 (not cached) | 929 | 210 | 250 | 0.04910 |
| Orchestration steps, hard break (8 steps) | Sonnet 5.5 | 1.60 | 2,350 (not cached) | 1,525 | 188 | 250 | 0.02135 |
| KB response generation inside the agent | Sonnet 5.5 | 1.20 | – | 1,410 | 300 | 0 | 0.00768 |
| **Total** | | | | | | | **0.0781** |

**What drives C.** A typical break takes 5 orchestration steps: get_trade, get_ssi, KB search, `send_or_queue` (pauses for confirmation), finish. A hard break takes 8, and we assume 20% are hard (edge cases, genuine escalations, corporate actions; **A**). Each step resends a 2,350-token static prompt, and the scratchpad grows by every tool result. That is why C sends **about 21,000 input tokens per break**, against about 3,800 for B.

### Compare

| Per break, tokens | A | B | C |
|---|---:|---:|---:|
| input | 6,619 | 1,779 | 21,008 |
| cache read | 0 | 1,811 | 0 |
| cache write | 0 | 201 | 0 |
| output | 840 | 340 | 1,501 |
| reasoning | 480 | 221 | 1,400 |

| Cost | A | B | C |
|---|---:|---:|---:|
| USD per break | 0.0291 | 0.0085 | 0.0781 |
| INR per break | 2.47 | 0.72 | 6.64 |
| USD per month | 768 | 225 | 2,063 |
| USD per year | 8,726 | 2,552 | 23,438 |
| INR million per year | 0.74 | 0.22 | 1.99 |

Option B, pilot scope only (SSI + allocation), per in-scope break: USD 0.0113 = INR 0.96

**Read:**
- **B is the cheapest:** about **USD 225 a month (INR 0.72 a break)**. It is 3–4× cheaper than A and about 9× cheaper than C, and it does more than A: it classifies, proposes and drafts. Half the volume (allocation, price/quantity, insufficient securities) costs only the Haiku classify call.
- **C costs the most:** about **USD 2,060 a month (INR 6.64 a break)**. The orchestration loop re-sends its whole prompt on every step, and nothing is cached in the base case.
- **A sits in between.** It drafts nothing, so on its own it doesn't remove the drafting minutes (see the placement section above).
- **Against the ROI model:** ROI v1 used a placeholder of **INR 5 a break** for run cost, models plus infrastructure (input I7). B's tokens use about 15% of that and A's about half; C's tokens alone already exceed it. B leaves the most room for the infrastructure lines that aren't costed yet.
- **Pilot scope (B, SSI + allocation only):** **INR 0.96 per in-scope break.** SSI breaks carry the extract, propose and draft calls; allocation breaks only need classify.
- **Every option is small next to the labour baseline** (INR 264 a break in analyst time, SC-02). The choice between A, B and C turns on criteria, control and risk, not on token cost. Tokens only become a deciding factor if C's step count runs away (see the sensitivity table).

### Sensitivity (one input at a time)

| Option | Change | Per month | vs base |
|---|---|---:|---:|
| A | Base case | 768 | — |
| A | 5 questions on every break (heavy use) | 1,600 | +832 |
| A | Retrieve 10 chunks instead of 5 | 977 | +209 |
| A | No reasoning tokens | 628 | -139 |
| A | Opus 5.5 instead of Sonnet 5.5 | 1,536 | +768 |
| A | KB only supports Sonnet 4.5 | 1,152 | +384 |
| B | Base case | 225 | — |
| B | No prompt caching (Flows prompt nodes without cache points) | 257 | +33 |
| B | Classify on Sonnet 5.5 instead of Haiku 5.5 | 265 | +40 |
| B | Retrieve 6 chunks instead of 3 | 239 | +15 |
| B | Answer and draft on Opus 5.5 | 374 | +150 |
| C | Base case (no caching) | 2,063 | — |
| C | Agent prompt caching on the static prefix | 1,428 | -634 |
| C | 50% more orchestration steps | 2,992 | +930 |
| C | Reasoning doubles (500 per step) | 2,469 | +407 |
| C | Opus 5.5 orchestrates | 4,125 | +2,063 |
| C | Agents only supports Sonnet 4.5 | 3,094 | +1,031 |
| B | Cache hit rate 70% instead of 90% | 234 | +10 |
| All | Volume doubles (2,400 breaks/day) | A 1,536, B 449, C 4,125 | x2 |

**What moves the result most:**
- **C:** the model (Opus doubles it) and the number of orchestration steps. Caching the static prefix cuts about 30%. **Check first:** run 10 breaks through a Bedrock Agent and read the real step count and tokens from the trace.
- **A:** how many questions analysts actually ask. Five per break doubles the cost.
- **B:** the answer/draft model. Caching saves only about 13%, because most of B's spend is in dynamic tokens and output, not the static prefix.
- **Service lag:** if a managed service only supports Sonnet 4.5, A and C rise by about 50%.

### Not in this model yet

| Cost | Applies to | Why it matters | Next step |
|---|---|---|---|
| Vector store for the knowledge base (OpenSearch Serverless minimum, or S3 Vectors) | A, B, C | Likely the biggest fixed line. The Day 4 demo used a USD 500/month placeholder. | Price both in the Pricing Calculator (1.7) |
| Flows node transitions | B | Charged per node transition, not per token | Count nodes per break from the flow design |
| Lambda, Step Functions/EventBridge, API Gateway | B, C | Lookups and the batch file | Calculator |
| Textract for confirmation PDFs | B, C | Per page | Needs the 60 PDFs from Appendix B |
| CloudWatch logs and traces, Langfuse | All | Volume of logged tokens | Sprint 4 |
| Offline evals on the golden set | All | 40 cases per PR; can run as batch on Sonnet 5.6 at 50% off | Sprint 4 (4.2, 4.6) |
| Guardrails (Bedrock Guardrails, per text unit) | All | PII redaction on inputs and outputs | Sprint 3 (3.7) |

### Open items

| # | Item | Changes | Owner role | By |
|---|---|---|---|---|
| 1 | Read real token counts from one call per step in the sandbox (`usage` in the response), instead of CountTokens × 1.35 | All payload sizes | AI Builder | Day 7 |
| 2 | Confirm Flows prompt nodes and Bedrock Agents support prompt caching, and which Claude versions each service supports in us-east-1 | B caching; C caching; model rows | Solution Architect | Day 5 |
| 3 | Measure questions per break for A with the named analyst | A volume | Client Lead | Day 11 |
| 4 | Trace 10 breaks through a Bedrock Agent: steps, tokens, reasoning per step | All of C | AI Builder | Day 9 |
| 5 | Replace placeholder chunk size and k once the 40 SOPs are indexed (2.3, 2.5) | Retrieved tokens in A, B, C | AI Builder | Day 8 |
| 6 | Price the non-token lines in the Pricing Calculator, one link per option | Total run cost, ROI I7 | Platform and DevOps | Day 5 |
