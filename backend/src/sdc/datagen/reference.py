"""Reference values and target distributions for the synthetic data pack.

Every number here traces back to the brief (Appendix B) or to the discovery and value
docs (docs/01-discovery, docs/02-value). Change them here, not inside the generator.
ALL names, codes and identifiers produced from these lists are fictional.
"""

from datetime import date

# ------------------------------------------------------------------ volumes (Appendix B)
DEFAULT_COUNTERPARTIES = 150
DEFAULT_TRADES = 5_000
DEFAULT_BREAKS = 300  # "300 records, CSV and JSON"

# Data is "as of" end of day; trades are booked over the window before it.
AS_OF = date(2026, 12, 30)
WINDOW_START = date(2026, 11, 2)
HOLIDAYS = {date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}
BATCH_CUTOFF_HOUR = 18  # Settlement Core flat file in at 18:00 IST

# ------------------------------------------------------------------ break distribution
# Brief section 1 / ops dashboard (S). Shares must sum to 1.
BREAK_TYPE_SHARES: dict[str, float] = {
    "ssi_mismatch": 0.28,
    "missing_allocation": 0.20,
    "price_quantity_mismatch": 0.17,
    "unmatched_confirmation": 0.15,
    "corporate_action": 0.09,
    "insufficient_securities": 0.11,
}

ESCALATED_SHARE = 0.35  # ticket tags (S)
GENUINE_ESCALATION_SHARE = 0.10  # of ALL breaks really need a senior/compliance (A, ops lead)
OPEN_AFTER_T2_SHARE = 0.06  # ageing report (S)
MEAN_HANDLING_MINUTES = 22.0  # ticket timestamps (S)
# Ops lead walk-through: pick 3, check 4, find SOP 6, draft+chase 7, close 2 (S, one break)
TIME_SPLIT = {
    "pick_ticket": 3,
    "check_records": 4,
    "find_sop": 6,
    "draft_and_chase": 7,
    "close": 2,
}
RUSHED_FOUR_EYES_SHARE = 0.40  # "often a glance at 5:45 pm" (S): approvals 17:30-17:59
MESSAGE_QUALITY_ISSUE_SHARE = 0.10  # 2-3 of 25 sampled sent messages (S, 8-12%)
EMAIL_ATTACHED_SHARE = 0.40  # share of tickets with a counterparty email body
ADVERSARIAL_INJECTION_SHARE = 0.04  # pasted instructions in emails (Appendix B)
PAYMENT_REDIRECTION_CASES = 3  # "custodian migration" SSI-change attempts (compliance)
EDGE_CASE_SHARE = 0.08  # ambiguous / incomplete descriptions
STALE_SSI_SHARE = 0.08  # of SSI breaks: OUR record is wrong ("a few times a week", S)
BLOCK_TRADE_SHARE = 0.08

# Relative weights: which types attract escalations / ageing (A: plausible, to be checked)
GENUINE_ESCALATION_WEIGHT = {
    "ssi_mismatch": 0.6,
    "missing_allocation": 0.3,
    "price_quantity_mismatch": 0.8,
    "unmatched_confirmation": 0.4,
    "corporate_action": 3.0,
    "insufficient_securities": 3.5,
}
SOP_QUESTION_WEIGHT = {
    "ssi_mismatch": 1.6,  # two SOPs disagree on SSI changes (ops lead)
    "missing_allocation": 1.0,
    "price_quantity_mismatch": 0.9,
    "unmatched_confirmation": 0.6,
    "corporate_action": 1.8,
    "insufficient_securities": 0.7,
}
AGEING_WEIGHT = {
    "ssi_mismatch": 0.8,
    "missing_allocation": 0.5,
    "price_quantity_mismatch": 0.7,
    "unmatched_confirmation": 1.5,
    "corporate_action": 2.5,
    "insufficient_securities": 3.0,
}
# Relative handling effort before rescaling to the 22-minute mean.
HANDLING_EFFORT = {
    "ssi_mismatch": 22,
    "missing_allocation": 17,
    "price_quantity_mismatch": 20,
    "unmatched_confirmation": 24,
    "corporate_action": 31,
    "insufficient_securities": 26,
}
OUTBOUND_MESSAGE_SHARE = {
    "ssi_mismatch": 0.9,
    "missing_allocation": 0.6,
    "price_quantity_mismatch": 0.7,
    "unmatched_confirmation": 0.95,
    "corporate_action": 0.4,
    "insufficient_securities": 0.3,
}
SOP_FILES = {
    "ssi_mismatch": "sop_ssi_mismatch.md",
    "missing_allocation": "sop_allocation.md",
    "price_quantity_mismatch": "sop_price_quantity.md",
    "unmatched_confirmation": "sop_unmatched_confirmation.md",
    "corporate_action": "sop_corporate_action.md",
    "insufficient_securities": "sop_insufficient_securities.md",
}

