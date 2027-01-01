#!/usr/bin/env python3
"""A3 Seven Dollars: the scoring rules, and the composites of Table 7 that follow.

WHAT THIS IS. The paper's collateral-eligibility result is Table 7. This script
computes it. One rule per metric turns facts that the manuscript states (DEX
volumes, depeg readings, attestation cadences, exit mechanisms, the dependency
rows of Table 4) into a score between 0 and 1, and the composite is the weighted
sum of the eight. Table 7a prints every cell, and
data/eligibility_per_metric_operationalized.csv gives the basis of each.

WHAT IS JUDGMENT IN IT. The weights, the classes and the value of each class are
conventions that the author set, and so are the 45 percent scale, the tier cutoffs
and the ranking limit. The stated facts put a product into a class and order the
classes; they do not give the number that a class carries. Check 6 tests twelve
other readings that the facts leave open. No rule counts a concentration at a
single custodian, an operational incident, exchange counterparty risk or the
quality of the reserves.

EARLIER VERSIONS. Versions 1 to 7 of the paper printed another result: the
author's own per-product assessments on the same metrics. The metric values
behind them were never published and cannot be recovered (eight unknowns, one
composite per product), so nobody could recompute them. They stand beside the
composites for comparison (Table 7b, data/assessments_of_earlier_versions.csv).
Versions 3 to 7 also printed an earlier form of these rules, as a robustness
exhibit beside the assessments, so their agreement is no independent check.

ONE DEPEG RULE FOR EVERY PRODUCT. The lowest hourly price of CoinGecko's index
since a product has traded at scale sets the score (reading M). Three readings
from the exchanges stand beside it: the worst hour of all listed pairs together
(P), the worst hour on one exchange (H) and the worst single trade (T).
data/depeg_readings.csv has them, depeg_readings.py checks them, and NOTES.md
says how the rule came about. OUSG has no peg and takes the midpoint.

Two composites less than 0.05 apart are not ranked against each other.

Checks:
  1. The eight metric weights on disk match Section 7.1, one row for each metric.
  2. The five computed CSV files match the rules encoded here (regenerate with
     --write after a rule change).
  3. data/us_holder_design_scorecard.csv (Matrix A) has the eleven products and
     the 6 / 5 / 0 class split stated in Section 3.2. The geographic marker (M4)
     alone gives the same split. M3 and M5 each mark the same four products as
     eligible, and two of the six that admit US holders have no US issuer.
  4. data/collateral_eligibility.csv (Table 7) has the composites, tiers, tier
     ranges and ranks that the rules give.
  5. USDC's composite stays above USDT's on every reading of Table 7d: outside
     the depeg metric it is 0.150 higher, the whole weight of that metric. The
     last reading of the table is taken inside its 3-year window.
  6. Alternative readings that the stated facts leave open. The plain order of the
     composites: in all twelve USDC, PYUSD and USDT keep the first three places in
     this order, DAI stays seventh and OUSG last. Only USDe, USDS and USDG change
     places among themselves. The ranks by the limit of 0.05, computed anew for
     each reading: five of the twelve leave every rank of Table 7 as it is. In four
     DAI comes too close to USDe or USDS to rank, in one USDC comes too close to
     PYUSD, and in two PYUSD and USDT move far enough apart to be ranked. With
     eight equal weights USDC and PYUSD share ranks 1 to 2, and USDT is third alone.
     No pair that is ranked in Table 7 is ranked the other way round.
  7. Tiers. No tier changes between M, P and H. On the worst single trade (T)
     two do: USDe and USDG go from B to C.
  8. Against the assessments of earlier versions: 21 pairs of products are 0.05
     or more apart in both columns of Table 7b, and 20 of them stand in the same
     order. The other pair is DAI and USDG.
  9. A holder who can sell but cannot redeem with the issuer (Table 7e). The
     redemption score is 0 and one exit of three is left. DAI and USDS keep their
     cells, because their swap is a contract that every address can call. USDC and
     PYUSD stay in Tier A, USDT falls to B, USDe and USDG fall to C. The swap ends in
     USDC, which this holder cannot redeem. With 0.25 for it USDS and DAI fall to C.
 10. USDG with depth and hours read together. Both cells rest on one missing fact,
     the depth of its trading on exchanges, and make 0.195 of its distance of 0.232
     to PYUSD. The twelve readings of Check 6 move one cell at a time.
 11. The order of the operators on the CLII against the order of the products: of 14
     pairs 10 agree, one is too close to rank and three are turned round. Without
     PYUSD, which has no score of its own operator entity, 7 of 10 agree and the same
     three are turned round. With both cells of USDG open two are left. For the holder
     of Check 9 seven agree, three are too close and four are turned round, DAI above
     USDG among them.
 12. Past falls. The five products that have both a peg and an operator on the CLII
     make nine pairs with different operator scores. Without its depeg metric the
     score puts the smaller fall of reading M first in four of them, and the CLII in
     five. The one pair between them is USDG and USDT, on every reading. This looks
     back, and the periods differ in length (NOTES.md), so it is no test of a forecast.

Run: python3 eligibility_matrix.py          (standard library only)
     python3 eligibility_matrix.py --write  (regenerate the computed CSV files)
Exit code 0 and "eligibility matrix acceptance test PASSED" on success.
"""

import argparse
import csv
import math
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
W_DEPEG = WEIGHTS["maximum_observed_depeg"]

# Table 7, highest composite first. Neighbours less than RANK_LIMIT apart are not
# ranked against each other.
ORDER = ["USDC", "PYUSD", "USDT", "USDe", "USDS", "USDG", "DAI", "OUSG"]
RANK_LIMIT = 0.05

# Maximum-observed-depeg normalization: score = 1 - d / DEPEG_CEILING (floor 0).
# The ceiling is a FIXED SCALE of 45 percent. It comes from the earlier versions,
# where it was the sample's largest stated depeg (USDT's 42.7 percent) rounded up.
# That reading is withdrawn; the scale stays so that scores remain comparable.
# With the metric's weight of 0.15, one percentage point of depeg moves a composite
# by 0.15 / 45, about 0.0033.
DEPEG_CEILING = 0.45

