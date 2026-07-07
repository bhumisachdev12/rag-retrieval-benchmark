"""Chroma-backed vector store and retrieval."""

from __future__ import annotations

import logging
import shutil

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from utils import CHROMA_DIR

logger = logging.getLogger("rag_benchmark.retriever")


class ChromaRetriever:
    """Builds a per-pipeline Chroma collection and retrieves top-k chunks."""

    def __init__(self, collection_name: str, embedding_model: HuggingFaceEmbeddings) -> None:
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        self.persist_dir = str(CHROMA_DIR / collection_name)
        shutil.rmtree(self.persist_dir, ignore_errors=True)
        self.store: Chroma | None = None

    def index(self, chunks: list[Document]) -> None:
        logger.info("Indexing %d chunks into Chroma collection '%s'", len(chunks), self.collection_name)
        self.store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embedding_model,
            collection_name=self.collection_name,
            persist_directory=self.persist_dir,
        )

    def retrieve(self, query: str, top_k: int) -> list[Document]:
        if self.store is None:
            raise RuntimeError("Call index() before retrieve().")
        return self.store.similarity_search(query, k=top_k)
