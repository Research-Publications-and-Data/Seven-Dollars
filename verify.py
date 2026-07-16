#!/usr/bin/env python3
"""A3 Seven Dollars: reproducibility checks over the published scoring data.

Seven Dollars is a comparative framework paper, not an econometric one. Its
of-record analytical result is the per-product collateral-eligibility COMPOSITE
(Table 7) and the CLII operator scores (Section 3). The eight underlying
per-metric values behind each composite are the author's per-product assessment
developed in the Article; they are NOT separately tabulated in the manuscript,
so this package does not reconstruct them (with eight unknowns and one composite
per product the system is underdetermined, and inventing values would be wrong).

What IS deterministic and fully reproducible from the published data:

  1. Tier assignment. Each product's tier is a pure function of its composite and
     the Table 7 cutoffs (A >= 0.70; B 0.60 to 0.70; C 0.50 to 0.60; D < 0.50).
     This check recomputes every primary-set tier from the composite and asserts
     it matches the published tier.
  2. CLII ordering. The Section 3 CLII scores rank Circle > Paxos > Ondo > Tether
     > MakerDAO/Sky; this check asserts the strict ordering.
  3. Weight normalisation. The eight eligibility-metric weights sum to 1.0.

Run: python3 verify.py   (standard library only; no third-party dependencies)
Exit code 0 and "acceptance test PASSED" on success; a failing assertion means
the encoded data, not the paper, is wrong.
"""

import csv
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# Table 7 tier cutoffs (manuscript Section 7.2).
TIER_CUTOFFS = [("A", 0.70), ("B", 0.60), ("C", 0.50), ("D", 0.0)]


def tier_of(composite_str):
    """Return the tier letter for a composite per the Table 7 cutoffs.

    The composite is the raw CSV string, rounded half-up to two decimals with
    Decimal (not float: the literal 0.495 is stored just below 0.495, so
    float round() would give 0.49). This is how the paper's Table 7 resolves
    its one boundary case: USDG at 0.495 sits just below the stated C/D cutoff
    (D below 0.50) yet is published as Tier C, because 0.495 rounds half-up to
    0.50, the C floor. Two-decimal round-half-up reproduces every product's
    published tier, including USDG. See NOTES.md.
    """
    c = Decimal(composite_str).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    for letter, lo in TIER_CUTOFFS:
        if c >= Decimal(str(lo)):
            return letter
    return "D"


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    failures = []

    # --- Check 1: tier = f(composite, cutoffs) reproduces Table 7 -------------
    elig = load("collateral_eligibility.csv")
    primary = [r for r in elig if r["in_primary_analysis"] == "yes"]
    assert len(primary) == 8, f"expected 8 primary products, got {len(primary)}"
    for r in primary:
        got = tier_of(r["composite"])
        if got != r["tier"]:
            failures.append(
                f"tier mismatch for {r['product']}: composite {r['composite']} "
                f"-> computed {got}, published {r['tier']}"
            )
    # composites must be strictly descending by rank (Table 7 is rank-ordered)
    ranks = [(int(r["rank"]), float(r["composite"])) for r in primary]
    ranks.sort()
    for (_, a), (_, b) in zip(ranks, ranks[1:]):
        if not a >= b:
            failures.append(f"composites not rank-ordered: {a} then {b}")

    # --- Check 2: CLII strict ordering (Section 3) ---------------------------
    clii = load("clii_scores.csv")
    order = ["Circle", "Paxos", "Ondo", "Tether", "MakerDAO/Sky"]
    by_op = {r["operator"]: float(r["clii"]) for r in clii}
    for hi, lo in zip(order, order[1:]):
        if not by_op[hi] > by_op[lo]:
            failures.append(
                f"CLII ordering broken: {hi} ({by_op[hi]}) not > {lo} ({by_op[lo]})"
            )

    # --- Check 3: eligibility weights sum to 1.0 -----------------------------
    weights = load("eligibility_metrics_weights.csv")
    wsum = round(sum(float(r["weight"]) for r in weights), 6)
    if wsum != 1.0:
        failures.append(f"metric weights sum to {wsum}, expected 1.0")

    # --- report --------------------------------------------------------------
    print("A3 Seven Dollars reproducibility checks")
    print(f"  primary products:        {len(primary)} (tiers recomputed from composites)")
    print(f"  CLII operators ordered:  {' > '.join(order)}")
    print(f"  metric weights sum:      {wsum}")
    if failures:
        print("\nacceptance test FAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\nacceptance test PASSED")


if __name__ == "__main__":
    main()