# The readings of Table 7c: M scores, P, H and T stand beside it, and the last one is
# M within the 3-year window that ends at the paper's data date, March 31, 2026.
READINGS = (("M", "M, the market index (scores)"), ("P", "P, the worst hour of all listed pairs together"),
            ("H", "H, the worst hour on one exchange"), ("T", "T, the worst single trade"),
            ("M_three_years", "M, 3-year window to March 31, 2026"))
FOUR = [k for k, _ in READINGS[:4]]
WINDOW = ("2023-04-01", "2026-03-31")


def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def number(text):
    """A finite number. Python reads "nan" as a number that passes every comparison, so it is refused here."""
    x = float(text)
    if not math.isfinite(x):
        raise SystemExit(f"eligibility matrix acceptance test FAILED: {text!r} stands where a number belongs")
    return x


def depeg_score(d):
    return max(0.0, 1.0 - d / DEPEG_CEILING)


def depeg_readings():
    """{(product, reading): fall below a dollar as a fraction, or None where there is no reading}"""
    return {(r["product"], r["reading"]): (number(r["fall_pct"]) / 100.0 if r["fall_pct"] else None)
            for r in load("depeg_readings.csv")}


DEPEG = depeg_readings()

# Where the paper states no restriction control for a product, the CLII tier of its operator stands in (Section 7.3). The
# tier is read from data/clii_scores.csv, so the scores of USDC and USDT follow that file.
RESTRICTION_BY_CLII_TIER = {"1": 1.00, "2": 0.75}
CLII_TIER = {r["product"]: r["clii_tier"] for r in load("clii_scores.csv")}


