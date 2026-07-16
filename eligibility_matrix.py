#!/usr/bin/env python3
"""A3 Seven Dollars: transparent per-metric OPERATIONALIZATION of the Table 7 composites.

WHAT THIS IS (and is not). The manuscript's of-record result is the per-product
collateral-eligibility composite (Table 7). Those composites are the author's
per-product assessment; the eight underlying metric values were never published,
and they cannot be recovered from the composites (eight unknowns, one composite
per product; see verify.py and NOTES.md). This script does NOT recover or
re-derive them. It encodes an explicit, transparent scoring rule for each of the
eight metrics, grounded ONLY in facts the manuscript states per product (DEX
volumes, stated depeg magnitudes, attestation cadences, stated path structures,
Table 4 dependency rows, stated key limiters), computes a MECHANICAL composite
from those rules, and compares it honestly to the published composite.

The mechanical composites APPROXIMATE the published ones and reproduce the
published rank ORDERING (the one assertion this script enforces, with the
published USDS/USDT tie at 0.657 treated as unordered). The per-product residual
between mechanical and published IS the author's judgment, and is printed, not
hidden. Back-fitting cell values to reproduce the exact published composites was
considered and rejected: it would present judgment as derivation.

Checks:
  1. The eight metric weights on disk match Section 7.1.
  2. data/eligibility_per_metric_operationalized.csv matches the rules encoded
     here (regenerate with --write after a rule change).
  3. data/us_holder_design_scorecard.csv (Matrix A, real memo data) has the
     eleven products and the 5 / 4 / 2 class split stated in Section 3.2.
  4. Mechanical composites reproduce the published Table 7 rank ordering
     (USDS/USDT tie unordered).
  5. The 3-year depeg-window sensitivity moves USDT's mechanical composite into
     the band of the manuscript's stated "approximately 0.80" robustness check.
  6. Judgment-tier sensitivity: the ordering survives each alternative reading
     that the stated facts leave open for the judgment-shaped cells (USDS
     family-record depeg; PYUSD depth tier; the strict product-level reading of
     the USDC/USDT restriction fallback; the USDG hours midpoint).

Run: python3 eligibility_matrix.py          (standard library only)
     python3 eligibility_matrix.py --write  (regenerate the operationalized CSV)
Exit code 0 and "eligibility matrix acceptance test PASSED" on success.
"""

import argparse
import csv
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# Section 7.1 metric weights (must match data/eligibility_metrics_weights.csv).
WEIGHTS = {
    "secondary_market_depth": 0.20,
    "instant_redemption_availability": 0.15,
    "maximum_observed_depeg": 0.15,
    "liquidation_path_count": 0.10,
    "business_hours_coverage": 0.10,
    "transfer_restriction_model": 0.10,
    "reserve_collateral_transparency": 0.10,
    "contagion_independence": 0.10,
}

# Published Table 7 rank order, top first; USDS and USDT are published at the
# same composite (0.657), so their relative order is a tie, not a ranking.
PUBLISHED_ORDER = ["USDC", "PYUSD", "USDS", "USDT", "USDe", "DAI", "USDG", "OUSG"]
TIED_PAIRS = [("USDS", "USDT")]

# Maximum-observed-depeg normalization: score = 1 - d / DEPEG_CEILING (floor 0).
# The ceiling is the sample's largest stated depeg (USDT, 42.7 percent, 2018)
# rounded up to 45 percent. External consistency check: under a 3-year window
# the 2018 event rolls off and USDT's mechanical composite rises by ~0.14 to
# ~0.82, matching the manuscript's stated "approximately 0.80" (Section 7.2).
DEPEG_CEILING = 0.45


def depeg_score(d):
    return max(0.0, 1.0 - d / DEPEG_CEILING)


