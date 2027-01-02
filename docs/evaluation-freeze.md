# Evaluation freeze record

Frozen on 2026-12-30, before the sealed pool was generated or labelled.
Nothing in this record may change after sealed labelling starts; any change
creates a new system version that needs a new sealed set to prove itself.

## System under test

- Code: `level-3b` tag (core freeze). Level 3C adds evaluation only.
- Pipeline: BM25 top 20 + embedding top 20 (parallel) -> RRF fusion ->
  rerank all fused candidates -> filter below refusal threshold -> top 5.
- Refusal threshold: -2.4 (calibrated on the development set only).
- Embedding: Ollama `bge-m3`, 1024-dim, `http://localhost:11434`.
- Reranker: llama.cpp `bge-reranker-v2-m3` Q8_0 GGUF,
  SHA-256 `a43c7c9b11a4c1517e5bf95151960e1621d1b72f7a493364b01e386cf1aaa1d3`,
  `http://localhost:8080`, server started with `-ub 2048`.
- Runtime versions and endpoints: see `models.lock`.

## Corpus and tasks

- Frozen corpus snapshot: 137 entries, 2026-12-18,
  SHA-256 `9663ee1f9e102c259198ff4a4af303c5884d99984fd115d410408a7cda4dab68`.
  The snapshot itself never enters this repo.
- 60 tasks: development 20 (14 answerable + 6 unanswerable),
  sealed 40 (30 answerable + 10 unanswerable). A9 was found missing from
  the task file on 2026-12-30 (lost in the 2026-12-18 manual split
  adjustment) and restored from the curator's memory before any sealed
  labelling; the sealed pool was regenerated afterwards. Task text is the query,
  verbatim; no query rewriting in Tier 1.
- Development qrels: 790 judgments, finalised 2026-12-27.
- Pooling, labelling and gap-filling rules: `docs/labelling-rules.md`
  (amended 2026-12-27; sealed set uses the identical method).

## Scoring conventions

- Grades: 0 irrelevant, 1 partly relevant, 1+ partly relevant but enough
  to act on alone, 2 highly relevant.
- nDCG@5 relevance mapping: 0->0, 1->1, 1+->1, 2->2, linear gain.
  1+ differs from 1 in answerability, not relevance; answerability is
  governed by the refusal line and reported through actionable Recall.
- Recall@10 reported both ways: all-relevant (grades 1/1+/2) as the main
  indicator, actionable (grades 1+/2) alongside.
- Ranking means are over answerable (A) tasks only. Unanswerable (U) tasks
  are judged on refusal behaviour, not ranking.
- Scorers: `scripts/score.py` (gateway systems),
  `scripts/site_search_baseline.mjs` (site search replica).

## Development-set baselines (means over 14 answerable tasks)

| System | nDCG@5 | Recall@10 | Actionable Recall@10 |
| --- | --- | --- | --- |
| BM25 | 0.398 | 0.490 | 0.595 |
| Site search (MiniSearch replica) | 0.689 | 0.707 | 0.758 |
| RRF fusion | 0.680 | 0.757 | 0.855 |
| Fusion + rerank | 0.817 | 0.826 | 0.910 |
| Embedding only | 0.827 | 0.841 | 0.937 |

Notes:

- Site search is Shicang's in-site MiniSearch configuration (field boosts
  title 4, description/topics/tags 3, note/summary 2; Chinese segmentation
  with stop words; prefix and fuzzy 0.15; OR combination) replicated over
  the frozen snapshot, because the live site corpus has grown past 137
  entries and would not be comparable. Measured on the project machine
  (Node v23.6.0, minisearch 7.3.0); the Chinese segmenter ships with Node,
  so scores can shift slightly across Node versions. Sealed-set site
  search must run on the same machine for comparability.
- Site search has no refusal mechanism: on the 6 development U tasks it
  returned 57-101 results each, top-1 grade 0 every time.
- Fusion underperforms embedding-only on the development set; reranking
  recovers most of the loss but does not beat embedding-only there.
  Recorded as measured, not adjusted.

## Acceptance hypothesis

From the project plan, verbatim:

> **Acceptance line as hypothesis:** `nDCG@5` and `Recall@10` beating the
> strongest non-AI baseline by 0.10 is a falsifiable hypothesis, not a
> guaranteed deliverable. If missed, report it honestly.

The strongest non-AI baseline on the development set is site search
(nDCG@5 0.689, Recall@10 0.707). The hypothesis is judged on the sealed
set. Latency (P95), per-call cost, offline privacy and 10,000-item
scaling are reported separately.
