"""Central configuration for photo-rag.

Why a config module at all? Because "where are the photos?" and "which model?"
should be decided in ONE place, not scattered through the code. This is the
same idea as .env files or Django settings -- single source of truth.

Your job (M1a, part of your first task):
    Set PHOTO_ROOT to a real folder of your photos, e.g. your Pictures folder.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

# TODO(YOU): point this at a folder that actually contains photos.
# Example: Path.home() / "Pictures" / "Camera Roll"
PHOTO_ROOT = Path.home() / "Pictures"

# Where derived data lives (index files, LanceDB tables, manifest).
# Kept inside the project but gitignored -- derived data is reproducible,
# so we never commit it.
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
MANIFEST_PATH = DATA_DIR / "manifest.json"
INDEX_DIR = DATA_DIR / "index"
LANCEDB_DIR = DATA_DIR / "lancedb"

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------

# SigLIP2-base via open_clip. Apache-2.0 open weights, ~400MB download,
# runs comfortably on a 16GB GPU. The "2" in SigLIP2 means it was trained
# with sigmoid loss instead of softmax contrastive loss -- better retrieval.
MODEL_NAME = "siglip2-base-patch16-256"

# Embedding dimension for siglip2-base: 768 floats per image.
# (We'll verify this at runtime in M1b -- never hardcode-and-trust.)
EMBEDDING_DIM = 768

# ---------------------------------------------------------------------------
# Scanner rules (M1a)
# ---------------------------------------------------------------------------

# File extensions we treat as photos. Lowercase, no dot.
# QUESTION for you: should .gif animate-search work? .webp? .heic (iPhone)?
# Decide, write it down in the PR/commit message, and justify it.
PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}