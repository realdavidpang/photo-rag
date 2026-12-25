"""Indexer package: photos in, vectors out.

Pipeline order (each module owns exactly one stage):
    scanner.py  -> finds photo files, computes content hashes, diffs vs.
                   previous run so we only re-embed new/changed files
    embedder.py -> turns image bytes into float vectors (M1b)
    store.py    -> vector store interface + implementations (M1c)
"""