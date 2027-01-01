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
  5. Weight normalisation. The file has eight rows for eight different metrics, and
     their weights sum to 1.0.
  6. Figure 1. The coordinates that figure1/A3_figure1_divergence_map.py lists are the
     composites of Table 7 and the CLII scores of Section 3 (USDe has no CLII score).
     This check reads the list and draws nothing. The figure script reads each point
     back from its own drawing and compares it with the same two data files.
  7. The order of the operators on the CLII against the order of the products: of the
     14 pairs whose operators differ 10 agree, one is too close to rank and three are
     turned round. Without PYUSD, which borrows the score of USDG's issuer, 7 of 10
     agree and the same three are turned round.
  8. A holder who can sell but cannot redeem with the issuer (Table 7e): the redemption
     cell at 0 and the paths at one of three, for the products that redeem through an
     issuer, from the same cells and weights. Of the 14 pairs of check 7 seven agree for
     this holder, three are too close and four are turned round.
  9. What Circle's reserve report before the bank run gave away. It names seven banks and
     one sum for all of them (three rows of data/stress_events.csv). An equal split puts
     2.9 percent of the reserve at Silicon Valley Bank, the 8 percent of March 2023 fits
     the report as well, and so does every share up to 20.6 percent.
 10. Past falls: of nine pairs of pegged products with different operator scores the CLII
     puts the smaller fall of reading M first in five, and the composite without its depeg
     metric in four.

