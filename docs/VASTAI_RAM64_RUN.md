# VAST.ai 64 GB RAM Run Guide

This branch adds VAST.ai-oriented RAM64 implementations for running the three LSFM segmentation methods on a high-RAM Linux instance.

The raw input `.npy` file and generated full-resolution `.npy` masks are intentionally not committed to Git. Upload the data to the VAST.ai machine, run the pipelines there, then package only GitHub-friendly reports, CSV files, logs, and PNG qualitative figures.

## Recommended Instance

- RAM: 64 GB or higher
- Disk: at least 80 GB free
- OS image: Ubuntu/Linux with Python 3.10+
- GPU: not required by this CPU-only implementation

## Repository Setup

```bash
cd /workspace
git clone https://github.com/tahirakram15/LSFM_segmentation.git
cd LSFM_segmentation
git switch vastai-ram64-optimized

python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

## Data Layout

Create the expected data and output folders:

```bash
mkdir -p /workspace/data /workspace/output
```

Upload or copy the input volume to:

```text
/workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy
```

You can use the VAST.ai web file manager, `scp`, `rsync`, or cloud storage tooling.

## Run All Three RAM64 Commands

From the repository root:

```bash
source .venv/bin/activate
bash scripts/run_vastai_all_ram64.sh
```

This runs:

1. `global_otsu_thresholding_baseline`
2. `coarse_to_fine_3d_morphological_refinement`
3. `background_corrected_marker_watershed`

It then calls `scripts/package_github_results.py` to create GitHub-displayable qualitative outputs.

## Run One Method At A Time

Global Otsu:

```bash
bash scripts/run_vastai_ram64_global.sh
```

Coarse-to-fine:

```bash
bash scripts/run_vastai_ram64_coarse.sh
```

Background watershed:

```bash
bash scripts/run_vastai_ram64_watershed.sh
```

Package results after running one or more methods:

```bash
python scripts/package_github_results.py \
  --input /workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy \
  --output-dir /workspace/output \
  --slice-count 30 \
  --include-all-methods
```

## Environment Variables

The runner scripts can be configured without editing files:

```bash
export INPUT=/workspace/data/250616_WT564_NS5-594_Gal3-647_11-49-06.npy
export OUTDIR=/workspace/output
export WORKERS=8
export FLUSH_EVERY=10
```

Method-specific values:

```bash
export BATCH_SLICES=64
export TILE_ROWS=512
export Z_FACTOR=2
export XY_FACTOR=8
export BOUNDARY_FACTOR=0.75
export FG_PERCENTILE=88
export BG_PERCENTILE=35
```

Default RAM64 batch sizes:

```text
global:    BATCH_SLICES=128
coarse:    BATCH_SLICES=64
watershed: BATCH_SLICES=32
```

If the instance runs out of RAM, lower `BATCH_SLICES`. If RAM use is still low and the run is stable, raise it.

## What Uses More RAM

With `--profile ram64`, the implementation now intentionally uses high memory:

- preloads the full float32 input volume into RAM
- allocates the full output mask in RAM before saving
- for `coarse` and `watershed`, builds full-resolution inner/outer spatial priors in RAM
- processes full Z-batches instead of one slice at a time
- uses worker threads for per-slice cleanup within each batch

For the provided `(608, 2560, 2176)` float32 volume, the input alone is about 12.6 GiB. Coarse and watershed RAM64 runs can use substantially more because they also hold priors, output masks, and batch temporaries.

## Output Files

Expected full-resolution masks:

```text
/workspace/output/mouse_brain_mask_global_otsu.npy
/workspace/output/mouse_brain_mask_coarse_to_fine.npy
/workspace/output/mouse_brain_mask_background_watershed.npy
```

Expected reports and logs:

```text
/workspace/output/global_otsu_report.json
/workspace/output/coarse_to_fine_report.json
/workspace/output/background_watershed_report.json
/workspace/output/logs/
```

Expected GitHub-friendly packaged artifacts:

```text
/workspace/output/method_comparison_summary.csv
/workspace/output/qualitative_all_methods/
```

## Save Or Publish Results

This scaffold branch intentionally ignores `output/` and `RESULTS.md` so committed local/main-branch results do not mix with high-RAM VAST.ai runs.

After packaging, copy lightweight files into the repo's `output/` folder only if you want to create a separate result commit or result branch:

```bash
rsync -av --exclude='*.npy' --exclude='*.npz' /workspace/output/ output/
```

Recommended: create a dedicated result branch before committing VAST.ai outputs:

```bash
git switch -c vastai-ram64-results
git status --short --ignored
git add -f output
git commit -m "Add VAST.ai RAM64 results"
git push origin vastai-ram64-results
```

Use `git add -f output` because `output/` is ignored on the scaffold branch. The `.gitignore` file still excludes the multi-GB `.npy` masks and `.npz` caches.

## Notes On The RAM64 Scaffold

The RAM64 CLI flags are:

```text
--profile ram64
--batch-slices N
--workers N
```

These values are recorded in JSON reports under `execution_profile`. Use `--profile safe` for the original memory-conservative implementation, or `--profile ram64` for the high-RAM implementation.
