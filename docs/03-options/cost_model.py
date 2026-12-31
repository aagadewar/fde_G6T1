"""Token cost model (increment 1.7) for options A, B and C. Tokens only.

    python3 docs/03-options/cost_model.py            # prints the markdown tables used in README.md

Stdlib only. Every input is in the ASSUMPTIONS block with a source tag:
  M = measured (synthetic data pack + Bedrock CountTokens, or the AWS Price List API)
  S = said in discovery,  A = assumed (replace with a measurement)
Change one input, rerun, paste the tables. Nothing here calls a model.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

# ============================================================================ ASSUMPTIONS
# ---- volume ---------------------------------------------------------------------------
BREAKS_PER_DAY = 1_200  # S, ops dashboard
DAYS_PER_MONTH = 22  # A, Day 4 deck
DAYS_PER_YEAR = 250  # A, same as ROI model input I2
USD_INR = 85.0  # A, planning rate

# ---- break mix (S, dashboard; same shares as data/generation_report.json) ---------------
MIX = {
    "ssi_mismatch": 0.28,
    "missing_allocation": 0.20,
    "price_quantity_mismatch": 0.17,
    "unmatched_confirmation": 0.15,
    "corporate_action": 0.09,
    "insufficient_securities": 0.11,
}
# M, data/tickets/breaks.json (seed 42)
EMAIL_SHARE = {"ssi_mismatch": 0.45, "missing_allocation": 0.42, "price_quantity_mismatch": 0.33,
               "unmatched_confirmation": 0.36, "corporate_action": 0.44,
               "insufficient_securities": 0.36}
OUTBOUND_SHARE = {"ssi_mismatch": 0.88, "missing_allocation": 0.62,
                  "price_quantity_mismatch": 0.65, "unmatched_confirmation": 1.00,
                  "corporate_action": 0.41, "insufficient_securities": 0.36}
SOP_QUESTION_SHARE = 0.25  # M, 75 of 300 tickets escalated as "SOP question"

# ---- token sizes of the payloads (M) -----------------------------------------------------
# Bedrock CountTokens on Claude Sonnet 4.5 over all 300 tickets, x1.35 because the Claude 5.x
# tokenizer produces up to 1.35x as many tokens (upper bound, so costs err high).
TOKENIZER_FACTOR = 1.35
_m = lambda n: round(n * TOKENIZER_FACTOR)  # noqa: E731
T_BREAK = _m(140)  # break record as JSON (id, description, severity, details)
T_EMAIL = _m(66)  # counterparty email body, mean where present (adversarial max: 110 -> 149)
T_TRADE = _m(150)  # trade row as JSON
T_SSI = _m(139)  # SSI row as JSON, account number masked
T_CONFIRMATION = 300  # A, confirmation PDF text after Textract (no PDFs in the pack yet)
T_CA_NOTICE = 600  # A, corporate-action notice excerpt

# ---- retrieval (A: Bedrock KB defaults, to tune in increment 2.5) --------------------------
CHUNK_TOKENS = 300  # KB default fixed-size chunking
K_OPEN = 5  # chunks returned for an open analyst question (KB default numberOfResults)
K_TYPED = 3  # chunks when the break type is already known (workflow, agent)
T_QUERY_EMBED = 60  # tokens embedded per KB query (Titan Text Embeddings V2)

# ---- model prices, USD per 1M tokens (M: AWS Price List API, us-east-1, 2026-12-31) --------
# Regional ("us." inference profile) rates, 10% above Global: compliance keeps data in the
# approved region, which rules out the cheaper Global cross-region profile.
@dataclass(frozen=True)
class Price:
    name: str
    inp: float
    out: float
    cache_write: float  # 5-minute TTL
    cache_read: float


HAIKU_55 = Price("Claude Haiku 5.5", 0.11, 0.55, 0.1375, 0.011)
SONNET_55 = Price("Claude Sonnet 5.5", 2.20, 11.00, 2.75, 0.11)
OPUS_55 = Price("Claude Opus 5.5", 4.40, 22.00, 5.50, 0.22)
SONNET_45 = Price("Claude Sonnet 4.5", 3.30, 16.50, 4.125, 0.33)  # fallback if a service lags
TITAN_EMBED_V2 = 0.02  # USD per 1M tokens
CACHE_MIN_TOKENS = 512  # minimum cacheable prefix on the 5.5 models (A: check Bedrock docs)
CACHE_HIT = 0.90  # A, share of calls that read a warm cache (1,200 breaks/day keeps 5-min TTL warm)


# ============================================================================ MECHANICS
@dataclass(frozen=True)
class Call:
    """One model call, sized for the average break that reaches it."""

    step: str
    model: Price
    share: float  # calls per break (0.28 = on 28% of breaks; 2.4 = 2.4 calls per break)
    prefix: int  # static tokens at the start of the prompt (cacheable if >= minimum)
    dynamic: int  # tokens that change per call (break, retrieved text, history)
    out: int  # visible output tokens
    reasoning: int = 0  # thinking tokens, billed as output
    cached: bool = False  # cache point after the static prefix
    embed: int = 0  # embedding tokens (KB queries)

    def cost(self, cache_hit: float = CACHE_HIT) -> float:
        p = self.model
        cacheable = self.cached and self.prefix >= CACHE_MIN_TOKENS
        if cacheable:
            prefix_cost = self.prefix * (cache_hit * p.cache_read + (1 - cache_hit) * p.cache_write)
        else:
            prefix_cost = self.prefix * p.inp
        usd = (prefix_cost + self.dynamic * p.inp + (self.out + self.reasoning) * p.out) / 1e6
        usd += self.embed * TITAN_EMBED_V2 / 1e6
        return usd * self.share

    def tokens(self) -> dict[str, float]:
        cacheable = self.cached and self.prefix >= CACHE_MIN_TOKENS
        s = self.share
        return {
            "input": s * (self.dynamic + (0 if cacheable else self.prefix)),
            "cache_read": s * self.prefix * CACHE_HIT if cacheable else 0,
            "cache_write": s * self.prefix * (1 - CACHE_HIT) if cacheable else 0,
            "output": s * self.out,
            "reasoning": s * self.reasoning,
        }


def per_break(calls: list[Call], cache_hit: float = CACHE_HIT) -> float:
    return sum(c.cost(cache_hit) for c in calls)


# ============================================================================ OPTION A
# Bedrock Knowledge Base, RetrieveAndGenerate, Claude Sonnet 5.5. Analyst asks; nothing drafted.
A_QUESTION_SHARE = 0.80  # A, Day 4 deck: questions on 80% of breaks
A_QUESTIONS = 3  # A, Day 4 deck: 3 questions per break that gets any
A_TEMPLATE = 450  # A, KB generation prompt template + system instructions
A_QUESTION = 40 + T_BREAK  # A question text + break details the analyst pastes
A_ANSWER = 350  # A, answer with citations
A_REASONING = 200  # A, adaptive thinking at low effort via additionalModelRequestFields


def option_a(questions_per_break: float | None = None, k: int = K_OPEN,
             model: Price = SONNET_55, reasoning: int = A_REASONING) -> list[Call]:
    n = questions_per_break if questions_per_break is not None else A_QUESTION_SHARE * A_QUESTIONS
    # Follow-ups in the same KB session carry the earlier turns: 0, 1, 2 previous Q+A pairs.
    history = (A_QUESTION + A_ANSWER) * (0 + 1 + 2) / 3
    return [
        Call("Answer analyst question (RetrieveAndGenerate)", model, n,
             prefix=A_TEMPLATE, dynamic=round(k * CHUNK_TOKENS + A_QUESTION + history),
             out=A_ANSWER, reasoning=reasoning, cached=False, embed=T_QUERY_EMBED),
    ]


# ============================================================================ OPTION B
# Bedrock Flows: prompt nodes (Prompt Management, cache point after the static prefix),
# a KB node (Retrieve only), condition and Lambda nodes for lookups (no tokens).
# Model steps follow the solution-spectrum placement above: allocation, price/quantity and
# insufficient securities have NO model step beyond classification.
def option_b(cached: bool = True, classify_model: Price = HAIKU_55, draft_share: dict | None = None,
             k: int = K_TYPED, answer_model: Price = SONNET_55) -> list[Call]:
    ssi, ca, um = MIX["ssi_mismatch"], MIX["corporate_action"], MIX["unmatched_confirmation"]
    drafts = draft_share or OUTBOUND_SHARE
    email_avg = sum(MIX[t] * EMAIL_SHARE[t] for t in MIX) * T_EMAIL
    records = T_BREAK + T_TRADE + T_SSI
    return [
        Call("1 Classify break type (all breaks)", classify_model, 1.0,
             prefix=1_200, dynamic=round(T_BREAK + email_avg), out=60, reasoning=0,
             cached=cached),  # 6 labels + definitions + 12 few-shot examples; thinking disabled
        Call("2 Extract SSI from confirmation/email (SSI)", HAIKU_55, ssi,
             prefix=700, dynamic=round(T_CONFIRMATION + EMAIL_SHARE["ssi_mismatch"] * T_EMAIL),
             out=80, reasoning=0, cached=cached),
        Call("3 Propose fix with cited SOP (SSI)", answer_model, ssi,
             prefix=900, dynamic=k * CHUNK_TOKENS + records, out=250, reasoning=300,
             cached=cached, embed=T_QUERY_EMBED),
        Call("4 Draft counterparty message (SSI)", answer_model, ssi * drafts["ssi_mismatch"],
             prefix=1_000, dynamic=250 + T_BREAK + round(EMAIL_SHARE["ssi_mismatch"] * T_EMAIL),
             out=220, reasoning=150, cached=cached),
        Call("5 Classify counterparty reply (unmatched conf.)", HAIKU_55, um * 1.5,
             prefix=450, dynamic=T_EMAIL, out=30, reasoning=0, cached=cached),  # below 512: no cache
        Call("6 Cited answer on the notice (corp. action)", answer_model, ca,
             prefix=900, dynamic=K_OPEN * CHUNK_TOKENS + T_CA_NOTICE + records, out=350,
             reasoning=500, cached=cached, embed=T_QUERY_EMBED),
        Call("7 Draft counterparty message (corp. action)", answer_model, ca * drafts["corporate_action"],
             prefix=1_000, dynamic=350 + T_BREAK, out=220, reasoning=150, cached=cached),
        Call("8 Ad-hoc SOP question (option A component)", SONNET_55, SOP_QUESTION_SHARE,
             prefix=A_TEMPLATE, dynamic=K_OPEN * CHUNK_TOKENS + A_QUESTION, out=A_ANSWER,
             reasoning=A_REASONING, cached=False, embed=T_QUERY_EMBED),
    ]


def option_b_pilot() -> list[Call]:
    """Pilot scope (SSI mismatch + allocation only), costed per in-scope break."""
    in_scope = MIX["ssi_mismatch"] + MIX["missing_allocation"]
    calls = []
    for c in option_b():
        if c.step.startswith("1"):
            calls.append(replace(c, share=1.0))
        elif "(SSI)" in c.step:
            calls.append(replace(c, share=c.share / in_scope))
        elif c.step.startswith("8"):
            calls.append(c)
    return calls


# ============================================================================ OPTION C
# Bedrock Agent (Claude Sonnet 5.5) with action groups get_trade, get_ssi, send_or_queue
# (user confirmation enabled = the approval gate) and the SOP knowledge base attached.
# Every orchestration step re-sends the whole prompt: template + instructions + tool
# schemas + the break + the growing scratchpad of thoughts and tool results.
C_TEMPLATE = 1_500  # A, default orchestration template + agent instructions
C_TOOLS = 3 * 250 + 100  # A, 3 action-group function schemas + KB description
C_STEP_OUT = 150  # A, thought + action per step
C_FINAL_OUT = 450  # A, proposal + draft message on the last step
C_REASONING = 250  # A, thinking per step (adaptive, medium effort)
C_KB_GEN_IN = 450 + K_TYPED * CHUNK_TOKENS + 60  # A, KB response-generation call inside the agent
C_KB_GEN_OUT = 300


def _agent_trace(observations: list[int]) -> tuple[int, int, int]:
    """Return (static prefix, total dynamic input, steps) for one break's ReAct trace."""
    static = C_TEMPLATE + C_TOOLS
    user = T_BREAK + round(sum(MIX[t] * EMAIL_SHARE[t] for t in MIX) * T_EMAIL)
    dynamic, scratch = 0, 0
    for obs in observations:
        dynamic += user + scratch
        scratch += C_STEP_OUT + obs  # this step's thought/action and the tool result it gets
    return static, dynamic, len(observations)


