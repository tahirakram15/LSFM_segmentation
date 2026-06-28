from __future__ import annotations

import gc
import json
import os
import time
from pathlib import Path
from typing import Any, Dict

import numpy as np
import psutil


def ram_gb() -> float:
    """Return resident memory of the current process in GB."""
    return psutil.Process(os.getpid()).memory_info().rss / (1024 ** 3)


def file_size_gb(path: str | os.PathLike[str]) -> float:
    """Return file size in GB."""
    return Path(path).stat().st_size / (1024 ** 3)


def ensure_parent(path: str | os.PathLike[str]) -> None:
    """Create the parent directory for a path if it does not already exist."""
    parent = Path(path).expanduser().resolve().parent
    parent.mkdir(parents=True, exist_ok=True)


def load_volume_mmap(path: str | os.PathLike[str]) -> np.memmap:
    """Open a NumPy volume using memory mapping."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input volume not found: {path}")
    vol = np.load(path, mmap_mode="r", allow_pickle=False)
    if vol.ndim != 3:
        raise ValueError(f"Expected a 3D volume with shape (Z,H,W), got {vol.shape}")
    return vol


def open_output_memmap(path: str | os.PathLike[str], shape: tuple[int, int, int], start_z: int = 0) -> np.memmap:
    """Create or resume a uint8 NumPy output mask."""
    ensure_parent(path)
    path = Path(path)
    if start_z == 0 or not path.exists():
        return np.lib.format.open_memmap(path, mode="w+", dtype=np.uint8, shape=shape)
    return np.lib.format.open_memmap(path, mode="r+", dtype=np.uint8, shape=shape)


def write_json(path: str | os.PathLike[str], data: Dict[str, Any]) -> None:
    ensure_parent(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def npy_metadata(path: str | os.PathLike[str]) -> Dict[str, Any]:
    vol = load_volume_mmap(path)
    meta = {
        "path": str(path),
        "shape": tuple(int(v) for v in vol.shape),
        "dtype": str(vol.dtype),
        "file_size_gb": file_size_gb(path),
        "ram_gb": ram_gb(),
    }
    del vol
    gc.collect()
    return meta


class Timer:
    """Simple wall-clock timer."""

    def __init__(self) -> None:
        self.start_time = time.time()

    @property
    def seconds(self) -> float:
        return time.time() - self.start_time

    @property
    def minutes(self) -> float:
        return self.seconds / 60.0
