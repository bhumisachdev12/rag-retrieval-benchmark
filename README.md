# rag-retrieval-benchmark

A reproducible benchmark that compares three Retrieval-Augmented Generation (RAG) retrieval strategies on the **same document corpus** and the **same question set**, scored with [RAGAS](https://github.com/explodinggradients/ragas). This is not a chatbot — it's an evaluation harness for deciding which retrieval strategy actually performs better, with numbers to back it up.

## Overview

Three pipelines are built over identical FastAPI documentation and identical questions, differing only in **chunking strategy** and **retrieval strategy**:

| Pipeline | Chunking | Retrieval |
|---|---|---|
| **A** | Fixed-size, 500 tokens, no overlap | Top-4 similarity search |
| **B** | Recursive, structure-aware (headings/paragraphs) | Top-4 similarity search |
| **C** | Recursive, structure-aware | Top-8 similarity search → CrossEncoder rerank → Top-3 |

Each pipeline answers the same 20 questions, and every answer is scored with RAGAS across four metrics: **Context Precision**, **Context Recall**, **Faithfulness**, and **Answer Relevancy**. The benchmark produces a CSV of raw scores and a markdown report with an automatic verdict on which strategy wins and why.

## Architecture

```
                     ┌─────────────────┐
                     │   data/docs/*.md │
                     └────────┬────────┘
                              │
                        DocumentLoader
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
        Fixed Chunker   Recursive Chunker  Recursive Chunker
         (Pipeline A)      (Pipeline B)       (Pipeline C)
              │               │               │
              ▼               ▼               ▼
        Embeddings      Embeddings        Embeddings
      (MiniLM-L6-v2)   (MiniLM-L6-v2)    (MiniLM-L6-v2)
              │               │               │
              ▼               ▼               ▼
           Chroma          Chroma            Chroma
         Top-4 search    Top-4 search      Top-8 search
              │               │               │
              │               │               ▼
              │               │        CrossEncoder rerank
              │               │           → Top-3
              │               │               │
              ▼               ▼               ▼
              └───────────────┴───────────────┘
                              │
                       LLM Generation
                    (Groq → Ollama fallback)
                              │
                              ▼
                     RAGAS Evaluation
              (Context Precision / Recall,
               Faithfulness, Answer Relevancy)
                              │
                              ▼
        outputs/ragas_results.csv + comparison_table.md
```

## Folder structure

```
rag-retrieval-benchmark/
├── data/
│   ├── docs/              # 13 FastAPI documentation pages (markdown)
│   └── qa_pairs.json      # 20 question/ground-truth pairs
├── src/
│   ├── loader.py          # Loads markdown docs into LangChain Documents
│   ├── chunking.py        # FixedSizeChunker + RecursiveChunker
│   ├── embeddings.py       # sentence-transformers embedding wrapper
│   ├── retriever.py       # Chroma indexing + similarity search
│   ├── reranker.py        # CrossEncoder reranking (Pipeline C)
│   ├── generator.py       # LLM answer generation (Groq / Ollama)
│   ├── evaluator.py       # RAGAS evaluation wrapper
│   ├── benchmark.py       # Orchestrates everything end-to-end
│   └── utils.py           # Config, logging, shared settings
├── outputs/
│   ├── pipeline_a.json
│   ├── pipeline_b.json
│   ├── pipeline_c.json
│   ├── ragas_results.csv
│   └── comparison_table.md
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### Requirements

- Python 3.12
- A [Groq API key](https://console.groq.com/keys) (recommended), **or** a local [Ollama](https://ollama.com) install as a fallback

### Installation

```bash
git clone <this-repo>
cd rag-retrieval-benchmark

python3.12 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# edit .env and set GROQ_API_KEY=<your key>
```

If you don't set `GROQ_API_KEY`, the benchmark automatically falls back to Ollama. In that case, pull a model first:

```bash
ollama pull llama3.1
```

## Running the benchmark

Everything runs in one command, no manual steps:

```bash
python src/benchmark.py
```

This will:

1. Load all markdown docs from `data/docs/`
2. Build embeddings with `sentence-transformers/all-MiniLM-L6-v2`
3. Chunk, index, retrieve, (rerank), and generate answers for all 20 questions across Pipelines A, B, and C
4. Save each pipeline's raw outputs to `outputs/pipeline_{a,b,c}.json`
5. Score every pipeline with RAGAS
6. Write `outputs/ragas_results.csv`
7. Write `outputs/comparison_table.md` with an automatic verdict
8. Print the comparison table and verdict to the console

## Evaluation metrics

| Metric | What it measures |
|---|---|
| **Context Precision** | How much of the retrieved context is actually relevant to the question |
| **Context Recall** | How much of the ground-truth answer's supporting information was retrieved |
| **Faithfulness** | Whether the generated answer is factually grounded in the retrieved context (no hallucination) |
| **Answer Relevancy** | How directly the generated answer addresses the question asked |

All four are computed per-question by RAGAS using the configured LLM as judge, then averaged per pipeline.

## Example output

`outputs/comparison_table.md` (illustrative):

```markdown
# RAG Pipeline Comparison

| Metric | Pipeline A | Pipeline B | Pipeline C |
|---|---|---|---|
| Context Precision | 0.612 | 0.734 | **0.881** |
| Context Recall | 0.588 | **0.762** | 0.749 |
| Faithfulness | 0.701 | 0.755 | **0.902** |
| Answer Relevancy | 0.803 | 0.821 | **0.877** |

## Verdict

**Pipeline C** achieved the strongest overall RAGAS performance.

Pipeline C led on faithfulness and/or context precision because cross-encoder reranking
filtered noisy Top-8 retrieval results down to the 3 most relevant chunks before generation,
reducing irrelevant context reaching the LLM.

Pipeline B improved recall over Pipeline A by preserving paragraph and heading structure
during chunking, keeping semantically related content together instead of splitting it at
arbitrary token boundaries.

Pipeline A, using fixed-size chunking with no structural awareness, was the simplest and
fastest to index but produced the weakest retrieval quality of the three.
```

## Results

Run `python src/benchmark.py` to generate live results for your environment — scores depend on the LLM backend (Groq vs. Ollama) and model used as the RAGAS judge. The generated `outputs/ragas_results.csv` and `outputs/comparison_table.md` are the source of truth for your run.

## Future improvements

- Add a fourth pipeline using hybrid (BM25 + dense) retrieval
- Sweep chunk sizes and overlap as a hyperparameter grid instead of fixed values
- Add latency/cost tracking per pipeline alongside quality metrics
- Support additional judge LLMs to sanity-check RAGAS score stability across models
- Extend the corpus beyond a single documentation source once multi-domain retrieval is in scope