# Typical: get_trade, get_ssi, KB search, send_or_queue (awaits confirmation), finish.
C_TYPICAL = [T_TRADE, T_SSI, 300, 50, 0]
# Hard (edge, multi-system, corporate action): two extra lookups and a second KB search.
C_HARD = [T_TRADE, T_SSI, 300, T_TRADE, 300, 200, 50, 0]
C_HARD_SHARE = 0.20  # A, edge cases + genuine escalations + corporate actions


def option_c(cached: bool = False, model: Price = SONNET_55, step_factor: float = 1.0,
             reasoning: int = C_REASONING) -> list[Call]:
    calls = []
    for label, trace, share in (("typical", C_TYPICAL, 1 - C_HARD_SHARE),
                                ("hard", C_HARD, C_HARD_SHARE)):
        static, dynamic, steps = _agent_trace(trace)
        n = steps * step_factor
        calls.append(Call(
            f"Orchestration steps, {label} break ({steps} steps)", model, share * n,
            prefix=static, dynamic=round(dynamic / steps),
            out=round((C_STEP_OUT * (steps - 1) + C_FINAL_OUT) / steps),
            reasoning=reasoning, cached=cached))
    kb_calls = 1 * (1 - C_HARD_SHARE) + 2 * C_HARD_SHARE
    calls.append(Call("KB response generation inside the agent", model, kb_calls,
                      prefix=0, dynamic=C_KB_GEN_IN, out=C_KB_GEN_OUT, reasoning=0,
                      embed=T_QUERY_EMBED))
    return calls


