#!/usr/bin/env python
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi


METHODS = [
    {
        "key": "global_otsu",
        "label": "Global Otsu",
        "option": "global_otsu_thresholding_baseline",
        "mask_name": "mouse_brain_mask_global_otsu.npy",
        "report_name": "global_otsu_report.json",
        "color": np.array([0, 145, 255], dtype=np.float32),
    },
    {
        "key": "coarse_to_fine",
        "label": "Coarse-to-Fine",
        "option": "coarse_to_fine_3d_morphological_refinement",
        "mask_name": "mouse_brain_mask_coarse_to_fine.npy",
        "report_name": "coarse_to_fine_report.json",
        "color": np.array([0, 175, 90], dtype=np.float32),
    },
    {
        "key": "background_watershed",
        "label": "Background Watershed",
        "option": "background_corrected_marker_watershed",
        "mask_name": "mouse_brain_mask_background_watershed.npy",
        "report_name": "background_watershed_report.json",
        "color": np.array([245, 130, 0], dtype=np.float32),
    },
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Package LSFM segmentation outputs into GitHub-friendly PNG, CSV, and Markdown artifacts.")
    parser.add_argument("--input", required=True, help="Input volume .npy path used to render raw/overlay slices.")
    parser.add_argument("--output-dir", required=True, help="Directory containing method reports and masks.")
    parser.add_argument("--slice-count", type=int, default=30, help="Number of aligned z-slices to export.")
    parser.add_argument("--include-all-methods", action="store_true", help="Export all available method masks into output/qualitative_all_methods.")
    parser.add_argument("--max-overlay-side", type=int, default=1024, help="Maximum side length for per-slice overlay PNGs.")
    return parser.parse_args()


def normalize_slice(img: np.ndarray) -> np.ndarray:
    arr = np.asarray(img, dtype=np.float32)
    finite = np.isfinite(arr)
    if not finite.any():
        return np.zeros(arr.shape, dtype=np.uint8)
    p1, p99 = np.percentile(arr[finite], [1, 99])
    if not np.isfinite(p1) or not np.isfinite(p99) or p99 <= p1:
        p1, p99 = float(np.nanmin(arr)), float(np.nanmax(arr))
    arr = np.clip((arr - p1) / (p99 - p1 + 1e-8), 0, 1)
    return (arr * 255).astype(np.uint8)


def make_overlay(gray_u8: np.ndarray, mask_bool: np.ndarray, color: np.ndarray) -> Image.Image:
    rgb = np.stack([gray_u8, gray_u8, gray_u8], axis=-1).astype(np.float32)
    boundary = mask_bool ^ ndi.binary_erosion(mask_bool)
    fill = mask_bool & ~boundary
    rgb[fill] = rgb[fill] * 0.65 + color * 0.35
    rgb[boundary] = np.array([255, 0, 180], dtype=np.float32)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def choose_slices(mask: np.ndarray, slice_count: int) -> list[int]:
    z_count, h, w = mask.shape
    areas = np.array([int(np.count_nonzero(mask[z])) for z in range(z_count)], dtype=np.int64)
    meaningful = np.flatnonzero(areas >= max(1, int(0.01 * h * w)))
    if meaningful.size:
        start, end = int(meaningful[0]), int(meaningful[-1])
    else:
        nonzero = np.flatnonzero(areas > 0)
        start, end = (int(nonzero[0]), int(nonzero[-1])) if nonzero.size else (0, z_count - 1)
    slices = [int(round(v)) for v in np.linspace(start, end, slice_count)]
    seen: set[int] = set()
    unique: list[int] = []
    for z in slices:
        if z not in seen:
            unique.append(z)
            seen.add(z)
    z = start
    while len(unique) < slice_count and z <= end:
        if z not in seen:
            unique.append(z)
            seen.add(z)
        z += 1
    return sorted(unique[:slice_count])


def thumb(img: Image.Image, size: tuple[int, int], nearest: bool = False) -> Image.Image:
    out = img.convert("RGB")
    out.thumbnail(size, Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
    return out


def label_tile(img: Image.Image, label: str, tile_w: int, tile_h: int, font: ImageFont.ImageFont) -> Image.Image:
    tile = Image.new("RGB", (tile_w, tile_h + 30), "white")
    tile.paste(img, ((tile_w - img.width) // 2, 0))
    draw = ImageDraw.Draw(tile)
    draw.text((8, tile_h + 8), label, fill="black", font=font)
    return tile


def save_contact_sheet(paths: Iterable[Path], out_path: Path, title: str, columns: int, thumb_size: tuple[int, int], font: ImageFont.ImageFont) -> None:
    tiles = []
    for path in paths:
        img = Image.open(path).convert("RGB")
        img.thumbnail(thumb_size, Image.Resampling.LANCZOS)
        tile = Image.new("RGB", (thumb_size[0], thumb_size[1] + 28), "white")
        tile.paste(img, ((thumb_size[0] - img.width) // 2, 0))
        draw = ImageDraw.Draw(tile)
        draw.text((8, thumb_size[1] + 7), path.stem.replace("_", " "), fill="black", font=font)
        tiles.append(tile)
    rows = math.ceil(len(tiles) / columns) if tiles else 0
    sheet = Image.new("RGB", (columns * thumb_size[0], rows * (thumb_size[1] + 28) + 42), "white")
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 14), title, fill="black", font=font)
    for idx, tile in enumerate(tiles):
        x = (idx % columns) * thumb_size[0]
        y = 42 + (idx // columns) * (thumb_size[1] + 28)
        sheet.paste(tile, (x, y))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, optimize=True)


def quantize_review_pngs(paths: Iterable[Path]) -> None:
    for path in paths:
        img = Image.open(path).convert("RGB")
        img.quantize(colors=160, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)


def write_summary_csv(output_dir: Path, available_methods: list[dict]) -> None:
    summary_path = output_dir / "method_comparison_summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["method_option", "report_method", "runtime_minutes", "peak_ram_gb", "total_foreground_voxels", "mean_foreground_fraction_per_slice", "report_path", "mask_path"])
        for method in available_methods:
            report_path = output_dir / method["report_name"]
            if not report_path.exists():
                continue
            report = json.loads(report_path.read_text(encoding="utf-8"))
            runtime = report.get("total_runtime_minutes", report.get("runtime_minutes", ""))
            peak_ram = report.get("peak_ram_gb", report.get("fullres_info", {}).get("peak_ram_gb", ""))
            summary = report.get("mask_summary", {})
            writer.writerow([
                method["option"],
                report.get("method", method["key"]),
                f"{float(runtime):.3f}" if runtime != "" else "",
                f"{float(peak_ram):.3f}" if peak_ram != "" else "",
                summary.get("total_foreground_voxels", ""),
                f"{float(summary.get('mean_foreground_fraction_per_slice', 0.0)):.6f}" if summary else "",
                method["report_name"],
                method["mask_name"],
            ])


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    vol = np.load(input_path, mmap_mode="r")
    available = [method for method in METHODS if (output_dir / method["mask_name"]).exists()]
    if not available:
        raise FileNotFoundError(f"No known method masks found in {output_dir}")
    if not args.include_all_methods:
        available = available[:1]

    font = ImageFont.load_default()
    masks = {method["key"]: np.load(output_dir / method["mask_name"], mmap_mode="r") for method in available}
    slices = choose_slices(masks[available[0]["key"]], args.slice_count)
    qual_dir = output_dir / "qualitative_all_methods"
    comparison_dir = qual_dir / "comparisons"
    comparison_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    review_pngs: list[Path] = []
    method_paths = {method["key"]: {"masks": [], "overlays": [], "panels": []} for method in available}
    comparison_paths: list[Path] = []

    _, h, w = vol.shape
    for index, z in enumerate(slices, start=1):
        gray = normalize_slice(vol[z])
        raw = Image.fromarray(gray, mode="L")
        comparison_tiles = [label_tile(thumb(raw, (300, 352)), f"Raw z={z}", 300, 352, font)]
        row = {"index": index, "z_slice": z}

        for method in available:
            key = method["key"]
            method_dir = qual_dir / key
            for sub in ("masks", "overlays", "panels"):
                (method_dir / sub).mkdir(parents=True, exist_ok=True)
            mask_bool = np.asarray(masks[key][z]) > 0
            mask_img = Image.fromarray((mask_bool.astype(np.uint8) * 255), mode="L")
            overlay = make_overlay(gray, mask_bool, method["color"])

            mask_file = method_dir / "masks" / f"{key}_mask_z{z:04d}.png"
            overlay_file = method_dir / "overlays" / f"{key}_overlay_z{z:04d}.png"
            panel_file = method_dir / "panels" / f"{key}_panel_z{z:04d}.png"
            mask_img.save(mask_file, optimize=True)
            overlay_display = overlay.copy()
            overlay_display.thumbnail((args.max_overlay_side, args.max_overlay_side), Image.Resampling.LANCZOS)
            overlay_display.save(overlay_file, optimize=True)

            panel_parts = [
                label_tile(thumb(raw, (360, 424)), f"Raw z={z}", 360, 424, font),
                label_tile(thumb(mask_img, (360, 424), nearest=True), f"{method['label']} Mask", 360, 424, font),
                label_tile(thumb(overlay, (360, 424)), f"{method['label']} Overlay", 360, 424, font),
            ]
            panel = Image.new("RGB", (1080, 454), "white")
            for i, part in enumerate(panel_parts):
                panel.paste(part, (i * 360, 0))
            panel.save(panel_file, optimize=True)

            comparison_tiles.append(label_tile(thumb(overlay, (300, 352)), method["label"], 300, 352, font))
            method_paths[key]["masks"].append(mask_file)
            method_paths[key]["overlays"].append(overlay_file)
            method_paths[key]["panels"].append(panel_file)
            review_pngs.extend([overlay_file, panel_file])
            row[f"{key}_foreground_voxels"] = int(np.count_nonzero(mask_bool))
            row[f"{key}_foreground_fraction"] = f"{np.count_nonzero(mask_bool) / (h * w):.6f}"
            row[f"{key}_mask_png"] = mask_file.relative_to(output_dir).as_posix()
            row[f"{key}_overlay_png"] = overlay_file.relative_to(output_dir).as_posix()
            row[f"{key}_panel_png"] = panel_file.relative_to(output_dir).as_posix()

        comparison = Image.new("RGB", (300 * len(comparison_tiles), 382), "white")
        for i, tile in enumerate(comparison_tiles):
            comparison.paste(tile, (i * 300, 0))
        comparison_file = comparison_dir / f"all_methods_comparison_z{z:04d}.png"
        comparison.save(comparison_file, optimize=True)
        comparison_paths.append(comparison_file)
        review_pngs.append(comparison_file)
        row["comparison_png"] = comparison_file.relative_to(output_dir).as_posix()
        rows.append(row)

    index_path = qual_dir / "all_methods_qualitative_index.csv"
    with index_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    for method in available:
        key = method["key"]
        save_contact_sheet(method_paths[key]["panels"], qual_dir / key / f"{key}_panels_contact_sheet.png", f"{method['label']}: {len(slices)} panels", 3, (420, 190), font)
        save_contact_sheet(method_paths[key]["masks"], qual_dir / key / f"{key}_mask_contact_sheet.png", f"{method['label']}: {len(slices)} binary masks", 5, (280, 330), font)
        save_contact_sheet(method_paths[key]["overlays"], qual_dir / key / f"{key}_overlay_contact_sheet.png", f"{method['label']}: {len(slices)} overlays", 5, (280, 330), font)
        review_pngs.extend([
            qual_dir / key / f"{key}_panels_contact_sheet.png",
            qual_dir / key / f"{key}_overlay_contact_sheet.png",
        ])
    save_contact_sheet(comparison_paths, qual_dir / "all_methods_comparison_contact_sheet.png", f"All methods: aligned {len(slices)}-slice comparison", 2, (720, 230), font)
    review_pngs.append(qual_dir / "all_methods_comparison_contact_sheet.png")
    quantize_review_pngs(review_pngs)
    write_summary_csv(output_dir, available)

    readme = qual_dir / "README.md"
    method_list = "\n".join(f"- `{method['option']}`" for method in available)
    readme.write_text(
        f"""# All-Method Qualitative Evaluation

This folder contains aligned qualitative outputs generated from VAST.ai or local segmentation results.

{method_list}

The same z-slices are used for every available method so the outputs can be compared directly.

## All-Method Comparison

![All methods comparison contact sheet](all_methods_comparison_contact_sheet.png)

## Files

- `all_methods_qualitative_index.csv`: per-slice links and foreground counts.
- `comparisons/`: aligned raw/method overlay panels for each exported slice.
- `<method>/masks/`: binary output mask slices as PNG files.
- `<method>/overlays/`: display-resolution raw slices with segmentation overlays.
- `<method>/panels/`: side-by-side raw, mask, and overlay panels.
- `../method_comparison_summary.csv`: method-level runtime and foreground summary.
""",
        encoding="utf-8",
    )
    print(f"Wrote {index_path}")
    print(f"Wrote {readme}")


if __name__ == "__main__":
    main()
