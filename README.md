# Mouse Brain LSFM Classical Segmentation

A GitHub-ready CPU-only project for full-resolution 3D segmentation of a large mouse brain LSFM NumPy volume.

The project converts three exploratory notebooks into a reusable Python package with command-line execution, memory-mapped I/O, chunked processing, reports, visualization utilities, and synthetic tests.

## Local execution results

This project has been executed on `250616_WT564_NS5-594_Gal3-647_11-49-06.npy`. See [RESULTS.md](RESULTS.md) for the run summary, foreground metrics, generated artifacts, and overlay figures.

## VAST.ai 64 GB RAM scaffold

The `vastai-ram64-optimized` branch includes Linux runner scripts, RAM64 configs, and packaging utilities for running the same three methods on a VAST.ai machine. See [docs/VASTAI_RAM64_RUN.md](docs/VASTAI_RAM64_RUN.md).

## Recommended method

Use **coarse-to-fine 3D morphological refinement**.

This method gave the best qualitative segmentation in the overlay figures because it produced the most complete and anatomically stable full brain/tissue mask. It first creates a low-resolution 3D mask, cleans it using 3D morphology and largest connected-component selection, then uses that mask as a spatial prior for full-resolution boundary refinement.

## Methods included

| CLI method | Notebook name | Technique | Recommended use |
|---|---|---|---|
| `coarse` | `coarse_to_fine_3d_morphological_refinement.ipynb` | Low-resolution 3D mask + full-resolution boundary refinement | Default and recommended method |
| `global` | `global_otsu_thresholding_baseline.ipynb` | Global sampled Otsu threshold + tiled full-resolution writing | Fast baseline and sanity check |
| `watershed` | `background_corrected_marker_watershed.ipynb` | Background correction + marker-based watershed + full-resolution refinement | Experimental method for uneven illumination |

## Why the default method is coarse-to-fine

Qualitatively, the coarse-to-fine method gave the best full tissue/brain mask. The global Otsu method is fast but intensity-driven, while the background-corrected watershed method is more advanced but was too conservative on the tested volume.

## Installation

```bash
pip install -r requirements.txt
pip install -e .
```

## Input and output

Input:

```text
3D NumPy .npy volume
axis order: (Z, H, W)
dtype: usually float32
expected size: around 13 GB
```

Output:

```text
full-resolution binary mask
same shape as input
uint8 dtype
values: {0, 1}
```

## Run the recommended method

```bash
lsfm-segment \
  --input "/path/to/input_volume.npy" \
  --output "/path/to/mouse_brain_mask_coarse_to_fine.npy" \
  --cache "/path/to/coarse_to_fine_cache.npz" \
  --method coarse \
  --z-factor 2 \
  --xy-factor 8 \
  --boundary-factor 0.75 \
  --report "/path/to/coarse_to_fine_report.json"
```

## Google Colab CPU example

Save locally first, then copy to Drive. This avoids crashes and slow direct writing to Google Drive.

```bash
lsfm-segment \
  --input "/content/drive/MyDrive/UMEA task/250616_WT564_NS5-594_Gal3-647_11-49-06.npy" \
  --output "/content/mouse_brain_mask_coarse_to_fine.npy" \
  --cache "/content/drive/MyDrive/UMEA task/coarse_to_fine_cache.npz" \
  --method coarse \
  --z-factor 2 \
  --xy-factor 8 \
  --boundary-factor 0.75 \
  --report "/content/coarse_to_fine_report.json" \
  --copy-to "/content/drive/MyDrive/UMEA task/mouse_brain_mask_coarse_to_fine.npy"
```

## Visualize segmentation

```bash
lsfm-visualize \
  --input "/path/to/input_volume.npy" \
  --mask "/path/to/mouse_brain_mask_coarse_to_fine.npy" \
  --out-dir "outputs/figures"
```

## Run alternative methods

Fast global Otsu baseline:

```bash
lsfm-segment \
  --input "/path/to/input_volume.npy" \
  --output "/path/to/mouse_brain_mask_global_otsu.npy" \
  --method global \
  --tile-size 512 \
  --report "/path/to/global_otsu_report.json"
```

Background-corrected marker watershed:

```bash
lsfm-segment \
  --input "/path/to/input_volume.npy" \
  --output "/path/to/mouse_brain_mask_background_watershed.npy" \
  --cache "/path/to/background_watershed_cache.npz" \
  --method watershed \
  --z-factor 2 \
  --xy-factor 8 \
  --boundary-factor 0.75 \
  --report "/path/to/background_watershed_report.json"
```

## Synthetic test

```bash
python scripts/create_synthetic_volume.py --output outputs/synthetic/synthetic_volume.npy

lsfm-segment \
  --input outputs/synthetic/synthetic_volume.npy \
  --output outputs/synthetic/synthetic_mask_coarse_to_fine.npy \
  --cache outputs/synthetic/coarse_to_fine_cache.npz \
  --method coarse \
  --z-factor 2 \
  --xy-factor 4 \
  --report outputs/synthetic/coarse_to_fine_report.json

lsfm-visualize \
  --input outputs/synthetic/synthetic_volume.npy \
  --mask outputs/synthetic/synthetic_mask_coarse_to_fine.npy \
  --out-dir outputs/synthetic/figures
```

Run tests:

```bash
pytest -q
```

## Repository structure

```text
mouse-brain-lsfm-segmentation/
├── configs/
├── docs/
├── examples/
├── notebooks/
│   ├── global_otsu_thresholding_baseline.ipynb
│   ├── coarse_to_fine_3d_morphological_refinement.ipynb
│   └── background_corrected_marker_watershed.ipynb
├── scripts/
├── src/lsfm_brain_seg/
└── tests/
```

## Output naming recommendation

Use technique-based output names instead of generic notebook numbers:

```text
mouse_brain_mask_global_otsu.npy
mouse_brain_mask_coarse_to_fine.npy
mouse_brain_mask_background_watershed.npy
```

This prevents accidental overwriting when multiple methods are tested.
