# photo-rag Architecture — a newbie-friendly walkthrough

> Generate the PDF version: `uv run python docs/make_architecture_pdf.py`
> (This document is updated as milestones complete; the PDF is a snapshot.)

## 0. The one-paragraph version

You want to search photos by MEANING, not filenames. The trick: a model
called **SigLIP2** can turn any photo into a list of 768 numbers ("an
embedding") and any sentence into a list of 768 numbers, such that a photo
and a sentence describing it get SIMILAR lists. So: embed every photo once
(store the numbers), then when you search, embed your query and find the
stored photos whose number-lists are closest. "RAG" is just the plumbing
around that idea: ingestion, storage, retrieval, and a UI.

## 1. The pipeline, step by step

```
 +-----------+     +-------------+     +------------------+     +-------------+
 |  Your     | --> |  Scanner    | --> |  Embedder        | --> |  Vector     |
 |  photo    |     |  (what's    |     |  SigLIP2 image   |     |  Store      |
 |  folders  |     |  new/edited)|     |  tower -> 768    |     |  NumPy ref  |
 +-----------+     |  hashes     |     |  floats          |     |  + LanceDB  |
                   +-------------+     +------------------+     +------+------+
                                                                        |
 +-----------+     +-------------+     +------------------+              |
 |  Web UI   | <-- |  FastAPI    | <-- |  Search          | <------------+
 |  (Jinja2  |     |  /api/      |     |  embed query ->  |   top-k by
 |  + JS)    |     |  search     |     |  cosine similarity|  cosine sim
 +-----------+     +-------------+     +------------------+
```

### 1.1 Scanner (`indexer/scanner.py`) — M1a, YOUR FIRST TASK

**Problem it solves:** embedding 5,000 photos takes minutes; adding 20 new
ones shouldn't cost minutes. **Solution:** a manifest (JSON) mapping each
photo path to a hash of its file CONTENTS. On each run: hash everything,
diff against the manifest → NEW / CHANGED / UNCHANGED / DELETED. Only
new+changed get embedded. This is the same trick `make` and `rsync` use.

**Why content hashes, not timestamps:** copying or cloud-syncing a file
changes its modified-time without changing the photo. Content doesn't lie.

**Key design lesson baked into the tests:** `diff_against_manifest` is a
PURE function (dicts in, ScanResult out, no disk). Pure functions are
trivially unit-testable. Disk I/O lives at the edges.

### 1.2 Embedder (`indexer/embedder.py`) — M1b

**The model:** SigLIP2-base (`google/siglip2-base-patch16-256`), Apache-2.0
open weights, loaded via the `open_clip` library. "SigLIP" = SIgLU-sigmoid
Loss for Image-Text Pretraining: instead of comparing every image against
every image in a batch (contrastive/softmax loss), it classifies each
(image, caption) pair independently with a sigmoid. Better retrieval at
scale — that's the "latest AI stack" part of your 2027 goal.

**Two towers, one space:** the image tower and text tower were trained so
matching pairs land close together. At search time you embed the QUERY with
the text tower — that's all "semantic search" is.

**Engineering details you'll implement:** batch encoding under
`torch.no_grad()` (no gradients needed at inference), L2-normalization
(makes cosine similarity a plain dot product), lazy `import torch` (the
scanner must run without torch installed), and device fallback (CUDA → CPU).

### 1.3 Vector store (`indexer/store.py`) — M1c, "stack them"

Two stores behind ONE `VectorStore` interface:

| | NumpySimilarityIndex | LanceDB |
|---|---|---|
| What | (N, 768) array, one matmul | on-disk embedded DB |
| Speed | sub-ms at 5k photos | scales to millions |
| Job | LEARNING + correctness reference | production storage |
| Extra | — | metadata filtering (tags), persistence |

A **parity test** asserts both return the same top-k. When stores disagree,
one has a bug — that's the point of keeping two. The `tags` field exists in
the schema from day one so a future face-detector ("selfie" boost) drops in
with no migration.

### 1.4 Search API + UI (`search/`) — M2

FastAPI: `GET /api/search?q=...` → embed text → store.search → JSON.
One Jinja2 page + vanilla JS (debounced input, fetch, image grid). API-first
so the endpoint is reusable and testable — system design practice.

### 1.5 Evaluation (`eval/`) — M3, the "resume-worthy" part

**Golden set:** 50–100 queries you write, each with the photos that SHOULD
be found. Metrics:
- **Recall@5 / Recall@10** — of the relevant photos, what fraction appear in
  the top 5/10 results?
- **MRR** — how high up does the first relevant photo appear? (1/rank.)

Measure the zero-shot baseline → publish in README → (optionally) LoRA
fine-tune in M5 → measure again → the before/after table IS the story of
your repo. **Measure, don't guess.**

## 2. Milestones

- **M1a** scanner (hash manifest, diffing) ← you are here
- **M1b** embedder (SigLIP2, batching, GPU)
- **M1c** stores (NumPy + LanceDB + parity test)
- **M2** FastAPI + web UI
- **M3** eval harness + baseline metrics
- **M4** Docker Compose + README with results
- **M5** LoRA fine-tune experiment (only if baseline is weak)
- **M6** PyInstaller installer
- **M7** database backend for photo sources

## 3. Design decisions log (the "why" a interviewer will ask about)

1. **Zero-shot first, fine-tune second** — establish the baseline with real
   metrics before spending GPU time; fine-tune only what the metrics say.
2. **Two vector stores** — cheap learning + production behavior, cross-checked.
3. **Pure-function core, I/O at the edges** — testability by structure.
4. **Content hashes over mtimes** — correctness against sync/copy noise.
5. **Tags column from day one** — future face search without a migration.
6. **API-first web layer** — reusable endpoint, testable, system-design skill.