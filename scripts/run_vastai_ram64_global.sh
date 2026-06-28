#!/usr/bin/env bash
set -euo pipefail

INPUT="${INPUT:-/workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy}"
OUTDIR="${OUTDIR:-/workspace/output}"
LOGDIR="${LOGDIR:-${OUTDIR}/logs}"

mkdir -p "${OUTDIR}" "${LOGDIR}"

python -u -m lsfm_brain_seg \
  --input "${INPUT}" \
  --output "${OUTDIR}/mouse_brain_mask_global_otsu.npy" \
  --method global \
  --profile ram64 \
  --batch-slices "${BATCH_SLICES:-128}" \
  --workers "${WORKERS:-8}" \
  --tile-rows "${TILE_ROWS:-512}" \
  --flush-every "${FLUSH_EVERY:-10}" \
  --report "${OUTDIR}/global_otsu_report.json" \
  2> "${LOGDIR}/global_otsu.err.log" | tee "${LOGDIR}/global_otsu.log"
