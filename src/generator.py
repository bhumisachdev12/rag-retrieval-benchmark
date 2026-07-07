"""LLM answer generation with automatic Groq -> Ollama fallback."""

from __future__ import annotations

import logging

from langchain_core.documents import Document
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from utils import SETTINGS

logger = logging.getLogger("rag_benchmark.generator")

SYSTEM_PROMPT = (
    "You are a technical assistant answering questions about the FastAPI documentation. "
    "Answer strictly using the provided context. If the context does not contain the answer, "
    "say you don't know. Be concise and precise."
)


class AnswerGenerator:
    """Generates answers grounded in retrieved context chunks."""

    def __init__(self) -> None:
        self.llm: BaseChatModel = self._build_llm()

    def _build_llm(self) -> BaseChatModel:
        if SETTINGS.use_groq:
            from langchain_groq import ChatGroq

            logger.info("Using Groq LLM: %s", SETTINGS.groq_model)
            return ChatGroq(
                model=SETTINGS.groq_model,
                api_key=SETTINGS.groq_api_key,
                temperature=SETTINGS.llm_temperature,
            )

        from langchain_ollama import ChatOllama

        logger.info("GROQ_API_KEY not set, falling back to Ollama LLM: %s", SETTINGS.ollama_model)
        return ChatOllama(
            model=SETTINGS.ollama_model,
            base_url=SETTINGS.ollama_base_url,
            temperature=SETTINGS.llm_temperature,
            # Thinking models (e.g. qwen3) emit long <think> chains by default,
            # which multiplies latency ~25x for both generation and RAGAS's
            # judge calls without improving answer quality here.
            reasoning=False,
        )

    def generate(self, question: str, context_chunks: list[Document]) -> str:
        context_text = "\n\n---\n\n".join(chunk.page_content for chunk in context_chunks)
        user_prompt = f"Context:\n{context_text}\n\nQuestion: {question}\n\nAnswer:"
        messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)]
        response = self.llm.invoke(messages)
        return response.content.strip()
