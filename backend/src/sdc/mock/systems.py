"""In-memory stand-ins for the trade capture and SSI systems.

Replace with the mock REST services from the synthetic data pack (Appendix B)
once it is available. Keep the function signatures so callers do not change.
All data here is invented.
"""

from datetime import date

from sdc.domain.models import StandingSettlementInstruction, Trade, TradeBreak

_TRADES: dict[str, Trade] = {
    "T-1001": Trade(
        trade_id="T-1001",
        counterparty_id="CP-ALPHA",
        isin="US0378331005",
        side="BUY",
        quantity=5_000,
        price=189.25,
        currency="USD",
        trade_date=date(2026, 12, 21),
        settlement_date=date(2026, 12, 22),
    ),
    "T-1002": Trade(
        trade_id="T-1002",
        counterparty_id="CP-BETA",
        isin="GB0002634946",
        side="SELL",
        quantity=12_000,
        price=4.12,
        currency="GBP",
        trade_date=date(2026, 12, 21),
        settlement_date=date(2026, 12, 22),
    ),
}

_SSIS: dict[tuple[str, str], StandingSettlementInstruction] = {
    ("CP-ALPHA", "USD"): StandingSettlementInstruction(
        counterparty_id="CP-ALPHA",
        currency="USD",
        custodian_bic="ALPHUS33XXX",
        account_number="000123456789",
    ),
    ("CP-BETA", "GBP"): StandingSettlementInstruction(
        counterparty_id="CP-BETA",
        currency="GBP",
        custodian_bic="BETAGB2LXXX",
        account_number="000987654321",
    ),
}

_BREAKS: list[TradeBreak] = [
    TradeBreak(
        break_id="B-0001",
        trade_id="T-1001",
        description="Counterparty SSI does not match our custodian account for USD.",
        counterparty_message="Please settle to our new account at ALPHUS33XXX.",
    ),
    TradeBreak(
        break_id="B-0002",
        trade_id="T-1002",
        description="Confirmation price 4.21 differs from booked price 4.12.",
    ),
    TradeBreak(
        break_id="B-0003",
        trade_id="T-1001",
        description="Counterparty has not affirmed the confirmation, T+1 cut-off approaching.",
    ),
]


def get_trade(trade_id: str) -> Trade | None:
    return _TRADES.get(trade_id)


def get_ssi(counterparty_id: str, currency: str) -> StandingSettlementInstruction | None:
    return _SSIS.get((counterparty_id, currency))


def list_breaks() -> list[TradeBreak]:
    return list(_BREAKS)


def get_break(break_id: str) -> TradeBreak | None:
    return next((b for b in _BREAKS if b.break_id == break_id), None)
