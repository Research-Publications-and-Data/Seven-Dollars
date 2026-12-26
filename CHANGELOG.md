# Changelog

All notable changes to this replication package. Versions match the `CITATION.cff` version field.

## [1.1.0] (2026-12-25)

### Corrected (December 24, 2026): the paper's own depeg data, and what hung on them

Every composite changes, because Table 7 is another object now. This release goes with version 8 of the paper on SSRN (December 2026).

- **Table 7 is computed (December 25, 2026).** The rules of Section 7.3 give the composites, tiers, and ranks. Until release 1.0.1 Table 7 held the author's own assessments, which nobody could recompute, and the rules were a robustness exhibit beside them. The assessments stay in the new `data/assessments_of_earlier_versions.csv` (Table 7b). Composites, with the assessment in brackets: USDC 0.926 (0.777), PYUSD 0.856 (0.753), USDT 0.806 (0.657), USDe 0.646 (0.604), USDS 0.628 (0.657), USDG 0.624 (0.495), DAI 0.574 (0.589), OUSG 0.313 (0.295). USDT goes from Tier B to A and USDG from C to B.
- After two independent readings (no cell value changes): the rule for hours reads as it was applied (a market that trades around the clock scores 1.00; one whose only stated depth is near zero 0.25), a twelfth alternative reading tests USDe's hours, the bases no longer cite Table 7 for its own cells, the descriptions of four metrics follow the rules, and Table 7's key limiters name what costs a product most.
- After a third independent reading (no cell value changes): the count of pairs with the CLII leaves out the one that Table 7 does not rank, the bases for around-the-clock trading cite where the paper states it, and `README.md` says that the hourly prices behind reading M are not in the package.
- `eligibility_matrix.py` computes Table 7. `verify.py` checks it from the data files alone, without the rules' code: composites from the 64 cells, tiers, ranks, CLII, weights, Figure 1.

- **One depeg rule for every product with a peg**, with its reasons and its history in `NOTES.md`. The lowest hourly price of CoinGecko's index since a product has traded at scale scores (reading M). The worst hour of all listed pairs together (P), the worst hour on one exchange (H), and the worst single trade (T) stand beside it. Versions 1 to 7 took the full history without a floor for a product's size, and had no rule for the venue or the length.
- **USDT's depeg.** The 42.7 percent of versions 1 to 7 was dated to 2018. It is CoinGecko's low of March 2, 2015, when the token had a market value of 144,046 dollars and a reported volume of 2 dollars that day. Its reading is 3.1 percent (October 15, 2018).
- **USDe.** Its depeg is 2.3 percent and not 0.75, and its transparency is no longer scored as on-chain only, because its custodians attest every month.
- **USDC and PYUSD.** Their depeg is 12.2 percent (it was 13) and 1.0 percent (it was 0.03).
- Composites less than 0.05 apart share ranks, and a tier is a range where the readings disagree (USDe and USDG, B to C). `data/collateral_eligibility.csv` has the new column `tier_range`.
- `eligibility_matrix.py` and `data/eligibility_per_metric_operationalized.csv` (Table 7a): every product with a peg takes reading M, and no convention is left. Before, USDG had the midpoint, USDS full marks, and PYUSD 0.03 percent. USDe's transparency is 1.00 (it was 0.25), OUSG's contagion score is 0.50 (its instant redemptions continued on March 27, 2025; it was 0.25), and USDe's contagion score stays 0.50 for a new reason (it holds USDC, USDT, and PYUSD).
- New: `data/depeg_readings.csv`, `data/pooled_hours.csv`, `data/index_faults.csv`, `data/usde_dollar_pools_2025-01-20.csv`, `data/exchange_minutes/`, and `depeg_readings.py`, which checks them; `data/composites_by_depeg_reading.csv` (Table 7d).
- **Staked share of USDe.** `data/usde_staked_share.csv` and `usde_staked_share.py`: 60.2 percent on March 31, 2026, from 14.0 to 77.7 percent since February 2024. Versions 1 to 7 divided sUSDe tokens by USDe tokens (49 percent), and their range of 27 to 64 percent also left out the days with the lowest and highest shares.
- `data/us_holder_design_scorecard.csv`: USDT blocks US persons by its terms, FDUSD has been issued by a British Virgin Islands company since August 2025 and is not for users in the United States by its white paper (it was the boundary case and is now Offshore-targeted), USDY's issuer has been offshore since December 15, 2025, USDM's primary market closed on August 22, 2025, and USD1 is issued by an OCC-supervised national trust bank with monthly examined reports, which makes it a For-US-holders product. The class split is 6 / 5 / 0.
- `data/within_operator_paxos.csv`: PYUSD's launch supply of 78 million dollars was DefiLlama's first value, 78 dollars. The row now holds 44.376 million tokens at the first month-end, August 31, 2023.
- `data/clii_scores.csv`: Circle's revenue is reserve income from its own filings (6.381 billion dollars, not a vendor's 5.05 billion), its licenses are 46 states, DC, and Puerto Rico, and OUSG's fund is audited once a year. The column `cumulative_fees_usd_jan2023_mar2026` is now `revenue_usd_jan2023_mar2026`, with a source column.
- `data/stress_events.csv`: the Circle pool row says that instant OUSG redemptions continued. USDC's trough of March 2023 is given on three bases (10.4 percent on decentralized exchanges, 12.2 in the index, 15.7 in the worst hour on Bitstamp) and no longer as 13 percent. Troughs of October 2018 and October 2025 were added.
- `data/within_operator_paxos.csv`: PYUSD's composite is 0.856 and USDG's 0.624.
- `figure1/`: the vertical axis shows the computed composites, three links to USDe were added, the arrows were drawn again around the new positions, and the link on which contagion has been seen (USDC to DAI) is drawn heavier than the others. Rendered with the pinned stack on Linux, so its letter shapes differ slightly from the 1.0 picture.
- `NOTES.md`, `README.md`, `CITATION.cff` (abstract: one production event, not two), and `reproduce.sh` (five steps) follow.

