from __future__ import annotations

import gc
import os
from typing import Dict, Tuple

import numpy as np
from scipy import ndimage as ndi
from skimage.segmentation import watershed

from .downsample import block_average_2d, build_lowres_volume
from .coarse_to_fine import _clean_batch_to_uint8, build_fullres_priors_ram64
from .morphology import clean_slice_2d, largest_component_3d, upscale_mask_nearest
from .thresholding import otsu_threshold_from_array, robust_normalize
from .utils import ensure_parent, load_volume_mmap, open_output_memmap, ram_gb, Timer


def background_correct_lowres(low: np.ndarray, sigma_z: float = 1, sigma_y: float = 18, sigma_x: float = 18) -> Tuple[np.ndarray, Dict[str, float]]:
    """Background-corrected watershed stage 1: estimate and subtract a smooth low-resolution background field."""
    background = ndi.gaussian_filter(low, sigma=(sigma_z, sigma_y, sigma_x))
    corrected = low - background
    p_low, p_high = np.percentile(corrected, [1, 99.5])
    corrected_norm = robust_normalize(corrected, float(p_low), float(p_high))
    info = {
        "corr_p_low": float(p_low),
        "corr_p_high": float(p_high),
        "sigma_z": float(sigma_z),
        "sigma_y": float(sigma_y),
        "sigma_x": float(sigma_x),
    }
    del background, corrected
    gc.collect()
    return corrected_norm.astype(np.float32), info


def watershed_lowres_segmentation(
    corrected_norm: np.ndarray,
    fg_percentile: float = 88,
    bg_percentile: float = 35,
    border_width: int = 5,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Dict[str, float]]:
    """Background-corrected watershed stage 2: marker-based watershed on a corrected low-res volume."""
    smooth = ndi.gaussian_filter(corrected_norm, sigma=(1, 1, 1))
    gradient = ndi.gaussian_gradient_magnitude(smooth, sigma=(1, 1, 1))

    otsu_t = otsu_threshold_from_array(smooth)
    fg_t = np.percentile(smooth, fg_percentile)
    bg_t = np.percentile(smooth, bg_percentile)
    fg_seed_threshold = max(float(otsu_t), float(fg_t))

    fg_seed = smooth > fg_seed_threshold
    bg_seed = smooth < bg_t
    if border_width > 0:
        bg_seed[:, :border_width, :] = True
        bg_seed[:, -border_width:, :] = True
        bg_seed[:, :, :border_width] = True
        bg_seed[:, :, -border_width:] = True

    markers = np.zeros(smooth.shape, dtype=np.int16)
    markers[bg_seed] = 1
    markers[fg_seed] = 2
    labels = watershed(gradient, markers=markers)
    binary = labels == 2

    binary = ndi.binary_opening(binary, structure=np.ones((3, 3, 3), dtype=bool), iterations=1)
    binary = ndi.binary_closing(binary, structure=np.ones((3, 5, 5), dtype=bool), iterations=2)
    binary = ndi.binary_fill_holes(binary)
    binary = largest_component_3d(binary)
    inner = ndi.binary_erosion(binary, iterations=1)
    outer = ndi.binary_dilation(binary, iterations=2)

    info = {
        "otsu_threshold": float(otsu_t),
        "fg_seed_threshold": float(fg_seed_threshold),
        "bg_seed_threshold": float(bg_t),
        "fg_percentile": float(fg_percentile),
        "bg_percentile": float(bg_percentile),
        "coarse_ratio": float(binary.mean()),
        "inner_ratio": float(inner.mean()),
        "outer_ratio": float(outer.mean()),
    }
    del smooth, gradient, markers, labels, fg_seed, bg_seed
    gc.collect()
    return binary.astype(bool), inner.astype(bool), outer.astype(bool), info


def estimate_fullres_background_from_small(img: np.ndarray, xy_factor: int, sigma_small: float = 18) -> np.ndarray:
    """Approximate a full-resolution background field via low-res smoothing and nearest upscaling."""
    H, W = img.shape
    small = block_average_2d(img, xy_factor)
    bg_small = ndi.gaussian_filter(small, sigma=sigma_small)
    bg_full = np.repeat(np.repeat(bg_small, xy_factor, axis=0), xy_factor, axis=1)
    pad_h = H - bg_full.shape[0]
    pad_w = W - bg_full.shape[1]
    if pad_h > 0 or pad_w > 0:
        bg_full = np.pad(bg_full, ((0, max(0, pad_h)), (0, max(0, pad_w))), mode="edge")
    return bg_full[:H, :W].astype(np.float32)


