# A3 Seven Dollars: scoring methodology and boundaries

This note documents how the scores in `data/` are constructed, and where they rest on the author's judgment.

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

## The depeg rule (new in release 1.1.0)

Versions 1 to 7 of the paper took the full history of each product, without a floor for its size, and had no rule for the venue or the length of a depeg. USDT stood at 42.7 percent, dated to 2018. That is CoinGecko's low of March 2, 2015, a day with a market value of 144,046 dollars and a reported volume of 2 dollars. USDe stood at 0.75 percent, a reading whose day and source were not recorded. One rule now holds for every product with a peg.

**The rule.**

1. Period: from the first of 30 days in a row with a market value of 100 million dollars or more (CoinGecko, daily) to March 31, 2026. The first days are USDT May 27, 2017; USDC October 25, 2018; DAI January 24, 2020; PYUSD October 6, 2023; USDe January 5, 2024; USDS October 26, 2024; USDG February 19, 2025.
2. Reading M scores. It is the lowest hourly price of CoinGecko's index, which averages over exchanges by volume. Each point is a look at the turn of the hour, not an average over it.
3. An hour is a fault of the index, and the next lowest is taken, if a listed pair against US dollars traded in that hour or beside it and none averaged at most one cent above the index price (`data/index_faults.csv`). An hour in which no such pair traded stands and is marked as doubtful.
4. Three readings from the exchanges stand beside M. P is the lowest volume-weighted average of all listed pairs of a product together in one clock hour with 1 million dollars or more (`data/pooled_hours.csv`). H is the lowest average of one clock hour on one pair. T is the lowest single trade on one pair, and no print is left out. H and T count days on which the pair traded 1 million dollars or more.
5. Pairs: the 33 spot pairs of the seven products against USD, USDT, or USDC that five exchanges listed on December 24, 2026. Binance: DAI/USDT, USDC/USD, USDC/USDT, USDe/USDC, USDe/USDT, USDT/USD. Bitfinex: USDC/USD, USDC/USDT, USDT/USD. Bitstamp: PYUSD/USD, USDC/USD, USDC/USDT, USDG/USD, USDT/USD. Coinbase: DAI/USD, DAI/USDC, PYUSD/USD, USDS/USD, USDT/USD, USDT/USDC. Kraken: DAI/USD, DAI/USDT, PYUSD/USD, USDC/USD, USDC/USDT, USDe/USD, USDe/USDC, USDe/USDT, USDG/USD, USDG/USDC, USDG/USDT, USDS/USD, USDT/USD. Binance's USDS/USDT is an older token of the same name and is left out.
6. The score is 1 minus the fall divided by 45 percent, not below 0. That scale goes back to the 42.7 percent that the paper has dropped, rounded up. It stays so that scores remain comparable.
7. Two composites less than 0.05 apart are not ranked against each other. The limit was set from the mean gap between two ways of scoring the same products, the author's assessments and the rules (0.049 in release 1.0, 0.055 in a draft), and stays fixed, although that gap is 0.079 now.

**Why M scores.** The metric asks how far below a dollar a product could be sold in the market as a whole in its worst hour. P answers that best where exchange pairs exist, but it does not cover USDS, whose listed pairs never traded 1 million dollars in one hour. M covers all seven products on one basis. No tier changes between M, P, and H.

**How the rule came about.** A first correction on December 24, 2026 was uneven: it read two products on an exchange's lowest trade, left one at a press figure, and gave three products without a fall three different values. An independent reader showed that. The rule was then written down before any exchange price was read for it. The index data had been read hours before, and these falls were known: USDC on March 11, 2023 (0.805 on Bitstamp, 0.830 on Bitfinex, 0.874 and 0.869 on Kraken) and its prints of 0.20 and 0.76 on Binance; USDT at 0.85 on Kraken (October 15, 2018), 0.910 on Bitstamp (May 12, 2022), and about 4.2 percent on the index; DAI at 0.85 on Kraken and 0.858 on Coinbase (March 11, 2023); USDe at 0.65 and 0.627 on Binance (October 10, 2025) and 2.3 percent on the index. So the choice of M was not blind. The rule, its reasons, and its amendments are kept with their dates in the author's evidence folder `a3_one_depeg_rule_2026-12-24`.

