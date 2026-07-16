# A3 Seven Dollars replication package

Self-contained data and code for "Seven Dollars: A Comparative Framework for Major Dollar-Denominated Digital Products" (manuscript of record on SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6483118).

Seven Dollars scores seven dollar-denominated digital products (USDC, USDT, USDG, PYUSD, DAI, USDe, OUSG) to show that operator regulation and product equivalence are separate dimensions: a heavily regulated operator is not a proxy for a resilient product. It extends the Control Layer Intensity Index (CLII, developed in the companion paper "Routing the Dollar") to five operators, and constructs an eight-metric collateral-eligibility framework.

## What this package is (and is not)

This is a comparative FRAMEWORK paper, not an econometric one. Its of-record analytical results are:

- the per-product collateral-eligibility COMPOSITE scores and tiers (Table 7), and
- the CLII operator scores (Section 3),

together with the supporting stress-event and within-operator data. This package encodes those published results as data, documents the scoring methodology, and provides deterministic checks plus the Figure 1 generator.

It does NOT reconstruct the eight underlying per-metric values behind each composite. Those are the author's per-product assessment developed in the Article and are not separately tabulated in the manuscript; with eight unknown metric values and one composite per product the system is underdetermined, so this package encodes what the paper publishes (the composites) rather than inventing the inputs. Several inputs are also explicitly author-assessed judgment (per the Article's Limitations: the CLII scores for Paxos and Ondo are author-assessed from public information; USDe's centralized-exchange counterparty risk is a qualitative factor, not a metric score). See `NOTES.md` for the full boundary.

What the package DOES additionally ship (July 2026, alongside the manuscript's Section 7.3 exhibit) is a clearly-labeled transparent OPERATIONALIZATION, which is a different thing from a reconstruction: `eligibility_matrix.py` encodes one explicit scoring rule per metric, grounded only in facts the manuscript states per product, and computes mechanical composites that reproduce the published rank ORDERING but not the exact published values. The per-product residual is the author's judgment and is printed, not hidden; the per-cell stated-fact bases are tabulated in `data/eligibility_per_metric_operationalized.csv`. The package also ships the Section 3.2 US-holder design scorecard (`data/us_holder_design_scorecard.csv`), which is real author-memo data (the five-marker, eleven-product classification matrix), not an operationalization.

## What is deterministically reproducible

`verify.py` checks the parts of the analysis that ARE a pure function of the published numbers:

1. Tier assignment. Each product's tier is a function of its composite and the Table 7 cutoffs (A at or above 0.70; B 0.60 to 0.70; C 0.50 to 0.60; D below 0.50). Every primary-set tier is recomputed from its composite and asserted against the published tier.
2. CLII ordering. The Section 3 CLII scores rank Circle > Paxos > Ondo > Tether > MakerDAO/Sky; the strict ordering is asserted.
3. Weight normalisation. The eight eligibility-metric weights sum to 1.0.

`eligibility_matrix.py` runs the Section 7.3 exhibit deterministically: it recomputes the mechanical composites from the encoded stated-fact rules, checks the operationalized CSV against those rules, checks the US-holder scorecard's 5 / 4 / 2 class split, asserts that the mechanical composites reproduce the published Table 7 rank ordering (the published USDS/USDT tie may resolve in either order), and prints the per-product mechanical-versus-published deltas rather than hiding them.

`figure1/A3_figure1_divergence_map.py` regenerates Figure 1 (the divergence map) deterministically.

## Contents

```
replication/
  README.md            this file
  NOTES.md             methodology, weights, tier cutoffs, and the author-assessed boundaries
  LICENSE              MIT
  requirements.txt     matplotlib/numpy/pillow (figure only; verify.py needs nothing)
  reproduce.sh         run the checks, then regenerate Figure 1
  verify.py            reproducibility checks over the published data
  eligibility_matrix.py  Section 7.3 exhibit: transparent per-metric operationalization (rules + checks)
  data/
    collateral_eligibility.csv       Table 7 composites, tiers, key limiters (+ 4 reference-only products)
    eligibility_metrics_weights.csv  the eight metrics and their weights (Section 7.1)
    clii_scores.csv                  the five CLII operator scores and attributes (Section 3)
    stress_events.csv                SVB March 2023 and Circle pool March 2025 event data (Sections 5-6)
    within_operator_paxos.csv        the Paxos BUSD/PYUSD natural experiment (Section 6.9)
    us_holder_design_scorecard.csv   Section 3.2 / Table 3a five-marker US-holder matrix (real memo data)
    eligibility_per_metric_operationalized.csv  Section 7.3 / Table 7a per-metric scores with per-cell stated-fact bases (operationalization, NOT the of-record derivation)
  figure1/
    A3_figure1_divergence_map.py     the Figure 1 generator (self-contained)
    A3_figure1_divergence_map.png    committed reference figure
    CAPTION.md                       figure caption and legend
```

## Reproduce

```
python3 verify.py                          # checks only; no install needed
python3 eligibility_matrix.py              # Section 7.3 exhibit checks; no install needed
python3 -m pip install -r requirements.txt # for the figure
./reproduce.sh                             # all checks + regenerate Figure 1
```

`verify.py` prints `acceptance test PASSED` and `eligibility_matrix.py` prints `eligibility matrix acceptance test PASSED`; each exits 0 on success. A failing assertion means the encoded data, not the paper, is wrong.

## Provenance

This package corresponds to the SSRN version of record (abstract 6483118). The data files transcribe the manuscript's published scores; the figure script is a snapshot of the generator used for the Article, so a future revision may advance it ahead of this package. All figures and prose in this package use only ASCII hyphens (no em-dashes or en-dashes).

## Citation

Zukowski, Z. (2026). Seven Dollars: A Comparative Framework for Major Dollar-Denominated Digital Products. SSRN Working Paper 6483118. https://doi.org/10.2139/ssrn.6483118

## License

See `LICENSE` (MIT).
