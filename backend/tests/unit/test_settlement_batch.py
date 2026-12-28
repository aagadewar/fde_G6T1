import pytest

from sdc.integrations.settlement_batch import (
    BatchInstruction,
    parse_response_file,
    render_batch_file,
)


def _ins(approved_by: str = "analyst.a") -> BatchInstruction:
    return BatchInstruction("B-1", "T-1", "UPDATE_SSI", "ALPHUS33XXX", approved_by)


def test_render_has_header_and_row():
    out = render_batch_file([_ins()])
    lines = out.strip().splitlines()
    assert lines[0] == "break_id,trade_id,action,custodian_bic,approved_by"
    assert lines[1].startswith("B-1,T-1,UPDATE_SSI")


def test_render_refuses_unapproved_instruction():
    with pytest.raises(ValueError, match="no approver"):
        render_batch_file([_ins(approved_by="")])


def test_parse_response_file():
    resp = parse_response_file("break_id,status,reason\nB-1,REJECTED,bad BIC\n")
    assert resp[0].status == "REJECTED"
    assert resp[0].reason == "bad BIC"
