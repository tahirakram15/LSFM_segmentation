from __future__ import annotations

import gc

import numpy as np
from scipy import ndimage as ndi


def largest_component_3d(binary: np.ndarray) -> np.ndarray:
    """Keep the largest connected component in a 3D binary volume."""
    labels, n = ndi.label(binary)
    if n == 0:
        return binary.astype(bool)
    counts = np.bincount(labels.ravel())
    counts[0] = 0
    largest = labels == int(counts.argmax())
    del labels, counts
    gc.collect()
    return largest.astype(bool)


def upscale_mask_nearest(mask_low: np.ndarray, target_shape: tuple[int, int], xy_factor: int) -> np.ndarray:
    """Upscale a low-resolution 2D binary mask to full-resolution shape."""
    H, W = target_shape
    full = np.repeat(np.repeat(mask_low, xy_factor, axis=0), xy_factor, axis=1)
    pad_h = H - full.shape[0]
    pad_w = W - full.shape[1]
    if pad_h > 0 or pad_w > 0:
        full = np.pad(full, ((0, max(0, pad_h)), (0, max(0, pad_w))), mode="edge")
    return full[:H, :W].astype(bool)


def clean_slice_2d(mask: np.ndarray, fill_holes: bool = True) -> np.ndarray:
    """Light 2D post-processing for a full-resolution slice."""
    mask = ndi.binary_closing(mask, structure=np.ones((3, 3), dtype=bool), iterations=1)
    if fill_holes:
        mask = ndi.binary_fill_holes(mask)
    return mask.astype(bool)
