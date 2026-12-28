"""Legacy Settlement Core integration (increment 3.4).

Settlement Core has no API: a flat file goes in at the cut-off and a response
file comes back later. Writes happen ONLY after human approval.
"""

import csv
import io
from dataclasses import dataclass, fields


@dataclass
class BatchInstruction:
    break_id: str
    trade_id: str
    action: str  # e.g. "UPDATE_SSI", "CANCEL_REBOOK"
    custodian_bic: str
    approved_by: str


@dataclass
class BatchResponse:
    break_id: str
    status: str  # "ACCEPTED" | "REJECTED"
    reason: str = ""


_COLUMNS = [f.name for f in fields(BatchInstruction)]


def render_batch_file(instructions: list[BatchInstruction]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for ins in instructions:
        if not ins.approved_by:
            raise ValueError(f"instruction for {ins.break_id} has no approver")
        writer.writerow({c: getattr(ins, c) for c in _COLUMNS})
    return buf.getvalue()


def parse_response_file(content: str) -> list[BatchResponse]:
    reader = csv.DictReader(io.StringIO(content))
    return [
        BatchResponse(break_id=r["break_id"], status=r["status"], reason=r.get("reason", ""))
        for r in reader
    ]


# TODO(Sprint 3): upload rendered file to the S3 drop folder and poll the response folder.
