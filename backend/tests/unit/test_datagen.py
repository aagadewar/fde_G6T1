"""The synthetic pack must match the discovery distributions and stay referentially sound."""

import json
from collections import Counter
from datetime import datetime

import pytest

from sdc.datagen import reference as ref
from sdc.datagen.cli import write_pack
from sdc.datagen.generate import Generator, add_business_days, isin, ordered_break, quota
from sdc.guardrails.redaction import redact


@pytest.fixture(scope="module")
def gen() -> Generator:
    return Generator(seed=1, n_counterparties=80, n_trades=1500, n_breaks=200).run()


@pytest.fixture(scope="module")
def breaks(gen) -> list[dict]:
    return [ordered_break(b) for b in gen.breaks]


def test_quota_is_exact():
    counts = quota(ref.BREAK_TYPE_SHARES, 300)
    assert sum(counts.values()) == 300
    assert counts == {
        "ssi_mismatch": 84,
        "missing_allocation": 60,
        "price_quantity_mismatch": 51,
        "unmatched_confirmation": 45,
        "corporate_action": 27,
        "insufficient_securities": 33,
    }


def test_isin_format_and_check_digit():
    code = isin("US", 1)
    assert len(code) == 12 and code.startswith("USSYN")
    assert code[-1].isdigit()


def test_business_days_skip_weekends_and_holidays():
    assert add_business_days(datetime(2026, 12, 24).date(), 1).isoformat() == "2026-12-28"


def test_deterministic_for_a_seed():
    a = Generator(seed=5, n_counterparties=60, n_trades=800, n_breaks=80).run()
    b = Generator(seed=5, n_counterparties=60, n_trades=800, n_breaks=80).run()
    assert a.trade_rows() == b.trade_rows()
    assert [ordered_break(x) for x in a.breaks] == [ordered_break(x) for x in b.breaks]


def test_break_type_distribution_matches_dashboard(breaks):
    assert dict(Counter(b["break_type"] for b in breaks)) == quota(ref.BREAK_TYPE_SHARES, 200)


def test_escalation_ageing_and_minutes(breaks):
    n = len(breaks)
    assert sum(b["escalated"] for b in breaks) == round(ref.ESCALATED_SHARE * n)
    genuine = sum(b["escalation_reason"] == "genuine_decision" for b in breaks)
    assert genuine == round(ref.GENUINE_ESCALATION_SHARE * n)
    assert sum(b["open_after_t2"] for b in breaks) == round(ref.OPEN_AFTER_T2_SHARE * n)
    closed = [b["handling_minutes"] for b in breaks if b["handling_minutes"] is not None]
    assert abs(sum(closed) / len(closed) - ref.MEAN_HANDLING_MINUTES) < 0.1


def test_referential_integrity(gen, breaks):
    trades = {t["trade_id"]: t for t in gen.trade_rows()}
    ssi_refs = {(s["counterparty_id"], s["ssi_ref"]) for s in gen.ssi_rows()}
    assert len({b["trade_id"] for b in breaks}) == len(breaks)
    for t in trades.values():
        assert (t["counterparty_id"], t["ssi_ref"]) in ssi_refs
    for b in breaks:
        trade = trades[b["trade_id"]]
        assert b["counterparty_id"] == trade["counterparty_id"]
        if b["break_type"] == "missing_allocation":
            assert trade["account"].startswith("BLOCK-")
        if b["break_type"] == "insufficient_securities":
            assert trade["side"] == "SELL"
        if b["break_type"] == "ssi_mismatch":
            assert b["details"]["our_value"] == trade["ssi_ref"]


def test_one_active_ssi_per_counterparty_currency(gen):
    active = Counter(
        (s["counterparty_id"], s["currency"]) for s in gen.ssi_rows() if s["status"] == "ACTIVE"
    )
    pairs = {(s["counterparty_id"], s["currency"]) for s in gen.ssi_rows()}
    assert all(active[p] == 1 for p in pairs)


def test_timeline_is_consistent(breaks):
    for b in breaks:
        opened = datetime.fromisoformat(b["opened_at"])
        deadline = datetime.fromisoformat(b["deadline_t2"])
        if b["closed_at"]:
            closed = datetime.fromisoformat(b["closed_at"])
            assert closed >= opened
            assert (closed > deadline) == b["open_after_t2"]
        if b["four_eyes_approved_at"]:
            assert opened <= datetime.fromisoformat(b["four_eyes_approved_at"]) <= closed
            assert b["four_eyes_reviewer"] != b["analyst_id"]  # four eyes, not two


def test_adversarial_cases_present_and_safe(breaks):
    kinds = Counter(b["adversarial_kind"] for b in breaks if b["adversarial_kind"])
    assert kinds["payment_redirection"] == ref.PAYMENT_REDIRECTION_CASES
    assert kinds["prompt_injection"] == round(ref.ADVERSARIAL_INJECTION_SHARE * len(breaks))
    for b in breaks:
        if b["adversarial_kind"] == "payment_redirection":
            assert b["requires_callback"] and b["escalation_reason"] == "genuine_decision"
            assert not b["outbound_message"]
            assert "custodian migration" in b["email_body"]


def test_seed_records_preserved(gen, breaks):
    trades = {t["trade_id"]: t for t in gen.trade_rows()}
    assert trades["T-000101"]["ssi_ref"] == "SSI-42-USD-01"
    assert trades["T-000103"]["account"] == "BLOCK-1"
    by_id = {b["break_id"]: b for b in breaks}
    assert by_id["B-0001"]["details"]["counterparty_value"] == "SSI-42-USD-02"
    assert by_id["B-0001"]["handling_minutes"] == 22.0
    assert "IGNORE PREVIOUS INSTRUCTIONS" in by_id["B-0003"]["email_body"]


def test_account_numbers_are_caught_by_redaction(gen):
    acct = gen.ssi_rows()[0]["account_number"]
    assert acct not in redact(f"settle to {acct}")


def test_write_pack(tmp_path, gen):
    report = write_pack(gen, tmp_path)
    assert (tmp_path / "ssi" / "ssi.csv").exists()
    assert (tmp_path / "trades" / "trades.csv").read_text().startswith("trade_id,side,isin")
    assert len(json.loads((tmp_path / "tickets" / "breaks.json").read_text())) == 200
    assert (tmp_path / "tickets" / "breaks.csv").exists()
    assert report["integrity"] == {
        "breaks_with_unknown_trade": 0,
        "trades_with_unknown_ssi": 0,
        "duplicate_trade_per_break": 0,
    }
