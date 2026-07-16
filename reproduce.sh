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

echo "[1/3] verify.py  reproducibility checks (standard library only)"
echo "      tier = f(composite, cutoffs) reproduces Table 7; CLII ordering; weights sum to 1.0"
python3 "$HERE/verify.py"
echo

echo "[2/3] eligibility_matrix.py  Section 7.3 operationalization exhibit (standard library only)"
echo "      rule-based per-metric matrix; mechanical composites reproduce the published ORDERING (not the values)"
python3 "$HERE/eligibility_matrix.py"
echo

echo "[3/3] figure1  regenerate the divergence map (needs matplotlib, numpy, pillow)"
echo "      writes figure1/A3_figure1_divergence_map.png"
python3 "$HERE/figure1/A3_figure1_divergence_map.py"
echo

echo "Done. Checks passed and Figure 1 regenerated under figure1/."
echo "To confirm an exact figure reproduction, diff the regenerated PNG against the committed copy:"
echo "  git diff --stat figure1/A3_figure1_divergence_map.png   # expect no changes with the pinned stack"
