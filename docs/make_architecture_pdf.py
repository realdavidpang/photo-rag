"""Generate docs/architecture.pdf -- the visual companion to architecture.md.

Run:  uv run python docs/make_architecture_pdf.py
(Requires the dev dependency group: matplotlib. `uv sync` installs it.)

The diagram is regenerated on every milestone completion so the PDF always
matches the implementation state -- docs that can't be regenerated go stale.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent / "architecture.pdf"

# Milestone status -- updated as you complete milestones. This is how the
# PDF stays honest about what exists vs. what's planned.
STATUS_DONE = "#2e7d32"     # implemented
STATUS_NEXT = "#f9a825"     # your current task
STATUS_TODO = "#9e9e9e"     # planned


def box(ax, xy, wh, title, subtitle, color, title_color="white"):
    x, y = xy
    w, h = wh
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.02",
            linewidth=1.5, edgecolor=color, facecolor="white",
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (x + 0.005, y + h - 0.075), w - 0.01, 0.07,
            boxstyle="round,pad=0.01,rounding_size=0.015",
            linewidth=0, facecolor=color,
        )
    )
    ax.text(x + w / 2, y + h - 0.04, title, ha="center", va="center",
            fontsize=10, fontweight="bold", color=title_color)
    ax.text(x + w / 2, y + (h - 0.075) / 2, subtitle, ha="center", va="center",
            fontsize=7.5, color="#212121")


def arrow(ax, p1, p2, label=""):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                                 linewidth=1.4, color="#455a64"))
    if label:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my + 0.015, label, ha="center", fontsize=7,
                color="#455a64", style="italic")


def main() -> None:
    fig, ax = plt.subplots(figsize=(11.7, 8.3))  # A4 landscape
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.965, "photo-rag — semantic photo search (RAG for images)",
            ha="center", fontsize=15, fontweight="bold")
    ax.text(0.5, 0.935, "SigLIP2 embeddings · incremental indexing · dual vector store · measured retrieval",
            ha="center", fontsize=9, color="#546e7a")

    # ---- Indexing pipeline (top row) ----
    box(ax, (0.03, 0.72), (0.17, 0.16), "1. Photo folders",
        "your images on disk\n(nature, landscapes, people)", STATUS_TODO)
    box(ax, (0.27, 0.72), (0.20, 0.16), "2. Scanner  [M1a]",
        "find photos → hash CONTENTS →\ndiff vs manifest →\nNEW / CHANGED / UNCHANGED / DELETED",
        STATUS_NEXT)
    box(ax, (0.54, 0.72), (0.20, 0.16), "3. Embedder  [M1b]",
        "SigLIP2 image tower\n(SHA256 open weights)\n→ 768 floats, L2-normalized",
        STATUS_TODO)
    box(ax, (0.54, 0.46), (0.20, 0.16), "3b. Same model, text tower",
        "query text → 768 floats\nin the SAME vector space\n(why 'amusement park'\nfinds amusement-park photos)",
        STATUS_TODO)

    # ---- Storage (middle) ----
    box(ax, (0.27, 0.46), (0.20, 0.16), "4a. NumPy index  [M1c]",
        "brute force: one matmul =\ncosine similarity for ALL photos\n= learning + correctness reference",
        STATUS_TODO)
    box(ax, (0.27, 0.24), (0.20, 0.16), "4b. LanceDB  [M1c]",
        "real store: on-disk, scalable,\nmetadata filtering (tags)\nparity-tested against 4a",
        STATUS_TODO)

    # ---- Serving (bottom row) ----
    box(ax, (0.54, 0.24), (0.20, 0.16), "5. Search API  [M2]",
        "FastAPI  GET /api/search?q=...\nembed query → top-k\nby cosine similarity",
        STATUS_TODO)
    box(ax, (0.79, 0.24), (0.17, 0.16), "6. Web UI  [M2]",
        "Jinja2 + vanilla JS\ndebounced search box\nimage grid results",
        STATUS_TODO)
    box(ax, (0.03, 0.24), (0.17, 0.16), "7. Eval harness  [M3]",
        "golden set: 50-100 queries\nyou label by hand →\nRecall@5/10 · MRR",
        STATUS_TODO)

    # ---- Arrows ----
    arrow(ax, (0.20, 0.80), (0.27, 0.80), "scan")
    arrow(ax, (0.47, 0.80), (0.54, 0.80), "only new/changed")
    arrow(ax, (0.64, 0.72), (0.47, 0.62), "vectors")
    arrow(ax, (0.40, 0.62), (0.40, 0.62))  # noop spacer
    arrow(ax, (0.37, 0.54), (0.37, 0.40))
    arrow(ax, (0.64, 0.46), (0.64, 0.40), "query vec")
    arrow(ax, (0.54, 0.32), (0.47, 0.32), "top-k")
    arrow(ax, (0.74, 0.32), (0.79, 0.32), "JSON")
    arrow(ax, (0.20, 0.32), (0.27, 0.32), "labels")

    # ---- Legend ----
    ax.plot([0.05, 0.08], [0.09, 0.09], color=STATUS_DONE, lw=8, solid_capstyle="butt")
    ax.text(0.09, 0.09, "done", fontsize=8, va="center")
    ax.plot([0.15, 0.18], [0.09, 0.09], color=STATUS_NEXT, lw=8, solid_capstyle="butt")
    ax.text(0.18, 0.09, "your current task", fontsize=8, va="center")
    ax.plot([0.33, 0.36], [0.09, 0.09], color=STATUS_TODO, lw=8, solid_capstyle="butt")
    ax.text(0.36, 0.09, "planned milestone", fontsize=8, va="center")
    ax.text(0.05, 0.045,
            "Design decisions: content-hash manifest over mtimes (sync-proof) · pure-function diff core "
            "(testable) · two stores behind one interface (parity test) · zero-shot baseline before any fine-tune.",
            fontsize=7.5, color="#546e7a")

    fig.savefig(OUT, bbox_inches="tight")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()