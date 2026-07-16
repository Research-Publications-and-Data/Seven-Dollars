# Figure 1. The Divergence Map

Regulatory intensity (CLII) and collateral eligibility diverge across seven dollar-denominated products. The x-axis is Regulatory Intensity (CLII, Section 3, scaled 0 to 1); the y-axis is Collateral Eligibility (the eight-metric composite, Section 7).

Marker shade encodes regulatory intensity (darker = more regulated). USDe is plotted with an open marker because its CLII is unscored (qualitative only; Section 3 scope boundary).

Arrows mark contagion dependencies confirmed during SVB (March 2023):

- Solid brown arrows are DIRECT contagion dependencies (a reserve or infrastructure holding of one product in another): USDC to DAI (DAI holds USDC in its Peg Stability Module) and USDC to OUSG (OUSG depends on the Circle-operated BUIDL instant-redemption pool).
- The dashed brown arrow from DAI to OUSG is the INDIRECT shared-infrastructure link: the two share Ethereum settlement infrastructure rather than a direct holding (Scenario C, Section 5.1).
- The dashed grey diagonal is the no-divergence expectation: it would imply regulation predicts equivalence. The empirical scatter shows it does not (USDC's high CLII coincided with the largest SVB-period depeg, while USDT held its peg despite a lower CLII score).

`A3_figure1_divergence_map.py` is self-contained: it encodes the plotted CLII and eligibility coordinates directly (from `../data/clii_scores.csv` and `../data/collateral_eligibility.csv`) and renders the PNG deterministically. The dashed indirect link is drawn with a solid arrowhead sampled from the same Bezier curve as its dashed shaft, so the shaft and head are tangent-continuous.
