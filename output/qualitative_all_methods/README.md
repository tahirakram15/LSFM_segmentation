# All-Method Qualitative Evaluation

This folder contains aligned qualitative outputs generated from VAST.ai or local segmentation results.

- `global_otsu_thresholding_baseline`
- `coarse_to_fine_3d_morphological_refinement`
- `background_corrected_marker_watershed`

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
