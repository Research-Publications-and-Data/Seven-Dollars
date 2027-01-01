# Figure 1. The Divergence Map

Regulatory intensity (CLII) and collateral eligibility of seven dollar-denominated products. The x-axis is Regulatory Intensity (CLII, Section 3, scaled 0 to 1); the y-axis is Collateral Eligibility (the eight-metric composite, Section 7).

Marker shade encodes regulatory intensity (darker = more regulated). USDe is plotted with an open marker because its operator has no CLII score (Section 3).

Arrows mark the dependencies of Table 5:

- The heavy solid arrow, USDC to DAI, is the direct dependency on which contagion has been seen (SVB, March 2023): DAI holds USDC in its Peg Stability Module.
- The light solid arrows are direct dependencies on which no contagion has been seen so far: USDC to OUSG (OUSG's instant redemption pays USDC, in March 2025 through the BUIDL pool operated by Circle, and by Ondo's account a backup facility kept it open on March 27, 2025), and USDC, USDT, and PYUSD to USDe (USDe held all three as backing at the end of February 2026).
- The dashed arrow from DAI to OUSG is the INDIRECT shared-infrastructure link: the two share Ethereum settlement infrastructure rather than a direct holding (Scenario C, Section 5.3).
- The dashed grey diagonal marks equal values on the two scales. Both scales are conventions, so it is only a guide for the eye. USDC and PYUSD lie within 0.03 of it, USDT and DAI above it, and USDG and OUSG below it. Of the 14 pairs among the seven products whose operators differ on the CLII, 10 stand in the same order on eligibility, one (PYUSD and USDT) is too close to rank, and three stand in the opposite order. PYUSD is drawn at the CLII score of its operator, which the paper scores on the issuer of USDG.

`A3_figure1_divergence_map.py` is self-contained: it encodes the plotted CLII and eligibility coordinates directly (from `../data/clii_scores.csv` and `../data/collateral_eligibility.csv`) and renders the PNG deterministically. The dashed indirect link is drawn with a solid arrowhead that follows the same Bezier curve as its dashed shaft, from the point where the shaft ends. The script reads the seven points back from the drawing and compares them with the two data files.

Changed after release 1.0.1: the y-axis shows the composites that the rules of Section 7.3 compute (Table 7), no longer the author's assessments of earlier versions. The three links to USDe were added, one arrow style became two, and arrows, labels, and the title box were placed again around the new positions. Points less than 0.05 apart on the y-axis are not ranked against each other.