**Amendments.** The first came before M was computed for any product: an hour in which none of the listed pairs traded stands and is marked. The second came after the results, when an independent recomputation found two faults in the calculation. (a) A pair quoted in USDT or USDC had confirmed an index hour through the index price of that token, which was itself wrong in that hour. On May 13, 2021, 00:00 UTC, the index had USDT at 0.958 and USDC at 0.962, while the dollar pairs of USDT traded between 1.0008 and 1.0012 on Bitfinex, Coinbase, and Kraken. On May 19, 2021, 13:00 UTC, it had USDC at 0.896, which made a price of 1.0027 USDC on Coinbase look like a fall of USDT by 10 percent. Now only dollar pairs confirm an index hour, and no price is converted through an index price that the token's own dollar pairs contradict. USDT's M is 3.1 percent (October 15, 2018) and not 4.2. (b) Minutes that two answers of an exchange had in common were counted twice. USDC's H is 15.7 percent and not 15.5. Reading P was added in the same step.

**Two doubtful hours.** USDe's M (January 20, 2025, 17:00 UTC, 2.3 percent) is probably a fault of the index. None of the listed pairs traded then, but 30 swaps for 11.9 million dollars in two dollar pools on Ethereum averaged 0.997 (`data/usde_dollar_pools_2025-01-20.csv`), and the index had PYUSD at 0.978 in the same hour while Kraken had it at par. Without that hour the reading is 1.1 percent (June 11, 2024), and USDe has 0.651. USDS's M (October 26, 2024, 10:00 UTC, 2.6 percent) has a 24-hour volume of 4,360 dollars in CoinGecko's record, between hours of 4.7 and 4.6 million. Without it the reading is 2.5 percent (November 17, 2024) and the composite the same. Its period also begins late, because CoinGecko records no market value before that day. The supply on Ethereum was 397 million on September 20, 2024, and on October 3, 2024 the index stood at 0.949. With that hour USDS has 0.620. No tier changes in any of these cases.

**What M does not show.** On October 10, 2025 the lowest hourly price of USDe in the index is 0.998, while the five exchanges together averaged 0.847 in the hour from 21:00 UTC (P, 15.3 percent). A fall that the exchanges show and the index misses is not added to M. Readings of about 1 percent or less (PYUSD, USDG, and all but USDS and USDe in the last three years) are the noise of the index, because a pair at par lies within one cent of them.

## The rules, and the composites of Table 7 (Section 7.3)

`eligibility_matrix.py` and `data/eligibility_per_metric_operationalized.csv` hold the rules and the 64 cells.