# ============================================================================ REPORT
def money(usd_per_break: float) -> dict[str, float]:
    month = usd_per_break * BREAKS_PER_DAY * DAYS_PER_MONTH
    year = usd_per_break * BREAKS_PER_DAY * DAYS_PER_YEAR
    return {"break_usd": usd_per_break, "break_inr": usd_per_break * USD_INR,
            "month_usd": month, "year_usd": year, "year_inr_m": year * USD_INR / 1e6}


def step_table(calls: list[Call]) -> str:
    rows = ["| Step | Model | Calls / break | Static prefix (cached?) | Dynamic in | Output | Reasoning | USD / break |",
            "|---|---|---:|---|---:|---:|---:|---:|"]
    for c in calls:
        cacheable = c.cached and c.prefix >= CACHE_MIN_TOKENS
        tag = "cached" if cacheable else ("too short to cache" if c.cached and c.prefix else "not cached")
        pre = f"{c.prefix:,} ({tag})" if c.prefix else "–"
        rows.append(f"| {c.step} | {c.model.name.replace('Claude ', '')} | {c.share:.2f} | {pre} | "
                    f"{c.dynamic:,} | {c.out:,} | {c.reasoning:,} | {c.cost():.5f} |")
    total = per_break(calls)
    rows.append(f"| **Total** | | | | | | | **{total:.4f}** |")
    return "\n".join(rows)