Run: python3 verify.py   (standard library only; no third-party dependencies)
Exit code 0 and "acceptance test PASSED" on success; a failing assertion means
that the data files and the paper no longer agree.
"""

import ast
import csv
import math
import os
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


def number(text):
    """A finite number. Python reads "nan" as a number that passes every comparison, so it is refused here."""
    x = float(text)
    if not math.isfinite(x):
        raise SystemExit(f"acceptance test FAILED: {text!r} stands where a number belongs")
    return x


def listed_points():
    """{product: (x, y)} from the list `products` of the figure script. The script is parsed, not run."""
    with open(os.path.join(HERE, "figure1", "A3_figure1_divergence_map.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and [getattr(t, "id", "") for t in node.targets] == ["products"]:
            rows = [[getattr(e, "value", None) for e in row.elts[:3]] for row in node.value.elts]
            return {name.rstrip("*"): (x, y) for name, x, y in rows}
    return {}


def main():
    failures = []
    primary = [r for r in load("collateral_eligibility.csv") if r["in_primary_analysis"] == "yes"]
    assert len(primary) == 8, f"expected 8 primary products, got {len(primary)}"
    names = [r["product"] for r in primary]

    # --- Check 1: composites from the cells and the weights -------------------
    weight_rows = load("eligibility_metrics_weights.csv")
    weight = {r["metric"]: number(r["weight"]) for r in weight_rows}
    if len(weight_rows) != 8 or len(weight) != 8:
        failures.append(f"eligibility_metrics_weights.csv has {len(weight_rows)} rows for {len(weight)} metrics, expected eight for eight")
    cells, cell_rows = {}, load("eligibility_per_metric_operationalized.csv")
    for r in cell_rows:
        cells.setdefault(r["product"], {})[r["metric"]] = number(r["score"])
    if len(cell_rows) != sum(map(len, cells.values())):
        failures.append("eligibility_per_metric_operationalized.csv has a cell twice")
    total = {}
    for r in primary:
        p = r["product"]
        if set(cells.get(p, {})) != set(weight):
            failures.append(f"{p}: the cells do not cover the eight metrics")
            continue
        total[p] = sum(weight[m] * s for m, s in cells[p].items())
        if abs(total[p] - number(r["composite"])) > 0.0006:   # cells have four decimals, composites three
            failures.append(f"{p}: the cells give {total[p]:.4f}, Table 7 has {r['composite']}")

    # --- Check 2: tiers and tier ranges ---------------------------------------
    by_reading = {}
    for r in load("composites_by_depeg_reading.csv"):
        if "window" not in r["depeg_reading"] and r["composite"]:   # M, P, H and T
            by_reading.setdefault(r["product"], []).append(tier_of(number(r["composite"])))
    for r in primary:
        got = tier_of(number(r["composite"]))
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
    by_op = {r["operator"]: number(r["clii"]) for r in clii}
    for hi, lo in zip(order, order[1:]):
        if not by_op[hi] > by_op[lo]:
            failures.append(f"CLII ordering broken: {hi} ({by_op[hi]}) not > {lo} ({by_op[lo]})")

    # --- Check 5: eligibility weights sum to 1.0 ------------------------------
    wsum = round(sum(weight.values()), 6)
    if wsum != 1.0:
        failures.append(f"metric weights sum to {wsum}, expected 1.0")

    # --- Check 6: the coordinates of Figure 1 ---------------------------------
    listed = listed_points()
    x_of = {r["product"]: number(r["clii"]) for r in clii}
    x_of["PYUSD"] = x_of["USDG"]   # the same operator, Paxos
    y_of = {r["product"]: number(r["composite"]) for r in primary}
    if set(listed) != set(y_of) - {"USDS"}:
        failures.append(f"Figure 1 lists {sorted(listed)}")
    for p, (x, y) in listed.items():
        if y != y_of.get(p) or (p != "USDe" and x != x_of.get(p)):
            failures.append(f"Figure 1 lists {p} at {x}, {y}; the data files have {x_of.get(p)}, {y_of.get(p)}")

    # --- Check 7: the order of the operators against that of the products ------
    pairs = {}
    for name, held in (("with PYUSD at the score of USDG's issuer", set(x_of)), ("without PYUSD", set(x_of) - {"PYUSD"})):
        split = {"agree": 0, "too close": 0, "turned round": 0}
        for i, p in enumerate(names):
            for q in names[i + 1:]:      # p stands above q in Table 7
                if p in held and q in held and x_of[p] != x_of[q]:
                    split["too close" if abs(total[p] - total[q]) < RANK_LIMIT else "agree" if x_of[p] > x_of[q] else "turned round"] += 1
        pairs[name] = tuple(split.values())
    if list(pairs.values()) != [(10, 1, 3), (7, 0, 3)]:
        failures.append(f"operators against products (agree, too close, turned round): {pairs}, the paper has (10, 1, 3) and (7, 0, 3)")

    # --- Check 8: a holder who cannot redeem with the issuer ------------------
    access = {r["product"]: r for r in load("composites_by_holder_access.csv")}
    sale = {}
    for p in names:
        gone = 0.0
        if access[p]["redeems_through"] == "the issuer":
            gone = weight["instant_redemption_availability"] * cells[p]["instant_redemption_availability"]
            gone += weight["liquidation_path_count"] * (cells[p]["liquidation_path_count"] - 1 / 3)
        sale[p] = total[p] - gone
        if abs(sale[p] - number(access[p]["composite_sale_only"])) > 0.0006:
            failures.append(f"{p} without the issuer: the cells give {sale[p]:.4f}, Table 7e has {access[p]['composite_sale_only']}")
    top = [p for p in names if tier_of(sale[p]) == "A"]
    if top != ["USDC", "PYUSD"]:
        failures.append(f"Tier A without the issuer: {top}, the paper has USDC and PYUSD")

    split = [0, 0, 0]
    for p in x_of:
        for q in x_of:
            if p in sale and q in sale and x_of[p] > x_of[q]:
                split[1 if abs(sale[p] - sale[q]) < RANK_LIMIT else 0 if sale[p] > sale[q] else 2] += 1
    if split != [7, 3, 4]:
        failures.append(f"operators against products without the issuer (agree, too close, turned round): {split}, the paper has [7, 3, 4]")

    # --- Check 9: the reserve report before the bank run ----------------------
    svb = {r["metric"]: number(r["value"]) for r in load("stress_events.csv") if r["event"] == "SVB_2023-03"}
    reserve, cash, banks = (svb[k] for k in ("usdc_reserve_2023-01-31", "usdc_bank_cash_2023-01-31", "usdc_banks_named_2023-01-31"))
    equal, most = 100 * cash / banks / reserve, 100 * cash / reserve
    if (round(equal, 1), round(most, 1)) != (2.9, 20.6) or not equal < svb["usdc_reserve_share"] < most:
        failures.append(f"the report of January 31, 2023 allows {equal:.2f} percent by an equal split and at most {most:.2f}")

    # --- Check 10: past falls --------------------------------------------------
    fall = {r["product"]: number(r["fall_pct"]) for r in load("depeg_readings.csv") if r["reading"] == "M"}
    depeg = "maximum_observed_depeg"
    rest = {p: total[p] - weight[depeg] * cells[p][depeg] for p in names}       # the order is that of the brought-back weights
    pegged = [p for p in names if p in x_of and p in fall]
    met = {"CLII": 0, "score": 0, "pairs": 0}
    for i, p in enumerate(pegged):
        for q in pegged[i + 1:]:
            if x_of[p] != x_of[q]:
                met["pairs"] += 1
                met["CLII"] += (x_of[p] > x_of[q]) == (fall[p] < fall[q])
                met["score"] += (rest[p] > rest[q]) == (fall[p] < fall[q])
    if met != {"CLII": 5, "score": 4, "pairs": 9}:
        failures.append(f"past falls: {met}, the paper has the CLII first in 5 and the score without its depeg metric in 4 of 9 pairs")

    # --- report ---------------------------------------------------------------
    print("A3 Seven Dollars reproducibility checks")
    print(f"  primary products:        {len(primary)} (composites recomputed from {sum(map(len, cells.values()))} cells, tiers and ranks from the composites)")
    print("  Table 7:                 " + "; ".join(f"{r['rank']}: {r['product']} {r['composite']} {r['tier_range']}" for r in primary))
    print(f"  CLII operators ordered:  {' > '.join(order)}")
    print(f"  metric weights sum:      {wsum}")
    print(f"  Figure 1 coordinates:    {len(listed)} products listed as in the data files (the figure script checks the drawn points)")
    print("  operators and products:  " + "; ".join(f"{n}: {a} pairs agree, {b} too close, {c} turned round" for n, (a, b, c) in pairs.items()))
    print("  without the issuer:      " + "; ".join(f"{p} {sale[p]:.3f} {tier_of(sale[p])}" for p in sorted(names, key=sale.get, reverse=True)))
    print(f"  report of January 2023:  {banks:.0f} banks hold {cash:.2f} of {reserve:.2f} billion dollars together; one bank has {equal:.1f} percent by an equal split and at most {most:.1f}")
    print(f"  smaller past fall first: the CLII in {met['CLII']} and the score without its depeg metric in {met['score']} of {met['pairs']} pairs")
    if failures:
        print("\nacceptance test FAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\nacceptance test PASSED")


if __name__ == "__main__":
    main()
