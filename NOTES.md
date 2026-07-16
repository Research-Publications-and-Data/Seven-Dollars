# A3 Seven Dollars: scoring methodology and boundaries

This note documents how the published scores in `data/` are constructed, and where the analysis rests on author judgment rather than mechanical computation. It is the honest boundary statement for the replication package.

## Collateral eligibility (Section 7)

Eight observable metrics, each scored 0 to 1, are combined into a weighted composite. The metrics and weights (`data/eligibility_metrics_weights.csv`):

| Metric | Weight |
|---|---|
| Secondary market depth | 0.20 |
| Instant redemption availability | 0.15 |
| Maximum observed depeg | 0.15 |
| Liquidation path count | 0.10 |
| Business-hours coverage | 0.10 |
| Transfer restriction model | 0.10 |
| Reserve / collateral transparency | 0.10 |
| Contagion independence | 0.10 |

Composite = the weighted sum of the eight metric scores. Tier cutoffs (`data/collateral_eligibility.csv`): A at or above 0.70; B 0.60 to 0.70; C 0.50 to 0.60; D below 0.50.

**Why the eight of-record per-metric values are not in this package.** The manuscript publishes the composite for each product (Table 7), not the eight underlying metric values. With eight unknown metric scores and a single published composite per product, the inputs cannot be recovered from the output, and this package does not invent them. What it encodes is exactly what the paper publishes: the composites, the weights, the tier cutoffs, and each product's binding "key limiter." If the author releases the underlying per-product scoring sheet, it can be added here and `verify.py` extended to recompute each composite from its inputs. The Section 7.3 operationalization below is a different object from that scoring sheet: it is a rule-based approximation from stated facts, clearly labeled as such, not a release of the original inputs.

## Per-metric operationalization (Section 7.3 exhibit; NOT the of-record derivation)

`eligibility_matrix.py` plus `data/eligibility_per_metric_operationalized.csv` implement the manuscript's Section 7.3 robustness exhibit. Epistemic status, stated bluntly:

