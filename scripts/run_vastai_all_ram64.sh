#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

bash "${SCRIPT_DIR}/run_vastai_ram64_global.sh"
bash "${SCRIPT_DIR}/run_vastai_ram64_coarse.sh"
bash "${SCRIPT_DIR}/run_vastai_ram64_watershed.sh"

python "${SCRIPT_DIR}/package_github_results.py" \
  --input "${INPUT:-/workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy}" \
  --output-dir "${OUTDIR:-/workspace/output}" \
  --slice-count "${SLICE_COUNT:-30}" \
  --include-all-methods
