from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage as ndi

from .utils import ensure_parent, load_volume_mmap


def normalize_for_display(img: np.ndarray, p_low: float = 1, p_high: float = 99) -> np.ndarray:
    p1, p99 = np.percentile(img, [p_low, p_high])
    return np.clip((img - p1) / (p99 - p1 + 1e-8), 0, 1)


def save_overlay(volume_path: str, mask_path: str, z: int, output_path: str) -> None:
    """Save a full-resolution slice overlay with mask boundary."""
    vol = load_volume_mmap(volume_path)
    mask = load_volume_mmap(mask_path)
    img = np.asarray(vol[z], dtype=np.float32)
    m = mask[z] > 0
    boundary = m ^ ndi.binary_erosion(m)
    img_show = normalize_for_display(img)

    ensure_parent(output_path)
    plt.figure(figsize=(8, 8))
    plt.imshow(img_show, cmap="gray")
    plt.imshow(boundary, alpha=0.7)
    plt.title(f"Mask boundary overlay, z={z}")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close()


def save_area_plot(mask_path: str, output_path: str) -> None:
    """Save foreground area per slice plot."""
    mask = load_volume_mmap(mask_path)
    areas = np.array([np.count_nonzero(mask[z]) for z in range(mask.shape[0])], dtype=np.int64)
    ensure_parent(output_path)
    plt.figure(figsize=(12, 4))
    plt.plot(areas)
    plt.xlabel("Z slice")
    plt.ylabel("Foreground voxels")
    plt.title("Foreground area per slice")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Create overlay/area figures for LSFM segmentation outputs.")
    parser.add_argument("--input", required=True, help="Input 3D .npy volume")
    parser.add_argument("--mask", required=True, help="Binary 3D .npy mask")
    parser.add_argument("--out-dir", default="outputs/figures", help="Directory for figures")
    parser.add_argument("--slices", nargs="*", type=int, default=None, help="Z slices to plot. Default: 1/5, 1/3, 1/2, 2/3, 4/5.")
    args = parser.parse_args()

    vol = load_volume_mmap(args.input)
    Z = vol.shape[0]
    slices = args.slices or [Z // 5, Z // 3, Z // 2, 2 * Z // 3, 4 * Z // 5]
    out_dir = Path(args.out_dir)
    for z in slices:
        save_overlay(args.input, args.mask, int(z), str(out_dir / f"overlay_z{int(z):04d}.png"))
    save_area_plot(args.mask, str(out_dir / "foreground_area_per_slice.png"))
    print(f"Saved figures to: {out_dir}")


if __name__ == "__main__":
    main()