def token_mix(calls: list[Call]) -> dict[str, float]:
    t = {"input": 0.0, "cache_read": 0.0, "cache_write": 0.0, "output": 0.0, "reasoning": 0.0}
    for c in calls:
        for k, v in c.tokens().items():
            t[k] += v
    return t


def main() -> None:
    opts = {"A. KB copilot (Bedrock Knowledge Base)": option_a(),
            "B. Deterministic workflow (Bedrock Flows)": option_b(),
            "C. Agent with approval (Bedrock Agents)": option_c()}
    for name, calls in opts.items():
        print(f"\n### {name}\n\n{step_table(calls)}\n")
    print("\n### Compare\n")
    print("| Per break, tokens | A | B | C |\n|---|---:|---:|---:|")
    mixes = [token_mix(c) for c in opts.values()]
    for k in ("input", "cache_read", "cache_write", "output", "reasoning"):
        print(f"| {k.replace('_', ' ')} | " + " | ".join(f"{m[k]:,.0f}" for m in mixes) + " |")
    print("\n| Cost | A | B | C |\n|---|---:|---:|---:|")
    ms = [money(per_break(c)) for c in opts.values()]
    for key, label, fmt in (("break_usd", "USD per break", "{:.4f}"), ("break_inr", "INR per break", "{:.2f}"),
                            ("month_usd", "USD per month", "{:,.0f}"), ("year_usd", "USD per year", "{:,.0f}"),
                            ("year_inr_m", "INR million per year", "{:.2f}")):
        print(f"| {label} | " + " | ".join(fmt.format(m[key]) for m in ms) + " |")
    pilot = money(per_break(option_b_pilot()))
    print(f"\nOption B, pilot scope only (SSI + allocation), per in-scope break: "
          f"USD {pilot['break_usd']:.4f} = INR {pilot['break_inr']:.2f}")

    print("\n### Sensitivity (one input at a time, USD per month)\n")
    print("| Option | Change | Per month | vs base |\n|---|---|---:|---:|")
    base = {k: money(per_break(v))["month_usd"] for k, v in zip("ABC", opts.values(), strict=True)}
    cases = [
        ("A", "Base case", option_a()),
        ("A", "5 questions on every break (heavy use)", option_a(questions_per_break=5)),
        ("A", "Retrieve 10 chunks instead of 5", option_a(k=10)),
        ("A", "No reasoning tokens", option_a(reasoning=0)),
        ("A", "Opus 5.5 instead of Sonnet 5.5", option_a(model=OPUS_55)),
        ("A", "KB only supports Sonnet 4.5", option_a(model=SONNET_45)),
        ("B", "Base case", option_b()),
        ("B", "No prompt caching (Flows prompt nodes without cache points)", option_b(cached=False)),
        ("B", "Classify on Sonnet 5.5 instead of Haiku 5.5", option_b(classify_model=SONNET_55)),
        ("B", "Retrieve 6 chunks instead of 3", option_b(k=6)),
        ("B", "Answer and draft on Opus 5.5", option_b(answer_model=OPUS_55)),
        ("C", "Base case (no caching)", option_c()),
        ("C", "Agent prompt caching on the static prefix", option_c(cached=True)),
        ("C", "50% more orchestration steps", option_c(step_factor=1.5)),
        ("C", "Reasoning doubles (500 per step)", option_c(reasoning=500)),
        ("C", "Opus 5.5 orchestrates", option_c(model=OPUS_55)),
        ("C", "Agents only supports Sonnet 4.5", option_c(model=SONNET_45)),
    ]
    for opt, label, calls in cases:
        m = money(per_break(calls))["month_usd"]
        delta = m - base[opt]
        print(f"| {opt} | {label} | {m:,.0f} | {'—' if label.startswith('Base') else f'{delta:+,.0f}'} |")
    print("| B | Cache hit rate 70% instead of 90% | "
          f"{money(per_break(option_b(), cache_hit=0.70))['month_usd']:,.0f} | "
          f"{money(per_break(option_b(), cache_hit=0.70))['month_usd'] - base['B']:+,.0f} |")
    print("| All | Volume doubles (2,400 breaks/day) | "
          + ", ".join(f"{k} {2 * v:,.0f}" for k, v in base.items()) + " | x2 |")


if __name__ == "__main__":
    main()
