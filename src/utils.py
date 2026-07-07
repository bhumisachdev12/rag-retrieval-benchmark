"""Shared configuration, logging, and constants for the benchmark."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "data" / "docs"
QA_PAIRS_PATH = ROOT_DIR / "data" / "qa_pairs.json"
OUTPUTS_DIR = ROOT_DIR / "outputs"
CHROMA_DIR = ROOT_DIR / ".chroma"


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure a shared console logger for the whole project."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )
    return logging.getLogger("rag_benchmark")


@dataclass
class Settings:
    """Central configuration for models and pipeline parameters."""

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    groq_api_key: str | None = field(default_factory=lambda: os.getenv("GROQ_API_KEY"))
    groq_model: str = "llama-3.3-70b-versatile"
    ollama_model: str = "qwen3:8b"
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    fixed_chunk_size: int = 500
    fixed_chunk_overlap: int = 0

    recursive_chunk_size: int = 1000
    recursive_chunk_overlap: int = 100

    top_k_standard: int = 4
    top_k_pre_rerank: int = 8
    top_k_post_rerank: int = 3

    llm_temperature: float = 0.0

    @property
    def use_groq(self) -> bool:
        return bool(self.groq_api_key)


SETTINGS = Settings()
