"""Core domain types shared by the agent, the API and the evals."""

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field


class BreakType(StrEnum):
    """The six break types the desk sees (see the project brief, section 1)."""

    SSI_MISMATCH = "ssi_mismatch"
    MISSING_ALLOCATION = "missing_allocation"
    PRICE_QUANTITY_MISMATCH = "price_quantity_mismatch"
    UNMATCHED_CONFIRMATION = "unmatched_confirmation"
    CORPORATE_ACTION = "corporate_action"
    INSUFFICIENT_SECURITIES = "insufficient_securities"
    UNKNOWN = "unknown"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Trade(BaseModel):
    trade_id: str
    counterparty_id: str
    isin: str
    side: str  # "BUY" | "SELL"
    quantity: int
    price: float
    currency: str
    trade_date: date
    settlement_date: date


class StandingSettlementInstruction(BaseModel):
    counterparty_id: str
    currency: str
    custodian_bic: str
    account_number: str  # classified CONFIDENTIAL: never log in clear text


class TradeBreak(BaseModel):
    """A break as it arrives at the desk (ticket, daily break file row or email)."""

    break_id: str
    trade_id: str
    description: str
    source: str = "break_file"  # "break_file" | "email" | "ops_console"
    counterparty_message: str | None = None


class TriageResult(BaseModel):
    """Structured output of the triage step (Sprint 2, increment 2.1)."""

    break_type: BreakType
    severity: Severity
    missing_fields: list[str] = Field(default_factory=list)
    next_step: str
    confidence: float = Field(ge=0.0, le=1.0)


class Citation(BaseModel):
    document: str
    section: str
    snippet: str = ""


class ProposedResolution(BaseModel):
    summary: str
    draft_message: str | None = None
    batch_instruction: dict | None = None
    citations: list[Citation] = Field(default_factory=list)
