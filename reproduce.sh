#!/usr/bin/env bash
#
# A3 Seven Dollars replication: run the reproducibility checks over the published
# scoring data, then regenerate Figure 1. Each script resolves its own paths from
# __file__, so this runs correctly from any working directory.
#
# Usage:
#   python3 -m pip install -r requirements.txt   # only needed for the figure
#   ./reproduce.sh
#
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "[1/5] verify.py  reproducibility checks (standard library only)"
echo "      Table 7 from the data files alone: composites, tiers, ranks; CLII ordering; weights; coordinates of Figure 1"
python3 "$HERE/verify.py"
echo

echo "[2/5] depeg_readings.py  depeg readings against the exchanges' own records (standard library only)"
python3 "$HERE/depeg_readings.py"
echo

echo "[3/5] eligibility_matrix.py  the scoring rules and the composites of Table 7 (standard library only)"
echo "      the 64 cells of Table 7a; twelve alternative readings; the assessments of earlier versions;"
echo "      every depeg reading of Table 7d"
python3 "$HERE/eligibility_matrix.py"
echo

echo "[4/5] usde_staked_share.py  staked share of USDe from Ethereum state (standard library only)"
python3 "$HERE/usde_staked_share.py"
echo

echo "[5/5] figure1  regenerate the divergence map (needs matplotlib, numpy, pillow)"
echo "      writes figure1/A3_figure1_divergence_map.png"
python3 "$HERE/figure1/A3_figure1_divergence_map.py"
echo

echo "Done. Checks passed and Figure 1 regenerated under figure1/."
echo "To confirm an exact figure reproduction, diff the regenerated PNG against the committed copy:"
echo "  git diff --stat figure1/A3_figure1_divergence_map.png   # expect no changes with the pinned stack"
