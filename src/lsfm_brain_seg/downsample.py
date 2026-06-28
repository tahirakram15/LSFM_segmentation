from __future__ import annotations

import gc
from typing import Tuple

import numpy as np

from .utils import load_volume_mmap, ram_gb, Timer


def block_average_2d(img: np.ndarray, xy_factor: int) -> np.ndarray:
    """Downsample a 2D image by non-overlapping block averaging."""
    H, W = img.shape
    H_low = H // xy_factor
    W_low = W // xy_factor
    H_crop = H_low * xy_factor
    W_crop = W_low * xy_factor
    img = np.asarray(img[:H_crop, :W_crop], dtype=np.float32)
    return img.reshape(H_low, xy_factor, W_low, xy_factor).mean(axis=(1, 3), dtype=np.float32)


def build_lowres_volume(
    input_path: str,
    z_factor: int = 2,
    xy_factor: int = 8,
) -> Tuple[np.ndarray, dict]:
    """Build a small 3D proxy volume from a large memmapped volume."""
    vol = load_volume_mmap(input_path)
    Z, H, W = vol.shape
    z_indices = list(range(0, Z, z_factor))
    H_low = H // xy_factor
    W_low = W // xy_factor
    low = np.empty((len(z_indices), H_low, W_low), dtype=np.float32)
    timer = Timer()

    print("Building low-resolution 3D volume...")
    print("Original shape:", vol.shape)
    print("Low-res shape:", low.shape)
    print(f"z_factor={z_factor}, xy_factor={xy_factor}")

    for i, z in enumerate(z_indices):
        low[i] = block_average_2d(vol[z], xy_factor)
        if i % 20 == 0:
            print(f"Built low-res slice {i}/{len(z_indices)} | RAM: {ram_gb():.2f} GB")

    info = {
        "z_factor": int(z_factor),
        "xy_factor": int(xy_factor),
        "lowres_shape": tuple(int(v) for v in low.shape),
        "lowres_runtime_minutes": timer.minutes,
    }
    del vol
    gc.collect()
    return low, info