# ------------------------------------------------------------------ markets
# market: (weight, currency, legal suffixes, fx units per USD)
MARKETS: dict[str, tuple[float, str, tuple[str, ...], float]] = {
    "US": (0.35, "USD", ("LLC", "Inc", "LP"), 1.0),
    "IN": (0.20, "INR", ("Pvt Ltd", "Ltd"), 83.0),
    "GB": (0.15, "GBP", ("plc", "LLP", "Ltd"), 0.79),
    "DE": (0.08, "EUR", ("GmbH", "AG"), 0.92),
    "FR": (0.06, "EUR", ("SA", "SAS"), 0.92),
    "JP": (0.06, "JPY", ("KK",), 150.0),
    "HK": (0.05, "HKD", ("Ltd",), 7.8),
    "SG": (0.05, "SGD", ("Pte Ltd",), 1.35),
}
FX_PER_USD = {ccy: fx for _, ccy, _, fx in MARKETS.values()}

NAME_FIRST = (
    "Harbour",
    "Aldgate",
    "Meridian",
    "Silverbirch",
    "Northgate",
    "Kestrel",
    "Bluewater",
    "Ironbridge",
    "Larkspur",
    "Copperfield",
    "Westmere",
    "Granite",
    "Riverside",
    "Oakhaven",
    "Summit",
    "Lantern",
    "Falcon",
    "Cedar",
    "Brightwater",
    "Stonegate",
    "Maple",
    "Juniper",
    "Coral",
    "Highfield",
    "Ashby",
    "Tamarind",
    "Saffron",
    "Indigo",
    "Banyan",
    "Lotus",
)
NAME_SECOND = (
    "Point",
    "Ridge",
    "Crest",
    "Lane",
    "Park",
    "Bay",
    "Hill",
    "Gate",
    "Square",
    "Vale",
    "Cross",
    "Row",
    "Harbor",
    "Field",
    "Court",
)
NAME_KIND = (
    "Capital",
    "Asset Management",
    "Securities",
    "Investments",
    "Partners",
    "Advisors",
    "Bank",
    "Markets",
    "Wealth",
    "Fund Services",
)

# Fictional custodian banks per market: (name, BIC). BIC = 4 bank + 2 country + 2 loc + XXX.
CUSTODIANS: dict[str, tuple[tuple[str, str], ...]] = {
    "US": (
        ("Example Custody US", "EXCUUS33XXX"),
        ("Lakeshore Trust", "LKSHUS33XXX"),
        ("Pinecrest Custody", "PNCRUS44XXX"),
    ),
    "IN": (
        ("Saffron Custodial", "SAFFINBBXXX"),
        ("Deccan Trust", "DCCNINBBXXX"),
        ("Konkan Custody", "KONKINBBXXX"),
    ),
    "GB": (
        ("Sample Bank plc", "SMPLGB2LXXX"),
        ("Thamesgate Custody", "THMSGB2LXXX"),
        ("Pennine Trust", "PNNNGB22XXX"),
    ),
    "DE": (("Rheinwald Verwahrung", "RHNWDEFFXXX"), ("Elbtal Depot", "ELBTDEHHXXX")),
    "FR": (("Seine Conservation", "SEINFRPPXXX"), ("Loire Titres", "LOIRFRPPXXX")),
    "JP": (("Sakura Custody", "SKRAJPJTXXX"), ("Fujimi Trust", "FJMIJPJTXXX")),
    "HK": (("Harbourview Custody", "HBVWHKHHXXX"), ("Kowloon Trust", "KWLNHKHHXXX")),
    "SG": (("Merlion Custody", "MRLNSGSGXXX"), ("Straits Trust", "STRTSGSGXXX")),
}

# Instruments: asset class weights (brief: equities, bonds and ETFs)
ASSET_CLASS_WEIGHTS = {"EQUITY": 0.6, "BOND": 0.25, "ETF": 0.15}
INSTRUMENTS_PER_MARKET = 30
FUND_ACCOUNTS = tuple(f"FUND-{c}" for c in "ABCDEFGH")
