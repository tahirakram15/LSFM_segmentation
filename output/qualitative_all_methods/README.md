# All-Method Qualitative Evaluation

This folder contains aligned 30-slice qualitative outputs for all three repository methods:

- `global_otsu_thresholding_baseline`
- `coarse_to_fine_3d_morphological_refinement`
- `background_corrected_marker_watershed`

The same z-slices are used for every method so the outputs can be compared directly.

## Method Summary

| Method option | Report method | Runtime minutes | Peak RAM GB | Foreground voxels | Mean foreground fraction | Report |
|---|---|---:|---:|---:|---:|---|
| Global Otsu thresholding baseline | `global_otsu` | 0.857 | 10.436 | 1,192,150,262 | 0.351989 | [report](../global_otsu_report.json) |
| Coarse-to-fine 3D morphological refinement | `coarse_to_fine` | 6.035 | 10.231 | 1,281,452,478 | 0.378356 | [report](../coarse_to_fine_report.json) |
| Background-corrected marker watershed | `background_watershed` | 8.033 | 10.611 | 413,168,753 | 0.121990 | [report](../background_watershed_report.json) |

A machine-readable version is available at [../method_comparison_summary.csv](../method_comparison_summary.csv).

## All-Method Comparison

![All methods comparison contact sheet](all_methods_comparison_contact_sheet.png)

## Per-Method Contact Sheets

### Global Otsu Thresholding Baseline

![Global Otsu panels](global_otsu/global_otsu_panels_contact_sheet.png)

![Global Otsu masks](global_otsu/global_otsu_mask_contact_sheet.png)

![Global Otsu overlays](global_otsu/global_otsu_overlay_contact_sheet.png)

### Coarse-to-Fine 3D Morphological Refinement

![Coarse-to-fine panels](coarse_to_fine/coarse_to_fine_panels_contact_sheet.png)

![Coarse-to-fine masks](coarse_to_fine/coarse_to_fine_mask_contact_sheet.png)

![Coarse-to-fine overlays](coarse_to_fine/coarse_to_fine_overlay_contact_sheet.png)

### Background-Corrected Marker Watershed

![Background watershed panels](background_watershed/background_watershed_panels_contact_sheet.png)

![Background watershed masks](background_watershed/background_watershed_mask_contact_sheet.png)

![Background watershed overlays](background_watershed/background_watershed_overlay_contact_sheet.png)

## Slice Index

