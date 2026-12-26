# A3 Seven Dollars replication package

Self-contained data and code for "Seven Dollars: A Comparative Framework for Major Dollar-Denominated Digital Products" (manuscript of record on SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6483118).

Seven Dollars scores seven dollar-denominated digital products (USDC, USDT, USDG, PYUSD, DAI, USDe, OUSG) to show that operator regulation and product equivalence are separate dimensions: a heavily regulated operator is not a proxy for a resilient product. It extends the Control Layer Intensity Index (CLII, developed in the companion paper "Routing the Dollar") to five operators, and constructs an eight-metric collateral-eligibility framework.

## What this package is (and is not)

This is a comparative FRAMEWORK paper, not an econometric one. Its analytical results are:

- the collateral-eligibility COMPOSITES, tiers, and ranks of eight products (Table 7), and
- the CLII operator scores (Section 3),

together with the supporting stress-event and within-operator data.

**Table 7 can be recomputed.** `eligibility_matrix.py` holds one scoring rule per metric, grounded only in facts that the manuscript states, and computes the composites. `data/eligibility_per_metric_operationalized.csv` gives all 64 cells with the basis of each.

**What stays judgment.** The eight weights, the classes, and the value of each class are conventions that the author set. The facts put a product into a class; they do not give the number that a class carries. The rules count no concentration at a single custodian, no operational incident, no exchange counterparty risk, and no quality of the reserves. The CLII scores for Paxos and Ondo are author-assessed from public information. `NOTES.md` has the full boundary.

**What changed against releases 1.0 and 1.0.1.** Their Table 7 held the author's own per-product assessments. The metric values behind those were never published, so nobody could recompute them. They are kept for comparison in `data/assessments_of_earlier_versions.csv` and in Table 7b of the paper.

The package also ships the Section 3.2 US-holder design scorecard (`data/us_holder_design_scorecard.csv`), the five-marker, eleven-product classification matrix.

## What is deterministically reproducible

`eligibility_matrix.py` computes the composites, tiers, and ranks of Table 7 from the encoded rules, checks the computed CSV files against those rules, checks the US-holder scorecard's 6 / 5 / 0 class split, compares USDC with USDT on every depeg reading, tests twelve alternative readings that the stated facts leave open, and sets the composites beside the assessments that versions 1 to 7 printed (21 pairs of products are 0.05 or more apart in both columns, and 20 stand in the same order).

`verify.py` checks the same table from the data files alone, without the rules' code:

1. Composites. Each is recomputed from its eight cells and the weights.
2. Tier assignment. Each product's tier is a function of its composite and the Table 7 cutoffs (A at or above 0.70; B 0.60 to 0.70; C 0.50 to 0.60; D below 0.50). Every primary-set tier is recomputed from its composite and asserted against the published tier, and so are the tier ranges (where the depeg readings do not agree) and the shared ranks (composites less than 0.05 apart).
3. CLII ordering. The Section 3 CLII scores rank Circle > Paxos > Ondo > Tether > MakerDAO/Sky; the strict ordering is asserted.
4. Weight normalisation. The eight eligibility-metric weights sum to 1.0.
5. Figure 1. Its coordinates are the composites of Table 7 and the CLII scores.

`depeg_readings.py` checks the depeg readings against one-minute bars of the exchanges' own records (Kraken, Binance, and Bitstamp). The hourly CoinGecko prices behind reading M, the one that scores, are not in the package, so the values of M are given and not recomputed. The rule behind them and its history are in `NOTES.md`.

`usde_staked_share.py` checks the staked share of USDe (Finding 8) and can read any day again from an Ethereum archive node.

`figure1/A3_figure1_divergence_map.py` regenerates Figure 1 (the divergence map) deterministically.

## Contents

