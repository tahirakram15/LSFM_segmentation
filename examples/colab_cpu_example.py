"""Minimal Colab CPU example.

1. Mount Google Drive.
2. Install this repository.
3. Run the default coarse-to-fine segmentation method.
"""

# from google.colab import drive
# drive.mount('/content/drive')

# !pip install -e /content/mouse-brain-lsfm-segmentation

# !lsfm-segment \
#   --input "/content/drive/MyDrive/UMEA task/250616_WT564_NS5-594_Gal3-647_11-49-06.npy" \
#   --output "/content/mouse_brain_mask_coarse_to_fine.npy" \
#   --cache "/content/drive/MyDrive/UMEA task/coarse_to_fine_cache.npz" \
#   --method coarse \
#   --z-factor 2 \
#   --xy-factor 8 \
#   --boundary-factor 0.75 \
#   --report "/content/coarse_to_fine_report.json" \
#   --copy-to "/content/drive/MyDrive/UMEA task/mouse_brain_mask_coarse_to_fine.npy"
