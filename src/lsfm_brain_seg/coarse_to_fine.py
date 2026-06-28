from __future__ import annotations

import gc
import os
from typing import Dict, Tuple

import numpy as np
from scipy import ndimage as ndi

from .downsample import build_lowres_volume
from .morphology import clean_slice_2d, largest_component_3d, upscale_mask_nearest
from .thresholding import otsu_threshold_from_array, robust_normalize
from .utils import ensure_parent, load_volume_mmap, open_output_memmap, ram_gb, Timer


def segment_lowres_3d(low: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Dict[str, float]]:
    """Coarse-to-fine stage 1: create coarse, inner and outer low-resolution masks."""
    print("Segmenting low-resolution 3D volume...")
    p_low, p_high = np.percentile(low, [1, 99.5])
    low_norm = robust_normalize(low, float(p_low), float(p_high))
    threshold_norm = otsu_threshold_from_array(low_norm)
    binary = low_norm > threshold_norm

    print(f"Initial low-res foreground ratio: {binary.mean():.4f}")
    binary = ndi.binary_opening(binary, structure=np.ones((3, 3, 3), dtype=bool), iterations=1)
    binary = ndi.binary_closing(binary, structure=np.ones((3, 5, 5), dtype=bool), iterations=2)
    binary = ndi.binary_fill_holes(binary)
    binary = largest_component_3d(binary)

    inner = ndi.binary_erosion(binary, iterations=1)
    outer = ndi.binary_dilation(binary, iterations=2)

    info = {
        "p_low": float(p_low),
        "p_high": float(p_high),
        "threshold_norm": float(threshold_norm),
        "coarse_ratio": float(binary.mean()),
        "inner_ratio": float(inner.mean()),
        "outer_ratio": float(outer.mean()),
    }
    print("Low-res segmentation info:", info)
    return binary.astype(bool), inner.astype(bool), outer.astype(bool), info


def save_coarse_cache(
    cache_path: str,
    coarse_mask: np.ndarray,
    inner_mask: np.ndarray,
    outer_mask: np.ndarray,
    coarse_info: Dict[str, float],
    lowres_info: Dict[str, object],
) -> None:
    ensure_parent(cache_path)
    np.savez_compressed(
        cache_path,
        coarse_mask=coarse_mask.astype(np.uint8),
        inner_mask=inner_mask.astype(np.uint8),
        outer_mask=outer_mask.astype(np.uint8),
        p_low=coarse_info["p_low"],
        p_high=coarse_info["p_high"],
        threshold_norm=coarse_info["threshold_norm"],
        z_factor=lowres_info["z_factor"],
        xy_factor=lowres_info["xy_factor"],
    )


def load_coarse_cache(cache_path: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Dict[str, float], Dict[str, int]]:
    cache = np.load(cache_path, allow_pickle=False)
    coarse_mask = cache["coarse_mask"].astype(bool)
    inner_mask = cache["inner_mask"].astype(bool)
    outer_mask = cache["outer_mask"].astype(bool)
    coarse_info = {
        "p_low": float(cache["p_low"]),
        "p_high": float(cache["p_high"]),
        "threshold_norm": float(cache["threshold_norm"]),
    }
    lowres_info = {"z_factor": int(cache["z_factor"]), "xy_factor": int(cache["xy_factor"])}
    return coarse_mask, inner_mask, outer_mask, coarse_info, lowres_info


def segment_fullres_from_coarse(
    input_path: str,
    output_path: str,
    inner_mask: np.ndarray,
    outer_mask: np.ndarray,
    coarse_info: Dict[str, float],
    z_factor: int,
    xy_factor: int,
    boundary_factor: float = 0.75,
    flush_every: int = 5,
    start_z: int = 0,
    fill_holes: bool = True,
) -> Dict[str, object]:
    """Coarse-to-fine stage 2: full-resolution writing using low-res masks as spatial priors."""
    timer = Timer()
    peak_ram = ram_gb()
    vol = load_volume_mmap(input_path)
    Z, H, W = vol.shape
    out = open_output_memmap(output_path, shape=vol.shape, start_z=start_z)

    p_low = coarse_info["p_low"]
    p_high = coarse_info["p_high"]
    threshold_norm = coarse_info["threshold_norm"]
    threshold_original = p_low + threshold_norm * (p_high - p_low)
    boundary_threshold = boundary_factor * threshold_original

    print("Full-resolution refinement")
    print(f"threshold_original={threshold_original:.4f}, boundary_threshold={boundary_threshold:.4f}")

    for z in range(start_z, Z):
        low_z = min(int(round(z / z_factor)), inner_mask.shape[0] - 1)
        inner_full = upscale_mask_nearest(inner_mask[low_z], (H, W), xy_factor)
        outer_full = upscale_mask_nearest(outer_mask[low_z], (H, W), xy_factor)
        boundary_zone = outer_full & (~inner_full)

        img = vol[z]
        final_slice = np.zeros((H, W), dtype=bool)
        final_slice[inner_full] = True
        final_slice[boundary_zone] = img[boundary_zone] > boundary_threshold
        final_slice = clean_slice_2d(final_slice, fill_holes=fill_holes)
        out[z] = final_slice.astype(np.uint8)

        del inner_full, outer_full, boundary_zone, final_slice, img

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
        "stage": "fullres_refinement",
        "shape": [int(Z), int(H), int(W)],
        "runtime_minutes": timer.minutes,
        "peak_ram_gb": peak_ram,
        "threshold_original": float(threshold_original),
        "boundary_threshold": float(boundary_threshold),
        "boundary_factor": float(boundary_factor),
    }


def segment_coarse_to_fine(
    input_path: str,
    output_path: str,
    cache_path: str | None = None,
    z_factor: int = 2,
    xy_factor: int = 8,
    boundary_factor: float = 0.75,
    flush_every: int = 5,
    start_z: int = 0,
    reuse_cache: bool = False,
    fill_holes: bool = True,
) -> Dict[str, object]:
    """Complete coarse-to-fine pipeline: low-resolution 3D mask plus full-resolution refinement."""
    overall = Timer()
    if reuse_cache and cache_path and os.path.exists(cache_path):
        print(f"Loading existing coarse cache: {cache_path}")
        coarse_mask, inner_mask, outer_mask, coarse_info, lowres_info = load_coarse_cache(cache_path)
        z_factor = lowres_info["z_factor"]
        xy_factor = lowres_info["xy_factor"]
        lowres_info = {**lowres_info, "loaded_from_cache": True}
    else:
        low, lowres_info = build_lowres_volume(input_path, z_factor=z_factor, xy_factor=xy_factor)
        coarse_mask, inner_mask, outer_mask, coarse_info = segment_lowres_3d(low)
        if cache_path:
            save_coarse_cache(cache_path, coarse_mask, inner_mask, outer_mask, coarse_info, lowres_info)
        del low, coarse_mask
        gc.collect()

    fullres_info = segment_fullres_from_coarse(
        input_path=input_path,
        output_path=output_path,
        inner_mask=inner_mask,
        outer_mask=outer_mask,
        coarse_info=coarse_info,
        z_factor=z_factor,
        xy_factor=xy_factor,
        boundary_factor=boundary_factor,
        flush_every=flush_every,
        start_z=start_z,
        fill_holes=fill_holes,
    )
    return {
        "method": "coarse_to_fine",
        "input_path": os.fspath(input_path),
        "output_path": os.fspath(output_path),
        "cache_path": os.fspath(cache_path) if cache_path else None,
        "lowres_info": lowres_info,
        "coarse_info": coarse_info,
        "fullres_info": fullres_info,
        "total_runtime_minutes": overall.minutes,
    }
