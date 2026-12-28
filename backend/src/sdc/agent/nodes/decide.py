"""Decide: propose a resolution and draft the counterparty message."""

from sdc.agent.state import AgentState
from sdc.domain.models import ProposedResolution


def propose(state: AgentState) -> AgentState:
    # TODO(2.6): generate with Bedrock, grounded ONLY in citations + looked-up records.
    triage, trade = state["triage"], state.get("trade")
    summary = f"{triage.break_type} on {state['trade_break'].trade_id}: {triage.next_step}."
    draft = None
    if trade:
        draft = (
            f"Dear {trade.counterparty_id} operations,\n\n"
            f"Regarding trade {trade.trade_id} ({trade.isin}), we have identified a "
            f"{triage.break_type.replace('_', ' ')}. Please review and confirm.\n\n"
            "Kind regards,\nNorthbridge Securities Settlements"
        )
    proposal = ProposedResolution(
        summary=summary, draft_message=draft, citations=state.get("citations", [])
    )
    return {"proposal": proposal, "audit": ["propose: draft ready"]}
