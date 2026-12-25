"""Scanner: find photo files and figure out which ones are new or changed.

WHY THIS MODULE EXISTS (read this, it's the core concept of the whole
incremental-indexing feature):

    Embedding a photo with SigLIP2 costs ~10-50ms on GPU. If you have 5,000
    photos and add 20 new vacation ones, you do NOT want to re-embed all 5,000.
    So we keep a *manifest*: a JSON file mapping each photo's path to a hash
    of its CONTENTS. On the next run we:

        1. scan the folder for photo files
        2. hash each file's contents
        3. diff against the saved manifest:
             - path in manifest, same hash        -> UNCHANGED, skip embedding
             - path in manifest, different hash   -> CHANGED (photo edited!)
             - path NOT in manifest               -> NEW
             - manifest has path, file is gone    -> DELETED (drop from index)

    This is exactly how tools like `make` and `rsync` decide what to redo.

WHY HASH THE CONTENTS AND NOT USE FILE MODIFIED-TIMES?

    Timestamps lie: copying a file, syncing OneDrive, or re-downloading an
    album changes mtime without changing the photo. Contents don't lie.
    (Fast hashing algorithm choice matters -- see the HINT below.)

YOUR TASK (M1a):
    Implement scan_photos() so that tests/test_scanner.py passes.
    Run them with:  uv run pytest tests/test_scanner.py -v

    Hints below escalate: concept -> signature -> skeleton.
    Do NOT read further than you need.
"""

import hashlib  # noqa: F401 -- pre-staged for YOUR M1a implementation
import json  # noqa: F401 -- pre-staged for YOUR M1a implementation (load/save_manifest)
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from photo_rag import config  # noqa: F401 -- pre-staged: config.PHOTO_EXTENSIONS

# ---------------------------------------------------------------------------
# Data structures -- already written for you, learn them.
# ---------------------------------------------------------------------------


class ChangeType(Enum):
    """The four possible fates of a photo between two indexing runs."""

    NEW = "new"          # file exists now, wasn't in the old manifest
    CHANGED = "changed"  # file existed, but its contents-hash differs
    UNCHANGED = "unchanged"  # same path, same hash -> no re-embedding needed
    DELETED = "deleted"  # was in the manifest, file is gone now


@dataclass
class PhotoRecord:
    """Everything we know about one photo file on disk."""

    path: Path              # absolute path
    hash: str               # content hash (see hash_file below)
    size_bytes: int         # cheap sanity signal; useful for progress reporting
    mtime: float            # kept for debugging/UX, NOT for change detection


@dataclass
class ScanResult:
    """Output of one scan: every photo bucketed by what changed.

    `unchanged` is a dict path->PhotoRecord so the embedder can pass old
    records straight through without recomputing hashes.
    """

    new: list[PhotoRecord] = field(default_factory=list)
    changed: list[PhotoRecord] = field(default_factory=list)
    deleted: list[PhotoRecord] = field(default_factory=list)
    unchanged: dict[Path, PhotoRecord] = field(default_factory=dict)

    @property
    def needs_embedding(self) -> list[PhotoRecord]:
        """Records the embedder must process: new + changed."""
        return self.new + self.changed


# ---------------------------------------------------------------------------
# Hashing
# ---------------------------------------------------------------------------


def hash_file(path: Path) -> str:
    """Return a hex digest of a file's CONTENTS.

    HINT (concept): hashlib.sha256 is fine and built in. Read the file in
    CHUNKS (e.g. 1 MiB at a time) rather than path.read_bytes(), because
    photos can be 10+ MB and you don't want them all in memory at once.
    Update the hash incrementally: h.update(chunk) in a loop.

    BONUS QUESTION (why bother with sha256 at all, and not e.g. md5?):
    Look up "collision resistance" -- one sentence in your commit message.

    TODO(YOU): implement.
    """
    raise NotImplementedError("Your task M1a: hash the file contents in chunks")


# ---------------------------------------------------------------------------
# Scanning
# ---------------------------------------------------------------------------


def find_photo_files(root: Path) -> list[Path]:
    """Recursively list all files under `root` whose suffix is in
    config.PHOTO_EXTENSIONS.

    HINT: Path.rglob("*") walks a tree; filter by .suffix.lower().
    Sort the result so runs are deterministic (matters for tests!).
    Skip hidden directories (names starting with ".") -- cheap win.

    TODO(YOU): implement.
    """
    raise NotImplementedError("Your task M1a: rglob + suffix filter")


def build_record(path: Path) -> PhotoRecord:
    """Make one PhotoRecord for a file (hash + size + mtime).

    TODO(YOU): trivial once hash_file works -- 3 lines.
    """
    raise NotImplementedError("Your task M1a")


# ---------------------------------------------------------------------------
# Manifest (persistence) -- deliberately simple: one JSON file.
# ---------------------------------------------------------------------------


def load_manifest(manifest_path: Path) -> dict[str, PhotoRecord]:
    """Load the previous manifest as {str(path): PhotoRecord}.

    If the file doesn't exist yet, return {} (first run ever).

    HINT: json.load + reconstruct PhotoRecords. Store mtime as float,
    everything else is already JSON-native types.

    TODO(YOU): implement.
    """
    raise NotImplementedError("Your task M1a")


def save_manifest(manifest_path: Path, records: dict[str, PhotoRecord]) -> None:
    """Write the manifest as JSON. Create parent dirs if needed.

    HINT: json.dump with indent=2 (humans diff JSON files, be kind to them).

    TODO(YOU): implement.
    """
    raise NotImplementedError("Your task M1a")


# ---------------------------------------------------------------------------
# The main entry point -- implement this one to make the tests pass.
# ---------------------------------------------------------------------------


def diff_against_manifest(
    records: dict[str, PhotoRecord],
    old_manifest: dict[str, PhotoRecord],
) -> ScanResult:
    """Pure function: given current records and the old manifest,
    bucket every photo into NEW / CHANGED / UNCHANGED / DELETED.

    This is separated from file I/O ON PURPOSE (dependency inversion):
    a pure function is trivial to unit-test -- which is exactly what
    tests/test_scanner.py does for this function.

    Algorithm sketch:
        for path, rec in records:
            if path not in old_manifest:            -> new
            elif old[path].hash != rec.hash:        -> changed
            else:                                   -> unchanged
        for path in old_manifest:
            if path not in records:                 -> deleted

    TODO(YOU): implement.
    """
    raise NotImplementedError("Your task M1a")


def scan_photos(
    root: Path,
    manifest_path: Path,
) -> ScanResult:
    """Full scan: find files -> build records -> diff -> (caller saves).

    NOTE: this function does NOT save the manifest -- the caller decides when
    to persist (after a successful embed, not before! if embedding crashes,
    you don't want the manifest claiming everything is indexed).
    That ordering is a real system-design lesson; think about why.

    TODO(YOU): wire together find_photo_files, build_record,
    load_manifest, diff_against_manifest.
    """
    raise NotImplementedError("Your task M1a")