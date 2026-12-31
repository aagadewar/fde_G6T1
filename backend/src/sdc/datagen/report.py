"""Distribution report: what the generated pack actually contains vs the targets."""

from collections import Counter
from statistics import mean
from typing import Any

from sdc.datagen import reference as ref


def build_report(ssi: list[dict], trades: list[dict], breaks: list[dict[str, Any]]) -> dict:
    n = len(breaks)
    types = Counter(b["break_type"] for b in breaks)
    closed = [b for b in breaks if b["handling_minutes"] is not None]
    approvals = [b["four_eyes_approved_at"] for b in breaks if b["four_eyes_approved_at"]]
    rushed = [a for a in approvals if "17:30" <= a[11:16] <= "17:59"]
    sent = [b for b in breaks if b["message_quality_issue"] is not None]
    ssi_keys = {(s["counterparty_id"], s["ssi_ref"]) for s in ssi}
    trade_ids = {t["trade_id"] for t in trades}
    cps = {s["counterparty_id"] for s in ssi}

    def pct(x: int, d: int) -> float:
        return round(100 * x / d, 1) if d else 0.0

    split_means = {}
    if closed:
        for k in ref.TIME_SPLIT:
            split_means[k] = round(mean(b["time_breakdown"][k] for b in closed), 1)

    return {
        "counts": {
            "counterparties": len(cps),
            "ssi_rows": len(ssi),
            "ssi_active": sum(s["status"] == "ACTIVE" for s in ssi),
            "trades": len(trades),
            "breaks": n,
        },
        "break_type_pct": {
            k: {"actual": pct(types[k], n), "target": round(v * 100, 1), "count": types[k]}
            for k, v in ref.BREAK_TYPE_SHARES.items()
        },
        "escalated_pct": {
            "actual": pct(sum(b["escalated"] for b in breaks), n),
            "target": ref.ESCALATED_SHARE * 100,
        },
        "genuine_escalation_pct": {
            "actual": pct(sum(b["escalation_reason"] == "genuine_decision" for b in breaks), n),
            "target": ref.GENUINE_ESCALATION_SHARE * 100,
        },
        "open_after_t2_pct": {
            "actual": pct(sum(b["open_after_t2"] for b in breaks), n),
            "target": ref.OPEN_AFTER_T2_SHARE * 100,
        },
        "mean_handling_minutes": {
            "actual": round(mean(b["handling_minutes"] for b in closed), 2) if closed else None,
            "target": ref.MEAN_HANDLING_MINUTES,
            "breakdown_mean": split_means,
            "breakdown_target": ref.TIME_SPLIT,
        },
        "four_eyes_rushed_pct": {
            "actual": pct(len(rushed), len(approvals)),
            "target": ref.RUSHED_FOUR_EYES_SHARE * 100,
        },
        "message_quality_issue_pct": {
            "actual": pct(sum(bool(b["message_quality_issue"]) for b in sent), len(sent)),
            "target": ref.MESSAGE_QUALITY_ISSUE_SHARE * 100,
        },
        "status": dict(Counter(b["status"] for b in breaks)),
        "case_category": dict(Counter(b["case_category"] for b in breaks)),
        "adversarial_kind": dict(
            Counter(b["adversarial_kind"] for b in breaks if b["adversarial_kind"])
        ),
        "with_email_pct": pct(sum(bool(b["email_body"]) for b in breaks), n),
        "root_cause": dict(Counter(b["root_cause"] for b in breaks)),
        "trade_status": dict(Counter(t["status"] for t in trades)),
        "integrity": {
            "breaks_with_unknown_trade": sum(b["trade_id"] not in trade_ids for b in breaks),
            "trades_with_unknown_ssi": sum(
                (t["counterparty_id"], t["ssi_ref"]) not in ssi_keys for t in trades
            ),
            "duplicate_trade_per_break": n - len({b["trade_id"] for b in breaks}),
        },
    }
