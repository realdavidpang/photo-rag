"""Vector stores: the 'stack them' design (M1c -- stubs + hints for now).

DESIGN DECISION, and why it matters for your learning:

    We implement TWO stores behind ONE interface:

      1. NumpySimilarityIndex  -- brute force: store all vectors in an
         (N, 768) array, compute ALL cosine similarities with one matrix
         multiply, return the top-k. O(N) per query, zero dependencies,
         ~30 lines of real code. For 5,000 photos that's SUB-MILLISECOND
         on a laptop -- you do NOT need a fancy index at your scale.
         Its job: teach you what 'vector search' actually IS, and serve as
         the correctness reference.

      2. LanceDBStore -- the real store: on-disk, memory-mapped, supports
         metadata filtering (e.g. tags: 'face'), scales to millions.
         Its job: production behavior + the 'boring plumbing' skill.

    A parity test (M1c) asserts both return the SAME top-k for the same
    query. When they ever disagree, one of them has a bug -- that's the
    point of keeping two.

THE INTERFACE (already written -- learn it, you'll implement against it):
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class SearchHit:
    """One result row: which photo, how similar, and its metadata."""

    photo_id: str        # stable id (we'll use the manifest path hash)
    score: float         # cosine similarity in [-1, 1]
    path: str            # for the UI to display
    tags: dict           # future face-detector tags etc. -- schema from day one


class VectorStore(Protocol):
    """The contract both stores must satisfy.

    A Protocol = structural typing ('duck typing, checked statically').
    Any class with these methods IS a VectorStore -- no inheritance needed.
    """

    def add(self, photo_id: str, vector: list[float], path: str, tags: dict) -> None:
        """Insert or update one embedded photo."""
        ...

    def delete(self, photo_id: str) -> None:
        """Remove one photo (manifest said the file was deleted)."""
        ...

    def search(self, query_vector: list[float], top_k: int = 20) -> list[SearchHit]:
        """Return the top_k most similar photos, best score first."""
        ...

    def count(self) -> int:
        """How many vectors are stored? (Used by eval + health checks.)"""
        ...


# ---------------------------------------------------------------------------


class NumpySimilarityIndex:
    """TODO(M1c): ~30 lines. Hints:

    - storage: dict photo_id -> (vector, path, tags), plus a cached
      np.array of stacked vectors rebuilt on add/delete (fine at this scale)
    - search: sims = matrix @ query_vector  (embeddings are pre-normalized,
      so matmul == cosine similarity); np.argsort descending, take top_k
    - tie-breaking: sort by (-score, photo_id) so results are deterministic
    """


class LanceDBStore:
    """TODO(M1c). Hints:

    - lancedb.connect(dir); table = db.create_table("photos", data)
    - schema: photo_id (str), vector (fixed_size_list 768), path (str),
      tags (string -> string map)   <- the tags column exists from DAY ONE
    - upsert/delete via the table API; search via table.search(vec).limit(k)
    - this is where metadata filtering ('only photos tagged face') lands later
    """