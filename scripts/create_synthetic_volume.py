#!/usr/bin/env python
"""Create a tiny synthetic 3D LSFM-like volume for testing the repository."""

from pathlib import Path

import numpy as np


def main() -> None:
    out_dir = Path("outputs/synthetic")
    out_dir.mkdir(parents=True, exist_ok=True)
    Z, H, W = 32, 128, 128
    z, y, x = np.indices((Z, H, W))
    ellipsoid = ((z - Z / 2) / 11) ** 2 + ((y - H / 2) / 42) ** 2 + ((x - W / 2) / 48) ** 2 < 1
    rng = np.random.default_rng(7)
    volume = rng.normal(15, 3, size=(Z, H, W)).astype(np.float32)
    volume += ellipsoid.astype(np.float32) * 80
    volume += (x / W).astype(np.float32) * 20
    np.save(out_dir / "synthetic_volume.npy", volume.astype(np.float32))
    np.save(out_dir / "synthetic_reference_mask.npy", ellipsoid.astype(np.uint8))
    print(f"Saved {out_dir / 'synthetic_volume.npy'}")
    print(f"Saved {out_dir / 'synthetic_reference_mask.npy'}")


if __name__ == "__main__":
    main()
