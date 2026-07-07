"""Chunking strategies used by the three retrieval pipelines."""

from __future__ import annotations

import logging

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter, TokenTextSplitter

from utils import SETTINGS

logger = logging.getLogger("rag_benchmark.chunking")


class FixedSizeChunker:
    """Pipeline A: fixed-size, non-overlapping token chunks."""

    def __init__(self, chunk_size: int = SETTINGS.fixed_chunk_size, chunk_overlap: int = SETTINGS.fixed_chunk_overlap) -> None:
        self.splitter = TokenTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def split(self, documents: list[Document]) -> list[Document]:
        chunks = self.splitter.split_documents(documents)
        logger.info("FixedSizeChunker produced %d chunks", len(chunks))
        return chunks


class RecursiveChunker:
    """Pipelines B & C: recursive splitting that preserves headings and paragraphs."""

    def __init__(
        self,
        chunk_size: int = SETTINGS.recursive_chunk_size,
        chunk_overlap: int = SETTINGS.recursive_chunk_overlap,
    ) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n## ", "\n### ", "\n\n", "\n", ". ", " ", ""],
        )

    def split(self, documents: list[Document]) -> list[Document]:
        chunks = self.splitter.split_documents(documents)
        logger.info("RecursiveChunker produced %d chunks", len(chunks))
        return chunks
