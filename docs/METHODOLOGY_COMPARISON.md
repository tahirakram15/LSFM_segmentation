# Methodology Comparison

This project contains three classical image-processing pipelines. The original exploratory notebook numbers have been replaced with technique-based names so that the repository is easier to understand and defend.

## 1. Global Otsu thresholding baseline

Notebook: `notebooks/global_otsu_thresholding_baseline.ipynb`  
CLI method: `global`  
Source module: `src/lsfm_brain_seg/global_otsu.py`

This is the fastest baseline. It estimates one global Otsu threshold from sparse samples of the full 3D volume and applies that threshold tile-by-tile at full resolution.

Strengths:

- Very fast.
- Very memory efficient.
- Useful for sanity checking and quick baseline masks.

Limitations:

- No 3D anatomical prior.
- Sensitive to intensity non-uniformity.
- Can miss darker tissue regions or include bright artifacts.

## 2. Coarse-to-fine 3D morphological refinement

Notebook: `notebooks/coarse_to_fine_3d_morphological_refinement.ipynb`  
CLI method: `coarse`  
Source module: `src/lsfm_brain_seg/coarse_to_fine.py`

This is the recommended method. It first builds a low-resolution 3D representation of the volume, performs robust normalization, Otsu thresholding, 3D morphology, hole filling, and largest connected-component selection. It then upsamples the coarse mask and uses it as a spatial prior for full-resolution boundary refinement.

Strengths:

- Best qualitative segmentation in the visual overlays.
- Produces the most complete full tissue/brain mask.
- Uses 3D spatial context while remaining CPU and RAM friendly.
- Safer for full-resolution output than loading the whole mask into memory.

Limitations:

- Slower than global Otsu.
- Depends on the quality of the low-resolution coarse mask.

## 3. Background-corrected marker watershed

Notebook: `notebooks/background_corrected_marker_watershed.ipynb`  
CLI method: `watershed`  
Source module: `src/lsfm_brain_seg/watershed.py`

This method estimates a smooth background field, subtracts it, computes gradient information, creates foreground/background markers, and applies marker-based watershed. Full-resolution boundary refinement is then performed using slice-wise background correction.

Strengths:

- More advanced handling of uneven illumination.
- Useful when background variation is the main failure mode.
- Adds marker-based spatial separation.

Limitations:

- More parameter-sensitive.
- In the tested notebook figures, it was too conservative and under-segmented the tissue region.

## Qualitative ranking from overlay figures

| Rank | Method | CLI name | Qualitative judgment |
|---:|---|---|---|
| 1 | Coarse-to-fine 3D morphological refinement | `coarse` | Best full tissue/brain coverage and most stable boundary |
| 2 | Global Otsu thresholding baseline | `global` | Fast baseline, but intensity-driven and less anatomical |
| 3 | Background-corrected marker watershed | `watershed` | Sophisticated but conservative; under-segmented in the tested volume |

## Quantitative runtime and memory summary

The performance summary is stored in:

```text
docs/figures/method_performance_summary.csv
```

The main comparison figures are stored in:

```text
docs/figures/runtime_comparison.png
docs/figures/ram_comparison.png
docs/figures/foreground_coverage_comparison.png
docs/figures/slice_foreground_comparison.png
docs/figures/central_slice_overlay_montage.png
docs/figures/methodology_flow_comparison.png
```
