from __future__ import annotations

import gc
import os
from typing import Dict

import numpy as np

from .thresholding import estimate_global_threshold
from .utils import ensure_parent, load_volume_mmap, open_output_memmap, ram_gb, Timer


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


def segment_global_otsu_ram64(
    input_path: str,
    output_path: str,
    threshold: float | None = None,
    batch_slices: int = 64,
    flush_every: int = 10,
    start_z: int = 0,
) -> Dict[str, object]:
    """RAM64 global Otsu: dense threshold estimate plus batched full-volume output in RAM."""
    timer = Timer()
    peak_ram = ram_gb()
    if threshold is None:
        threshold, th_info = estimate_global_threshold(
            input_path,
            z_step=4,
            y_step=8,
            x_step=8,
            max_samples=20_000_000,
        )
        th_info = {**th_info, "sampling_mode": "ram64_dense"}
    else:
        th_info = {"threshold": float(threshold), "source": "user_supplied"}

    vol_mmap = load_volume_mmap(input_path)
    print("RAM64: preloading full input volume into RAM")
    vol = np.array(vol_mmap, dtype=np.float32, copy=True)
    del vol_mmap
    Z, H, W = vol.shape
    batch_slices = max(1, int(batch_slices))

    print("RAM64 global Otsu thresholding")
    print(f"Allocating in-memory output mask: shape={vol.shape}, dtype=uint8")
    if start_z > 0 and os.path.exists(output_path):
        output_mask = np.asarray(np.load(output_path, mmap_mode="r", allow_pickle=False), dtype=np.uint8).copy()
        print(f"Loaded existing output into RAM for resume from z={start_z}")
    else:
        output_mask = np.zeros(vol.shape, dtype=np.uint8)
    peak_ram = max(peak_ram, ram_gb())

    for z0 in range(start_z, Z, batch_slices):
        z1 = min(z0 + batch_slices, Z)
        block = np.asarray(vol[z0:z1], dtype=np.float32)
        output_mask[z0:z1] = (block > threshold).astype(np.uint8)
        del block
        if z0 % max(flush_every, 1) == 0:
            gc.collect()
        peak_ram = max(peak_ram, ram_gb())
        print(f"Processed batch z={z0}:{z1}/{Z} | RAM={ram_gb():.2f} GB | Peak={peak_ram:.2f} GB")

    ensure_parent(output_path)
    np.save(output_path, output_mask)
    del output_mask, vol
    gc.collect()
    return {
        "method": "global_otsu_ram64",
        "input_path": os.fspath(input_path),
        "output_path": os.fspath(output_path),
        "shape": [int(Z), int(H), int(W)],
        "threshold_info": th_info,
        "runtime_minutes": timer.minutes,
        "peak_ram_gb": peak_ram,
        "batch_slices": int(batch_slices),
        "ram64_strategy": "preload_full_input_dense_threshold_sampling_in_memory_output",
    }