# ---------------------------------------------------------------------------
# The operationalized scoring rules. Every cell is (score, basis); the basis
# cites the stated fact and manuscript location it is scored from. "S" =
# manuscript section. Scores are rule-tier values, not tuned per product.
# ---------------------------------------------------------------------------
SCORES = {
    "USDC": {
        "secondary_market_depth": (1.00, "Stated deep secondary market class (S2.4); 30-day DEX volume 15.8 billion dollars stated (S7.2)"),
        "instant_redemption_availability": (1.00, "Near-instant issuer redemption stated, for Circle Mint customers (S4.6)"),
        "maximum_observed_depeg": (depeg_score(DEPEG["USDC", "M"]), "The lowest hourly price of CoinGecko's index since scale: 12.2 percent, March 11, 2023, SVB (S7.3, Table 7c)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: deep secondary market and issuer redemption backup (S2.4)"),
        "business_hours_coverage": (1.00, "Continuous 24/7 exit at stated deep scale (S2.4)"),
        "transfer_restriction_model": (RESTRICTION_BY_CLII_TIER[CLII_TIER["USDC"]], "No product-level restriction control stated; operator-level fallback: Circle is a Tier 1 CLII operator (0.92, Table 3) under state money transmitter licenses, scored on a dimension set that includes freeze capability (S3)"),
        "reserve_collateral_transparency": (1.00, "Monthly Deloitte attestation plus disclosed 2a-7 Circle Reserve Fund structure (S1.1, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is a regulated TradFi custodian (BNY Mellon)"),
    },
    "PYUSD": {
        "secondary_market_depth": (0.65, "Stated high-velocity class: 849 million dollars 30-day DEX volume, 21.8 percent of market cap versus USDC's 20.5 percent; in absolute terms a small part of USDC's volume (S2.4, S7.2)"),
        "instant_redemption_availability": (0.75, "Issuer-direct redemption via the same regulated Paxos trust infrastructure, production mint/burn evidence (S2.4, S6.7); instant availability not separately stated"),
        "maximum_observed_depeg": (depeg_score(DEPEG["PYUSD", "M"]), "The lowest hourly price of CoinGecko's index since scale: 1.0 percent, March 15, 2024, within the noise of the index (S7.3, Table 7c)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: issuer redemption (Paxos) and secondary market (S2.4)"),
        "business_hours_coverage": (1.00, "Trades around the clock (S7.3), at the stated high-velocity scale (S2.4)"),
        "transfer_restriction_model": (1.00, "freeze() function stated, Paxos trust charter (NYDFS until the OCC national trust conversion) (S1.1)"),
        "reserve_collateral_transparency": (1.00, "Monthly attestation (Withum, then KPMG), trust-charter reserve segregation (NYDFS, then OCC) (S1.1, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is Paxos Trust custody of repurchase agreements, Treasury bills and cash"),
    },
    "USDT": {
        "secondary_market_depth": (1.00, "Stated deep secondary market class, centralized and decentralized venues (S2.4, S4.6)"),
        "instant_redemption_availability": (0.50, "Issuer redemption promise with a stated qualification: terms of service historically allowed redemption in assets other than USD at the issuer's discretion (S4.1)"),
        "maximum_observed_depeg": (depeg_score(DEPEG["USDT", "M"]), "The lowest hourly price of CoinGecko's index since scale: 3.1 percent, October 15, 2018 (S7.2, S7.3, Table 7c). The 42.7 percent of March 2, 2015 is left out, because the token hardly traded then"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: deep secondary market and issuer redemption backup (S2.4)"),
        "business_hours_coverage": (1.00, "Continuous 24/7 exit at stated deep scale (S2.4)"),
        "transfer_restriction_model": (RESTRICTION_BY_CLII_TIER[CLII_TIER["USDT"]], "No product-level restriction control stated; operator-level fallback: Tether is a Tier 2 CLII operator (0.52, Table 3) under an offshore (El Salvador, formerly BVI) regime with stated historical discretionary redemption terms (S4.1)"),
        "reserve_collateral_transparency": (0.50, "Quarterly BDO reasonable-assurance attestation at a single reporting date, stated as narrower than a financial-statement audit (S1.1, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchor is a regulated TradFi custodian (Cantor Fitzgerald)"),
    },
    "USDS": {
        "secondary_market_depth": (0.60, "DEX-traded majority token of the stated-liquid DAI/USDS family market: 8.5 billion dollars, 64.8 percent of combined supply and growing (S1.1, S4.6)"),
        "instant_redemption_availability": (0.50, "Instant at-par PSM swap into USDC rather than fiat (S1.1, S7.3). USDS converts one to one with DAI (S1.1), and the record of the swap in the direction of exit is DAI's, from before USDS existed: from February 1 to April 29, 2023 its module paid out 4.6 billion USDC (gross, 4.4 billion came in), at most 339 million in a day and 286 million in 60 minutes (psm_exits.py)"),
        "maximum_observed_depeg": (depeg_score(DEPEG["USDS", "M"]), "The lowest hourly price of CoinGecko's index since scale: 2.6 percent, October 26, 2024; none of the listed pairs traded in that hour (S7.3, Table 7c)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: DEX secondary market and PSM at-par swap (S1.1); S2.4 characterizes ultimate fiat liquidation as DEX-dependent"),
        "business_hours_coverage": (1.00, "Trades around the clock, on chain (S7.3)"),
        "transfer_restriction_model": (0.50, "Potential freeze function through a proxy-upgradeable contract; censorship-resistance properties stated as in flux (S4.7, S6.4)"),
        "reserve_collateral_transparency": (0.25, "On-chain data only, no independent attestation (Table 3); collateral composition stated as evolving (S8)"),
        "contagion_independence": (0.50, "In-set structural dependency on USDC via the family PSM (S1.1), not production-observed on this token: USDS launched August 2024, after SVB (S1.1)"),
    },
    "USDe": {
        "secondary_market_depth": (0.50, "Trades on centralized and decentralized exchanges (S7.2); the manuscript does not characterize the depth (S1.1, S2.4)"),
        "instant_redemption_availability": (0.25, "No fiat redemption path stated (S1.1); protocol redemption is for whitelisted customers, draws on a stablecoin buffer first and requires unwinding the basis trade for the rest (S2.4)"),
        "maximum_observed_depeg": (depeg_score(DEPEG["USDe", "M"]), "The lowest hourly price of CoinGecko's index since scale: 2.3 percent, January 20, 2025; none of the listed pairs traded in that hour (S7.2, S7.3, Table 7c). On Binance, October 10, 2025: 15.4 percent in the worst hour, 37.3 percent in the worst trade"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: secondary market and protocol redemption via basis-trade unwind (S2.4)"),
        "business_hours_coverage": (1.00, "Trades around the clock, on centralized exchanges and in pools on Ethereum (S2.4, S7.2)"),
        "transfer_restriction_model": (0.50, "No restriction mechanism stated; operator (BVI entity) and protocol-governance control only (S1.1, S2.1)"),
        "reserve_collateral_transparency": (1.00, "Monthly attestations by the custodians that hold about half of the backing off the exchanges, the rest in wallets readable on-chain, plus a weekly proof of reserves (S7.2). The rule goes by cadence and segregation, not by who attests"),
        "contagion_independence": (0.50, "In-set reserve dependency on USDC, USDT and PYUSD (Tables 4 and 5), not production-observed on this token: USDe launched publicly in February 2024, after SVB"),
    },
    "DAI": {
        "secondary_market_depth": (0.60, "Stated liquid secondary markets on decentralized exchanges (S4.6); DEX-dependent class (S2.4)"),
        "instant_redemption_availability": (0.50, "Instant at-par PSM swap into USDC rather than fiat (S1.1, S7.3). Its record in the direction of exit: from February 1 to April 29, 2023 the module paid out 4.6 billion USDC (gross, 4.4 billion came in), at most 339 million in a day and 286 million in 60 minutes (psm_exits.py)"),
        "maximum_observed_depeg": (depeg_score(DEPEG["DAI", "M"]), "The lowest hourly price of CoinGecko's index since scale: 11.4 percent, March 11, 2023, SVB, the same hour as USDC (Table 5, S7.3, Table 7c)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: DEX secondary market and PSM at-par swap (S1.1); S2.4 characterizes ultimate fiat liquidation as DEX-dependent"),
        "business_hours_coverage": (1.00, "Trades around the clock, on chain and on exchanges (S7.3, Table 7c)"),
        "transfer_restriction_model": (0.50, "No restriction mechanism; protocol-governance control only (S2.1, S4.7)"),
        "reserve_collateral_transparency": (0.25, "On-chain data only, no attestation (Table 3)"),
        "contagion_independence": (0.25, "In-set dependency on USDC via the PSM with production-tested impairment: SVB March 2023, depeg to approximately 0.89 dollars (Tables 4 and 5)"),
    },
    "USDG": {
        "secondary_market_depth": (0.05, "Stated near-zero 30-day depth on decentralized exchanges (S7.2); its trading on Kraken (S2.4, Table 7c) has no stated depth"),
        "instant_redemption_availability": (0.50, "Issuer redemption promise with reserves segregated under undertakings to MAS, but by March 2026 not tested by a run or by redemptions at scale (S4.1, S6.3)"),
        "maximum_observed_depeg": (depeg_score(DEPEG["USDG", "M"]), "The lowest hourly price of CoinGecko's index since scale: 0.9 percent, February 21, 2025, within the noise of the index (S7.3, Table 7c)"),
        "liquidation_path_count": (2 / 3, "Two stated exit mechanisms: issuer redemption and a growing (near-zero depth) secondary market (S2.4)"),
        "business_hours_coverage": (0.25, "The only stated depth is near zero, on decentralized exchanges (S7.2). Kraken traded USDG in every hour of October 10, 2025 (S2.4, Table 7c), but the paper states no depth for it; around-the-clock availability is not stated for the issuer-redemption path (S2.4, S4.6)"),
        "transfer_restriction_model": (1.00, "Standard ERC-20 pause function with rate-limited supply controllers stated, MAS framework (S3)"),
        "reserve_collateral_transparency": (1.00, "Monthly KPMG attestation, segregated accounts stated (S1.1, S3, Table 3)"),
        "contagion_independence": (1.00, "No in-set dependency (Table 4); external anchors are a regulated money market fund (BNY Dreyfus) and regulated banks (DBS, Standard Chartered)"),
    },
    "OUSG": {
        "secondary_market_depth": (0.00, "Stated thin secondary market, whitelist-gated to approved counterparties only (S2.4)"),
        "instant_redemption_availability": (0.25, "Instant redemption pays from a limited stock of USDC (8.5 million on March 31, 2026); in March 2025 it drew on Circle's BUIDL facility, which had 23 hours of limited availability on March 27, 2025; standard path is T+1 to T+3 KYC-gated (S2.4, S5.1)"),
        "maximum_observed_depeg": (0.50, "Midpoint: accumulating-NAV product with no peg to deviate from (S1.1); the metric does not apply. The composite is 0.238 with a score of 0 and 0.388 with a score of 1 (S7.3)"),
        "liquidation_path_count": (1.00, "Three stated liquidation paths: instant-redemption pool, secondary market sale, standard fund redemption (S2.4)"),
        "business_hours_coverage": (0.00, "Stated business-hours limitation on the standard path with the depleted-weekend (2am Saturday) failure case (S2.4, S4.6)"),
        "transfer_restriction_model": (0.00, "Whitelist transfer restriction model, approved counterparties only (S2.4, S3)"),
        "reserve_collateral_transparency": (0.50, "Daily NAV published and an annual audit, but no monthly independent attestation (S3, Table 3)"),
        "contagion_independence": (0.50, "In-set infrastructure dependency on USDC, the stock that pays instant redemptions; on March 27, 2025, when they ran through Circle's BUIDL pool, a backup facility kept them open, so no impairment was observed on the token itself (Tables 4 and 5)"),
    },
}

# --- Check 6 battery: the alternative readings the stated facts leave OPEN ---
# Each entry replaces ONE cell with an alternative reading and tests the order again.
# Readings that the record refutes are closed, not open, and are not among the twelve.
# The PSM swap of DAI and USDS cannot move up to 0.75, because it ends in USDC and not
# in dollars. It does not move down to 0.25, the class of a constrained redemption,
# because it is instant and at par (S1.1) and has carried large flows out: 4.6 billion
# USDC (gross) from February 1 to April 29, 2023, at most 339 million in a day and 286
# million in 60 minutes, without a fee (psm_exits.py). In the SVB days of Table 5, March
# 10 to 12, the net flow ran the other way, 2.5 billion USDC in against 0.2 billion out.
# The report prints what 0.25 and 0.75 would give.
SENSITIVITY_ALTERNATIVES = [
    ("PYUSD depth at the family-class floor 0.60",
     "PYUSD", "secondary_market_depth", 0.60),
    ("PYUSD depth at the upper convention 0.75",
     "PYUSD", "secondary_market_depth", 0.75),
    ("USDC restrictions under the strict product-level reading (0.50 midpoint)",
     "USDC", "transfer_restriction_model", 0.50),
    ("USDT restrictions under the strict product-level reading (0.50 midpoint)",
     "USDT", "transfer_restriction_model", 0.50),
    ("USDe transparency at 0.50 (the custodians attest, not an accounting firm)",
     "USDe", "reserve_collateral_transparency", 0.50),
    ("USDG hours at the uninformative midpoint 0.50",
     "USDG", "business_hours_coverage", 0.50),
    ("USDe hours at the uninformative midpoint 0.50",
     "USDe", "business_hours_coverage", 0.50),
    ("USDS depeg = family record, DAI's 11.4 percent (Table 5)",
     "USDS", "maximum_observed_depeg", depeg_score(DEPEG["DAI", "M"])),
    ("USDS depeg at its index low before CoinGecko records a market value, 5.1 percent (October 3, 2024)",
     "USDS", "maximum_observed_depeg", depeg_score(0.0511)),
    ("USDe depeg without its unconfirmed hour, 1.1 percent (June 11, 2024)",
     "USDe", "maximum_observed_depeg", depeg_score(0.0106)),
    ("OUSG depeg score 0", "OUSG", "maximum_observed_depeg", 0.0),
    ("OUSG depeg score 1", "OUSG", "maximum_observed_depeg", 1.0),
]
# --- Check 9: a holder who can sell but cannot redeem with the issuer ------------------
# Issuers redeem for their own customers only (Section 2.1): the four payment stablecoins for verified ones, Ethena for
# whitelisted ones, Ondo for approved holders. For everybody else the redemption score is 0, and of the exits the sale is
# left. DAI and USDS keep both cells: any address can call the contract that swaps them into USDC.
NEEDS_THE_ISSUER = ("USDC", "PYUSD", "USDT", "USDe", "USDG", "OUSG")
SALE_ONLY = {"USDC": ("0.743", "A to B", "1 to 3"), "PYUSD": ("0.710", "A", "1 to 3"), "USDT": ("0.698", "B", "1 to 3"),
             "USDe": ("0.576", "C to D", "5 to 6"), "USDS": ("0.628", "B", "4"), "USDG": ("0.515", "C to D", "7"),
             "DAI": ("0.574", "C", "5 to 6"), "OUSG": ("0.208", "D", "8")}
SWAP_AT_A_QUARTER = {"USDS": ("0.590", "C", "4 to 5"), "DAI": ("0.536", "C", "5 to 7")}   # the same holder, 0.25 for the swap into USDC

# --- Check 10: the two cells of USDG that rest on one missing fact ---------------------
# (depth, hours): composite, tier, rank of USDG. 0.05 and 0.25 are the scores of the rules. 0.50 is the depth of a market that
# the paper does not characterize (USDe's class), and 1.00 the hours of a market that trades around the clock.
USDG_CELLS = {(0.05, 0.25): ("0.624", "B", "4 to 6"), (0.05, 1.00): ("0.699", "B", "4"), (0.50, 0.25): ("0.714", "A", "4"),
              (0.50, 0.50): ("0.739", "A", "4"), (0.50, 1.00): ("0.789", "A", "3 to 4")}

# --- Check 11: the operators' order against the products' order (agree, too close, turned round) ---
AGAINST_CLII = {"all fourteen": (10, 1, 3), "without PYUSD": (7, 0, 3), "USDG's two cells open": (10, 2, 2),
                "a holder who can only sell": (7, 3, 4)}

# --- Check 12: pairs, and in how many the CLII and the score without its depeg metric put the smaller past fall first ---
# On T the lowest trades of USDT and DAI are equal, so that pair says nothing there.
PAST_FALLS = {"M": (9, 5, 4), "P": (9, 6, 5), "H": (9, 5, 4), "T": (8, 4, 3), "M_three_years": (9, 7, 6)}
MIDDLE = {"USDe", "USDS", "USDG"}
# What the twelve do to the ranks of Table 7, by the same limit of 0.05 (Section 7.3).
KEEP_EVERY_RANK, DAI_NOT_ALONE, USDC_NOT_ALONE, PYUSD_AND_USDT_APART = 5, 4, 1, 2
EQUAL_WEIGHT_RANKS = {"USDC": "1 to 2", "PYUSD": "1 to 2", "USDT": "3", "USDG": "4 to 5", "USDe": "4 to 5", "USDS": "6",
                      "DAI": "7", "OUSG": "8"}

# --- Check 8: the assessments that versions 1 to 7 printed as their Table 7 ------
# USDT's was set on a depeg of 42.7 percent (CoinGecko's low of March 2, 2015, when the
# token hardly traded), USDe's on 0.75 percent and on-chain transparency only, USDC's on
# 10.4 to 13 percent. For USDS, DAI and USDG no version named the depeg behind it.
ASSESSED = {"USDC": 0.777, "PYUSD": 0.753, "USDT": 0.657, "USDe": 0.604,
            "USDS": 0.657, "USDG": 0.495, "DAI": 0.589, "OUSG": 0.295}
ASSESSED_TIER = {"USDC": "A", "PYUSD": "A", "USDT": "B", "USDe": "B",
                 "USDS": "B", "USDG": "C", "DAI": "C", "OUSG": "D"}

# Matrix A: expected shape of data/us_holder_design_scorecard.csv.
SCORECARD_CLASSES = {
    "For US holders": {"USDC", "USDS", "PYUSD", "RLUSD", "FRAX", "USD1"},
    "Offshore-targeted": {"USDT", "USDe", "FDUSD", "USDY", "USDM"},
}


def three(x):
    """Three decimals, half up, as the manuscript prints them (OUSG's 0.3125 is 0.313)."""
    return str(Decimal(f"{x:.6f}").quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def tier_of(composite):
    """Tier per the Table 7 cutoffs."""
    for letter, lo in [("A", 0.70), ("B", 0.60), ("C", 0.50)]:
        if composite >= lo:
            return letter
    return "D"


def tier_range(values):
    """'A', or 'A to B' where the readings do not give the same tier"""
    t = sorted({tier_of(v) for v in values if v is not None})
    return t[0] if len(t) == 1 else f"{t[0]} to {t[-1]}"


def order_of(composites):
    return sorted(composites, key=composites.get, reverse=True)


def composites(reading="M"):
    """{product: composite by the rules, or None where the reading does not exist}"""
    out = {}
    for p, metrics in SCORES.items():
        c = sum(WEIGHTS[m] * s for m, (s, _) in metrics.items())
        if p != "OUSG":
            d = DEPEG[p, reading]
            c = None if d is None else c + W_DEPEG * (depeg_score(d) - metrics["maximum_observed_depeg"][0])
        out[p] = c
    return out


def rank_range(c, p):
    """'1', or '2 to 3' where a neighbour is less than RANK_LIMIT away, in the order of these composites"""
    near = [i for i, q in enumerate(order_of(c)) if abs(c[p] - c[q]) < RANK_LIMIT]
    return str(near[0] + 1) if len(near) == 1 else f"{near[0] + 1} to {near[-1] + 1}"


def rank_ranges(c):
    return {p: rank_range(c, p) for p in order_of(c)}


def sale_only(reading="M"):
    """{product: composite of a holder who can sell but cannot redeem with the issuer}"""
    out = composites(reading)
    for p in NEEDS_THE_ISSUER:
        if out[p] is not None:
            out[p] -= WEIGHTS["instant_redemption_availability"] * SCORES[p]["instant_redemption_availability"][0]
            out[p] -= WEIGHTS["liquidation_path_count"] * (SCORES[p]["liquidation_path_count"][0] - 1 / 3)
    return out


def with_usdg(depth, hours):
    """The composites with other scores in USDG's two cells"""
    c = composites()
    c["USDG"] += WEIGHTS["secondary_market_depth"] * (depth - SCORES["USDG"]["secondary_market_depth"][0])
    c["USDG"] += WEIGHTS["business_hours_coverage"] * (hours - SCORES["USDG"]["business_hours_coverage"][0])
    return c


def against_clii(c, borrowed=True):
    """(pairs in the order of their operators, too close to rank, turned round) and the last two by name. PYUSD has no row
    in data/clii_scores.csv. It borrows the score of USDG's issuer, and the pair of the two is then no comparison."""
    x = {r["product"]: number(r["clii"]) for r in load("clii_scores.csv")}
    if borrowed:
        x["PYUSD"] = x["USDG"]
    agree, close, turned = 0, [], []
    names = sorted(x, key=x.get, reverse=True)
    for i, hi in enumerate(names):
        for lo in names[i + 1:]:
            if x[hi] == x[lo]:
                continue
            if abs(c[hi] - c[lo]) < RANK_LIMIT:
                close.append(f"{hi} and {lo}")
            elif c[hi] < c[lo]:
                turned.append(f"{lo} above {hi}")
            else:
                agree += 1
    return (agree, len(close), len(turned)), close, turned


def past_falls(reading="M"):
    """One row for each pair of pegged products whose operators differ on the CLII: which of the two scores puts the smaller
    fall first. The score is the composite of the other seven metrics, their weights brought back to a sum of 1."""
    x = {r["product"]: number(r["clii"]) for r in load("clii_scores.csv") if r["product"] != "OUSG"}
    x["PYUSD"] = x["USDG"]
    c = composites()
    rest = {p: (c[p] - W_DEPEG * SCORES[p]["maximum_observed_depeg"][0]) / (1 - W_DEPEG) for p in x}
    names, rows = sorted(x, key=x.get, reverse=True), []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            fall_a, fall_b = DEPEG[a, reading], DEPEG[b, reading]
            if x[a] == x[b] or abs(fall_a - fall_b) < 1e-9:
                continue
            rows.append({"higher_on_the_clii": a, "lower_on_the_clii": b, "clii": f"{x[a]:.2f} and {x[b]:.2f}",
                         "score_without_depeg": f"{three(rest[a])} and {three(rest[b])}", "fall_pct": f"{100 * fall_a:.2f} and {100 * fall_b:.2f}",
                         "clii_puts_the_smaller_fall_first": "yes" if fall_a < fall_b else "no",
                         "score_puts_the_smaller_fall_first": "yes" if (rest[a] > rest[b]) == (fall_a < fall_b) else "no"})
    return rows


def pairs_apart_in_both(a, b):
    """[(higher in a, lower in a, same order in b)] for the pairs that are RANK_LIMIT or more apart in both"""
    out = []
    for i, p in enumerate(ORDER):
        for q in ORDER[i + 1:]:
            if abs(a[p] - a[q]) >= RANK_LIMIT and abs(b[p] - b[q]) >= RANK_LIMIT:
                hi, lo = (p, q) if a[p] > a[q] else (q, p)
                out.append((hi, lo, b[hi] > b[lo]))
    return out


def matrix_rows():
    rows = []
    for p in ORDER:
        for m in WEIGHTS:
            s, basis = SCORES[p][m]
            rows.append(
                {"product": p, "metric": m, "weight": f"{WEIGHTS[m]:.2f}",
                 "score": f"{s:.4f}", "basis": basis}
            )
    return rows


def reading_rows():
    rows = []
    for key, name in READINGS:
        c = composites(key)
        for p in ORDER:
            rows.append({"depeg_reading": name, "product": p, "composite": "" if c[p] is None else three(c[p]),
                         "tier": "" if c[p] is None else tier_of(c[p])})
    return rows


def assessment_rows():
    c, by = composites(), [composites(k) for k in FOUR]
    return [{"product": p, "composite": three(c[p]), "tier": tier_range([x[p] for x in by]), "assessment_versions_1_to_7": f"{ASSESSED[p]:.3f}",
             "tier_versions_1_to_7": ASSESSED_TIER[p], "difference": f"{float(three(c[p])) - ASSESSED[p]:+.3f}"} for p in ORDER]


def access_rows():
    """Table 7e: beside the composite of Table 7 that of a holder who can sell but cannot redeem with the issuer"""
    c, s = composites(), sale_only()
    by, by_sale = [composites(k) for k in FOUR], [sale_only(k) for k in FOUR]
    return [{"product": p, "composite": three(c[p]), "tier_range": tier_range([x[p] for x in by]), "composite_sale_only": three(s[p]),
             "tier_range_sale_only": tier_range([x[p] for x in by_sale]), "rank_sale_only": rank_range(s, p),
             "redeems_through": "the issuer" if p in NEEDS_THE_ISSUER else "a contract open to every address"} for p in ORDER]


COMPUTED = {
    "eligibility_per_metric_operationalized.csv": matrix_rows,
    "composites_by_depeg_reading.csv": reading_rows,
    "assessments_of_earlier_versions.csv": assessment_rows,
    "composites_by_holder_access.csv": access_rows,
    "past_falls_by_pair.csv": past_falls,
}


def write_csv(name):
    rows = COMPUTED[name]()
    path = os.path.join(DATA, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true",
                    help="regenerate the computed CSV files in data/ from the encoded rules")
    args = ap.parse_args()

    if args.write:
        for name in COMPUTED:
            print("wrote", write_csv(name))
        return

    failures = []

    # --- Check 1: weights on disk match Section 7.1 ---------------------------
    weight_rows = load("eligibility_metrics_weights.csv")
    disk_weights = {r["metric"]: number(r["weight"]) for r in weight_rows}
    if disk_weights != WEIGHTS or len(weight_rows) != len(WEIGHTS):
        failures.append(f"weights mismatch: disk {disk_weights} in {len(weight_rows)} rows vs encoded {WEIGHTS}")

    # --- Check 2: computed CSV files match the encoded rules ------------------
    for name, rows in COMPUTED.items():
        if load(name) != rows():
            failures.append(f"{name} does not match the encoded rules (rerun with --write after a deliberate rule change)")

    # --- Check 3: Matrix A scorecard shape ------------------------------------
    card = load("us_holder_design_scorecard.csv")
    if len(card) != 11:
        failures.append(f"us_holder_design_scorecard.csv has {len(card)} rows, expected 11")
    by_class = {}
    for r in card:
        by_class.setdefault(r["classification"], set()).add(r["product"])
    if by_class != SCORECARD_CLASSES:
        failures.append(f"scorecard class split {by_class} != stated 6/5/0 split {SCORECARD_CLASSES}")
    admits = {r["product"] for r in card if r["m4_geofencing_posture"].startswith("Allow-US")}
    us_issuer = {r["product"] for r in card if r["m3_jurisdiction"] == "US"}
    eligible = {r["product"] for r in card if "PPSI-eligible" in r["m5_legal_character"]}
    if admits != by_class.get("For US holders") or us_issuer != eligible or admits - us_issuer != {"USDS", "FRAX"}:
        failures.append(f"scorecard: M4 admits US holders of {sorted(admits)}, M3 has a US issuer for {sorted(us_issuer)}, M5 marks {sorted(eligible)}")

    # --- Check 4: Table 7 ------------------------------------------------------
    c, by = composites(), {k: composites(k) for k in FOUR}
    table7 = {r["product"]: r for r in load("collateral_eligibility.csv") if r["in_primary_analysis"] == "yes"}
    if order_of(c) != ORDER or list(table7) != ORDER:
        failures.append(f"order: computed {order_of(c)}, file {list(table7)}")
    for p in ORDER:
        want = (three(c[p]), tier_of(c[p]), tier_range([x[p] for x in by.values()]), rank_range(c, p))
        got = tuple(table7[p][k] for k in ("composite", "tier", "tier_range", "rank"))
        if got != want:
            failures.append(f"{p}: collateral_eligibility.csv has {got}, the rules give {want}")

    # --- Check 5: USDC against USDT on every reading --------------------------
    rest = {p: c[p] - W_DEPEG * SCORES[p]["maximum_observed_depeg"][0] for p in ("USDC", "USDT")}
    if rest["USDC"] - rest["USDT"] < W_DEPEG - 1e-9:
        failures.append(f"outside the depeg metric USDC is only {rest['USDC'] - rest['USDT']:.4f} above USDT")
    for key, name in READINGS:
        b = composites(key)
        if not b["USDC"] > b["USDT"]:
            failures.append(f"{name}: USDC {b['USDC']:.4f} is not above USDT {b['USDT']:.4f}")
    for r in load("depeg_readings.csv"):
        if r["reading"] == "M_three_years" and not WINDOW[0] <= r["when_utc"][:10] <= WINDOW[1]:
            failures.append(f"{r['product']}: the 3-year reading is of {r['when_utc']}, outside {WINDOW[0]} to {WINDOW[1]}")

    # --- Check 6: alternative readings ----------------------------------------
    battery, printed, moved, turned = [], rank_ranges(c), [], []
    for label, prod, metric, alt in SENSITIVITY_ALTERNATIVES:
        x = dict(c)
        x[prod] += WEIGHTS[metric] * (alt - SCORES[prod][metric][0])
        got, ranks = order_of(x), rank_ranges(x)
        battery.append((label, prod, x[prod], got == ORDER, got[3:6]))
        moved.append({p: ranks[p] for p in got if ranks[p] != printed[p]})
        turned += [(label, p, q) for p, q, same in pairs_apart_in_both(c, x) if not same]
        if got[:3] != ORDER[:3] or set(got[3:6]) != MIDDLE or got[6:] != ORDER[6:]:
            failures.append(f"reading [{label}]: {got}")
    lower = sorted(label for label, prod, value, _, _ in battery if tier_of(value) != tier_of(c[prod]))
    if len(battery) != 12 or len(lower) != 3:
        failures.append(f"{len(battery)} alternative readings, and {lower} change a tier; the manuscript says twelve and three")
    if sum(same for _, _, _, same, _ in battery) != 7:
        failures.append(f"{sum(same for _, _, _, same, _ in battery)} alternative readings keep the whole order; the manuscript says seven")
    counts = (sum(not m for m in moved), sum("DAI" in m for m in moved), sum("USDC" in m for m in moved),
              sum(m.get("PYUSD") == "2" and m.get("USDT") == "3" for m in moved))
    if counts != (KEEP_EVERY_RANK, DAI_NOT_ALONE, USDC_NOT_ALONE, PYUSD_AND_USDT_APART) or sum(counts) != len(battery):
        failures.append(f"ranks under the alternative readings (all kept, DAI not alone, USDC not alone, PYUSD and USDT apart): {counts}")
    equal = {p: sum(s for s, _ in m.values()) / len(m) for p, m in SCORES.items()}
    turned += [("eight equal weights", p, q) for p, q, same in pairs_apart_in_both(c, equal) if not same]
    if rank_ranges(equal) != EQUAL_WEIGHT_RANKS:
        failures.append(f"ranks with eight equal weights: {rank_ranges(equal)}")
    if turned:
        failures.append(f"pairs that are ranked in Table 7 and the other way round under an alternative reading: {turned}")

    # --- Check 7: tiers by reading --------------------------------------------
    moves = {(k, p): f"{tier_of(c[p])} to {tier_of(v)}" for k in ("P", "H", "T") for p, v in by[k].items()
             if v is not None and tier_of(v) != tier_of(c[p])}
    if moves != {("T", "USDe"): "B to C", ("T", "USDG"): "B to C"}:
        failures.append(f"tiers that change with the reading: {moves}")

    # --- Check 8: the assessments of earlier versions -------------------------
    both = pairs_apart_in_both(c, ASSESSED)
    differ = [(p, q) for p, q, same in both if not same]
    if len(both) != 21 or differ != [("USDG", "DAI")]:
        failures.append(f"{len(both)} pairs are apart in both columns and {differ} differ; the manuscript says 21 and USDG/DAI")
    gap = sum(abs(c[p] - ASSESSED[p]) for p in ORDER) / len(ORDER)

    # --- Check 9: a holder who cannot redeem with the issuer ------------------
    for r in access_rows():
        got = (r["composite_sale_only"], r["tier_range_sale_only"], r["rank_sale_only"])
        if got != SALE_ONLY[r["product"]]:
            failures.append(f"{r['product']} without the issuer: the rules give {got}, Table 7e has {SALE_ONLY[r['product']]}")

    quarter = sale_only()
    for p in SWAP_AT_A_QUARTER:
        quarter[p] += WEIGHTS["instant_redemption_availability"] * (0.25 - SCORES[p]["instant_redemption_availability"][0])
    for p, want in SWAP_AT_A_QUARTER.items():
        got = (three(quarter[p]), tier_of(quarter[p]), rank_range(quarter, p))
        if got != want:
            failures.append(f"{p} without the issuer and 0.25 for the swap: the rules give {got}, the manuscript {want}")

    # --- Check 10: USDG with both cells ----------------------------------------
    for (depth, hours), want in USDG_CELLS.items():
        x = with_usdg(depth, hours)
        got = (three(x["USDG"]), tier_of(x["USDG"]), rank_range(x, "USDG"))
        if got != want:
            failures.append(f"USDG with depth {depth} and hours {hours}: the rules give {got}, the manuscript {want}")
    parts = {m: WEIGHTS[m] * (SCORES["PYUSD"][m][0] - SCORES["USDG"][m][0]) for m in WEIGHTS}
    both_cells = parts["secondary_market_depth"] + parts["business_hours_coverage"]
    if (three(sum(parts.values())), three(both_cells)) != ("0.232", "0.195"):
        failures.append(f"PYUSD stands {sum(parts.values()):.4f} above USDG, {both_cells:.4f} of it on depth and hours")

    # --- Check 11: the operators' order against the products' order -----------
    orders = {"all fourteen": against_clii(c), "without PYUSD": against_clii(c, borrowed=False),
              "USDG's two cells open": against_clii(with_usdg(0.50, 1.00)), "a holder who can only sell": against_clii(sale_only())}
    for name, want in AGAINST_CLII.items():
        if orders[name][0] != want:
            failures.append(f"pairs with the CLII, {name}: {orders[name]}, the manuscript has {want}")

    # --- Check 12: past falls --------------------------------------------------
    falls = {}
    for key, _ in READINGS:
        rows_of = past_falls(key)
        first = [sum(r[k] == "yes" for r in rows_of) for k in ("clii_puts_the_smaller_fall_first", "score_puts_the_smaller_fall_first")]
        falls[key] = (len(rows_of), *first)
        differ_on = {(r["higher_on_the_clii"], r["lower_on_the_clii"]) for r in rows_of
                     if r["clii_puts_the_smaller_fall_first"] != r["score_puts_the_smaller_fall_first"]}
        if falls[key] != PAST_FALLS[key] or differ_on != {("USDG", "USDT")}:
            failures.append(f"past falls on {key}: {falls[key]} (pairs, CLII, score), and the two differ on {sorted(differ_on)}; the manuscript has {PAST_FALLS[key]} and USDG/USDT")

    # --- report ----------------------------------------------------------------
    print("A3 eligibility matrix: the scoring rules and the composites of Table 7")
    print(f"  depeg normalization: score = 1 - d/{DEPEG_CEILING} (a fixed scale)")
    print(f"  {'rank':7} {'product':8} {'composite':>9}  {'tier':7} | versions 1 to 7 (assessed): value, tier, difference")
    for r in assessment_rows():
        print(f"  {rank_range(c, r['product']):7} {r['product']:8} {c[r['product']]:>9.4f}  {r['tier']:7} | {r['assessment_versions_1_to_7']}  {r['tier_versions_1_to_7']}  {r['difference']}")
    print(f"  mean absolute difference {gap:.4f}; {len(both)} pairs are {RANK_LIMIT} or more apart in both columns, {len(both) - len(differ)} in the same order (Check 8)")
    print(f"  the closest calls of the ranking: PYUSD over USDT {c['PYUSD'] - c['USDT']:.4f}, USDG over DAI {c['USDG'] - c['DAI']:.4f}")
    print(f"  USDC over USDT outside the depeg metric (Check 5): {rest['USDC'] - rest['USDT']:.4f}")
    print("  composites by depeg reading (Table 7d):")
    for key, name in READINGS:
        b = composites(key)
        print(f"    {name:46} " + "  ".join(f"{p} {three(b[p]) if b[p] is not None else 'none'}" for p in ORDER))
    print("  tiers that change with the reading (Check 7): " + "; ".join(f"{p} {v} on {k}" for (k, p), v in moves.items()))
    print("  alternative readings (Check 6):")
    for (label, prod, value, same, middle), m in zip(battery, moved):
        print(f"    {'same order' if same else 'middle: ' + ', '.join(middle)} | {label}: {prod} {value:.4f} {tier_of(value)} | "
              + ("ranks as in Table 7" if not m else "ranks: " + ", ".join(f"{p} {r}" for p, r in m.items())))
    print(f"  of the twelve {counts[0]} leave every rank of Table 7; DAI shares a rank in {counts[1]} and USDC in {counts[2]}; PYUSD and USDT are ranked apart in {counts[3]}")
    print("  with eight equal weights: " + "  ".join(f"{p} {equal[p]:.3f} ({r})" for p, r in rank_ranges(equal).items()))
    low = {p: c[p] + WEIGHTS["instant_redemption_availability"] * (0.25 - SCORES[p]["instant_redemption_availability"][0]) for p in ("USDS", "DAI")}
    print("  not among the twelve, a score of 0.25 for the redemption of USDS and DAI: " + ", ".join(f"{p} {v:.4f} {tier_of(v)}" for p, v in low.items()))
    high = {p: c[p] + WEIGHTS["instant_redemption_availability"] * (0.75 - SCORES[p]["instant_redemption_availability"][0]) for p in ("USDS", "DAI")}
    print("  and with 0.75: " + ", ".join(f"{p} {v:.4f} {tier_of(v)}" for p, v in high.items()))
    print("  the scorecard (Check 3): M4 alone gives the classes of all eleven; US issuer and eligible under the Act: " + ", ".join(sorted(eligible)))
    print("  a holder who can sell but cannot redeem with the issuer (Check 9, Table 7e):")
    print("    " + "; ".join(f"{r['rank_sale_only']}: {r['product']} {r['composite_sale_only']} {r['tier_range_sale_only']}" for r in access_rows()))
    print("    with 0.25 for the swap of USDS and DAI into USDC: " + "; ".join(f"{rank_range(quarter, p)}: {p} {three(quarter[p])} {tier_of(quarter[p])}" for p in SWAP_AT_A_QUARTER))
    print(f"  PYUSD stands {sum(parts.values()):.4f} above USDG, {both_cells:.4f} of it ({100 * both_cells / sum(parts.values()):.0f} percent) on depth and hours (Check 10):")
    for (depth, hours), (value, letter, rank) in USDG_CELLS.items():
        print(f"    USDG with depth {depth:.2f} and hours {hours:.2f}: {value} {letter}, rank {rank}")
    print("  operators against products (Check 11): agree, too close, turned round")
    for name, (counts3, close, turned_round) in orders.items():
        print(f"    {name}: {counts3}; too close {', '.join(close) or 'none'}; turned round {', '.join(turned_round)}")
    print("  the smaller past fall first (Check 12), pairs / CLII / score without its depeg metric: "
          + "; ".join(f"{k} {n} / {a} / {b}" for k, (n, a, b) in falls.items()) + "; the one pair between them is USDG and USDT")
    if failures:
        print("\neligibility matrix acceptance test FAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\neligibility matrix acceptance test PASSED")


if __name__ == "__main__":
    main()
