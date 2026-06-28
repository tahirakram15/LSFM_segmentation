#!/usr/bin/env bash
set -euo pipefail

INPUT="${INPUT:-/workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy}"
OUTDIR="${OUTDIR:-/workspace/output}"
LOGDIR="${LOGDIR:-${OUTDIR}/logs}"

mkdir -p "${OUTDIR}" "${LOGDIR}"

python -u -m lsfm_brain_seg \
  --input "${INPUT}" \
  --output "${OUTDIR}/mouse_brain_mask_background_watershed.npy" \
  --method watershed \
  --profile ram64 \
  --batch-slices "${BATCH_SLICES:-32}" \
  --workers "${WORKERS:-8}" \
  --z-factor "${Z_FACTOR:-2}" \
  --xy-factor "${XY_FACTOR:-8}" \
  --boundary-factor "${BOUNDARY_FACTOR:-0.75}" \
  --fg-percentile "${FG_PERCENTILE:-88}" \
  --bg-percentile "${BG_PERCENTILE:-35}" \
  --flush-every "${FLUSH_EVERY:-10}" \
  --report "${OUTDIR}/background_watershed_report.json" \
  2> "${LOGDIR}/background_watershed.err.log" | tee "${LOGDIR}/background_watershed.log"
