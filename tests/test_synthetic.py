import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lsfm_brain_seg.coarse_to_fine import segment_coarse_to_fine
from lsfm_brain_seg.metrics import dice_score, mask_summary


def make_synthetic(path_vol: Path, path_ref: Path) -> None:
    Z, H, W = 20, 96, 96
    z, y, x = np.indices((Z, H, W))
    ellipsoid = ((z - Z / 2) / 7) ** 2 + ((y - H / 2) / 28) ** 2 + ((x - W / 2) / 32) ** 2 < 1
    rng = np.random.default_rng(42)
    volume = rng.normal(10, 2, size=(Z, H, W)).astype(np.float32)
    volume += ellipsoid.astype(np.float32) * 80
    np.save(path_vol, volume.astype(np.float32))
    np.save(path_ref, ellipsoid.astype(np.uint8))


def test_coarse_to_fine_on_synthetic(tmp_path):
    volume = tmp_path / "vol.npy"
    ref = tmp_path / "ref.npy"
    out = tmp_path / "mask.npy"
    cache = tmp_path / "cache.npz"
    make_synthetic(volume, ref)
    report = segment_coarse_to_fine(
        input_path=str(volume),
        output_path=str(out),
        cache_path=str(cache),
        z_factor=2,
        xy_factor=4,
        boundary_factor=0.75,
        flush_every=2,
    )
    summary = mask_summary(str(out))
    assert out.exists()
    assert cache.exists()
    assert tuple(summary["shape"]) == (20, 96, 96)
    assert summary["total_foreground_voxels"] > 0
    assert dice_score(str(out), str(ref)) > 0.50
    assert report["method"] == "coarse_to_fine"