- Each of the eight metrics gets one rule grounded only in facts that the manuscript states (DEX volumes and depth language; the largest depeg under one rule, divided by 45 percent; exit-mechanism counts; attestation cadences; the Table 4 dependency map; key limiters). Every cell carries its basis and manuscript location.
- The facts put a product into a class and order the classes. The number that a class carries is a convention, held constant across products, and so are the weights. Another choice would give other composites. In the six metrics that use classes 11 of the 23 classes hold a single product, so recomputing the table repeats the author's sorting. The tier cutoffs, the 45 percent scale, and the ranking limit are conventions too.
- Two pairs stand right at the limit of 0.05: PYUSD and USDT are 0.0495 apart and not ranked, and USDG stands 0.05001 above DAI and is ranked.
- Both calls rest on unrounded depeg scores. From the two-decimal cells of Table 7a the first pair would be 0.0500 apart and the second 0.0495.
- For USDC and USDT the restriction score is read off the operator's CLII tier, so their composites share an input with the CLII.
- USDe, USDS, and USDG lie within 0.03 of each other, so the middle of the table is not resolved.
- Depeg readings (`data/composites_by_depeg_reading.csv`, Table 7d): USDC stays above USDT on every reading, because outside the depeg metric it is 0.150 higher, the whole weight of that metric.
- Alternative readings (Check 6): in all twelve USDC, PYUSD, and USDT keep the first three places in this order, DAI stays seventh, and OUSG last. Seven leave the whole order as it is; five move USDe, USDS, and USDG among themselves. Three lower a tier from B to C (USDe with 0.50 for its transparency or its hours, USDS with DAI's depeg). None changes a weight. With eight equal weights only USDe, USDS, and USDG change places.
- OUSG has no peg and takes the 0.50 midpoint. Its composite is 0.313, and 0.238 or 0.388 with a depeg score of 0 or 1.

Regenerate the computed CSV files after a deliberate rule change with `python3 eligibility_matrix.py --write`. Without the option the script checks them against the rules and runs all checks.

## The assessments of versions 1 to 7 (Table 7b)

Versions 1 to 7 printed the author's own per-product assessments as their Table 7. The metric values behind them were never published. With eight unknown scores and one composite per product they cannot be recovered, and this package does not invent them. They stand in `data/assessments_of_earlier_versions.csv`. Versions 3 to 7 also printed an earlier form of the rules as a robustness exhibit, so the author knew the assessments when writing the rules, and the agreement between the two is no independent check.

- Differences (this version minus the assessment): USDC +0.149, PYUSD +0.103, USDT +0.149, USDe +0.042, USDS -0.029, USDG +0.129, DAI -0.015, OUSG +0.018. The mean absolute difference is 0.079. USDT goes from Tier B to A and USDG from C to B. Earlier versions held USDG (0.495) in Tier C by the author's judgment, although the cutoff gives Tier D.
- 21 pairs of products are 0.05 or more apart in both columns, and 20 stand in the same order. The other pair is DAI and USDG.
- By the author's account the assessments discounted risks that no rule counts: USDC's single custodian (BNY), the PYUSD mint-control incident, USDC's single issuer path for redemption, and, for USDe, the exchanges that carry its hedges. No rule counts the quality of the reserves either.
- USDT was assessed on a depeg of 42.7 percent. On the 45 percent scale the change to 3.1 percent is worth 0.132 of its 0.149. USDe was assessed on 0.75 percent and on on-chain transparency only, although its custodians attest every month. USDC was assessed on 10.4 to 13 percent, and PYUSD's only stated deviation was 0.03 percent. For USDS, DAI, and USDG no version named the depeg behind the assessment.

## US-holder design scorecard (Section 3.2 / Table 3a; real data)

`data/us_holder_design_scorecard.csv` is NOT an operationalization: it transcribes the author's May 2026 US-holder taxonomy memo, the five-marker (M1 KYC depth; M2 redemption channel; M3 jurisdiction; M4 geofencing posture; M5 legal-character) classification of the eleven-product sample, with five rows corrected in December 2026 against the issuers' own documents. USDT's terms of February 26, 2026 bar US persons (M4). FDUSD's issuer has been a British Virgin Islands company since August 2025 (M3), and its white paper of that month says that the token is not for individuals or entities in the United States (M4) and will not be licensed under the GENIUS Act (M5), so its markers and its class changed. USDY's issuer has been a British Virgin Islands company since December 15, 2025 (M3). USDM's primary market closed on August 22, 2025 (M2), and it stays in the sample as a closed product. USD1 is issued by BitGo Bank & Trust, N.A., a national trust bank under OCC supervision, with monthly reserve reports examined by Crowe LLP, so its markers and its class changed. The class split is 6 For-US-holders (USDC, USDS, PYUSD, RLUSD, FRAX, USD1), 5 Offshore-targeted (USDT, USDe, FDUSD, USDY, USDM), and no boundary case. M4 assignments rest on ToS geographic-restriction language and stated distribution posture; empirical IP-block testing is deferred in the memo. `eligibility_matrix.py` checks the row count and the class split against the manuscript's stated bifurcation.

**What `verify.py` checks.** It starts from the data files and does not import the rules. It recomputes each composite of Table 7 from its eight cells and the weights, then the tiers from the composites and the cutoffs, the tier ranges from the four depeg readings, and the shared ranks from the limit of 0.05. It also compares the coordinates of Figure 1 with the data files.

## CLII (Section 3)

The CLII (Control Layer Intensity Index) is developed and calibrated in the companion paper "Routing the Dollar" (Zukowski 2026b) and extended here to five operators (`data/clii_scores.csv`): Circle 0.92 (Tier 1), Paxos 0.83 (Tier 1), Ondo 0.61 (Tier 2), Tether 0.52 (Tier 2), MakerDAO/Sky 0.15 (Tier 3). `verify.py` asserts the strict ordering.

USDe (Ethena) is not CLII-scored: its operator has no CLII score, because whether the CLII applies as-is to the operator of a delta-neutral synthetic dollar, or needs a framework extension first, is left open (Section 3 scope boundary). This is why the divergence-map figure plots USDe with an open marker.

## Author-assessed inputs (Article Section 8, Limitations)

The paper states these boundaries directly, and they carry into this package:

- The CLII scores for Paxos and Ondo are author-assessed from publicly available information; they have not been validated against internal compliance documentation that may exist only under NDA.
- The eight eligibility-metric weights are author-assigned and reflect the author's assessment of metric importance for margin-collateral use cases; other institutional contexts (custodial acceptance, fund distribution, payment settlement) may weight differently.
- USDe's composite does not count centralized-exchange counterparty risk, because no rule covers it. Its scoring depeg does not show October 10, 2025: on the pooled worst hour of that day the composite is 0.603, and on the worst trade 0.530.
- The DAI/USDS collateral composition is shifting as the Sky Protocol migration proceeds (USDS was 64.8 percent of combined DAI/USDS supply as of March 2026); current composition should be verified on-chain before any institutional decision.

## Robustness

USDT's composite (0.806, Tier A) carries its fall of October 15, 2018 (3.1 percent on M, 9.2 percent for an hour and 15 percent in one trade on Kraken). In a 3-year window ending at the March 31, 2026 data date it is 0.814. The same window drops USDC's March 2023 SVB depeg (it opens on April 1, 2023) and lifts USDC to 0.964, and USDC stays ahead of USDT on every reading (Check 5 of `eligibility_matrix.py`). The full-history specification, counted from the day a product has traded at scale, is retained as primary because eligibility decisions benefit from the longest available stress record; the 3-year window is the reported sensitivity.

## Reference-only products

Four products have only the assessment that versions 1 to 7 gave them, and no result rests on it (`in_primary_analysis=no` in `data/collateral_eligibility.csv`): USDY (0.335, a secured-note comparator), and GHO (0.441), crvUSD (0.518), and USD1 (0.518). The rules were applied to the primary set only. The last three are outside it because the paper does not state the facts that the rules need for them, among others the depeg on reading M (Section 7.2). USD1's assessment was set before its issuer's reserve reports were taken into account.

## Data provenance

The scoring inputs draw on operator filings, reserve attestations, on-chain holdings, Dune Analytics queries, and CoinGecko and Token Terminal market metrics, plus one production stress episode with contagion (SVB, March 2023), one constraint without it (the Circle instant-redemption pool on March 27, 2025), and the Paxos within-operator natural experiment (BUSD wound down under an NYDFS order in February 2023 while PYUSD grew from 44 million dollars at its first month-end, August 31, 2023, to 3.9 billion 31 months later under the same issuer). Earlier versions read DefiLlama's first value for PYUSD, which is 78 dollars, as millions. The stress-event figures are in `data/stress_events.csv`; the Paxos series is in `data/within_operator_paxos.csv`.

The SVB row `usdc_depeg_dex_vwap` of `data/stress_events.csv` (10.4 percent) is the trough of USDC's decentralized-exchange volume-weighted average price over a sliding 60-minute window during the SVB weekend. `usdc_depeg_dex_vwap.py` reproduces it from the A5 replication package's minute series (`data/usdc_minute_vwap.csv` there): $0.896473 for the window from 2023-03-11 07:25 UTC, a 10.35 percent depeg. The basis matters. Over clock-hour windows the same minutes bottom at $0.902599 (9.74 percent), and the lowest single minute is $0.8900 (11.00 percent). How the figure was first computed was not recorded, and the sliding-hour window is the basis that reproduces it.

The staked share of USDe (Finding 8) is USDe held by the sUSDe contract divided by USDe supply, read from Ethereum state: `data/usde_staked_share.csv`, checked by `usde_staked_share.py`. Earlier versions divided sUSDe tokens by USDe tokens. One sUSDe was worth 1.2256 USDe on March 31, 2026, so that ratio (49.1 percent) understated the share (60.2 percent).

Circle's revenue in `data/clii_scores.csv` is reserve income from its own filings (6,381 million dollars, January 2023 to March 2026). Earlier versions used a vendor's 5.05 billion. Tether's 13.59 billion is still that vendor's estimate. Tether's own releases report net profits of more than 30 billion dollars for the same months, so the paper rests its comparison on what Tether reports from Treasuries and repo for 2023 and 2024 (about 11 billion against Circle's 3.09).
