"""CrossEncoder reranking used by Pipeline C."""

from __future__ import annotations

import logging

from langchain_core.documents import Document
from sentence_transformers import CrossEncoder

from utils import SETTINGS

logger = logging.getLogger("rag_benchmark.reranker")


class CrossEncoderReranker:
    """Reranks retrieved chunks with a cross-encoder and keeps the best N."""

    def __init__(self, model_name: str = SETTINGS.reranker_model) -> None:
        logger.info("Loading cross-encoder reranker: %s", model_name)
        self.model = CrossEncoder(model_name)

    def rerank(self, query: str, documents: list[Document], top_n: int) -> list[Document]:
        if not documents:
            return []
        pairs = [(query, doc.page_content) for doc in documents]
        scores = self.model.predict(pairs)
        ranked = sorted(zip(scores, documents), key=lambda pair: pair[0], reverse=True)
        return [doc for _, doc in ranked[:top_n]]
