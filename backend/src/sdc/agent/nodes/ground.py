"""Ground: retrieve SOPs (cited) and look up trade / SSI reference data."""

from collections.abc import Callable

from sdc.agent.state import AgentState
from sdc.mock import systems
from sdc.rag.retriever import Retriever


def make_retrieve_sop(retriever: Retriever) -> Callable[[AgentState], AgentState]:
    def retrieve_sop(state: AgentState) -> AgentState:
        query = f"{state['triage'].break_type} {state['trade_break'].description}"
        citations = retriever.retrieve(query)
        return {"citations": citations, "audit": [f"retrieve_sop: {len(citations)} citations"]}

    return retrieve_sop


def lookup(state: AgentState) -> AgentState:
    # TODO(2.7): call these through the MCP servers in sdc.mcp_servers, not direct imports.
    trade = systems.get_trade(state["trade_break"].trade_id)
    ssi = systems.get_ssi(trade.counterparty_id, trade.currency) if trade else None
    return {
        "trade": trade,
        "ssi": ssi,
        "audit": [
            f"lookup: trade={'found' if trade else 'missing'} ssi={'found' if ssi else 'missing'}"
        ],
    }
