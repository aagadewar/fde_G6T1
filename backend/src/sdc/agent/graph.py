"""LangGraph wiring for the copilot (increment 2.6).

intake -> classify -> extract -> retrieve_sop -> lookup -> propose
    -> approve (human interrupt) -> act -> log
    -> escalate -> log
"""

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph

from sdc.agent.nodes.act import act, log_outcome
from sdc.agent.nodes.control import approve, escalate, route_after_propose
from sdc.agent.nodes.decide import propose
from sdc.agent.nodes.ground import lookup, make_retrieve_sop
from sdc.agent.nodes.understand import classify, extract, intake
from sdc.agent.state import AgentState
from sdc.config import get_settings
from sdc.domain import models
from sdc.rag.retriever import DEFAULT_SOP_CHUNKS, KeywordRetriever, Retriever

# Domain types the checkpointer may deserialize. Add new state types here.
_STATE_TYPES = [
    models.TradeBreak,
    models.BreakType,
    models.Severity,
    models.TriageResult,
    models.Citation,
    models.Trade,
    models.StandingSettlementInstruction,
    models.ProposedResolution,
]


def default_checkpointer() -> InMemorySaver:
    serde = JsonPlusSerializer(
        allowed_msgpack_modules=[(t.__module__, t.__name__) for t in _STATE_TYPES]
    )
    return InMemorySaver(serde=serde)


def build_graph(
    retriever: Retriever | None = None,
    checkpointer: BaseCheckpointSaver | None = None,
):
    retriever = retriever or KeywordRetriever(DEFAULT_SOP_CHUNKS)

    g = StateGraph(AgentState)
    g.add_node("intake", intake)
    g.add_node("classify", classify)
    g.add_node("extract", extract)
    g.add_node("retrieve_sop", make_retrieve_sop(retriever))
    g.add_node("lookup", lookup)
    g.add_node("propose", propose)
    g.add_node("approve", approve)
    g.add_node("escalate", escalate)
    g.add_node("act", act)
    g.add_node("log", log_outcome)

    g.add_edge(START, "intake")
    g.add_edge("intake", "classify")
    g.add_edge("classify", "extract")
    g.add_edge("extract", "retrieve_sop")
    g.add_edge("retrieve_sop", "lookup")
    g.add_edge("lookup", "propose")
    g.add_conditional_edges("propose", route_after_propose, ["approve", "escalate"])
    g.add_edge("approve", "act")
    g.add_edge("act", "log")
    g.add_edge("escalate", "log")
    g.add_edge("log", END)

    return g.compile(checkpointer=checkpointer or default_checkpointer())


def run_config(thread_id: str) -> dict:
    """Per-run config: thread id for the checkpointer + a hard step budget."""
    return {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": get_settings().agent_step_budget,
    }
