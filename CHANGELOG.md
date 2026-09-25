# Changelog

All notable changes to this replication package. Versions match the `CITATION.cff` version field.

## [1.0.1] (2026-09-25)

### Fixed

- `eligibility_matrix.py` and `data/eligibility_per_metric_operationalized.csv`: the two PYUSD basis strings (instant redemption availability; maximum observed depeg) cited the October 2025 mint and burn evidence and the DEX VWAP within 0.03 percent of par as Section 6.8. In the SSRN v4 manuscript of record that evidence is in Section 6.7 (PYUSD: Operational Risk in Production), and Section 6.8 is the within-operator natural-experiments section, so both strings now cite S6.7. No score, weight, composite, tier or ordering changes; the acceptance test passes. The v1.0 tag, which the manuscript cites, keeps the old section pointers; its numbers are identical to this release's.

## [1.0] (2026-07-16)

Initial public release, published alongside the SSRN v4 manuscript of record (abstract 6483118).

### What ships

- `data/collateral_eligibility.csv`: the Table 7 published composites, tiers, and key limiters for the eight-product primary set, plus four reference-only products.
- `data/eligibility_metrics_weights.csv`: the eight Section 7.1 collateral-eligibility metrics and their weights.
- `data/clii_scores.csv`: the Section 3 Control Layer Intensity Index operator scores.
- `data/stress_events.csv` and `data/within_operator_paxos.csv`: the supporting stress-event and within-operator data.
- `data/us_holder_design_scorecard.csv`: the Section 3.2 / Table 3a five-marker, eleven-product US-holder classification matrix, transcribed from the author's May 2026 US-holder taxonomy memo.
- `data/eligibility_per_metric_operationalized.csv`: the Section 7.3 per-metric matrix, every cell carrying its stated-fact basis and manuscript location.
- `verify.py`: deterministic checks over the published data (tier assignment recomputed from composites and cutoffs; CLII strict ordering; weight normalisation).
- `eligibility_matrix.py`: the Section 7.3 exhibit, encoding one explicit scoring rule per metric grounded only in facts the manuscript states, recomputing the mechanical composites, checking the operationalized CSV against those rules, asserting that the mechanical composites reproduce the published Table 7 rank ordering, and printing the per-product mechanical-versus-published deltas.
- `figure1/A3_figure1_divergence_map.py` plus the committed reference PNG: deterministic regeneration of Figure 1.
- `reproduce.sh`: runs the checks, then regenerates Figure 1.
- `NOTES.md`: the methodology, weights, tier cutoffs, and the author-assessed boundary statement.

### Stated boundaries

- The package encodes what the manuscript publishes (the composites, weights, tier cutoffs, and key limiters). It does NOT reconstruct the eight of-record per-metric values behind each composite: with eight unknown inputs and one published composite per product the system is underdetermined, and the package does not invent them.
- The Section 7.3 operationalization is a rule-based approximation from stated facts, clearly labeled as such. It reproduces the published rank ORDERING, not the exact published values; the per-product residuals are the author's judgment and are printed rather than hidden (mean absolute delta 0.049).
- Several inputs are explicitly author-assessed judgment per the manuscript's Limitations: the CLII scores for Paxos and Ondo are author-assessed from public information, and USDe's centralized-exchange counterparty risk is a qualitative factor rather than a metric score.

Released as git tag v1.0; `CITATION.cff` version set to 1.0 and date-released 2026-07-16.
