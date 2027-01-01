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

`eligibility_matrix.py` computes the composites, tiers, and ranks of Table 7 from the encoded rules, checks the computed CSV files against those rules, checks the US-holder scorecard's 6 / 5 / 0 class split, compares USDC with USDT on every depeg reading, tests twelve alternative readings that the stated facts leave open, by the order of the composites and by the ranks that the limit of 0.05 allows, and sets the composites beside the assessments that versions 1 to 7 printed (on unrounded composites 21 pairs of products are 0.05 or more apart in both columns, and 20 stand in the same order). It also gives the composites of a holder who can sell but cannot redeem with the issuer (Table 7e), reads the two cells of USDG that rest on one missing fact together, sets the order of the operators on the CLII against the order of the products, with and without PYUSD, and counts how often the score without its depeg metric and the CLII put the smaller past fall first.

`verify.py` checks the same table from the data files alone, without the rules' code:

1. Composites. Each is recomputed from its eight cells and the weights.
2. Tier assignment. Each product's tier is a function of its composite and the Table 7 cutoffs (A at or above 0.70; B 0.60 to 0.70; C 0.50 to 0.60; D below 0.50). Every primary-set tier is recomputed from its composite and asserted against the published tier, and so are the tier ranges (where the depeg readings do not agree) and the shared ranks (composites less than 0.05 apart).
3. CLII ordering. The Section 3 CLII scores rank Circle > Paxos > Ondo > Tether > MakerDAO/Sky; the strict ordering is asserted.
4. Weight normalisation. The eight eligibility-metric weights sum to 1.0.
5. Figure 1. The coordinates that its script lists are the composites of Table 7 and the CLII scores. The script itself reads the seven points back from its drawing and stops when one of them is somewhere else.
6. Operators against products: 14 pairs, and 10 without PYUSD.
7. The composites of a holder who cannot redeem (Table 7e), from the same cells.
8. The share of USDC's reserve at one bank that Circle's report before the bank run of March 2023 allowed.
9. Past falls against the CLII and against the score without its depeg metric.

`joint_sensitivity.py` moves every weight and each of the 23 class values at once, by up to 0.05, and computes the exact lowest and highest composite of each product and the gaps that are left between the pairs that stand against the CLII.

`depeg_readings.py` checks the depeg readings against one-minute bars of the exchanges' own records (Kraken, Binance, and Bitstamp), volumes, days, and pairs included. The hourly CoinGecko prices behind reading M, the one that scores, are not in the package, so the values of M are given and not recomputed. The rule behind them and its history are in `NOTES.md`.

`usde_staked_share.py` checks the staked share of USDe (Finding 8) on the 773 days of its file, every day from February 18, 2024 to March 31, 2026, and can read each of these days again from an Ethereum archive node.

`psm_exits.py` reads what MakerDAO's Peg Stability Module paid out from February 1 to April 29, 2023, the way in which a holder of DAI leaves. It checks the 6,876 swaps of its file against the stock that the chain shows on each of the 88 days, and can read each of these days again from an Ethereum archive node.

`binding_categories.py` tries the binding categories of Table 2 on seven products outside the table, with the grades that the companion paper computes for all ten categories.

`figure1/A3_figure1_divergence_map.py` regenerates Figure 1 (the divergence map) deterministically.

`tests/test_wrong_data_is_refused.py` plants twenty-eight mistakes in copies of the package, one at a time. The checks have to refuse each, or, for an hour with a single traded minute, to leave it out and name it.

## Contents

