# Segmentation Results

This project ran all three repository segmentation methods on the provided full-resolution NumPy volume. The detailed numeric sections below focus on the recommended coarse-to-fine method, and the all-method comparison artifacts are linked near the top.

Generated: 2026-06-28 14:50:32

## All Methods Status

| Method option | Report method | Runtime | Peak RAM | Foreground voxels | Mean foreground fraction | Report |
|---|---|---:|---:|---:|---:|---|
| `global_otsu_thresholding_baseline` | `global_otsu` | 0.857 min | 10.436 GB | 1,192,150,262 | 0.351989 | [report](output/global_otsu_report.json) |
| `coarse_to_fine_3d_morphological_refinement` | `coarse_to_fine` | 6.035 min | 10.231 GB | 1,281,452,478 | 0.378356 | [report](output/coarse_to_fine_report.json) |
| `background_corrected_marker_watershed` | `background_watershed` | 8.033 min | 10.611 GB | 413,168,753 | 0.121990 | [report](output/background_watershed_report.json) |

See [output/method_comparison_summary.csv](output/method_comparison_summary.csv) for the machine-readable summary.

## Recommended Method Run Summary

| Metric | Value |
|---|---:|
| Method | `coarse_to_fine` |
| Input shape | `608 x 2560 x 2176` |
| Mask dtype | `uint8` |
| Total runtime | 6.035 minutes |
| Low-res stage runtime | 0.380 minutes |
| Full-res refinement runtime | 5.417 minutes |
| Peak RAM | 10.231 GB |
| Low-res shape | `304 x 320 x 272` |
| Z factor | 2 |
| XY factor | 8 |

## Thresholds And Mask Ratios

| Metric | Value |
|---|---:|
| p_low | 0.000000 |
| p_high | 0.949183 |
| Normalized Otsu threshold | 0.256836 |
| Original intensity threshold | 0.243784 |
| Boundary threshold | 0.182838 |
| Boundary factor | 0.750 |
| Coarse mask ratio | 0.365735 |
| Inner mask ratio | 0.353425 |
| Outer mask ratio | 0.390547 |

## Foreground Summary

| Metric | Value |
|---|---:|
| Total foreground voxels | 1,281,452,478 |
| Mean foreground per slice | 2,107,652.102 |
| Mean foreground fraction per slice | 0.378356 |
| Min foreground per slice | 0 |
| Max foreground per slice | 3,199,890 |

## Selected Slice Counts

| Z slice | Foreground voxels |
|---:|---:|
| 0 | 216,227 |
| 152 | 2,377,339 |
| 304 | 3,030,341 |
| 456 | 2,260,236 |
| 607 | 0 |

## Recommended Method Generated Files

| Item | Path | Size |
|---|---|---:|
| Input volume | `data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy` | 12.617 GiB |
| Output mask | `output/mouse_brain_mask_coarse_to_fine.npy` | 3.154 GiB |
| Coarse cache | `output/coarse_to_fine_cache.npz` | 0.001 GiB |
| JSON report | `output/coarse_to_fine_report.json` | 1.7 KiB |
| Run log | `output/coarse_to_fine_run.log` | 6.2 KiB |
| stderr log | `output/coarse_to_fine_run.err.log` | 0.0 KiB |
| Method comparison CSV | `output/method_comparison_summary.csv` | lightweight |

The raw `.npy` input, output mask, and `.npz` cache are intentionally ignored by Git. The report, logs, CSV summary, and figures are lightweight and suitable for GitHub display.

## Reproduction Command

```powershell
.\.venv\Scripts\python.exe -m lsfm_brain_seg `
  --input data\250616_WT564_NS5-594_Gal3-647_11-49-06.npy `
  --output output\mouse_brain_mask_coarse_to_fine.npy `
  --cache output\coarse_to_fine_cache.npz `
  --method coarse `
  --z-factor 2 `
  --xy-factor 8 `
  --boundary-factor 0.75 `
  --flush-every 5 `
  --report output\coarse_to_fine_report.json
```

## Visual Results

## All-Method 30-Slice Qualitative Evaluation

Thirty aligned slices were exported for all three methods. See [output/qualitative_all_methods/README.md](output/qualitative_all_methods/README.md) for the full method comparison index and per-slice links.

### All-Method Comparison Contact Sheet

![All methods comparison contact sheet](output/qualitative_all_methods/all_methods_comparison_contact_sheet.png)

## Coarse-Only 30-Slice Qualitative Evaluation

Thirty representative slices were exported for GitHub-based qualitative review. See [output/qualitative_slices/README.md](output/qualitative_slices/README.md) for the full slice index with foreground counts and per-slice links.

### Raw / Mask / Overlay Contact Sheet

![30-slice qualitative panels](output/qualitative_slices/qualitative_panels_contact_sheet.png)

### Binary Mask Contact Sheet

![30 binary mask slices](output/qualitative_slices/mask_contact_sheet.png)

### Overlay Contact Sheet

![30 overlay slices](output/qualitative_slices/overlay_contact_sheet.png)

## Sample Output Masks

These PNG files are extracted from the generated binary mask volume and can be displayed directly on GitHub.

### Mask slice montage

![Mask slice montage](output/figures/mask_slice_montage.png)

### Mask z=152

![Mask z=152](output/figures/mask_z0152.png)

### Mask z=304

![Mask z=304](output/figures/mask_z0304.png)

### Mask z=456

![Mask z=456](output/figures/mask_z0456.png)

## Overlay And Area Figures

### Foreground area per slice

![Foreground area per slice](output/figures/foreground_area_per_slice.png)

### Overlay z=152

![Overlay z=152](output/figures/overlay_z0152.png)

### Overlay z=304

![Overlay z=304](output/figures/overlay_z0304.png)

### Overlay z=456

![Overlay z=456](output/figures/overlay_z0456.png)