# ---------------------------------------------------------------------------
# The operationalized scoring rules. Every cell is (score, basis); the basis
# cites the stated fact and manuscript location it is scored from. "S" =
# manuscript section. Scores are rule-tier values, not tuned per product.
# ---------------------------------------------------------------------------
SCORES = {
    "USDC": {
        "secondary_market_depth": (1.00, "Stated deep secondary market class (S2.4); 30-day DEX volume 15.8 billion dollars stated (S7.2)"),
        "instant_redemption_availability": (1.00, "Instant issuer redemption stated (S4.6)"),
        "maximum_observed_depeg": (depeg_score(0.13), "Stated 10-13 percent SVB depeg; rule takes the larger stated venue figure, 13 percent CEX spot (Abstract, S3.1)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: deep secondary market and issuer redemption backup (S2.4); Table 7 key limiter (single redemption path) records issuer-path concentration"),
        "business_hours_coverage": (1.00, "Continuous 24/7 exit at stated deep scale (S2.4)"),
        "transfer_restriction_model": (1.00, "No product-level restriction control stated; operator-level fallback: Circle is a Tier 1 CLII operator (0.92, Table 3) under the 50-state MTL regime, scored on a dimension set that includes freeze capability (S3)"),
        "reserve_collateral_transparency": (1.00, "Monthly Deloitte attestation plus disclosed 2a-7 Circle Reserve Fund structure (S1.1, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is a regulated TradFi custodian (BNY Mellon)"),
    },
    "PYUSD": {
        "secondary_market_depth": (0.65, "Stated high-velocity class: 849 million dollars 30-day DEX volume, 21.8 percent of market cap versus USDC's 20.5 percent, with the stated absolute-depth limiter (S2.4, S7.2, Table 7)"),
        "instant_redemption_availability": (0.75, "Issuer-direct redemption via the same regulated Paxos trust infrastructure, production mint/burn evidence (S2.4, S6.8); instant availability not separately stated"),
        "maximum_observed_depeg": (depeg_score(0.0003), "No depeg stated; S6.8 documents DEX VWAP within 0.03 percent of par through the October 2025 mint incident window"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: issuer redemption (Paxos) and secondary market (S2.4)"),
        "business_hours_coverage": (1.00, "Continuous 24/7 exit at stated high-velocity scale (S2.4)"),
        "transfer_restriction_model": (1.00, "freeze() function stated, NYDFS trust charter (S1.1)"),
        "reserve_collateral_transparency": (1.00, "Monthly Withum attestation, NYDFS trust segregation (S1.1, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is Paxos Trust custody of Treasury bills and cash equivalents"),
    },
    "USDT": {
        "secondary_market_depth": (1.00, "Stated deep secondary market class, centralized and decentralized venues (S2.4, S4.6)"),
        "instant_redemption_availability": (0.50, "Issuer redemption promise with a stated qualification: terms of service historically allowed redemption in assets other than USD at the issuer's discretion (S4.1)"),
        "maximum_observed_depeg": (depeg_score(0.427), "Stated 42.7 percent historical depeg, 2018 (Abstract, S7.2, S8)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: deep secondary market and issuer redemption backup (S2.4)"),
        "business_hours_coverage": (1.00, "Continuous 24/7 exit at stated deep scale (S2.4)"),
        "transfer_restriction_model": (0.75, "No product-level restriction control stated; operator-level fallback: Tether is a Tier 2 CLII operator (0.52, Table 3) under an offshore (BVI) regime with stated historical discretionary redemption terms (S4.1)"),
        "reserve_collateral_transparency": (0.50, "Quarterly BDO limited assurance, stated as below full-audit verification (S1.1, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is a regulated TradFi custodian (Cantor Fitzgerald)"),
    },
    "USDS": {
        "secondary_market_depth": (0.60, "DEX-traded majority token of the stated-liquid DAI/USDS family market: 8.5 billion dollars, 64.8 percent of combined supply and growing (S1.1, S4.6)"),
        "instant_redemption_availability": (0.50, "Instant at-par PSM swap into USDC rather than fiat, production-tested at multi-billion flow (S1.1, Table 5)"),
        "maximum_observed_depeg": (depeg_score(0.0), "No depeg stated for USDS; token launched August 2024, after the March 2023 SVB event (S1.1)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: DEX secondary market and PSM at-par swap (S1.1); S2.4 characterizes ultimate fiat liquidation as DEX-dependent"),
        "business_hours_coverage": (1.00, "Continuous 24/7 on-chain exit (S2.4 family architecture)"),
        "transfer_restriction_model": (0.50, "Potential freeze function through a proxy-upgradeable contract; censorship-resistance properties stated as in flux (S4.7, S6.4)"),
        "reserve_collateral_transparency": (0.25, "On-chain data only, no independent attestation (Table 3); collateral composition stated as evolving (S8)"),
        "contagion_independence": (0.50, "In-set structural dependency on USDC via the family PSM (Table 7 key limiter; S1.1), not production-observed on this token: USDS launched August 2024, after SVB (S1.1)"),
    },
    "USDe": {
        "secondary_market_depth": (0.50, "DEX-traded, depth not characterized in the manuscript; stated exit is through secondary markets (S1.1, S2.4)"),
        "instant_redemption_availability": (0.25, "No fiat redemption path stated (S1.1); Table 7 limiter records no instant fiat redemption; protocol redemption requires unwinding the basis trade (S2.4)"),
        "maximum_observed_depeg": (depeg_score(0.0075), "Stated lowest maximum depeg among the twelve products surveyed: 0.75 percent (S7.2)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: secondary market and protocol redemption via basis-trade unwind (S2.4)"),
        "business_hours_coverage": (1.00, "Continuous 24/7 on-chain exit (S2.4)"),
        "transfer_restriction_model": (0.50, "No restriction mechanism stated; operator (Cayman entity) and protocol-governance control only (S1.1, S2.1)"),
        "reserve_collateral_transparency": (0.25, "On-chain-only transparency stated (S7.2 limiter) plus undisclosed CEX custody and insurance arrangements (S8)"),
        "contagion_independence": (0.50, "No in-set dependency (Table 4), but the external anchor is crypto-native CEX hedging counterparties with the stated FTX precedent (S5.1)"),
    },
    "DAI": {
        "secondary_market_depth": (0.60, "Stated liquid secondary markets on decentralized exchanges (S4.6); DEX-dependent class (S2.4)"),
        "instant_redemption_availability": (0.50, "Instant at-par PSM swap into USDC rather than fiat, production-tested at multi-billion flow (S1.1, Table 5)"),
        "maximum_observed_depeg": (depeg_score(0.11), "Stated SVB depeg to approximately 0.89 dollars, an 11 percent deviation (S1.1, Table 5)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: DEX secondary market and PSM at-par swap (S1.1); S2.4 characterizes ultimate fiat liquidation as DEX-dependent"),
        "business_hours_coverage": (1.00, "Continuous 24/7 on-chain exit (S2.4)"),
        "transfer_restriction_model": (0.50, "No restriction mechanism; protocol-governance control only (S2.1, S4.7)"),
        "reserve_collateral_transparency": (0.25, "On-chain data only, no attestation (Table 3)"),
        "contagion_independence": (0.25, "In-set dependency on USDC via the PSM with production-tested impairment: SVB March 2023, depeg to approximately 0.89 dollars (Tables 4 and 5)"),
    },
    "USDG": {
        "secondary_market_depth": (0.05, "Stated near-zero 30-day DEX secondary-market depth (S7.2, Table 7)"),
        "instant_redemption_availability": (0.50, "Issuer redemption promise under MAS segregation, but stated never tested under stress and distribution untested for redemption at scale (S4.1, S6.3)"),
        "maximum_observed_depeg": (0.50, "Midpoint: stated untested under stress since the November 2024 launch (S6.3); an unobserved depeg record is uninformative, not perfect"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: issuer redemption and a growing (near-zero depth) secondary market (S2.4)"),
        "business_hours_coverage": (0.25, "The only stated 24/7 venue is the DEX market at stated near-zero depth (S7.2, Table 7); around-the-clock availability is not stated for the issuer-redemption path (S2.4, S4.6)"),
        "transfer_restriction_model": (1.00, "Standard ERC-20 pause function with rate-limited supply controllers stated, MAS framework (S3)"),
        "reserve_collateral_transparency": (1.00, "Monthly KPMG attestation, segregated accounts at DBS stated (S1.1, S3, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is a regulated TradFi bank (DBS)"),
    },
    "OUSG": {
        "secondary_market_depth": (0.00, "Stated thin secondary market, whitelist-gated to approved counterparties only (S2.4)"),
        "instant_redemption_availability": (0.25, "Instant pool exists but depends on Circle's BUIDL facility with a documented 23-hour outage; standard path is T+1 to T+3 KYC-gated (S2.4, Table 7)"),
        "maximum_observed_depeg": (0.50, "Midpoint: accumulating-NAV product with no peg to deviate from (S1.1); the peg-deviation metric does not directly apply"),
        "liquidation_path_count": (1.00, "Three stated liquidation paths: instant-redemption pool, secondary market sale, standard fund redemption (S2.4)"),
        "business_hours_coverage": (0.00, "Stated business-hours limitation on the standard path with the depleted-weekend (2am Saturday) failure case (S2.4, S4.6)"),
        "transfer_restriction_model": (0.00, "Whitelist transfer restriction model, approved counterparties only (S2.4, S3)"),
        "reserve_collateral_transparency": (0.50, "Daily NAV published but no independent fund-level attestation (S3, Table 3)"),
        "contagion_independence": (0.25, "In-set infrastructure dependency on USDC via the BUIDL pool with production-tested impairment: March 27, 2025 (Tables 4 and 5)"),
    },
}

# --- Check 6 battery: the alternative readings the stated facts leave OPEN ---
# Each entry replaces ONE judgment-shaped cell with an alternative reading the
# stated facts leave open, then re-tests the published ordering. Readings the
# stated facts refute are closed, not open, and are not run: moving the
# DAI/USDS PSM swap up to 0.75 or down to 0.25 contradicts its stated instant
# at-par, production-tested, USDC-terminating record (S1.1, Table 5).
# "full-order": the tie-adjusted published ordering must hold exactly.
# "cluster": the tier-A pair, mid-cluster membership, and bottom rank must
# hold; mid-cluster inversions are tolerated only across gaps at or below
# CLUSTER_TOLERANCE (the 0.002 margin Section 7.3 already labels too thin to
# be meaningful).
CLUSTER_TOLERANCE = 0.002
MID_CLUSTER = {"USDS", "USDT", "USDe", "DAI", "USDG"}
SENSITIVITY_ALTERNATIVES = [
    ("USDS depeg = family stated record, DAI's 11 percent (S1.1, Table 5)",
     "USDS", "maximum_observed_depeg", depeg_score(0.11), "full-order"),
    ("PYUSD depth at the family-class floor 0.60",
     "PYUSD", "secondary_market_depth", 0.60, "full-order"),
    ("PYUSD depth at the upper convention 0.75",
     "PYUSD", "secondary_market_depth", 0.75, "full-order"),
    ("USDC restrictions under the strict product-level reading (0.50 midpoint)",
     "USDC", "transfer_restriction_model", 0.50, "full-order"),
    ("USDT restrictions under the strict product-level reading (0.50 midpoint)",
     "USDT", "transfer_restriction_model", 0.50, "full-order"),
    ("USDG hours at the uninformative midpoint 0.50",
     "USDG", "business_hours_coverage", 0.50, "cluster"),
]

# Matrix A (real memo data): expected shape of data/us_holder_design_scorecard.csv.
SCORECARD_CLASSES = {
    "For US holders": {"USDC", "USDS", "PYUSD", "RLUSD", "FRAX"},
    "Offshore-targeted": {"USDT", "USDe", "USDY", "USDM"},
    "Boundary case": {"FDUSD", "USD1"},
}


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tier_of(composite):
    """Tier per the Table 7 cutoffs on the two-decimal rounded composite (see verify.py)."""
    c = Decimal(str(composite)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    for letter, lo in [("A", "0.70"), ("B", "0.60"), ("C", "0.50"), ("D", "0")]:
        if c >= Decimal(lo):
            return letter
    return "D"


def mechanical_composites():
    return {
        p: sum(WEIGHTS[m] * s for m, (s, _) in metrics.items())
        for p, metrics in SCORES.items()
    }


def ordering_violation(mech):
    """None if mech reproduces the published ordering (tie-adjusted), else a message."""
    mech_order = sorted(mech, key=mech.get, reverse=True)
    canon = list(PUBLISHED_ORDER)
    for a, b in TIED_PAIRS:  # published tie: either mechanical order is consistent
        ia, ib = mech_order.index(a), mech_order.index(b)
        if abs(ia - ib) == 1 and canon.index(a) + canon.index(b) == ia + ib:
            canon[min(ia, ib)], canon[max(ia, ib)] = mech_order[min(ia, ib)], mech_order[max(ia, ib)]
    if mech_order != canon:
        return f"{mech_order} != published {PUBLISHED_ORDER} (tie-adjusted {canon})"
    return None


def csv_rows():
    rows = []
    for p in PUBLISHED_ORDER:
        for m in WEIGHTS:
            s, basis = SCORES[p][m]
            rows.append(
                {"product": p, "metric": m, "weight": f"{WEIGHTS[m]:.2f}",
                 "score": f"{s:.4f}", "basis": basis}
            )
    return rows


def write_csv():
    path = os.path.join(DATA, "eligibility_per_metric_operationalized.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["product", "metric", "weight", "score", "basis"])
        w.writeheader()
        w.writerows(csv_rows())
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true",
                    help="regenerate data/eligibility_per_metric_operationalized.csv from the encoded rules")
    args = ap.parse_args()

    if args.write:
        print("wrote", write_csv())
        return

    failures = []

    # --- Check 1: weights on disk match Section 7.1 ---------------------------
    disk_weights = {r["metric"]: float(r["weight"]) for r in load("eligibility_metrics_weights.csv")}
    if disk_weights != WEIGHTS:
        failures.append(f"weights mismatch: disk {disk_weights} vs encoded {WEIGHTS}")

    # --- Check 2: operationalized CSV matches the encoded rules ---------------
    disk = load("eligibility_per_metric_operationalized.csv")
    expect = csv_rows()
    if disk != expect:
        failures.append(
            "eligibility_per_metric_operationalized.csv does not match the encoded rules "
            "(rerun with --write after a deliberate rule change)"
        )

    # --- Check 3: Matrix A scorecard shape (real memo data) -------------------
    card = load("us_holder_design_scorecard.csv")
    if len(card) != 11:
        failures.append(f"us_holder_design_scorecard.csv has {len(card)} rows, expected 11")
    by_class = {}
    for r in card:
        by_class.setdefault(r["classification"], set()).add(r["product"])
    if by_class != SCORECARD_CLASSES:
        failures.append(f"scorecard class split {by_class} != stated 5/4/2 split {SCORECARD_CLASSES}")

    # --- Check 4: mechanical composites reproduce the published ordering ------
    mech = mechanical_composites()
    published = {r["product"]: float(r["composite"]) for r in load("collateral_eligibility.csv")
                 if r["in_primary_analysis"] == "yes"}
    mech_order = sorted(mech, key=mech.get, reverse=True)
    base_violation = ordering_violation(mech)
    if base_violation:
        failures.append(f"mechanical ordering {base_violation}")

    # --- Check 5: 3-year depeg-window sensitivity (USDT) ----------------------
    # Rolling the stated 2018 42.7 percent event off the window lifts USDT's
    # depeg score to 1.0 (USDT held its peg through SVB, S3.1); the manuscript
    # states the composite rises to approximately 0.80 (S7.2, S8).
    usdt_3yr = mech["USDT"] + WEIGHTS["maximum_observed_depeg"] * (1.0 - SCORES["USDT"]["maximum_observed_depeg"][0])
    if not (0.75 <= usdt_3yr <= 0.88 and usdt_3yr > mech["USDT"]):
        failures.append(f"USDT 3-year sensitivity {usdt_3yr:.4f} outside the stated approximately-0.80 band")

    # --- Check 6: judgment-tier sensitivity (open alternative readings) -------
    pub_rank = {p: i for i, p in enumerate(PUBLISHED_ORDER)}
    tied_sets = [set(t) for t in TIED_PAIRS]
    for label, prod, metric, alt, mode in SENSITIVITY_ALTERNATIVES:
        alt_mech = dict(mech)
        alt_mech[prod] = mech[prod] + WEIGHTS[metric] * (alt - SCORES[prod][metric][0])
        if mode == "full-order":
            viol = ordering_violation(alt_mech)
            if viol:
                failures.append(f"sensitivity [{label}]: ordering {viol}")
            continue
        order = sorted(alt_mech, key=alt_mech.get, reverse=True)
        problems = []
        if order[:2] != ["USDC", "PYUSD"]:
            problems.append(f"tier-A pair broke: {order[:2]}")
        if order[-1] != "OUSG":
            problems.append(f"bottom rank broke: {order[-1]}")
        if set(order[2:7]) != MID_CLUSTER:
            problems.append(f"mid-cluster membership broke: {order[2:7]}")
        for i, x in enumerate(order):
            for y in order[i + 1:]:
                if pub_rank[x] > pub_rank[y] and {x, y} not in tied_sets \
                        and alt_mech[x] - alt_mech[y] > CLUSTER_TOLERANCE:
                    problems.append(f"{x} above {y} by {alt_mech[x] - alt_mech[y]:.4f} (> {CLUSTER_TOLERANCE})")
        if problems:
            failures.append(f"sensitivity [{label}]: " + "; ".join(problems))

    # --- report ----------------------------------------------------------------
    print("A3 eligibility matrix: transparent operationalization (NOT the of-record derivation)")
    print(f"  depeg normalization: score = 1 - d/{DEPEG_CEILING}")
    print(f"  {'product':8} {'mechanical':>10} {'published':>9} {'delta':>7}  {'tier mech/pub'}")
    for p in PUBLISHED_ORDER:
        d = mech[p] - published[p]
        print(f"  {p:8} {mech[p]:>10.4f} {published[p]:>9.3f} {d:>+7.3f}  {tier_of(mech[p])}/{tier_of(published[p])}")
    mad = sum(abs(mech[p] - published[p]) for p in mech) / len(mech)
    print(f"  mean absolute delta:     {mad:.4f} (the residual is the author's judgment)")
    print(f"  USDT 3-year sensitivity: {usdt_3yr:.4f} (manuscript states approximately 0.80)")
    print(f"  mechanical rank order:   {' > '.join(mech_order)} (USDS/USDT published as a tie)")
    print(f"  judgment-tier sensitivity: {len(SENSITIVITY_ALTERNATIVES)} open alternative readings re-tested (Check 6)")
    if failures:
        print("\neligibility matrix acceptance test FAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\neligibility matrix acceptance test PASSED")


if __name__ == "__main__":
    main()
