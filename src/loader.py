"""Loads the technical documentation corpus from data/docs."""

from __future__ import annotations

import logging
from pathlib import Path

from langchain_core.documents import Document

from utils import DOCS_DIR

logger = logging.getLogger("rag_benchmark.loader")


class DocumentLoader:
    """Loads every markdown file in a directory into LangChain Documents."""

    def __init__(self, docs_dir: Path = DOCS_DIR) -> None:
        self.docs_dir = docs_dir

    def load(self) -> list[Document]:
        paths = sorted(self.docs_dir.glob("*.md"))
        if not paths:
            raise FileNotFoundError(f"No markdown documents found in {self.docs_dir}")

        documents: list[Document] = []
        for path in paths:
            text = path.read_text(encoding="utf-8").strip()
            if not text:
                continue
            documents.append(Document(page_content=text, metadata={"source": path.name}))

        logger.info("Loaded %d documents from %s", len(documents), self.docs_dir)
        return documents
