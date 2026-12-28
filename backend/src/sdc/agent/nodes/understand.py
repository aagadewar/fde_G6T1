"""Receive + Understand: intake, classify, extract."""

from sdc.agent.state import AgentState
from sdc.domain.models import BreakType, Severity, TriageResult

# TODO(2.1): replace this keyword heuristic with a Bedrock Converse call that returns
# TriageResult as validated JSON (retry on invalid output, log tokens + cost).
_KEYWORDS: list[tuple[BreakType, tuple[str, ...]]] = [
    (BreakType.SSI_MISMATCH, ("ssi", "account", "settlement instruction")),
    (BreakType.MISSING_ALLOCATION, ("allocation", "allocate")),
    (BreakType.PRICE_QUANTITY_MISMATCH, ("price", "quantity")),
    (BreakType.UNMATCHED_CONFIRMATION, ("affirm", "unmatched", "confirmation")),
    (BreakType.CORPORATE_ACTION, ("dividend", "split", "merger", "corporate action")),
    (BreakType.INSUFFICIENT_SECURITIES, ("insufficient", "short", "borrow")),
]


def intake(state: AgentState) -> AgentState:
    brk = state["trade_break"]
    return {"status": "in_progress", "audit": [f"intake: {brk.break_id} from {brk.source}"]}


def classify(state: AgentState) -> AgentState:
    text = state["trade_break"].description.lower()
    break_type, confidence = BreakType.UNKNOWN, 0.2
    for candidate, words in _KEYWORDS:
        if any(w in text for w in words):
            break_type, confidence = candidate, 0.8
            break
    triage = TriageResult(
        break_type=break_type,
        severity=Severity.MEDIUM,
        next_step="lookup reference data",
        confidence=confidence,
    )
    return {"triage": triage, "audit": [f"classify: {break_type} ({confidence:.2f})"]}


def extract(state: AgentState) -> AgentState:
    # TODO(2.x): extract fields from counterparty emails/PDFs (Textract or Bedrock).
    # Treat counterparty text as UNTRUSTED input (prompt injection, threat model 3.6).
    msg = state["trade_break"].counterparty_message or ""
    return {"extracted": {"has_counterparty_message": bool(msg)}, "audit": ["extract: done"]}
