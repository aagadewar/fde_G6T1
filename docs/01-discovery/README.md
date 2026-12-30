# 01 Discovery

Stakeholder map (1.1), pain-point log (1.2), interview notes + system inventory (1.3), success criteria (1.4), problem statement (1.5, see [`../02-value/README.md`](../02-value/README.md#problem-statement-increment-15)).

> **SYNTHETIC DATA.** These are invented notes from the Day 2 role-played interviews (Lab 3). Northbridge Securities, its people and every number below are fictional. Do not treat them as real client data.

**Contents**

1. [How to read these notes](#how-to-read-these-notes)
2. [Interview 1: Head of Settlement Operations](#interview-1-head-of-settlement-operations-sponsor)
3. [Interview 2: Ops team lead](#interview-2-ops-team-lead)
4. [Interview 3: Compliance officer](#interview-3-compliance-officer)
5. [Synthesis (Lab 4)](#synthesis-lab-4)

---

## How to read these notes

The notes use the live-notes sheet from the Day 2 deck.

| Tag | Meaning |
|---|---|
| **S** | *Said* by the interviewee, not yet checked |
| **M** | *Measured*: from a report or dataset we saw, or our own arithmetic on one |
| **A** | *Assumed* by us or the interviewee. Has to be tested. |
| `->` | Who or what resolves an unknown |

Each interview follows the arc **Open -> Walk the case -> Quantify -> Constraints -> Success and close**, and ends with a three-sentence playback.

| # | Stakeholder | Persona (fictional) | Lead interviewers | Note-taker | Time |
|---|---|---|---|---|---|
| 1 | Head of Settlement Operations (sponsor) | Priya Raman | Team 1 | Team 2 | 15 min |
| 2 | Ops team lead | Daniel Okafor | Team 2 | Team 3 | 15 min |
| 3 | Compliance officer | Meera Iyer | Team 3 | Team 1 | 15 min |

---

## Interview 1: Head of Settlement Operations (sponsor)

**Persona:** Priya Raman, Head of Settlement Operations. Owns the desk P&L and fail penalties. Reports to the COO.
**Opening line:** *"I want this fully automated by next quarter."*
**Likely stance:** champion who wants "full automation".

### Interview plan (Lab 2)

**What we most need to learn**
1. What "full automation" means to her in practice, and what must never happen.
2. Which outcome she will be judged on: fails, cost per break, or headcount.
3. Whether she has a budget and a timeline, and who else must say yes.

**Questions, ranked** (open-ended, none names a solution)
1. What happens on the desk when a break appears? *(Client Lead)*
2. What would "full automation" look like on a normal Tuesday? *(Client Lead)*
3. What is the worst thing that happens if a break is handled wrongly? *(Trust and Eval)*
4. How does the COO judge whether this desk had a good quarter? *(Solution Architect)*
5. What would the pilot need to show for you to pay for the next phase? *(Platform and DevOps: cost lens)*

Question card passed in by Team 3: *"Who else has to say yes before anything goes live?"*

### Notes

**01 Open.** Stated the purpose: understand the desk before proposing anything. 15 minutes, notes in the team repo, synthetic role-play. She agreed.

**02 Walk the case**
- She doesn't work breaks herself. Her view comes from the morning ageing report and from escalations that reach her.
- Last escalation she remembers: a corporate-action break on a dividend, which a client noticed before we did. "The client called me before my team did."
- Unpacking "full automation":
  - FDE: *What would full automation look like on a normal Tuesday?*
  - Head: *Analysts would not touch routine breaks.*
  - FDE: *Which breaks count as routine?*
  - Head: *The ones that follow the SOP, I think.*
  - FDE: *About how many is that?*
  - Head: *I'd have to check. Ask the team lead.* -> noted as UNKNOWN
  - FDE: *What's the worst that happens if one is handled wrongly?*
  - Head: *A fail. Penalties, and a client on the phone.*

**03 Quantify**
- About 1,200 breaks a day (**S**, ops dashboard). Said it "has crept up since the move to the shorter settlement cycle".
- About 6% still open after T+2 (**S**, ageing report). She wants it "halved" (**S**).
- Fail penalties and funding cost of roughly INR 1.8 crore last quarter (**S**). She wasn't sure whether that includes funding cost -> finance.
- Cost per break: she quoted "about 440 rupees" (**A**). She doesn't know how it is built -> finance / Client Lead to rebuild it in the ROI model (1.6).
- Loaded analyst cost: "finance uses about 12 rupees a minute" (**S**) -> finance to confirm.
- She had no number for analyst headcount -> ops lead.

**04 Constraints**
- Budget: "I'll set a pilot cap once I see what it costs per break" (**S**). There is no budget yet; it depends on our cost model (1.7).
- Timeline: wants a pilot result "before the quarterly review" (**S**). The exact date is unknown -> sponsor's office.
- Sign-off: when asked who else has to say yes, she named compliance ("they'll want four-eyes"), InfoSec ("they'll ask where the data goes"), and the Settlement Core owner ("he won't open an API, don't ask").
- When probed, she softened on full automation: *"If a human clicking approve still cuts handling time and fails, I can live with that."* **This is the key finding.**

**05 Success and close**

*Playback (read back to her, and she agreed):*
> You need fewer fails and lower cost per break, without adding new risk. "Full automation" is really about analysts no longer spending their time on routine breaks, and you would accept a human approving each action if handling time and fails go down measurably. You'll set a pilot budget once you see our cost-per-break model.

*Next steps:* she will introduce us to finance for the penalty and cost numbers, and agreed to a 10-minute readout at the Sprint 1 review (1.9).

### Live notes sheet

```
FACTS     About 1,200 breaks a day (S, ops dashboard)
          About 6% open after T+2 (S, ageing report)
          Penalties + funding about INR 1.8 cr last quarter (S, scope unclear)
          Loaded analyst cost about INR 12/min (S -> finance)
ASSUMED   Cost per break about INR 440 (A, origin unknown -> finance)
          "Routine" = follows the SOP (A -> ops lead, check tickets)
UNKNOWN   How many breaks are routine -> ops lead
          Pilot budget cap -> sponsor, after cost model (1.7)
          Quarterly review date -> sponsor's office
QUOTES    "I want this fully automated by next quarter."
          "Analysts would not touch routine breaks."
          "A fail. Penalties, and a client on the phone."
          "If a human clicking approve still cuts handling time and fails, I can live with that."
PEOPLE    Sponsor (champion). New: finance contact, COO (judges the outcome),
          InfoSec, Settlement Core owner
```

**Observer's best question:** *"Which breaks do you count as routine?"* It turned a slogan into a number we can go and measure.

---

## Interview 2: Ops team lead

**Persona:** Daniel Okafor, Ops team lead, day shift. Has worked on the desk for nine years and runs the analyst rota.
**Opening line:** *"My analysts know what they are doing."*
**Likely stance:** cautious about adoption.

### Interview plan (Lab 2)

**What we most need to learn**
1. Step by step, where the 22 minutes on a break actually go.
2. How many breaks are "routine" (the sponsor's unknown), and what makes the rest hard.
3. What would make analysts trust the tool, and what would make them ignore it.

**Questions, ranked**
1. Walk me through the last break you handled, step by step. *(Client Lead)*
2. How long did that one take, and where did the time go? *(Platform and DevOps)*
3. Which systems did you open, and how do you get into each? *(Solution Architect)*
4. When a record is wrong, who fixes it, and how often does that happen? *(AI Builder)*
5. What worries you most about changing how the desk works? *(Trust and Eval)*

Question card passed in by Team 1: *"You said analysts spend their time 'chasing'. Walk me through the last break you chased."*

### Notes

**01 Open.** Gave the purpose and the time. He asked straight away: *"Is this about cutting my team?"* We said we're here to understand the work, and that headcount decisions aren't ours. He relaxed a little. **Note the concern.**

**02 Walk the case.** His last break this morning was an SSI mismatch, trade `T-000101` from the synthetic pack, with counterparty `CP-0042`.

| Step | What he did | Minutes |
|---|---|---|
| 1 | Picked the ticket from the queue, opened the trade in Trade capture | 3 (**S**) |
| 2 | Looked up the SSI database for the counterparty and compared it with their confirmation PDF | 4 (**S**) |
| 3 | Searched the Ops wiki for the right SOP. Found two that disagree on SSI changes, so asked a senior. | 6 (**S**) |
| 4 | Drafted the email to the counterparty, then chased because no reply came within an hour | 7 (**S**) |
| 5 | Updated the ticket with the outcome and closed it | 2 (**S**) |
| | **Total** | **22** (**S**; matches the 22-minute baseline from ticket timestamps) |

- **"Chasing"** means steps 3 and 4: finding the right answer, then waiting for and nudging the counterparty. *"Most of the day is chasing, not fixing."*
- The fix itself is usually trivial once the reference record has been checked.

**03 Quantify**
- **Routine share:** *"SSI and allocation together, maybe 55%. Both are fixed by checking a reference record, then emailing."* (**S**)
  - **Conflict:** the dashboard shares for SSI (28%) and allocation (20%) add up to **48%**, not 55% -> AI Builder to recount from the historical tickets.
- **Analysts:** about 60 across two shifts, including contractors (**S**).
  - Cross-check: 1,200 breaks × 22 min = 26,400 min = 440 analyst-hours a day, which is about 59 FTE at 7.5 hours each (**M**, our arithmetic). That is consistent with 60.
- **Escalations:** about 35% are tagged "escalated" (**S**, ticket tags). He thinks *"more than half of those are people checking with a senior because the SOPs contradict each other"*. Only about 10% of all breaks really need compliance or a senior decision (**A**) -> check the ticket notes.
- **SOPs:** 40+ pages (**S**). *"Some are three years out of date; the real process lives in people's heads and in a shared mailbox."*
- **Bad reference records:** he estimates the SSI database is wrong *"a few times a week"* (**S**). The reference data team fixes these, usually the next day.

**04 Constraints**
- **Systems** (as he described them; see the inventory below):
  - Trade capture: read-only lookup.
  - SSI database: read-only lookup.
  - Confirmation platform: PDFs and emails.
  - Ops wiki.
  - Settlement Core: no API. A flat file goes in at **18:00 IST** and a response file comes back by **20:00** (**S**) -> confirm with the core system owner.
- **Counterparty emails are messy:** free-form, often with forwarded threads from other parties, and *"sometimes the instruction is in the third forwarded message"*.
- **Adoption:**
  - *"If it sends anything without one of my people reading it, we're done."*
  - *"If it's wrong twice in front of an analyst, they'll stop opening it."*
- **Message quality:** counterparties are external clients. Tone matters, and one rude or wrong email *"costs me a phone call with their ops head"*.

**05 Success and close**

*Playback (he agreed):*
> Most of the 22 minutes goes on finding the right SOP and chasing the counterparty, not on the fix itself, and about half of breaks are SSI or allocation issues solved by checking a reference record and emailing. Your analysts must stay in control: nothing goes out without a person reading it, and the drafts have to be good enough that they don't need rewriting. You'd judge success by less time chasing and fewer escalations that are just SOP questions.

*Next steps:* he will share 20 anonymised (synthetic) historical tickets for the golden Q&A, and will name an analyst to try the prototype in Sprint 2.

### Live notes sheet

```
FACTS     22 min on the last SSI break, broken into 5 steps (S; matches ticket baseline)
          About 60 analysts over 2 shifts (S); 440 analyst-h/day (M, arithmetic)
          About 35% tagged escalated (S, ticket tags)
          Settlement Core: file in 18:00 IST, response by 20:00 (S -> core owner)
ASSUMED   SSI + allocation = 55% of breaks (S/A; dashboard says 48% -> recount tickets)
          About 10% truly need a senior or compliance (A -> ticket notes)
UNKNOWN   Which SOPs contradict each other, and which one is current -> ops lead + compliance
          How often reference data is wrong, measured -> reference data team
QUOTES    "My analysts know what they are doing."
          "Is this about cutting my team?"
          "Most of the day is chasing, not fixing."
          "If it sends anything without one of my people reading it, we're done."
          "If it's wrong twice in front of an analyst, they'll stop opening it."
PEOPLE    Ops lead (cautious; possible champion if positioned as an assistant).
          New: senior analysts (the SOP "oracle"), reference data team,
          Settlement Core owner
```

**Observer's best question:** *"Walk me through the last break you chased, step by step."* It produced the time breakdown that the whole value case depends on.

---

## Interview 3: Compliance officer

**Persona:** Meera Iyer, Compliance officer, post-trade. Owns the four-eyes policy and the regulatory reporting of fails.
**Opening line:** *"Nothing goes to a counterparty without four eyes."*
**Likely stance:** gatekeeper.

### Interview plan (Lab 2)

**What we most need to learn**
1. The exact controls that must hold: four-eyes, audit trail, record retention.
2. Which data is sensitive, and where it may and may not go.
3. Under what conditions she would approve a pilot.

**Questions, ranked**
1. What happens today before a message goes to a counterparty? *(Client Lead)*
2. Tell me about the last time something went wrong with an outbound message. *(Trust and Eval)*
3. What would you need to see in the record to be comfortable with how a decision was made? *(Trust and Eval)*
4. Which data on this desk is most sensitive, and where is it allowed to live? *(Solution Architect)*
5. What must never happen, even once? *(AI Builder: becomes a hard gate)*

Question card passed in by Team 2: *"Who checks the checker today?"*

### Notes

**01 Open.** Gave the purpose, the time, and that the notes are synthetic and stored in the team repo. She asked us to write "draft" next to anything a model produces.

**02 Walk the case**
- Today an analyst drafts the counterparty email and a second analyst or a senior reads it before it is sent. This is the four-eyes control (**S**, policy extract).
- In practice, she says the second check is *"often a glance at 5:45 pm"* because of the 18:00 cut-off (**S**). Every week she samples 25 sent messages and finds *"two or three"* that should not have gone out as written (**S**) -> ask for the sample log (**M** candidate).
- **Last incident** (synthetic): a counterparty email asked to change SSIs to a new account *"due to a custodian migration"*. An analyst updated the instruction before the SSI call-back was done. The call-back caught it: it was a payment-redirection attempt. *"That's the one I lose sleep over."*

**03 Quantify**
- Four-eyes applies to **100%** of outbound counterparty messages (**S**, policy).
- 2–3 problem messages in a weekly sample of 25, about 8–12% (**S**) -> get her sample log for the baseline.
- Audit records must be kept *"for years, I'll confirm the exact period"* (**S**) -> retention policy extract.
- No figures on fines. She says regulatory reporting of fails is handled monthly by another team -> regulatory reporting team.

**04 Constraints**
- **Hard rules (S, each must become a gate):**
  1. No message reaches a counterparty without a named human approver.
  2. No autonomous writes to Settlement Core. A batch file is fine *"if a human approved each line in it"*.
  3. SSI changes need a call-back, never an email alone (matches `data/sops/sop_ssi_mismatch.md`).
- **Audit trail.** Per action, she wants: who drafted it (human or copilot), who approved it, what was changed between draft and approval, which SOP or record it relied on, and a timestamp. *"If I can't reconstruct why, it didn't happen properly."*
- **Data:**
  - SSI data is **confidential**, and account numbers count as PII-like (**S**).
  - Data must stay in the **approved AWS region** (**S**, InfoSec policy).
  - *"I don't want account numbers in someone's logs."*
- **Explainability:** she must be able to tell a regulator *why* a proposal was made. *"A fluent answer with no source is worse than no answer."*
- **Attitude:** not against it. *"A draft-and-approve flow with a full audit trail I can approve. Something that decides on its own, I can't."* **This is the key finding.**

**05 Success and close**

*Playback (she agreed, adding one correction):*
> Every outbound counterparty message keeps four-eyes, with a named approver, and nothing is ever written to Settlement Core without approval. Every action needs a full record of who drafted it, who approved it, what changed, and which SOP or record it relied on. SSI and account data stay confidential and in the approved region, and SSI changes always need a call-back.

*Her correction:* "approved" must mean a *named* person, not a shared login.

*Next steps:* she will send the four-eyes and settlement-cycle policy extracts, and her weekly sample log. She asked to see the threat model (3.6) before the Sprint 3 review panel.

### Live notes sheet

```
FACTS     Four-eyes on 100% of outbound counterparty messages (S, policy)
          No autonomous writes to Settlement Core (S, policy)
          SSI data confidential; account numbers PII-like; approved region only (S)
          Payment-redirection attempt via a "custodian migration" email (S, incident)
ASSUMED   2-3 of 25 sampled sent messages are flawed, about 8-12% (S -> sample log)
          Second check is often rushed near cut-off (S -> ticket timestamps vs 18:00)
UNKNOWN   Audit retention period -> retention policy extract
          Who reports fails to the regulator -> regulatory reporting team
          Whether shared logins exist for approval today -> InfoSec
QUOTES    "Nothing goes to a counterparty without four eyes."
          "That's the one I lose sleep over."
          "If I can't reconstruct why, it didn't happen properly."
          "A fluent answer with no source is worse than no answer."
          "A draft-and-approve flow with a full audit trail I can approve."
PEOPLE    Compliance (gatekeeper, conditional yes). New: InfoSec,
          regulatory reporting team, SSI call-back team
```

**Observer's best question:** *"What must never happen, even once?"* It gave us the hard gates directly.

---

## Synthesis (Lab 4)

### Stakeholder map v1 (update)

| Stakeholder | Influence | Interest | Stance after interview | What they need to see |
|---|---|---|---|---|
| Head of Settlement Ops (sponsor) | High | High | Champion; accepts human approval | Fewer fails, cost per break, a pilot cap |
| Ops team lead | Medium | High | Cautious; fears a headcount play | Analysts keep control; drafts good enough to send |
| Compliance officer | High | Medium | Gatekeeper; conditional yes | Four-eyes, named approver, full audit trail |
| *New:* Finance | Medium | Low | Unknown | To validate cost per break and penalties |
| *New:* InfoSec | High | Medium | Sceptic (according to the sponsor) | Data residency, SSI exposure, prompt injection |
| *New:* Settlement Core owner | High | Low | Protective; "no API" | Batch file only, approved lines only |
| *New:* Reference data team | Low | Medium | Unknown | How often bad SSI records get fixed |
| *New:* Senior analysts | Medium | High | Unknown; they are the "SOP oracle" | Contradictory SOPs resolved |
| Counterparty ops (external) | Low | High | Never in the room | Clear, correct, polite messages |

### Systems inventory (1.3)

| System | Holds | Owner | Access method | Data sensitivity |
|---|---|---|---|---|
| Trade capture | Booked trades | Unknown -> sponsor | Read-only lookup (mock REST, via MCP) | Internal |
| SSI database | Standing instructions per counterparty | Reference data team (**S**) | Read-only lookup (mock REST, via MCP) | **Confidential** (account numbers PII-like) |
| Confirmation platform | Confirmations, PDFs, counterparty emails | Unknown -> ops lead | Files in S3; Textract or Bedrock extraction | Confidential; **untrusted input** (forwarded text) |
| Ops wiki | 40+ SOPs and runbooks (some contradictory or stale) | Ops lead / senior analysts (**S**) | Documents in S3, in a knowledge base | Internal |
| Settlement Core (legacy) | Final settlement instructions | Core system owner | **No API.** Batch file in 18:00 IST, response by 20:00 (**S**) | Confidential; **write target, approval required** |
| Ticketing / ops dashboard | Breaks, timestamps, tags, ageing | Unknown -> ops lead | Export (format unknown) | Internal |
| Shared mailbox | Tribal knowledge, counterparty threads | Ops lead | Unknown | Confidential |

### Break types tagged with evidence (1.2)

| Break type | Share | Tag | Agent candidate? | Evidence from interviews |
|---|---|---|---|---|
| SSI mismatch | 28% (**S**, dashboard) | Workflow + LLM drafting + human approval | No for the decision; yes for drafting | Deterministic lookup and compare. The LLM only drafts the email. SSI changes need a call-back (compliance). |
| Missing or wrong allocation | 20% (**S**) | **Rule** | **No: rejected** | "Fixed by checking a reference record." The allocation logic is deterministic (ops lead). |
| Price or quantity mismatch | 17% (**S**) | Rule + LLM explanation | **No: rejected** | Comparing confirmation and booking is a rule. An explanation helps the analyst. |
| Unmatched confirmation | 15% (**S**) | RPA / workflow chase | No | "Most of the day is chasing": repetitive follow-up on a timer. |
| Corporate-action impact | 9% (**S**) | RAG-heavy agent | **Yes** | Needs reading of notices and entitlements. The sponsor's escalation example was this type. |
| Insufficient securities | 11% (**S**) | Deterministic alert + human decision | **No: rejected** | Funding and borrowing are human decisions (sponsor/compliance). |

**Rejected as agent candidates:** allocation, price or quantity, and insufficient securities. That satisfies the "at least two" rule.

### Contradictions and open questions

| # | Item | Resolve via | Owner role |
|---|---|---|---|
| 1 | The routine share is 55% according to the ops lead but 48% on the dashboard | Recount 300 historical tickets | AI Builder |
| 2 | Is the "INR 440 per break" figure labour only, or including penalties? 22 min × INR 12/min loaded cost (**S**, sponsor) = INR 264 labour (**M**, arithmetic) | Finance | Client Lead |
| 3 | How much of the 35% escalation rate is "SOP questions" and how much is a genuine senior decision | Ticket notes sample | Trust and Eval |
| 4 | The four-eyes check is rushed near cut-off | Approval timestamps vs 18:00 IST | Trust and Eval |
| 5 | Which SOPs contradict each other | Ops lead + compliance review | Solution Architect |
| 6 | Audit retention period | Policy extract | Trust and Eval |

### Success words heard (keep for 1.4)

| Stakeholder | Words | Draft measurable version (to finish in 1.4) |
|---|---|---|
| Sponsor | "fewer fails", "halve" | Breaks open after T+2: 6% -> 3% |
| Sponsor | "cheaper", "cost per break" | Cost per break: baseline to be rebuilt (440 or 264?) -> target after 1.7 |
| Sponsor | "analysts don't touch routine breaks" | Mean minutes per break: 22 -> 11 (net of review time) |
| Ops lead | "less chasing" | Minutes on steps 3 and 4 per break: 13 -> to be set |
| Ops lead | "drafts good enough to send" | Share of drafts approved without edits; reviewer rubric score |
| Ops lead | "fewer escalations that are just SOP questions" | Escalation rate: 35% -> to be set |
| Ops lead | "wrong twice and they stop" | Triage precision/recall by break type on 40 labelled breaks |
| Compliance | "nothing without four eyes" | **Hard gate:** unapproved outbound messages and unapproved writes = 0 |
| Compliance | "reconstruct why" | 100% of actions with drafter, approver, diff and cited source logged |
| Compliance | "worse than no answer" | Share of proposals with a valid SOP or record citation |
| Compliance | "account numbers not in logs" | **Hard gate:** account numbers in logs or traces = 0 |
