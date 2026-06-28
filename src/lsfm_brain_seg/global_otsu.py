from __future__ import annotations

import gc
import os
from typing import Dict

import numpy as np

from .thresholding import estimate_global_threshold
from .utils import load_volume_mmap, open_output_memmap, ram_gb, Timer


def segment_global_otsu(
    input_path: str,
    output_path: str,
    threshold: float | None = None,
    tile_rows: int = 128,
    flush_every: int = 5,
    start_z: int = 0,
) -> Dict[str, object]:
    """Global Otsu thresholding baseline: memory-safe global thresholding processed tile-by-tile."""
    timer = Timer()
    peak_ram = ram_gb()
    if threshold is None:
        threshold, th_info = estimate_global_threshold(input_path)
    else:
        th_info = {"threshold": float(threshold), "source": "user_supplied"}

    vol = load_volume_mmap(input_path)
    Z, H, W = vol.shape
    out = open_output_memmap(output_path, shape=vol.shape, start_z=start_z)

    for z in range(start_z, Z):
        for y0 in range(0, H, tile_rows):
            y1 = min(y0 + tile_rows, H)
            tile = vol[z, y0:y1, :]
            out[z, y0:y1, :] = (tile > threshold).astype(np.uint8)
            del tile

        if z % flush_every == 0:
            out.flush()
            gc.collect()

        if z % 10 == 0:
            peak_ram = max(peak_ram, ram_gb())
            print(f"Processed slice {z}/{Z} | RAM={ram_gb():.2f} GB | Peak={peak_ram:.2f} GB")

    out.flush()
    del out, vol
    gc.collect()
    return {
        "method": "global_otsu",
        "input_path": os.fspath(input_path),
        "output_path": os.fspath(output_path),
        "shape": [int(Z), int(H), int(W)],
        "threshold_info": th_info,
        "runtime_minutes": timer.minutes,
        "peak_ram_gb": peak_ram,
    }
