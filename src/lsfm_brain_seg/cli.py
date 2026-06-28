from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from .coarse_to_fine import segment_coarse_to_fine
from .global_otsu import segment_global_otsu
from .metrics import mask_summary
from .utils import npy_metadata, write_json
from .watershed import segment_background_watershed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CPU-only full-resolution segmentation for large mouse brain LSFM .npy volumes."
    )
    parser.add_argument("--input", required=True, help="Input 3D NumPy volume path, shape (Z,H,W).")
    parser.add_argument("--output", required=True, help="Output binary mask path, .npy uint8 values {0,1}.")
    parser.add_argument("--method", choices=["coarse", "global", "watershed"], default="coarse", help="Segmentation method. Default: coarse, based on the coarse-to-fine 3D morphological refinement method.")
    parser.add_argument("--cache", default=None, help="Optional .npz cache for coarse masks.")
    parser.add_argument("--reuse-cache", action="store_true", help="Reuse existing coarse cache when possible.")
    parser.add_argument("--z-factor", type=int, default=2, help="Low-res Z downsampling factor.")
    parser.add_argument("--xy-factor", type=int, default=8, help="Low-res XY downsampling factor.")
    parser.add_argument("--boundary-factor", type=float, default=0.75, help="Boundary threshold relaxation factor.")
    parser.add_argument("--flush-every", type=int, default=5, help="Flush output memmap every N slices.")
    parser.add_argument("--start-z", type=int, default=0, help="Resume processing from this Z slice.")
    parser.add_argument("--tile-rows", type=int, default=128, help="Tile height for global Otsu method.")
    parser.add_argument("--fg-percentile", type=float, default=88, help="Foreground seed percentile for watershed method.")
    parser.add_argument("--bg-percentile", type=float, default=35, help="Background seed percentile for watershed method.")
    parser.add_argument("--report", default=None, help="Optional JSON report output path.")
    parser.add_argument("--copy-to", default=None, help="Optional final copy destination, e.g. Google Drive path.")
    parser.add_argument("--no-fill-holes", action="store_true", help="Disable 2D hole filling during full-res cleanup.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    print("Input metadata:", npy_metadata(args.input))

    if args.method == "global":
        report = segment_global_otsu(
            input_path=args.input,
            output_path=args.output,
            tile_rows=args.tile_rows,
            flush_every=args.flush_every,
            start_z=args.start_z,
        )
    elif args.method == "watershed":
        report = segment_background_watershed(
            input_path=args.input,
            output_path=args.output,
            z_factor=args.z_factor,
            xy_factor=args.xy_factor,
            boundary_factor=args.boundary_factor,
            fg_percentile=args.fg_percentile,
            bg_percentile=args.bg_percentile,
            flush_every=args.flush_every,
            start_z=args.start_z,
            fill_holes=not args.no_fill_holes,
        )
    else:
        report = segment_coarse_to_fine(
            input_path=args.input,
            output_path=args.output,
            cache_path=args.cache,
            z_factor=args.z_factor,
            xy_factor=args.xy_factor,
            boundary_factor=args.boundary_factor,
            flush_every=args.flush_every,
            start_z=args.start_z,
            reuse_cache=args.reuse_cache,
            fill_holes=not args.no_fill_holes,
        )

    report["mask_summary"] = mask_summary(args.output)

    if args.copy_to:
        Path(args.copy_to).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(args.output, args.copy_to)
        report["copied_to"] = args.copy_to

    if args.report:
        write_json(args.report, report)
        print(f"Saved report: {args.report}")

    print("Done.")
    print(report)


if __name__ == "__main__":
    main()
