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
HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

echo "[1/8] verify.py  reproducibility checks (standard library only)"
echo "      Table 7 from the data files alone: composites, tiers, ranks; CLII ordering; weights; coordinates of Figure 1"
python3 "$HERE/verify.py"
echo

echo "[2/8] depeg_readings.py  depeg readings against the exchanges' own records (standard library only)"
python3 "$HERE/depeg_readings.py"
echo

echo "[3/8] eligibility_matrix.py  the scoring rules and the composites of Table 7 (standard library only)"
echo "      the 64 cells of Table 7a; twelve alternative readings; the assessments of earlier versions;"
echo "      every depeg reading of Table 7d; the holder who cannot redeem (Table 7e); the operators' order"
python3 "$HERE/eligibility_matrix.py"
echo

echo "[4/8] usde_staked_share.py  staked share of USDe from Ethereum state (standard library only)"
python3 "$HERE/usde_staked_share.py"
echo

echo "[5/8] psm_exits.py  what the Peg Stability Module paid out, February to April 2023 (standard library only)"
python3 "$HERE/psm_exits.py"
echo

echo "[6/8] binding_categories.py  Table 2 against the companion paper's verdicts (standard library only)"
python3 "$HERE/binding_categories.py"
echo

echo "[7/8] joint_sensitivity.py  every weight and every class value moved at once (standard library only)"
python3 "$HERE/joint_sensitivity.py"
echo

echo "[8/8] figure1  regenerate the divergence map (needs matplotlib, numpy, pillow)"
echo "      writes figure1/A3_figure1_divergence_map.png"
python3 "$HERE/figure1/A3_figure1_divergence_map.py"
echo

echo "Done. Checks passed and Figure 1 regenerated under figure1/."
echo "To confirm an exact figure reproduction, diff the regenerated PNG against the committed copy:"
echo "  git diff --stat figure1/A3_figure1_divergence_map.png   # expect no changes with the pinned stack"