| # | Z slice | All-method comparison | Global panel | Coarse panel | Watershed panel |
|---:|---:|---|---|---|---|
| 1 | 0 | [comparison](comparisons/all_methods_comparison_z0000.png) | [global](global_otsu/panels/global_otsu_panel_z0000.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0000.png) | [watershed](background_watershed/panels/background_watershed_panel_z0000.png) |
| 2 | 21 | [comparison](comparisons/all_methods_comparison_z0021.png) | [global](global_otsu/panels/global_otsu_panel_z0021.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0021.png) | [watershed](background_watershed/panels/background_watershed_panel_z0021.png) |
| 3 | 42 | [comparison](comparisons/all_methods_comparison_z0042.png) | [global](global_otsu/panels/global_otsu_panel_z0042.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0042.png) | [watershed](background_watershed/panels/background_watershed_panel_z0042.png) |
| 4 | 62 | [comparison](comparisons/all_methods_comparison_z0062.png) | [global](global_otsu/panels/global_otsu_panel_z0062.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0062.png) | [watershed](background_watershed/panels/background_watershed_panel_z0062.png) |
| 5 | 83 | [comparison](comparisons/all_methods_comparison_z0083.png) | [global](global_otsu/panels/global_otsu_panel_z0083.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0083.png) | [watershed](background_watershed/panels/background_watershed_panel_z0083.png) |
| 6 | 104 | [comparison](comparisons/all_methods_comparison_z0104.png) | [global](global_otsu/panels/global_otsu_panel_z0104.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0104.png) | [watershed](background_watershed/panels/background_watershed_panel_z0104.png) |
| 7 | 125 | [comparison](comparisons/all_methods_comparison_z0125.png) | [global](global_otsu/panels/global_otsu_panel_z0125.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0125.png) | [watershed](background_watershed/panels/background_watershed_panel_z0125.png) |
| 8 | 146 | [comparison](comparisons/all_methods_comparison_z0146.png) | [global](global_otsu/panels/global_otsu_panel_z0146.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0146.png) | [watershed](background_watershed/panels/background_watershed_panel_z0146.png) |
| 9 | 167 | [comparison](comparisons/all_methods_comparison_z0167.png) | [global](global_otsu/panels/global_otsu_panel_z0167.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0167.png) | [watershed](background_watershed/panels/background_watershed_panel_z0167.png) |
| 10 | 187 | [comparison](comparisons/all_methods_comparison_z0187.png) | [global](global_otsu/panels/global_otsu_panel_z0187.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0187.png) | [watershed](background_watershed/panels/background_watershed_panel_z0187.png) |
| 11 | 208 | [comparison](comparisons/all_methods_comparison_z0208.png) | [global](global_otsu/panels/global_otsu_panel_z0208.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0208.png) | [watershed](background_watershed/panels/background_watershed_panel_z0208.png) |
| 12 | 229 | [comparison](comparisons/all_methods_comparison_z0229.png) | [global](global_otsu/panels/global_otsu_panel_z0229.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0229.png) | [watershed](background_watershed/panels/background_watershed_panel_z0229.png) |
| 13 | 250 | [comparison](comparisons/all_methods_comparison_z0250.png) | [global](global_otsu/panels/global_otsu_panel_z0250.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0250.png) | [watershed](background_watershed/panels/background_watershed_panel_z0250.png) |
| 14 | 271 | [comparison](comparisons/all_methods_comparison_z0271.png) | [global](global_otsu/panels/global_otsu_panel_z0271.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0271.png) | [watershed](background_watershed/panels/background_watershed_panel_z0271.png) |
| 15 | 292 | [comparison](comparisons/all_methods_comparison_z0292.png) | [global](global_otsu/panels/global_otsu_panel_z0292.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0292.png) | [watershed](background_watershed/panels/background_watershed_panel_z0292.png) |
| 16 | 312 | [comparison](comparisons/all_methods_comparison_z0312.png) | [global](global_otsu/panels/global_otsu_panel_z0312.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0312.png) | [watershed](background_watershed/panels/background_watershed_panel_z0312.png) |
| 17 | 333 | [comparison](comparisons/all_methods_comparison_z0333.png) | [global](global_otsu/panels/global_otsu_panel_z0333.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0333.png) | [watershed](background_watershed/panels/background_watershed_panel_z0333.png) |
| 18 | 354 | [comparison](comparisons/all_methods_comparison_z0354.png) | [global](global_otsu/panels/global_otsu_panel_z0354.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0354.png) | [watershed](background_watershed/panels/background_watershed_panel_z0354.png) |
| 19 | 375 | [comparison](comparisons/all_methods_comparison_z0375.png) | [global](global_otsu/panels/global_otsu_panel_z0375.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0375.png) | [watershed](background_watershed/panels/background_watershed_panel_z0375.png) |
| 20 | 396 | [comparison](comparisons/all_methods_comparison_z0396.png) | [global](global_otsu/panels/global_otsu_panel_z0396.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0396.png) | [watershed](background_watershed/panels/background_watershed_panel_z0396.png) |
| 21 | 417 | [comparison](comparisons/all_methods_comparison_z0417.png) | [global](global_otsu/panels/global_otsu_panel_z0417.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0417.png) | [watershed](background_watershed/panels/background_watershed_panel_z0417.png) |
| 22 | 437 | [comparison](comparisons/all_methods_comparison_z0437.png) | [global](global_otsu/panels/global_otsu_panel_z0437.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0437.png) | [watershed](background_watershed/panels/background_watershed_panel_z0437.png) |
| 23 | 458 | [comparison](comparisons/all_methods_comparison_z0458.png) | [global](global_otsu/panels/global_otsu_panel_z0458.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0458.png) | [watershed](background_watershed/panels/background_watershed_panel_z0458.png) |
| 24 | 479 | [comparison](comparisons/all_methods_comparison_z0479.png) | [global](global_otsu/panels/global_otsu_panel_z0479.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0479.png) | [watershed](background_watershed/panels/background_watershed_panel_z0479.png) |
| 25 | 500 | [comparison](comparisons/all_methods_comparison_z0500.png) | [global](global_otsu/panels/global_otsu_panel_z0500.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0500.png) | [watershed](background_watershed/panels/background_watershed_panel_z0500.png) |
| 26 | 521 | [comparison](comparisons/all_methods_comparison_z0521.png) | [global](global_otsu/panels/global_otsu_panel_z0521.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0521.png) | [watershed](background_watershed/panels/background_watershed_panel_z0521.png) |
| 27 | 542 | [comparison](comparisons/all_methods_comparison_z0542.png) | [global](global_otsu/panels/global_otsu_panel_z0542.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0542.png) | [watershed](background_watershed/panels/background_watershed_panel_z0542.png) |
| 28 | 562 | [comparison](comparisons/all_methods_comparison_z0562.png) | [global](global_otsu/panels/global_otsu_panel_z0562.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0562.png) | [watershed](background_watershed/panels/background_watershed_panel_z0562.png) |
| 29 | 583 | [comparison](comparisons/all_methods_comparison_z0583.png) | [global](global_otsu/panels/global_otsu_panel_z0583.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0583.png) | [watershed](background_watershed/panels/background_watershed_panel_z0583.png) |
| 30 | 604 | [comparison](comparisons/all_methods_comparison_z0604.png) | [global](global_otsu/panels/global_otsu_panel_z0604.png) | [coarse](coarse_to_fine/panels/coarse_to_fine_panel_z0604.png) | [watershed](background_watershed/panels/background_watershed_panel_z0604.png) |

## Folder Structure

Each method folder contains:

- `masks/`: binary output mask slices as PNG files.
- `overlays/`: display-resolution raw slices with segmentation fill and boundary overlay.
- `panels/`: side-by-side raw, binary mask, and overlay PNGs.

The full-resolution `.npy` masks are intentionally ignored by Git; these PNG exports are intended for GitHub review.