def segment_fullres_watershed_refine(
    input_path: str,
    output_path: str,
    inner_mask: np.ndarray,
    outer_mask: np.ndarray,
    correction_info: Dict[str, float],
    watershed_info: Dict[str, float],
    z_factor: int,
    xy_factor: int,
    boundary_factor: float = 0.75,
    flush_every: int = 5,
    start_z: int = 0,
    fill_holes: bool = True,
) -> Dict[str, object]:
    """Background-corrected watershed stage 3: full-res boundary refinement after slice-wise background correction."""
    timer = Timer()
    peak_ram = ram_gb()
    vol = load_volume_mmap(input_path)
    Z, H, W = vol.shape
    out = open_output_memmap(output_path, shape=vol.shape, start_z=start_z)
    threshold = boundary_factor * watershed_info["fg_seed_threshold"]

    for z in range(start_z, Z):
        low_z = min(int(round(z / z_factor)), inner_mask.shape[0] - 1)
        inner_full = upscale_mask_nearest(inner_mask[low_z], (H, W), xy_factor)
        outer_full = upscale_mask_nearest(outer_mask[low_z], (H, W), xy_factor)
        boundary_zone = outer_full & (~inner_full)

        img = np.asarray(vol[z], dtype=np.float32)
        bg = estimate_fullres_background_from_small(img, xy_factor, sigma_small=correction_info["sigma_y"])
        corrected = img - bg
        norm = robust_normalize(corrected, correction_info["corr_p_low"], correction_info["corr_p_high"])

        final_slice = np.zeros((H, W), dtype=bool)
        final_slice[inner_full] = True
        final_slice[boundary_zone] = norm[boundary_zone] > threshold
        final_slice = clean_slice_2d(final_slice, fill_holes=fill_holes)
        out[z] = final_slice.astype(np.uint8)

        del inner_full, outer_full, boundary_zone, img, bg, corrected, norm, final_slice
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
        "stage": "watershed_fullres_refinement",
        "shape": [int(Z), int(H), int(W)],
        "runtime_minutes": timer.minutes,
        "peak_ram_gb": peak_ram,
        "boundary_factor": float(boundary_factor),
        "boundary_threshold_norm": float(threshold),
    }


def estimate_background_block_from_small_ram64(block: np.ndarray, xy_factor: int, sigma_small: float = 18) -> np.ndarray:
    """RAM64 batched background estimate via low-res 3D smoothing and full-res upscaling."""
    B, H, W = block.shape
    H_low = H // xy_factor
    W_low = W // xy_factor
    low = np.empty((B, H_low, W_low), dtype=np.float32)
    for i in range(B):
        low[i] = block_average_2d(block[i], xy_factor)
    bg_low = ndi.gaussian_filter(low, sigma=(1, sigma_small, sigma_small))
    bg_full = np.repeat(np.repeat(bg_low, xy_factor, axis=1), xy_factor, axis=2)
    pad_h = H - bg_full.shape[1]
    pad_w = W - bg_full.shape[2]
    if pad_h > 0 or pad_w > 0:
        bg_full = np.pad(bg_full, ((0, 0), (0, max(0, pad_h)), (0, max(0, pad_w))), mode="edge")
    return bg_full[:, :H, :W].astype(np.float32, copy=False)


def segment_fullres_watershed_refine_ram64(
    input_path: str,
    output_path: str,
    inner_mask: np.ndarray,
    outer_mask: np.ndarray,
    correction_info: Dict[str, float],
    watershed_info: Dict[str, float],
    z_factor: int,
    xy_factor: int,
    boundary_factor: float = 0.75,
    batch_slices: int = 16,
    workers: int = 8,
    start_z: int = 0,
    fill_holes: bool = True,
) -> Dict[str, object]:
    """RAM64 watershed refinement with full-res priors, batched correction, and in-memory output."""
    timer = Timer()
    peak_ram = ram_gb()
    vol_mmap = load_volume_mmap(input_path)
    print("RAM64: preloading full input volume into RAM")
    vol = np.array(vol_mmap, dtype=np.float32, copy=True)
    del vol_mmap
    Z, H, W = vol.shape
    batch_slices = max(1, int(batch_slices))
    threshold = boundary_factor * watershed_info["fg_seed_threshold"]

    print("RAM64 background watershed full-resolution refinement")
    inner_prior, outer_prior, prior_info = build_fullres_priors_ram64(
        inner_mask=inner_mask,
        outer_mask=outer_mask,
        target_shape=vol.shape,
        z_factor=z_factor,
        xy_factor=xy_factor,
    )
    peak_ram = max(peak_ram, prior_info["peak_ram_gb"], ram_gb())

    print("RAM64: allocating full in-memory watershed output mask")
    if start_z > 0 and os.path.exists(output_path):
        output_mask = np.asarray(np.load(output_path, mmap_mode="r", allow_pickle=False), dtype=np.uint8).copy()
        print(f"Loaded existing output into RAM for resume from z={start_z}")
    else:
        output_mask = np.zeros(vol.shape, dtype=np.uint8)
    peak_ram = max(peak_ram, ram_gb())

    for z0 in range(start_z, Z, batch_slices):
        z1 = min(z0 + batch_slices, Z)
        img_block = np.asarray(vol[z0:z1], dtype=np.float32)
        bg_block = estimate_background_block_from_small_ram64(
            img_block,
            xy_factor=xy_factor,
            sigma_small=correction_info["sigma_y"],
        )
        corrected = img_block - bg_block
        norm = robust_normalize(corrected, correction_info["corr_p_low"], correction_info["corr_p_high"])

        inner_block = inner_prior[z0:z1]
        outer_block = outer_prior[z0:z1]
        boundary_block = outer_block & (~inner_block)
        final_block = inner_block.copy()
        final_block[boundary_block] = norm[boundary_block] > threshold
        output_mask[z0:z1] = _clean_batch_to_uint8(final_block, fill_holes=fill_holes, workers=workers)
        del img_block, bg_block, corrected, norm, inner_block, outer_block, boundary_block, final_block
        gc.collect()
        peak_ram = max(peak_ram, ram_gb())
        print(f"Processed RAM64 watershed batch z={z0}:{z1}/{Z} | RAM={ram_gb():.2f} GB | Peak={peak_ram:.2f} GB")

    ensure_parent(output_path)
    np.save(output_path, output_mask)
    del output_mask, inner_prior, outer_prior, vol
    gc.collect()
    return {
        "stage": "ram64_watershed_fullres_refinement",
        "shape": [int(Z), int(H), int(W)],
        "runtime_minutes": timer.minutes,
        "peak_ram_gb": peak_ram,
        "boundary_factor": float(boundary_factor),
        "boundary_threshold_norm": float(threshold),
        "batch_slices": int(batch_slices),
        "workers": int(workers),
        "prior_info": prior_info,
        "ram64_strategy": "preload_full_input_in_memory_fullres_priors_batched_background_correction_in_memory_output",
    }