```
replication/
  README.md            this file
  NOTES.md             methodology, weights, tier cutoffs, and the author-assessed boundaries
  LICENSE              MIT
  requirements.txt     matplotlib/numpy/pillow (figure only, Python >= 3.11; the checks need nothing)
  reproduce.sh         run the checks, then regenerate Figure 1
  eligibility_matrix.py  the scoring rules and the composites of Table 7 (rules + checks)
  verify.py            an independent check of Table 7 from the data files alone
  depeg_readings.py    the depeg readings against the exchanges' own records
  usde_staked_share.py  the staked share of USDe from Ethereum state
  psm_exits.py         what the Peg Stability Module paid out, February to April 2023
  binding_categories.py  the binding categories of Table 2 against the companion paper's verdicts
  joint_sensitivity.py  every weight and every class value moved at once
  usdc_depeg_dex_vwap.py  reproduces the SVB DEX VWAP trough in data/stress_events.csv (needs the A5 package's minute series)
  tests/
    test_wrong_data_is_refused.py    twenty-eight planted mistakes, each of which a check has to refuse or to leave out
  data/
    collateral_eligibility.csv       Table 7: ranks, composites, tiers, key limiters (+ 4 products that only versions 1 to 7 assessed)
    composites_by_depeg_reading.csv  the composites on each depeg reading (Table 7d)
    composites_by_holder_access.csv  the composites of a holder who can sell but cannot redeem with the issuer (Table 7e)
    joint_sensitivity.csv            the lowest and highest composites and gaps when all weights and class values move
    past_falls_by_pair.csv           nine pairs: which of the two scores puts the smaller past fall first
    assessments_of_earlier_versions.csv  the author's assessments that versions 1 to 7 printed, beside the composites (Table 7b)
    depeg_readings.csv               the depeg of each product: M (scores), P, H, T, the last three years, earlier versions (Table 7c)
    pooled_hours.csv                 the hour behind reading P, one line per listed pair
    index_faults.csv                 hours of CoinGecko's index that dollar pairs contradict (left out of M)
    usde_dollar_pools_2025-01-20.csv 48 swaps of USDe in two dollar pools, against the doubtful hour of its M
    exchange_minutes/                one-minute bars behind M, H and T and behind P of USDe (Kraken, Binance, Bitstamp)
    usde_staked_share.csv            USDe supply, USDe in the sUSDe contract, and sUSDe supply on 773 days
    psm_events_2023.csv              every swap of MakerDAO's module for USDC, February 1 to April 29, 2023
    psm_stock_2023.csv               the USDC that the module held at the last swap of each day, and its fee
    mvep_verdicts_companion.csv      the companion paper's computed grades, ten categories for fourteen products (Section 4.7)
    eligibility_metrics_weights.csv  the eight metrics and their weights (Section 7.1)
    clii_scores.csv                  the five CLII operator scores and attributes (Section 3)
    stress_events.csv                SVB March 2023 with Circle's reserve report before it, Circle pool March 2025, and the troughs of October 2018 and October 2025 (Sections 5-7)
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
python3 psm_exits.py                       # payments out of the Peg Stability Module; no install needed
python3 binding_categories.py              # Table 2 against the companion paper's verdicts; no install needed
python3 joint_sensitivity.py               # all weights and class values at once; no install needed
python3 usdc_depeg_dex_vwap.py FILE        # SVB DEX VWAP trough; FILE is data/usdc_minute_vwap.csv of https://github.com/CryptoZach/a5-svb-replication
python3 tests/test_wrong_data_is_refused.py # the checks refuse planted mistakes; no install needed (one of the twenty-eight is skipped without matplotlib)
python3 -m venv .venv && . .venv/bin/activate # for the figure, where the system manages its own Python
python3 -m pip install -r requirements.txt # for the figure
./reproduce.sh                             # all checks + regenerate Figure 1
```

`verify.py` prints `acceptance test PASSED`, `depeg_readings.py` prints `depeg readings check PASSED`, `eligibility_matrix.py` prints `eligibility matrix acceptance test PASSED`, `usde_staked_share.py` prints `staked share check PASSED`, `psm_exits.py` prints `exit through the module check PASSED`, `binding_categories.py` prints `binding categories check PASSED`, and `joint_sensitivity.py` prints `joint sensitivity check PASSED`; each exits 0 on success. A failing assertion means that the encoded data and the paper no longer agree.

`usdc_depeg_dex_vwap.py` prints `MATCH` and exits 0 when the sliding 60-minute trough it computes from the A5 package's minute series rounds to the row's 10.4 percent; it exits 1 on a mismatch and 2 when the minute file is missing, and it is not part of `reproduce.sh`, which needs nothing outside this package. It reads March 10 to 13, 2023 only, and only hours with 60 different traded minutes.

The committed picture of Figure 1 was drawn with the pinned libraries and the font Liberation Serif (Debian package fonts-liberation 2.1.5). With both, the script gives the same file byte for byte. With another font or another version the points stay and the letter shapes differ.

## Provenance

Releases 1.0 and 1.0.1 correspond to versions 4 to 7 of the paper on SSRN (abstract 6483118), whose Table 7 held the author's assessments. Release 1.1.0 corresponds to version 8 (December 2026), whose Table 7 is computed by the rules. Release 1.1.1 corresponds to version 9 (December 2026). It changes no score of Table 7 and adds the checks that this version names; the figure script is a snapshot of the generator used for the Article, so a future revision may advance it ahead of this package. All figures and prose in this package use only ASCII hyphens (no em-dashes or en-dashes).

## Citation

Zukowski, Z. (2026). Seven Dollars: A Comparative Framework for Major Dollar-Denominated Digital Products. SSRN Working Paper 6483118. https://doi.org/10.2139/ssrn.6483118

## License

See `LICENSE` (MIT).
