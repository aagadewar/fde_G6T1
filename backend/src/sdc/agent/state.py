"""Typed agent state (increment 2.6)."""

import operator
from typing import Annotated, Literal, TypedDict

from sdc.domain.models import (
    Citation,
    ProposedResolution,
    StandingSettlementInstruction,
    Trade,
    TradeBreak,
    TriageResult,
)

Status = Literal["in_progress", "awaiting_approval", "approved", "rejected", "escalated", "failed"]


class Decision(TypedDict, total=False):
    action: Literal["approve", "edit", "reject"]
    reviewer: str
    edited_message: str
    comment: str


class AgentState(TypedDict, total=False):
    trade_break: TradeBreak
    triage: TriageResult
    extracted: dict
    citations: list[Citation]
    trade: Trade | None
    ssi: StandingSettlementInstruction | None
    proposal: ProposedResolution
    decision: Decision
    status: Status
    error: str
    # Appended by every node; becomes the audit trail compliance asked for.
    audit: Annotated[list[str], operator.add]
