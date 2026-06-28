from __future__ import annotations

import gc
from typing import Dict, Tuple

import numpy as np

from .utils import load_volume_mmap, ram_gb


def otsu_threshold_from_array(x: np.ndarray, bins: int = 512) -> float:
    """Compute an Otsu threshold from an array using a fixed-size histogram."""
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if x.size == 0:
        raise ValueError("No valid intensity values found for thresholding.")

    p1, p995 = np.percentile(x, [1, 99.5])
    if not np.isfinite(p1) or not np.isfinite(p995) or p995 <= p1:
        return float(np.median(x))

    x = np.clip(x, p1, p995)
    hist, bin_edges = np.histogram(x, bins=bins, range=(p1, p995))
    centers = (bin_edges[:-1] + bin_edges[1:]) / 2.0
    hist = hist.astype(np.float64)

    weight_bg = np.cumsum(hist)
    weight_fg = np.cumsum(hist[::-1])[::-1]
    mean_bg = np.cumsum(hist * centers) / np.maximum(weight_bg, 1)
    mean_fg = (np.cumsum((hist * centers)[::-1]) / np.maximum(weight_fg[::-1], 1))[::-1]

    variance = weight_bg[:-1] * weight_fg[1:] * (mean_bg[:-1] - mean_fg[1:]) ** 2
    return float(centers[:-1][int(np.argmax(variance))])


def robust_normalize(x: np.ndarray, p_low: float | None = None, p_high: float | None = None) -> np.ndarray:
    """Clip intensities to robust percentiles and normalize to [0, 1]."""
    x = x.astype(np.float32, copy=False)
    if p_low is None or p_high is None:
        p_low, p_high = np.percentile(x, [1, 99.5])
    x = np.clip(x, p_low, p_high)
    return (x - p_low) / (p_high - p_low + 1e-8)


def estimate_global_threshold(
    input_path: str,
    z_step: int = 16,
    y_step: int = 32,
    x_step: int = 32,
    max_samples: int = 2_000_000,
) -> Tuple[float, Dict[str, float]]:
    """Estimate a global Otsu threshold from sparse samples of a large memmapped volume."""
    vol = load_volume_mmap(input_path)
    Z, _, _ = vol.shape
    samples = []

    print("Sampling volume for global Otsu threshold estimation...")
    for z in range(0, Z, z_step):
        small = np.asarray(vol[z, ::y_step, ::x_step], dtype=np.float32).ravel()
        samples.append(small)
        if z % (z_step * 10) == 0:
            print(f"Sampled z={z}/{Z}, RAM={ram_gb():.2f} GB")

    sample = np.concatenate(samples)
    if sample.size > max_samples:
        step = int(np.ceil(sample.size / max_samples))
        sample = sample[::step]

    threshold = otsu_threshold_from_array(sample)
    info = {
        "threshold": float(threshold),
        "sample_voxels": int(sample.size),
        "z_step": int(z_step),
        "y_step": int(y_step),
        "x_step": int(x_step),
    }
    del vol, samples, sample
    gc.collect()
    return threshold, info
