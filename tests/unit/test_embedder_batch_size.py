"""Passages must be encoded in small batches so the 1 GB worker container is not OOM-killed."""

import numpy as np

from homespace_ai.knowledge.ingestion.embedder import PASSAGE_BATCH_SIZE, LocalE5EmbeddingAdapter


class _FakeModel:
    def __init__(self) -> None:
        self.kwargs: dict = {}

    def encode(self, passages, **kwargs):
        self.kwargs = kwargs
        return np.zeros((len(passages), 384), dtype="float32")


def test_embed_passages_uses_the_small_batch_size() -> None:
    adapter = LocalE5EmbeddingAdapter()
    model = _FakeModel()
    adapter._model = model  # skip the real model download

    vectors = adapter.embed_passages(["a", "b", "c"])

    assert len(vectors) == 3
    assert model.kwargs["batch_size"] == PASSAGE_BATCH_SIZE
    assert PASSAGE_BATCH_SIZE <= 8