- The published Table 7 composites are the author's per-product assessment and remain the of-record result. The mechanical composites here APPROXIMATE them; they do not re-derive them, and the per-metric values here are NOT the author's original inputs.
- Each of the eight metrics gets one explicit scoring rule grounded only in facts the manuscript states per product (stated DEX volumes and depth language; stated depeg magnitudes, normalized by 45 percent, the sample's largest stated depeg rounded up; stated exit-mechanism counts; attestation cadences; the Table 4 dependency map; stated key limiters). Every cell of the CSV carries its stated-fact basis and manuscript location.
- Back-fitting per-metric values to reproduce the exact published composites was explicitly rejected: it would present judgment as derivation.
- The one enforced assertion is ORDERING: the mechanical composites reproduce the published Table 7 rank ordering, with the published USDS/USDT tie (both 0.657) allowed to resolve in either order (mechanically it resolves USDT then USDS). Exact-value agreement is neither asserted nor claimed.
- The honest residuals (mechanical minus published): USDC +0.146, PYUSD +0.106, USDS -0.020, USDT +0.017, USDe -0.027, DAI -0.014, USDG +0.057, OUSG -0.008; mean absolute delta 0.049. The rules run generous at the top because stated operational concentrations the published scores discount (BNY single-custodian concentration; the PYUSD mint-control incident; the single-redemption-path limiter) have no quantified rule. One tier flips mechanically (USDe reads C at 0.577 against its published B at 0.604), consistent with the Limitations statement that USDe's CEX counterparty risk is a qualitative factor. The mechanical USDe-versus-DAI margin (0.002) is too thin to be meaningful; within the mid-table cluster the ordering is reproduced, not resolved.
- External consistency check: rolling the 2018 event off a 3-year depeg window lifts USDT's mechanical composite to 0.817, consistent with the manuscript's stated "approximately 0.80" robustness figure.

Regenerate the CSV after a deliberate rule change with `python3 eligibility_matrix.py --write`; the default invocation verifies the CSV against the encoded rules and runs all checks.

## US-holder design scorecard (Section 3.2 / Table 3a; real data)

`data/us_holder_design_scorecard.csv` is NOT an operationalization: it transcribes the author's May 2026 US-holder taxonomy memo, the five-marker (M1 KYC depth; M2 redemption channel; M3 jurisdiction; M4 geofencing posture; M5 legal-character) classification of the eleven-product sample. The class split is 5 For-US-holders (USDC, USDS, PYUSD, RLUSD, FRAX), 4 Offshore-targeted (USDT, USDe, USDY, USDM), 2 boundary cases (FDUSD, USD1). M4 assignments rest on ToS geographic-restriction language and stated distribution posture; empirical IP-block testing is deferred in the memo. `eligibility_matrix.py` checks the row count and the class split against the manuscript's stated bifurcation.

**What `verify.py` does check.** Tier assignment is a pure function of the composite and the cutoffs, so every primary-set tier is recomputed and asserted against the published tier. That confirms the tier column of Table 7 follows deterministically from the composites and the stated cutoffs.

**One boundary case (USDG).** USDG's composite is 0.495, published as Tier C, while the stated cutoff is "D below 0.50". 0.495 is fractionally below the C/D line, so on the exact cutoff it would read D. The paper's tier is reproduced by assigning tiers on the composite rounded to two decimals (0.495 rounds to 0.50, the C floor); `verify.py` does exactly this, and rounding to two decimals reproduces every other product's tier as well. This is a rounding-at-the-boundary case, not a scoring error; a future revision may want to state "tiers assigned on composites rounded to two decimals" (or widen the D cutoff wording) to make it explicit.

## CLII (Section 3)

The CLII (Control Layer Intensity Index) is developed and calibrated in the companion paper "Routing the Dollar" (Zukowski 2026b) and extended here to five operators (`data/clii_scores.csv`): Circle 0.92 (Tier 1), Paxos 0.83 (Tier 1), Ondo 0.61 (Tier 2), Tether 0.52 (Tier 2), MakerDAO/Sky 0.15 (Tier 3). `verify.py` asserts the strict ordering.

USDe (Ethena) is not CLII-scored: the paper assesses it qualitatively because whether the CLII applies as-is to the operator of a delta-neutral synthetic dollar, or needs a framework extension first, is left open (Section 3 scope boundary). This is why the divergence-map figure plots USDe with an open marker.

## Author-assessed inputs (Article Section 8, Limitations)

The paper states these boundaries directly, and they carry into this package:

- The CLII scores for Paxos and Ondo are author-assessed from publicly available information; they have not been validated against internal compliance documentation that may exist only under NDA.
- The eight eligibility-metric weights are author-assigned and reflect the author's assessment of metric importance for margin-collateral use cases; other institutional contexts (custodial acceptance, fund distribution, payment settlement) may weight differently.
- USDe's centralized-exchange counterparty risk is a qualitative factor, not a metric score.
- The DAI/USDS collateral composition is shifting as the Sky Protocol migration proceeds (USDS was 64.8 percent of combined DAI/USDS supply as of March 2026); current composition should be verified on-chain before any institutional decision.

## Robustness

USDT's composite (0.657, Tier B) is bound by the full-history maximum-depeg metric: its 42.7 percent 2018 depeg remains on the record. Under a 3-year rolling window USDT's depeg score recovers and its composite rises to approximately 0.80 (Tier A), flipping the USDC-over-USDT ordering. The full-history specification is retained as primary because eligibility decisions benefit from the longest available stress record; the 3-year window is the reported sensitivity.

## Reference-only products

Four products are scored but held out of the primary eight-product set (`in_primary_analysis=no` in `data/collateral_eligibility.csv`): USDY (0.335, included as a secured-note comparator), and GHO (0.441), crvUSD (0.518), and USD1 (0.518), which are excluded because they are issued by Tier-3 gateway protocols with circular dependencies the CLII does not capture, or (USD1) cannot be CLII-scored for lack of any public regulatory framework or attestation.

## Data provenance

The scoring inputs draw on operator filings, reserve attestations, on-chain holdings, Dune Analytics queries, and CoinGecko and Token Terminal market metrics, plus two production stress episodes (SVB March 2023; the Circle instant-redemption pool incident of March 27, 2025) and the Paxos within-operator natural experiment (BUSD wound down under an NYDFS order in February 2023 while PYUSD grew from 78 million to 3.9 billion dollars in 31 months under the same issuer and state regulator). The stress-event figures are in `data/stress_events.csv`; the Paxos series is in `data/within_operator_paxos.csv`.