def segment_background_watershed(
    input_path: str,
    output_path: str,
    z_factor: int = 2,
    xy_factor: int = 8,
    boundary_factor: float = 0.75,
    fg_percentile: float = 88,
    bg_percentile: float = 35,
    flush_every: int = 5,
    start_z: int = 0,
    fill_holes: bool = True,
) -> Dict[str, object]:
    """Complete background-corrected watershed pipeline: background correction + watershed + full-res refinement."""
    overall = Timer()
    low, lowres_info = build_lowres_volume(input_path, z_factor=z_factor, xy_factor=xy_factor)
    corrected_norm, correction_info = background_correct_lowres(low)
    coarse, inner, outer, watershed_info = watershed_lowres_segmentation(
        corrected_norm, fg_percentile=fg_percentile, bg_percentile=bg_percentile
    )
    del low, corrected_norm, coarse
    gc.collect()
    fullres_info = segment_fullres_watershed_refine(
        input_path=input_path,
        output_path=output_path,
        inner_mask=inner,
        outer_mask=outer,
        correction_info=correction_info,
        watershed_info=watershed_info,
        z_factor=z_factor,
        xy_factor=xy_factor,
        boundary_factor=boundary_factor,
        flush_every=flush_every,
        start_z=start_z,
        fill_holes=fill_holes,
    )
    return {
        "method": "background_watershed",
        "input_path": os.fspath(input_path),
        "output_path": os.fspath(output_path),
        "lowres_info": lowres_info,
        "correction_info": correction_info,
        "watershed_info": watershed_info,
        "fullres_info": fullres_info,
        "total_runtime_minutes": overall.minutes,
    }


def segment_background_watershed_ram64(
    input_path: str,
    output_path: str,
    z_factor: int = 2,
    xy_factor: int = 8,
    boundary_factor: float = 0.75,
    fg_percentile: float = 88,
    bg_percentile: float = 35,
    batch_slices: int = 16,
    workers: int = 8,
    start_z: int = 0,
    fill_holes: bool = True,
) -> Dict[str, object]:
    """RAM64 background-corrected watershed pipeline with batched full-resolution refinement."""
    overall = Timer()
    low, lowres_info = build_lowres_volume(input_path, z_factor=z_factor, xy_factor=xy_factor)
    corrected_norm, correction_info = background_correct_lowres(low)
    coarse, inner, outer, watershed_info = watershed_lowres_segmentation(
        corrected_norm, fg_percentile=fg_percentile, bg_percentile=bg_percentile
    )
    del low, corrected_norm, coarse
    gc.collect()
    fullres_info = segment_fullres_watershed_refine_ram64(
        input_path=input_path,
        output_path=output_path,
        inner_mask=inner,
        outer_mask=outer,
        correction_info=correction_info,
        watershed_info=watershed_info,
        z_factor=z_factor,
        xy_factor=xy_factor,
        boundary_factor=boundary_factor,
        batch_slices=batch_slices,
        workers=workers,
        start_z=start_z,
        fill_holes=fill_holes,
    )
    return {
        "method": "background_watershed_ram64",
        "input_path": os.fspath(input_path),
        "output_path": os.fspath(output_path),
        "lowres_info": lowres_info,
        "correction_info": correction_info,
        "watershed_info": watershed_info,
        "fullres_info": fullres_info,
        "total_runtime_minutes": overall.minutes,
    }
