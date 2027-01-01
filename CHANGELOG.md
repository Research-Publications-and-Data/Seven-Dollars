# Changelog

All notable changes to this replication package. Versions match the `CITATION.cff` version field.

## [1.1.1] (2027-01-01)

No score, tier, rank or composite of Table 7 changes. Table 7e is new. This release goes with version 9 of the paper on SSRN (December 2026) and adds the checks that its text names.

### Added

- Table 7e and `data/composites_by_holder_access.csv`: the composites of a holder who can sell but cannot redeem with the issuer. USDC (0.743) and PYUSD (0.710) stay in Tier A, USDT falls to B (0.698), USDe (0.576) and USDG (0.515) fall to C. DAI and USDS keep their scores, because their swap is a contract that any address can call. Of 14 pairs four then stand against the CLII, DAI above USDG among them.
- `eligibility_matrix.py`, Check 10: the two cells of USDG that rest on one missing fact, read together. With depth 0.50 and hours 1.00 it has 0.789, Tier A, and rank 3 to 4, too close to USDT to rank. They make 84 percent of its distance to PYUSD.
- `eligibility_matrix.py`, Check 11, and `verify.py`, Check 7: the order of the operators on the CLII against the order of the products. Of 14 pairs 10 agree, one is too close to rank and three are turned round. Without PYUSD, whose operator score is borrowed, it is 7, 0 and 3 of 10.
- `psm_exits.py` with `data/psm_events_2023.csv` and `data/psm_stock_2023.csv`: what the Peg Stability Module paid out from February 1 to April 29, 2023, the direction in which a holder of DAI leaves. 4,621.1 million USDC without a fee, at most 338.9 million in a day and 285.8 million in 60 minutes.
- `binding_categories.py` with `data/mvep_verdicts_companion.csv`: the binding categories of Table 2 on seven products outside the table. By the grades that the companion paper computes since December 30, 2026 they fail in 9 of 18 verdicts, the other categories in 16 of 42 (exact test, p = 0.41). On the four products that had no grade in print before the table it is 5 of 9 against 10 of 24. On the five of the table it is 6 of 17 against 15 of 33. A cell without a grade stays out of the count.
- `verify.py`, Check 9, and three rows of `data/stress_events.csv`: Circle's last reserve report before the bank run of March 2023 names seven banks and gives one sum for all of them. An equal split puts 2.9 percent of the reserve at Silicon Valley Bank, and 8 percent fits the report as well.
- `joint_sensitivity.py` with `data/joint_sensitivity.csv`: every weight and each of the 23 class values moves at once, by up to 0.05. The three pairs against the CLII keep their direction and at least two stay 0.05 or more apart. USDC (0.863 to 0.956) and PYUSD (0.773 to 0.916) stay in Tier A, and USDT runs from 0.693 to 0.892. USDC keeps the highest composite and OUSG the lowest.
- `eligibility_matrix.py`, Check 12, `verify.py`, Check 10, and `data/past_falls_by_pair.csv`: without its depeg metric the score puts the smaller past fall first in four of nine pairs, and the CLII in five. USDG and USDT make the difference.
- `eligibility_matrix.py`, Check 3: the geographic marker alone gives the classes of all eleven products of the scorecard.

### Changed

- `eligibility_matrix.py`, Check 6: the twelve alternative readings and the equal weights are also read by the ranking limit of 0.05, each on its own order. Five of the twelve leave every rank of Table 7. DAI shares a rank in four, USDC in one, and PYUSD and USDT are ranked apart in two. `NOTES.md` says both.
- `depeg_readings.py` prints readings H and P of USDe, and H of the other products, with 60 minutes from any start beside the clock hour. USDe falls 20.8 percent instead of 15.4 on H (0.585) and 19.2 instead of 15.3 on P (0.590), and would be in Tier C on both. No other tier changes on H. `data/exchange_minutes/` has the minutes of all five USDe pairs of October 10, 2025 for it.
- The redemption score of DAI and USDS (0.50) names what supports it: the Peg Stability Module paid out 4.6 billion USDC (gross, 4.4 billion came in) from February 1 to April 29, 2023. The basis named the SVB days before, when the net flow ran the other way. The results for 0.25 (USDS 0.590, DAI 0.536) and 0.75 (0.665, 0.611) are printed.
- `data/usde_staked_share.csv` has every day from February 18, 2024 to March 31, 2026 (773 instead of 200). The range of 14.0 to 77.7 percent stays. `usde_staked_share.py` and `NOTES.md` say that 1.2256 USDe for one sUSDe is the contract's own rate. The option `--rpc` prints that rate.
- `NOTES.md`: the pooled price of USDe on October 10, 2025 comes from five pairs on two exchanges, Binance with 99.9 percent of the volume. The range of USDT's dollar pairs on May 13, 2021 is one of hourly averages. PYUSD's index hour is confirmed by a Kraken average of 0.9995. In the SVB run the lowest trade of USDC that reading T counts was 0.80526 dollars.
- `CITATION.cff`: the 10 to 16 percent of USDC during SVB are hourly measures.
- `CITATION.cff` no longer calls the direction of contagion the reverse of what traditional finance usually assumes. In standard models a loss runs from an asset to its holder, and that is the direction found here.
- `README.md` and `requirements.txt` name the address of the A5 package, a virtual environment, and the font of Figure 1.

### Fixed

- Checks that passed on wrong data refuse it now: a pooled volume or dollar amount that does not fit the minutes, a price file of another product, exchange or day, a scoring hour of USDe or USDS in which a listed pair traded, missing swaps, a number that is not finite, a day's volume put together from two days or smaller than the hour in the file, a reading outside its period, a metric or a cell that stands twice, a staked share that does not fit its balances, a day that is missing from the staking file, minutes that stand twice or lie outside March 10 to 13, 2023, and CLII tiers that do not fit the restriction scores of USDC and USDT.
- The script of Figure 1 reads the seven points back from its drawing. `verify.py` parses the list of coordinates, so a change of indentation raises no false alarm.
- `data/stress_events.csv`: the module held 1.98 billion USDC before SVB's announcement and 4.21 billion at its peak, by its own swaps, and not 2.1 and 4.1. `psm_exits.py` checks both.
- `reproduce.sh` also runs where the shell variable `CDPATH` is set.
- `tests/test_wrong_data_is_refused.py` is new.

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
