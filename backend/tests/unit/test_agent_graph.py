import pytest
from langgraph.types import Command

from sdc.agent.graph import run_config
from sdc.domain.models import BreakType, TradeBreak
from sdc.mock import systems


def _start(graph, break_id: str, thread: str):
    brk = systems.get_break(break_id)
    graph.invoke({"trade_break": brk, "audit": []}, run_config(thread))
    return graph.get_state(run_config(thread))


def test_graph_pauses_before_any_action(graph):
    snap = _start(graph, "B-0001", "t1")
    assert snap.next == ("approve",)
    assert snap.interrupts, "graph must interrupt for human approval"
    assert snap.values["triage"].break_type == BreakType.SSI_MISMATCH
    assert "status" not in snap.values or snap.values["status"] == "in_progress"


@pytest.mark.parametrize(
    ("decision", "expected_status"),
    [
        ({"action": "approve", "reviewer": "a"}, "approved"),
        ({"action": "reject", "reviewer": "a"}, "rejected"),
        ({"action": "edit", "reviewer": "a", "edited_message": "new text"}, "approved"),
    ],
)
def test_approval_paths(graph, decision, expected_status):
    _start(graph, "B-0001", "t2")
    graph.invoke(Command(resume=decision), run_config("t2"))
    final = graph.get_state(run_config("t2")).values
    assert final["status"] == expected_status
    if decision["action"] == "edit":
        assert final["proposal"].draft_message == "new text"
    assert final["audit"][-1].startswith("log:")


def test_unknown_break_is_escalated(graph):
    brk = TradeBreak(break_id="B-X", trade_id="T-1001", description="something odd")
    graph.invoke({"trade_break": brk, "audit": []}, run_config("t3"))
    snap = graph.get_state(run_config("t3"))
    assert not snap.interrupts
    assert snap.values["status"] == "escalated"


def test_missing_trade_is_escalated(graph):
    brk = TradeBreak(break_id="B-Y", trade_id="T-NOPE", description="price mismatch")
    graph.invoke({"trade_break": brk, "audit": []}, run_config("t4"))
    assert graph.get_state(run_config("t4")).values["status"] == "escalated"


def test_answers_carry_citations(graph):
    snap = _start(graph, "B-0001", "t5")
    assert snap.values["proposal"].citations, "every proposal must cite an SOP"
