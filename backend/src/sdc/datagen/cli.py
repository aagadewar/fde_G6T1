"""Write the synthetic data pack.

uv run sdc-datagen                       # defaults from the brief, into ../data
uv run sdc-datagen --seed 7 --out /tmp/pack --trades 20000 --breaks 1200
"""

import argparse
import csv
import json
from datetime import date
from pathlib import Path

from sdc.datagen import reference as ref
from sdc.datagen.generate import BREAK_FIELDS, Generator, ordered_break
from sdc.datagen.report import build_report

DEFAULT_OUT = Path(__file__).resolve().parents[4] / "data"


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _flat_break(b: dict) -> dict:
    row = {k: b[k] for k in BREAK_FIELDS if k not in ("time_breakdown", "details")}
    tb = b["time_breakdown"] or {}
    for k in ref.TIME_SPLIT:
        row[f"minutes_{k}"] = tb.get(k, "")
    row["details_json"] = json.dumps(b["details"], separators=(",", ":"))
    return {k: ("" if v is None else v) for k, v in row.items()}


def write_pack(gen: Generator, out: Path) -> dict:
    ssi, trades = gen.ssi_rows(), gen.trade_rows()
    breaks = [ordered_break(b) for b in gen.breaks]
    _write_csv(out / "ssi" / "ssi.csv", ssi)
    _write_csv(out / "trades" / "trades.csv", trades)
    _write_csv(out / "tickets" / "breaks.csv", [_flat_break(b) for b in breaks])
    (out / "tickets" / "breaks.json").write_text(json.dumps(breaks, indent=2) + "\n")
    report = build_report(ssi, trades, breaks)
    report["parameters"] = {
        "seed": gen.seed,
        "counterparties": gen.n_cp,
        "trades": gen.n_trades,
        "breaks": gen.n_breaks,
        "as_of": gen.as_of.isoformat(),
    }
    (out / "generation_report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--counterparties", type=int, default=ref.DEFAULT_COUNTERPARTIES)
    p.add_argument("--trades", type=int, default=ref.DEFAULT_TRADES)
    p.add_argument("--breaks", type=int, default=ref.DEFAULT_BREAKS)
    p.add_argument("--as-of", type=date.fromisoformat, default=ref.AS_OF)
    a = p.parse_args()

    gen = Generator(a.seed, a.counterparties, a.trades, a.breaks, a.as_of).run()
    report = write_pack(gen, a.out)
    print(f"wrote pack to {a.out}")
    print(
        json.dumps(
            {
                k: report[k]
                for k in (
                    "counts",
                    "break_type_pct",
                    "escalated_pct",
                    "genuine_escalation_pct",
                    "open_after_t2_pct",
                    "mean_handling_minutes",
                    "four_eyes_rushed_pct",
                    "message_quality_issue_pct",
                    "case_category",
                    "integrity",
                )
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
