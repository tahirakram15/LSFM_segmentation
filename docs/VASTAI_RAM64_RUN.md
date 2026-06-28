# VAST.ai 64 GB RAM Run Guide

This branch adds a VAST.ai-oriented execution scaffold for running the three LSFM segmentation methods on a high-RAM Linux instance.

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
export BATCH_SLICES=32
export TILE_ROWS=512
export Z_FACTOR=2
export XY_FACTOR=8
export BOUNDARY_FACTOR=0.75
export FG_PERCENTILE=88
export BG_PERCENTILE=35
```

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

The new CLI flags are:

```text
--profile ram64
--batch-slices N
--workers N
```

These values are recorded in JSON reports under `execution_profile`. The current method internals remain memory-safe and compatible with smaller machines. The scaffold creates a stable VAST.ai command contract so batch and worker optimizations can be added method-by-method without changing the run scripts.
