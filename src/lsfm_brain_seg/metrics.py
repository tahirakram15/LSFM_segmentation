from __future__ import annotations

from typing import Dict, Iterable

import numpy as np
from scipy import ndimage as ndi

from .utils import load_volume_mmap


def mask_summary(mask_path: str, slices: Iterable[int] | None = None) -> Dict[str, object]:
    """Compute foreground counts and simple sanity metrics for a binary mask."""
    mask = load_volume_mmap(mask_path)
    Z, H, W = mask.shape
    areas = np.zeros(Z, dtype=np.int64)
    for z in range(Z):
        areas[z] = int(np.count_nonzero(mask[z]))
    if slices is None:
        slices = [0, Z // 4, Z // 2, 3 * Z // 4, Z - 1]
    selected = {int(z): int(np.count_nonzero(mask[int(z)])) for z in slices}
    return {
        "shape": [int(Z), int(H), int(W)],
        "dtype": str(mask.dtype),
        "total_foreground_voxels": int(areas.sum()),
        "mean_foreground_per_slice": float(areas.mean()),
        "min_foreground_per_slice": int(areas.min()),
        "max_foreground_per_slice": int(areas.max()),
        "mean_foreground_fraction_per_slice": float(areas.mean() / (H * W)),
        "selected_slice_counts": selected,
    }


def dice_score(mask_path: str, reference_path: str) -> float:
    """Compute Dice score against a reference mask, both stored as .npy volumes."""
    pred = load_volume_mmap(mask_path)
    ref = load_volume_mmap(reference_path)
    if pred.shape != ref.shape:
        raise ValueError(f"Shape mismatch: pred={pred.shape}, ref={ref.shape}")
    intersection = 0
    pred_sum = 0
    ref_sum = 0
    for z in range(pred.shape[0]):
        p = pred[z] > 0
        r = ref[z] > 0
        intersection += int(np.logical_and(p, r).sum())
        pred_sum += int(p.sum())
        ref_sum += int(r.sum())
    return float((2.0 * intersection) / max(pred_sum + ref_sum, 1))
