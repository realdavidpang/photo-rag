# photo-rag

**Semantic search over your personal photo library.** Type "amusement park" or
"selfie at the beach" and get the matching photos -- no folder naming, no tags.

Built as a RAG (Retrieval-Augmented Generation) pipeline where the "documents"
are images:

```
photos -> [scanner] -> [embedder: SigLIP2] -> [vector store: NumPy + LanceDB]
                                                    ^
query text -> [same embedder] -> similarity search -> ranked photos -> web UI
```

> Read **[docs/architecture.md](docs/architecture.md)** for the full design,
> and run `uv run python docs/make_architecture_pdf.py` to regenerate the PDF.

## Why this project?

- **RAG for images**: embeddings + vector search, the same architecture used
  for text RAG -- but you'll implement the tricky parts yourself.
- **Real metrics**: a personal golden set of queries with labeled relevant
  photos; evaluated with Recall@5 / Recall@10 / MRR.
- **Model adaptation**: zero-shot SigLIP2 baseline first, LoRA fine-tune only
  if the baseline misses the mark (measure, don't guess).
- **Two vector stores on purpose**: a pure-NumPy brute-force index (learning
  artifact + correctness reference) and LanceDB (the real store), kept in
  parity by a test.

## Roadmap

| Milestone | What | Status |
|---|---|---|
| **M1a** | Project scaffold, scanner (hash manifest, incremental indexing) | **<- you are here** |
| M1b | Embedder: SigLIP2 via open_clip, batch encoding on GPU | |
| M1c | Stores: NumPy `SimilarityIndex` + LanceDB, parity test | |
| M2 | FastAPI search API + Jinja2/vanilla-JS web UI | |
| M3 | Eval harness: golden set, Recall@5/10, MRR baseline metrics | |
| M4 | Docker Compose packaging + README with results | |
| M5 | LoRA fine-tune experiment (only if baseline is weak) | |
| M6 | PyInstaller installer | |
| M7 | Database backend for photo sources | |

## Quickstart (dev)

```powershell
uv sync                      # light deps only
uv run pytest                # tests (the scanner test FAILS until you implement it)
uv sync --extra ml           # when you reach M1b (downloads torch + model)
```

## Your first task

Implement `scan_photos()` in `src/photo_rag/indexer/scanner.py` until
`tests/test_scanner.py` passes. The file is full of hints -- hints escalate
from concept -> signature -> skeleton. Only peek at the solution if you're
genuinely stuck.

## Project layout

```
src/photo_rag/
  config.py           # paths + model name (edit PHOTO_ROOT to point at your photos)
  indexer/
    scanner.py        # TASK M1a: find photos, hash them, diff against manifest
    embedder.py       # M1b: SigLIP2 embeddings (hints inside)
    store.py          # M1c: SimilarityIndex interface + stubs
  eval/
    golden_set.example.yaml   # template for your labeled query set
docs/
  architecture.md     # detailed design doc
  make_architecture_pdf.py    # regenerates architecture.pdf
tests/
```