"""Control: route to human approval or escalation; pause for the analyst."""

from typing import Literal

from langgraph.types import interrupt

from sdc.agent.state import AgentState, Decision
from sdc.config import get_settings
from sdc.domain.models import BreakType


def route_after_propose(state: AgentState) -> Literal["approve", "escalate"]:
    triage = state["triage"]
    threshold = get_settings().escalation_confidence_threshold
    if triage.break_type == BreakType.UNKNOWN or triage.confidence < threshold:
        return "escalate"
    if not state.get("trade"):
        return "escalate"
    return "approve"


def approve(state: AgentState) -> AgentState:
    """Pause the graph. Nothing goes out and nothing is written without four eyes."""
    decision: Decision = interrupt(
        {
            "break_id": state["trade_break"].break_id,
            "proposal": state["proposal"].model_dump(mode="json"),
        }
    )
    action = decision.get("action")
    if action not in ("approve", "edit", "reject"):
        raise ValueError(f"invalid decision: {decision!r}")
    return {
        "decision": decision,
        "audit": [f"approve: {action} by {decision.get('reviewer', '?')}"],
    }


def escalate(state: AgentState) -> AgentState:
    return {"status": "escalated", "audit": ["escalate: sent to senior analyst"]}
