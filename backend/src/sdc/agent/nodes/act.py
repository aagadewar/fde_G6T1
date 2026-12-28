"""Act: send / queue only after approval; then log."""

from sdc.agent.state import AgentState
from sdc.observability.logging import get_logger

log = get_logger(__name__)


def act(state: AgentState) -> AgentState:
    decision = state["decision"]
    if decision["action"] == "reject":
        return {"status": "rejected", "audit": ["act: nothing sent (rejected)"]}

    proposal = state["proposal"]
    if decision["action"] == "edit" and decision.get("edited_message"):
        proposal = proposal.model_copy(update={"draft_message": decision["edited_message"]})
    # TODO(Sprint 2/3): send via ops console outbox or append to the Settlement Core batch
    # (sdc.integrations.settlement_batch). Never write without an approver.
    return {"status": "approved", "proposal": proposal, "audit": ["act: queued for sending"]}


def log_outcome(state: AgentState) -> AgentState:
    brk = state["trade_break"]
    log.info("break=%s status=%s", brk.break_id, state.get("status"))
    # TODO(4.3): emit a Langfuse trace + scores here.
    return {"audit": [f"log: final status {state.get('status')}"]}