```
replication/
  README.md            this file
  NOTES.md             methodology, weights, tier cutoffs, and the author-assessed boundaries
  LICENSE              MIT
  requirements.txt     matplotlib/numpy/pillow (figure only; verify.py needs nothing)
  reproduce.sh         run the checks, then regenerate Figure 1
  eligibility_matrix.py  the scoring rules and the composites of Table 7 (rules + checks)
  verify.py            an independent check of Table 7 from the data files alone
  depeg_readings.py    the depeg readings against the exchanges' own records
  usde_staked_share.py  the staked share of USDe from Ethereum state
  usdc_depeg_dex_vwap.py  reproduces the SVB DEX VWAP trough in data/stress_events.csv (needs the A5 package's minute series)
  data/
    collateral_eligibility.csv       Table 7: ranks, composites, tiers, key limiters (+ 4 products that only versions 1 to 7 assessed)
    composites_by_depeg_reading.csv  the composites on each depeg reading (Table 7d)
    assessments_of_earlier_versions.csv  the author's assessments that versions 1 to 7 printed, beside the composites (Table 7b)
    depeg_readings.csv               the depeg of each product: M (scores), P, H, T, the last three years, earlier versions (Table 7c)
    pooled_hours.csv                 the hour behind reading P, one line per listed pair
    index_faults.csv                 hours of CoinGecko's index that dollar pairs contradict (left out of M)
    usde_dollar_pools_2025-01-20.csv 48 swaps of USDe in two dollar pools, against the doubtful hour of its M
    exchange_minutes/                one-minute bars behind M, H and T (Kraken, Binance, Bitstamp)
    usde_staked_share.csv            USDe supply, USDe in the sUSDe contract, and sUSDe supply on 200 days
    eligibility_metrics_weights.csv  the eight metrics and their weights (Section 7.1)
    clii_scores.csv                  the five CLII operator scores and attributes (Section 3)
    stress_events.csv                SVB March 2023, Circle pool March 2025, and the troughs of October 2018 and October 2025 (Sections 5-7)
    within_operator_paxos.csv        the Paxos BUSD/PYUSD natural experiment (Section 6.8)
    us_holder_design_scorecard.csv   Section 3.2 / Table 3a five-marker US-holder matrix (memo data, five rows corrected)
    eligibility_per_metric_operationalized.csv  Table 7a: the 64 cells behind Table 7, each with its stated-fact basis
  figure1/
    A3_figure1_divergence_map.py     the Figure 1 generator (self-contained)
    A3_figure1_divergence_map.png    committed reference figure
    CAPTION.md                       figure caption and legend
```

## Reproduce

```
python3 verify.py                          # Table 7 from the data files; no install needed
python3 depeg_readings.py                  # depeg readings against exchange records; no install needed
python3 eligibility_matrix.py              # the scoring rules and Table 7; no install needed
python3 usde_staked_share.py               # staked share of USDe; no install needed
python3 usdc_depeg_dex_vwap.py             # SVB DEX VWAP trough; reads ../../A5_svb_causal/replication/data/usdc_minute_vwap.csv
python3 -m pip install -r requirements.txt # for the figure
./reproduce.sh                             # all checks + regenerate Figure 1
```

`verify.py` prints `acceptance test PASSED`, `depeg_readings.py` prints `depeg readings check PASSED`, `eligibility_matrix.py` prints `eligibility matrix acceptance test PASSED`, and `usde_staked_share.py` prints `staked share check PASSED`; each exits 0 on success. A failing assertion means that the encoded data and the paper no longer agree.

`usdc_depeg_dex_vwap.py` prints `MATCH` and exits 0 when the sliding 60-minute trough it computes from the A5 package's minute series rounds to the row's 10.4 percent; it exits 1 on a mismatch and 2 when the minute file is missing, and it is not part of `reproduce.sh`, which needs nothing outside this package.

## Provenance

Releases 1.0 and 1.0.1 correspond to versions 4 to 7 of the paper on SSRN (abstract 6483118), whose Table 7 held the author's assessments. Release 1.1.0 corresponds to version 8 (December 2026), whose Table 7 is computed by the rules; the figure script is a snapshot of the generator used for the Article, so a future revision may advance it ahead of this package. All figures and prose in this package use only ASCII hyphens (no em-dashes or en-dashes).

## Citation

Zukowski, Z. (2026). Seven Dollars: A Comparative Framework for Major Dollar-Denominated Digital Products. SSRN Working Paper 6483118. https://doi.org/10.2139/ssrn.6483118

## License

See `LICENSE` (MIT).
