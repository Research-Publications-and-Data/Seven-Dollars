#!/usr/bin/env python3
"""A3 Seven Dollars: an independent check of Table 7 and of the published data.

eligibility_matrix.py computes the composites of Table 7 from the scoring rules.
This script does not import it. It starts from the data files alone, so that a
fault in one of the two shows in the other:

  1. Composites. Each composite of Table 7 is the sum of its eight cells in
     data/eligibility_per_metric_operationalized.csv times their weights in
     data/eligibility_metrics_weights.csv.
  2. Tiers. Each tier follows from the composite and the Table 7 cutoffs (A at or
     above 0.70; B 0.60 to 0.70; C 0.50 to 0.60; D below 0.50). Where the four depeg
     readings of Table 7c give different tiers, Table 7 prints the range, and this
     check recomputes it from data/composites_by_depeg_reading.csv.
  3. Ranks. Composites less than 0.05 apart are not ranked against each other and
     share a range of ranks. This check recomputes the ranges.
  4. CLII ordering. The Section 3 CLII scores rank Circle > Paxos > Ondo > Tether
     > MakerDAO/Sky; this check asserts the strict ordering.
  5. Weight normalisation. The eight eligibility-metric weights sum to 1.0.
  6. Figure 1. The coordinates in figure1/A3_figure1_divergence_map.py are the
     composites of Table 7 and the CLII scores of Section 3 (USDe has no CLII score).

Run: python3 verify.py   (standard library only; no third-party dependencies)
Exit code 0 and "acceptance test PASSED" on success; a failing assertion means
that the data files and the paper no longer agree.
"""

import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# Table 7 tier cutoffs (manuscript Section 7.2).
TIER_CUTOFFS = [("A", 0.70), ("B", 0.60), ("C", 0.50), ("D", 0.0)]
# Composites closer than this are not ranked against each other (Section 7.2).
RANK_LIMIT = 0.05


def tier_of(composite):
    return next(letter for letter, lo in TIER_CUTOFFS if composite >= lo)


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    failures = []
    primary = [r for r in load("collateral_eligibility.csv") if r["in_primary_analysis"] == "yes"]
    assert len(primary) == 8, f"expected 8 primary products, got {len(primary)}"
    names = [r["product"] for r in primary]

    # --- Check 1: composites from the cells and the weights -------------------
    weight = {r["metric"]: float(r["weight"]) for r in load("eligibility_metrics_weights.csv")}
    cells = {}
    for r in load("eligibility_per_metric_operationalized.csv"):
        cells.setdefault(r["product"], {})[r["metric"]] = float(r["score"])
    total = {}
    for r in primary:
        p = r["product"]
        if set(cells.get(p, {})) != set(weight):
            failures.append(f"{p}: the cells do not cover the eight metrics")
            continue
        total[p] = sum(weight[m] * s for m, s in cells[p].items())
        if abs(total[p] - float(r["composite"])) > 0.0006:   # cells have four decimals, composites three
            failures.append(f"{p}: the cells give {total[p]:.4f}, Table 7 has {r['composite']}")

    # --- Check 2: tiers and tier ranges ---------------------------------------
    by_reading = {}
    for r in load("composites_by_depeg_reading.csv"):
        if "window" not in r["depeg_reading"] and r["composite"]:   # M, P, H and T
            by_reading.setdefault(r["product"], []).append(tier_of(float(r["composite"])))
    for r in primary:
        got = tier_of(float(r["composite"]))
        if got != r["tier"]:
            failures.append(f"tier of {r['product']}: computed {got}, published {r['tier']}")
        t = sorted(set(by_reading[r["product"]]))
        want = t[0] if len(t) == 1 else f"{t[0]} to {t[-1]}"
        if want != r["tier_range"]:
            failures.append(f"tier range of {r['product']}: computed {want}, published {r['tier_range']}")

    # --- Check 3: order and ranks ---------------------------------------------
    if sorted(names, key=total.get, reverse=True) != names:
        failures.append(f"Table 7 is not in the order of its composites: {names}")
    for r in primary:
        near = [i + 1 for i, q in enumerate(names) if abs(total[q] - total[r["product"]]) < RANK_LIMIT]
        want = str(near[0]) if len(near) == 1 else f"{near[0]} to {near[-1]}"
        if want != r["rank"]:
            failures.append(f"rank of {r['product']}: computed {want}, published {r['rank']}")

    # --- Check 4: CLII strict ordering (Section 3) ----------------------------
    clii = load("clii_scores.csv")
    order = ["Circle", "Paxos", "Ondo", "Tether", "MakerDAO/Sky"]
    by_op = {r["operator"]: float(r["clii"]) for r in clii}
    for hi, lo in zip(order, order[1:]):
        if not by_op[hi] > by_op[lo]:
            failures.append(f"CLII ordering broken: {hi} ({by_op[hi]}) not > {lo} ({by_op[lo]})")

    # --- Check 5: eligibility weights sum to 1.0 ------------------------------
    wsum = round(sum(weight.values()), 6)
    if wsum != 1.0:
        failures.append(f"metric weights sum to {wsum}, expected 1.0")

    # --- Check 6: the coordinates of Figure 1 ---------------------------------
    with open(os.path.join(HERE, "figure1", "A3_figure1_divergence_map.py"), encoding="utf-8") as f:
        drawn = {n: (float(x), float(y)) for n, x, y in
                 re.findall(r"^    \('(\w+)\*?',\s+([\d.]+),\s*([\d.]+),", f.read(), re.M)}
    x_of = {r["product"]: float(r["clii"]) for r in clii}
    x_of["PYUSD"] = x_of["USDG"]   # the same operator, Paxos
    y_of = {r["product"]: float(r["composite"]) for r in primary}
    if set(drawn) != set(y_of) - {"USDS"}:
        failures.append(f"Figure 1 draws {sorted(drawn)}")
    for p, (x, y) in drawn.items():
        if y != y_of.get(p) or (p != "USDe" and x != x_of.get(p)):
            failures.append(f"Figure 1 draws {p} at {x}, {y}; the data files have {x_of.get(p)}, {y_of.get(p)}")

    # --- report ---------------------------------------------------------------
    print("A3 Seven Dollars reproducibility checks")
    print(f"  primary products:        {len(primary)} (composites recomputed from {sum(map(len, cells.values()))} cells, tiers and ranks from the composites)")
    print("  Table 7:                 " + "; ".join(f"{r['rank']}: {r['product']} {r['composite']} {r['tier_range']}" for r in primary))
    print(f"  CLII operators ordered:  {' > '.join(order)}")
    print(f"  metric weights sum:      {wsum}")
    print(f"  Figure 1 coordinates:    {len(drawn)} products as in the data files")
    if failures:
        print("\nacceptance test FAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\nacceptance test PASSED")


if __name__ == "__main__":
    main()
