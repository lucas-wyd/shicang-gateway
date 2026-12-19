# Overview of Tools

# ADR

## ADR #0: Hybrid retrieval pipeline

**Context.** Shicang's current keyword search matches literal words only, so colloquial questions and synonyms often miss the right entries. Pure vector search has the opposite weakness: proper nouns such as model and tool names get buried by semantically similar entries.

**Decision.** Use a hybrid pipeline: BM25 and vector retrieval recall candidates in parallel, RRF merges the two rankings, and a reranker reorders the shortlist by reading each query–entry pair.

**Rationale.** The two recall methods fail in different places, so combining them covers both exact terms and colloquial phrasing. RRF merges by rank because the two score scales are not comparable. The reranker adds content-level judgement that rank merging cannot provide.

**Consequences.** This pipeline is a hypothesis, not a proven design. The 60-task evaluation will measure each stage, and any component that does not earn its cost will be removed.

## ADR #1: Ollama for embeddings, llama.cpp for reranking

**Context.** The gateway needs two kinds of local inference: embeddings and reranking. Ollama has no rerank endpoint, while llama.cpp's llama-server exposes `/v1/rerank` and was verified with bge-reranker-v2-m3.

**Decision.** Use both tools on purpose: Ollama serves embeddings, llama.cpp serves reranking.

**Rationale.** Ollama makes model download and management easy. llama.cpp is the only one of the two that can rerank. Using both also means learning two serving styles, which is one of this project's goals.

**Consequences.** Two interfaces and two processes to maintain. If that burden grows, Tier 2 will reassess unifying on one tool.

## ADR #2: Tier 1 read-only, Postgres writes frozen

**Context.** Shicang is a running site with a production database. The gateway is unproven, and evaluation labels assume a fixed corpus.

**Decision.** Tier 1 is read-only retrieval over a frozen snapshot. Postgres writes stay frozen until Tier 2.

**Rationale.** A read-only gateway cannot disturb or endanger the running site. A fixed corpus keeps evaluation results valid. Freezing writes also controls scope: the write path needs a review layer, permissions and a tunnel, and retrieval value should be proven first.

**Consequences.** The gateway cannot add or update entries in Tier 1. Uploads continue through the existing browser route until the Tier 2 write path is built.

## ADR #3: Field evidence instead of generated reasons

**Context.** Search results need some explanation of why an entry was returned. A small local model could generate a one-line reason for each result.

**Decision.** Return deterministic field evidence instead: matched topic, tags, keywords and scores. No generated reasons.

**Rationale.** A small model can drift from the actual data and invent justifications. Field evidence is trustworthy, verifiable and direct, and it is reproducible — the same query always shows the same evidence, which helps debugging and evaluation.

**Consequences.** Explanations are less fluent than generated text. In return they cost no extra inference and can never claim a match that did not happen.

# Tools overview

The gateway itself runs in Docker. The two models run on the host and are called over HTTP, so the gateway container stays small and the models can use the host's hardware directly.

- **Ollama** serves the embedding model. It downloads and manages models with one command, which keeps setup simple.
- **llama.cpp** (`llama-server`) serves the reranker through its `/v1/rerank` endpoint, because Ollama has no rerank endpoint.
- **BM25** runs inside the gateway process over the frozen corpus snapshot; no external search service is needed at this corpus size.

Using two serving tools is deliberate: this project is also for learning how local inference serving works, and the two tools show two different styles. The cost is two interfaces and two processes to maintain (see ADR #1).

# Concepts

- **Retrieval pipeline**: recall first, then rank. Cheap methods gather a candidate list; an expensive method reorders only that shortlist.

- **Lexical vs vector retrieval**: lexical (BM25) matches literal words and is strong on proper nouns; vector retrieval matches meaning and is strong on colloquial phrasing and synonyms. Each fails where the other works.

- **Reranking**: a model reads each query–entry pair and scores relevance, then reorders the shortlist. Unlike rank fusion, it reads content.

- **Local inference serving**: models run on my own machine behind an HTTP interface, so corpus data never leaves the machine.

- **Recall@10**: of all relevant entries, how many appear in the top 10. Example: 4 relevant entries, 3 in the top 10, Recall@10 = 0.75. Order does not matter; it measures coverage.

- **nDCG@5** (Normalized Discounted Cumulative Gain): how well the top 5 are ordered. Relevant entries ranked higher count more; the score is divided by the ideal ordering, so 1.0 is a perfect ranking. Example: grades [2, 0, 1, 0, 0] against the ideal [2, 1, 0, 0, 0] gives nDCG@5 ≈ 0.96. (gain = 2^grade − 1, discounted by log2(rank + 1)).

# models.lock — hands-on lessons so far

- `llama-server` needs `--reranking` (with `--pooling rank`) to expose `POST /v1/rerank`. The endpoint is not OpenAI-compatible.
- `--reranking` and `--embedding` are separate modes: one process serves one mode, so embedding and reranking need separate processes and ports.
- Verified working: `bge-reranker-v2-m3` (GGUF, Q8_0) under `llama-server --reranking`. Scores returned are raw logits, not probabilities, so any refusal threshold must be calibrated on these scores, not assumed to be between 0 and 1.
- Failed: two Qwen3-Reranker GGUF builds did not load on llama.cpp b6497 (tensor-count mismatch, 311 vs 310). Lesson: pin the llama.cpp version and the exact model file together in models.lock, and re-verify after upgrades.
- Ollama has no native rerank endpoint (issue #3368, open since March 2024), so reranking cannot move to Ollama until that lands.
- The embedding model is not chosen yet. It will be added here only after it is verified running on my machine.
