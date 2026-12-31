"""Options trade-off matrix (increment 1.8, Day 5): weighted totals and weight sensitivity.

    python3 docs/03-options/matrix.py

Stdlib only. Scores and weights are copied from README.md; evidence for every cell is there.
"""

CRITERIA = ("Fit", "Cost", "Feasibility", "Adoption", "Security")

# Scores 1-5 against the Day 5 anchors (see README "Scores, with evidence").
SCORES = {
    "A. KB copilot (Bedrock Knowledge Bases)": (2, 5, 5, 3, 5),
    "B. Workflow (Bedrock Flows)": (4, 4, 4, 4, 4),
    "C. Agent with approval (Bedrock Agents)": (4, 2, 3, 3, 2),
}

# Weight sets, each summing to 100, taken from the Day 2 interviews (see README "Weights").
WEIGHTS = {
    "W0 Team consensus (locked)": (30, 15, 20, 15, 20),
    "W1 Sponsor (Head of Settlement Ops)": (40, 25, 20, 10, 5),
    "W2 Ops team lead": (25, 10, 15, 40, 10),
    "W3 Compliance officer + InfoSec": (20, 5, 15, 15, 45),
    "Day 5 deck example": (30, 20, 20, 15, 15),
    "Cost-heavy test": (10, 40, 20, 15, 15),
    "Fit-heavy test": (50, 10, 15, 15, 10),
}

TIE = 0.10  # Day 5: within 0.1 is effectively tied


def total(scores: tuple[int, ...], weights: tuple[int, ...]) -> float:
    assert sum(weights) == 100, weights
    return sum(s * w for s, w in zip(scores, weights, strict=True)) / 100


def main() -> None:
    names = list(SCORES)
    short = [n.split(".")[0] for n in names]
    print("| Weight set | Fit | Cost | Feas | Adopt | Sec | " + " | ".join(short) + " | Leader |")
    print("|---|---:|---:|---:|---:|---:|" + "---:|" * len(names) + "---|")
    for wname, w in WEIGHTS.items():
        totals = [total(SCORES[n], w) for n in names]
        ranked = sorted(zip(totals, short, strict=True), reverse=True)
        (t1, o1), (t2, o2) = ranked[0], ranked[1]
        leader = f"{o1}, tied with {o2}" if t1 - t2 < TIE else (f"{o1}, narrowly" if t1 - t2 < 0.3 else o1)
        cells = " | ".join(f"**{t:.2f}**" if o == o1 else f"{t:.2f}" for t, o in zip(totals, short, strict=True))
        print(f"| {wname} | " + " | ".join(map(str, w)) + f" | {cells} | {leader} |")

    # Score sensitivity: one cell at a time, under the locked weights W0.
    w0 = WEIGHTS["W0 Team consensus (locked)"]
    cases = [
        ("B fit 4 -> 3 (desk-wide SC-03 missed: review time stays near 9 min)", "B", 0, 3),
        ("B feasibility 4 -> 3 (approval wait outside Flows proves hard)", "B", 2, 3),
        ("A fit 2 -> 3 (analysts use answers more than expected)", "A", 0, 3),
        ("C security 2 -> 4 (red-team shows the agent cannot be steered)", "C", 4, 4),
        ("C fit 4 -> 5 and feasibility 3 -> 4 (agent spike beats B on messy breaks)", "C", None, None),
    ]
    print("\n| Change (weights W0) | A | B | C | Leader |\n|---|---:|---:|---:|---|")
    for label, opt, idx, val in cases:
        sc = {n.split(".")[0]: list(v) for n, v in SCORES.items()}
        if idx is None:
            sc["C"][0], sc["C"][2] = 5, 4
        else:
            sc[opt][idx] = val
        t = {k: total(tuple(v), w0) for k, v in sc.items()}
        lead = max(t, key=t.get)
        second = sorted(t.values())[-2]
        tag = f"{lead}, tied" if t[lead] - second < TIE else lead
        print(f"| {label} | {t['A']:.2f} | {t['B']:.2f} | {t['C']:.2f} | {tag} |")


if __name__ == "__main__":
    main()