### Fixed

- `data/stress_events.csv`: the SVB `usdc_depeg_dex_vwap` row (10.4 percent) named no sampling window, and nothing in the package produced it. Its note now names the window, a sliding 60-minute volume-weighted average, and the new `usdc_depeg_dex_vwap.py` reproduces the figure from the A5 package's minute series ($0.896473 for the window from 2023-03-11 07:25 UTC, 10.35 percent), against 9.74 percent over clock hours and 11.00 percent at the lowest minute. The value is unchanged. `README.md` and `NOTES.md` describe the script and the basis.
- `data/within_operator_paxos.csv`: the BUSD status row's note ("NYDFS mint-cease order, February 2023") carried an unquoted comma, so that row had six fields under the five-field header and pandas silently shifted every column of the file left by one. The note is now quoted; every row parses to the header's five fields and no value changes. Nothing in this package reads the file; it ships as supporting data.
- `README.md`: the data listing pointed `data/within_operator_paxos.csv` at Section 6.9. The v4 renumber moved the within-operator natural-experiments section to 6.8 (the renumber 1.0.1 corrected in two basis strings), so the listing now reads Section 6.8.
- `CITATION.cff`: `type: article` is not a value the declared `cff-version: 1.2.0` schema allows (it takes `software` or `dataset`); the file now reads `type: software`.

### Changed

- `figure1/A3_figure1_divergence_map.py`: the 1200 by 630 social-card crop is now written only when `A3_SOCIAL_OUT` names a path; before, every run (including `reproduce.sh`) also wrote it to `/tmp/A3_cover_social.png`, outside the package. Figure 1 itself, the file the package documents, is unchanged.
- `eligibility_matrix.py` and `data/eligibility_per_metric_operationalized.csv` (2026-09-29, commit e69639556b2a): three basis strings follow the manuscript's regulatory-fact corrections: PYUSD's transfer-restriction basis now names the Paxos trust charter "(NYDFS until the OCC national trust conversion)", PYUSD's reserve-transparency basis reads "trust-charter reserve segregation (NYDFS, then OCC)", and USDe's operator entity reads BVI, not Cayman. No score, weight, composite, tier or ordering changes. This entry records a change that reached the package without one.
- `eligibility_matrix.py`, `data/eligibility_per_metric_operationalized.csv` and `data/clii_scores.csv` (Tether correction pass, 2026-10-20): Tether's attestations are BDO reasonable-assurance engagements under ISAE 3000 (Revised), not limited assurance, and its issuer, Tether International, S.A. de C.V., relocated from the British Virgin Islands to El Salvador in January 2025. USDT's reserve-transparency and transfer-restriction basis strings and the Tether row of `clii_scores.csv` now say so; PYUSD's reserve-transparency basis names Withum and then KPMG (KPMG since February 2025). No score, weight, composite, tier or ordering changes; `verify.py` and `eligibility_matrix.py` both pass.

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
