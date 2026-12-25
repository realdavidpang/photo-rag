"""Eval package (M3): golden-set harness + metrics.

WHAT YOU'LL BUILD (hints so the shape is clear early):

    metrics.py:
      recall_at_k(relevant_ids, retrieved_ids, k)  -- of the photos that
        SHOULD be in the top k, how many actually are? 0.0..1.0
      mean_reciprocal_rank(...) -- rewards putting the FIRST relevant photo
        at rank 1: 1/rank of the best hit, averaged over queries.
      Both are ~5 lines each with set operations. Write them TDD-style:
        test first, then implement.

    harness.py:
      load golden_set.yaml, run embed_text() on each query, search the
      store, compute metrics, print a table. Run it before AND after any
      model change (baseline vs. M5 LoRA) -- that comparison table goes
      in the README.

    test_metrics.py:
      hand-compute expected values for tiny cases. (Recall@2 of ["a","b"]
      against retrieved ["b","c"] is 0.5. Prove your code knows that.)
"""