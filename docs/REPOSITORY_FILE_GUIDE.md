# Repository File Guide

This document explains the purpose of each major file in the repository.

## Top-level files

- `README.md`: Main user-facing documentation with installation, method selection, command examples, and output naming rules.
- `requirements.txt`: Runtime dependencies including NumPy, SciPy, scikit-image, matplotlib, psutil, and pytest.
- `pyproject.toml`: Package metadata and console entry points.
- `.gitignore`: Excludes large volumes, masks, caches, reports, and temporary outputs.
- `LICENSE`: MIT license.

## Source package: `src/lsfm_brain_seg/`

- `cli.py`: Command-line interface. Provides `lsfm-segment` and `lsfm-visualize` commands.
- `global_otsu.py`: Implements the global Otsu thresholding baseline.
- `coarse_to_fine.py`: Implements the recommended coarse-to-fine 3D morphological refinement method.
- `watershed.py`: Implements the background-corrected marker watershed method.
- `downsample.py`: Builds a low-resolution 3D volume using block averaging.
- `thresholding.py`: Provides robust normalization and sampled Otsu threshold estimation.
- `morphology.py`: Provides largest connected-component filtering, mask expansion, upsampling, and slice cleanup.
- `visualize.py`: Generates central-slice overlays and slice-wise foreground plots.
- `metrics.py`: Generates mask summaries and optional Dice score calculation.
- `utils.py`: Provides timers, memory reporting, JSON saving, file-size checks, and memmap helpers.
- `__main__.py`: Allows package execution through Python module syntax.
- `__init__.py`: Package version and metadata.

## Config files: `configs/`

- `default_coarse_to_fine.json`: Recommended configuration for the coarse-to-fine 3D morphological refinement method.
- `fast_global_otsu.json`: Configuration for the fast global Otsu thresholding baseline.
- `background_watershed.json`: Configuration for the background-corrected marker watershed method.

## Scripts: `scripts/`

- `run_segmentation.py`: Convenience wrapper for running the default segmentation pipeline.
- `create_synthetic_volume.py`: Creates a small synthetic 3D volume for testing the package without the 13 GB LSFM file.

## Examples: `examples/`

- `local_cpu_example.sh`: End-to-end local CPU test using a synthetic volume.
- `colab_cpu_example.py`: Google Colab CPU command template using Google Drive paths.

## Notebooks: `notebooks/`

- `global_otsu_thresholding_baseline.ipynb`: Original exploratory notebook for the global Otsu thresholding baseline.
- `coarse_to_fine_3d_morphological_refinement.ipynb`: Original exploratory notebook for the recommended coarse-to-fine method.
- `background_corrected_marker_watershed.ipynb`: Original exploratory notebook for the background-corrected marker watershed method.

## Documentation: `docs/`

- `METHODOLOGY_COMPARISON.md`: Explains and compares the three methods.
- `REPOSITORY_FILE_GUIDE.md`: This file-by-file explanation.
- `figures/`: Contains comparison charts, qualitative overlays, and the method performance CSV.

## Tests: `tests/`

- `test_synthetic.py`: Runs the package on a small synthetic volume to confirm that full pipeline execution works.
