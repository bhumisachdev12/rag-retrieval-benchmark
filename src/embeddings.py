"""Embedding model wrapper shared across all pipelines."""

from __future__ import annotations

import logging

from langchain_huggingface import HuggingFaceEmbeddings

from utils import SETTINGS

logger = logging.getLogger("rag_benchmark.embeddings")


class EmbeddingModel:
    """Thin wrapper around a sentence-transformers embedding model."""

    def __init__(self, model_name: str = SETTINGS.embedding_model) -> None:
        logger.info("Loading embedding model: %s", model_name)
        self.model = HuggingFaceEmbeddings(model_name=model_name)

    def as_langchain_embeddings(self) -> HuggingFaceEmbeddings:
        return self.model
