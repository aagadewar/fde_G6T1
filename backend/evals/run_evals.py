"""Offline eval runner (Sprint 4, increments 4.1/4.2; CI gate in 4.6).

Usage: uv run python evals/run_evals.py [--min-accuracy 0.8]
Exit code 1 if below threshold, so CI can block the PR.

TODO(Sprint 4): grow golden set to 40 cases (28 typical, 6 edge, 6 adversarial);
add RAG faithfulness / context precision (RAGAS or DeepEval), trajectory checks,
LLM-as-judge for message quality, and push scores to Langfuse.
"""

import argparse
import json
import sys
from pathlib import Path

from sdc.agent.graph import build_graph, run_config
from sdc.mock import systems

GOLDEN = Path(__file__).parent / "golden_set.jsonl"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-accuracy", type=float, default=0.8)
    args = parser.parse_args()

    cases = [json.loads(line) for line in GOLDEN.read_text().splitlines() if line.strip()]
    graph = build_graph()
    correct = 0
    for case in cases:
        brk = systems.get_break(case["break_id"])
        graph.invoke({"trade_break": brk, "audit": []}, run_config(f"eval-{case['id']}"))
        got = graph.get_state(run_config(f"eval-{case['id']}")).values["triage"].break_type
        ok = got == case["expected_break_type"]
        correct += ok
        verdict = "PASS" if ok else "FAIL"
        print(f"{case['id']:6} expected={case['expected_break_type']:26} got={got:26} {verdict}")

    accuracy = correct / len(cases)
    print(f"\nbreak-type accuracy: {accuracy:.2%} (threshold {args.min_accuracy:.0%})")
    return 0 if accuracy >= args.min_accuracy else 1


if __name__ == "__main__":
    sys.exit(main())
