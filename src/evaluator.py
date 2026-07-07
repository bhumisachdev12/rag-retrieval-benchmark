"""RAGAS-based evaluation of pipeline outputs."""

from __future__ import annotations

import logging

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import answer_relevancy, context_precision, context_recall, faithfulness
from ragas.run_config import RunConfig

from embeddings import EmbeddingModel
from generator import AnswerGenerator
from utils import SETTINGS

logger = logging.getLogger("rag_benchmark.evaluator")

METRICS = [context_precision, context_recall, faithfulness, answer_relevancy]
METRIC_NAMES = [m.name for m in METRICS]


class RagasEvaluator:
    """Runs RAGAS metrics over a pipeline's saved question/answer/context records."""

    def __init__(self, generator: AnswerGenerator, embedding_model: EmbeddingModel) -> None:
        self.llm = generator.llm
        self.embeddings = embedding_model.as_langchain_embeddings()
        # Local Ollama serves one generation at a time, and small models with
        # thinking enabled are slow per call. RAGAS's defaults (16 concurrent
        # workers, 180s timeout) queue far more requests than Ollama can serve
        # before the wall-clock timeout fires, which silently turns every
        # score into NaN. Groq's hosted API easily tolerates the defaults.
        if SETTINGS.use_groq:
            self.run_config = RunConfig()
        else:
            self.run_config = RunConfig(timeout=600, max_workers=2, max_retries=3, max_wait=90)

    def evaluate(self, records: list[dict]) -> dict[str, float]:
        dataset = Dataset.from_dict(
            {
                "question": [r["question"] for r in records],
                "answer": [r["answer"] for r in records],
                "contexts": [r["retrieved_chunks"] for r in records],
                "ground_truth": [r["ground_truth"] for r in records],
            }
        )
        logger.info("Running RAGAS evaluation over %d records", len(records))
        result = evaluate(
            dataset,
            metrics=METRICS,
            llm=self.llm,
            embeddings=self.embeddings,
            run_config=self.run_config,
            raise_exceptions=False,
        )
        df = result.to_pandas()
        nan_counts = df[METRIC_NAMES].isna().sum()
        if nan_counts.sum() > 0:
            logger.warning("RAGAS produced NaN scores per metric: %s", nan_counts.to_dict())
        scores = df[METRIC_NAMES].mean(skipna=True).to_dict()
        return {name: float(value) for name, value in scores.items()}
