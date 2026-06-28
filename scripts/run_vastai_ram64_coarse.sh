#!/usr/bin/env bash
set -euo pipefail

INPUT="${INPUT:-/workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy}"
OUTDIR="${OUTDIR:-/workspace/output}"
LOGDIR="${LOGDIR:-${OUTDIR}/logs}"

mkdir -p "${OUTDIR}" "${LOGDIR}"

python -u -m lsfm_brain_seg \
  --input "${INPUT}" \
  --output "${OUTDIR}/mouse_brain_mask_coarse_to_fine.npy" \
  --cache "${OUTDIR}/coarse_to_fine_cache.npz" \
  --method coarse \
  --profile ram64 \
  --batch-slices "${BATCH_SLICES:-64}" \
  --workers "${WORKERS:-8}" \
  --z-factor "${Z_FACTOR:-2}" \
  --xy-factor "${XY_FACTOR:-8}" \
  --boundary-factor "${BOUNDARY_FACTOR:-0.75}" \
  --flush-every "${FLUSH_EVERY:-10}" \
  --report "${OUTDIR}/coarse_to_fine_report.json" \
  2> "${LOGDIR}/coarse_to_fine.err.log" | tee "${LOGDIR}/coarse_to_fine.log"
