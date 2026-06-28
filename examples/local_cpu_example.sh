#!/usr/bin/env bash
set -e

python -m pip install -e .
python scripts/create_synthetic_volume.py

lsfm-segment \
  --input outputs/synthetic/synthetic_volume.npy \
  --output outputs/synthetic/synthetic_mask_coarse_to_fine.npy \
  --cache outputs/synthetic/synthetic_coarse_cache.npz \
  --method coarse \
  --z-factor 2 \
  --xy-factor 4 \
  --boundary-factor 0.75 \
  --report outputs/synthetic/synthetic_report.json

lsfm-overlay \
  --input outputs/synthetic/synthetic_volume.npy \
  --mask outputs/synthetic/synthetic_mask_coarse_to_fine.npy \
  --out-dir outputs/synthetic/figures
