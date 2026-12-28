"""API request/response models (the contract with the React ops console)."""

from typing import Literal

from pydantic import BaseModel

from sdc.domain.models import Citation, ProposedResolution, TradeBreak, TriageResult


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    version: str
    env: str


class DecisionRequest(BaseModel):
    action: Literal["approve", "edit", "reject"]
    reviewer: str
    edited_message: str | None = None
    comment: str | None = None


class RunResponse(BaseModel):
    run_id: str
    status: str
    trade_break: TradeBreak
    triage: TriageResult | None = None
    proposal: ProposedResolution | None = None
    citations: list[Citation] = []
    audit: list[str] = []
