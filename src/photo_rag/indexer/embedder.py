"""Embedder: image bytes -> float vectors. Milestone M1b -- hints only for now.

THE CORE TECHNOLOGY (30-second version):

    A vision-language model like SigLIP2 has two "towers":
      - an image encoder:  image  -> 768 floats (a point in 768-D space)
      - a text encoder:    text   -> 768 floats (a point in the SAME space)

    They were trained so that matching (image, caption) pairs land close
    together and non-matching pairs land far apart. THAT is why searching
    "amusement park" finds amusement-park photos: you embed the QUERY with
    the text tower and the PHOTOS with the image tower, then measure
    distance. No fine-tuning required -- this is the zero-shot baseline.

    Cosine similarity is the standard distance measure here:
        sim(a, b) = (a . b) / (|a| |b|)     in [-1, 1], higher = more similar
    SigLIP embeddings are usually L2-normalized, in which case cosine
    similarity is just a dot product. (You'll see this in M1c.)

YOUR M1b TASK (after M1a passes):
    1. load_model()  -- open_clip.load_model with config.MODEL_NAME
    2. embed_images()  -- batch encode with torch.no_grad(), normalize,
                          convert to float32 numpy arrays
    3. embed_text()   -- same for a query string; this is what the API will
                          call in M2

    Verify with a smoke test: embed one photo and the text "a photo",
    print their cosine similarity. It should be meaningfully higher than
    embedding "a photo" vs an unrelated text like "a rocket launch".
"""

from pathlib import Path

# HINT: these imports go INSIDE functions (lazy imports) so that `import
# photo_rag.indexer.embedder` doesn't pull in torch (2+ GB) for users who
# only run the scanner. Lazy imports are a standard trick for CLI tools.


class Embedder:
    """Loads SigLIP2 once, then encodes images/text in batches.

    Why a class instead of free functions? Model loading takes ~seconds and
    ~600MB RAM; you want to pay that ONCE and reuse the object. That's the
    'load once, encode many' pattern every inference service uses.
    """

    def load_model(self) -> None:
        """TODO(M1b):
        HINT: open_clip.create_model_and_transforms(config.MODEL_NAME)
        returns (model, preprocess, postprocess).
        model.eval().to("cuda") -- but write the device choice so it falls
        back to CPU with a warning (Docker CPU-only containers must work).
        """
        raise NotImplementedError("M1b")

    def embed_images(self, paths: list[Path], batch_size: int = 64) -> "list[list[float]]":
        """TODO(M1b):
        HINT:
          - PIL.Image.open(p).convert("RGB") then preprocess -> torch tensor
          - collate a batch, torch.no_grad() (saves memory, no gradients),
            model.encode_image(batch)
          - normalize: F.normalize(vec, dim=-1)
          - return .tolist() (JSON-serializable + LanceDB-friendly)
          - tqdm progress bar: you're indexing thousands of photos, feedback
            matters
        """
        raise NotImplementedError("M1b")

    def embed_text(self, query: str) -> "list[float]":
        """TODO(M1b):
        HINT: tokenizer = open_clip.get_tokenizer(config.MODEL_NAME);
        same no_grad + normalize pattern, batch size 1.
        """
        raise NotImplementedError("M1b")