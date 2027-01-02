# Evaluation Report: Local Retrieval Gateway for a Personal Bookmark Corpus

## Abstract

I built a local, read-only retrieval gateway for my own bookmark
collection: I describe what I am looking for in plain words, and
it returns the saved items most likely to answer it, or refuses
when nothing fits. This report evaluates that gateway over a
frozen snapshot of 137 bookmarks. The pipeline combines BM25 and
dense embedding retrieval (bge-m3), reciprocal-rank fusion,
cross-encoder reranking (bge-reranker-v2-m3), and a calibrated
refusal threshold. I designed the evaluation, labelled the tasks,
and implemented the pipeline and scoring scripts.

On a sealed set of 40 tasks never used for tuning, the pipeline's
pre-refusal ranking reaches **nDCG@5 0.784** and **Recall@10 0.808**
on answerable tasks. That beats the strongest non-AI baseline (a
replica of the in-site search) by 0.122 and 0.109, meeting the
pre-registered +0.10 acceptance hypothesis for ranking quality.

The refusal threshold, measured separately, rejects 9 of 10
unanswerable tasks but also blocks 8 answerable ones.

## What I built and what I found

The gateway is a local command-line tool over my bookmark
collection. It runs entirely on my laptop: two retrievers
(keyword BM25 and dense embeddings) propose candidates,
reciprocal-rank fusion merges them, a cross-encoder reranks
the merged list, and a calibrated threshold decides whether
anything is good enough to return.

On the sealed set it beats the site's own search by 0.122
nDCG@5 and 0.109 Recall@10 before refusal filtering. The
reranker earns its extra seconds on sealed tasks but not on
development tasks, and the refusal threshold is visibly too
strict for spoken wording. Details, methodology, and failure
analysis follow.

## 1. Setup

### Corpus

- Snapshot of **137 bookmarks**, frozen 2026-12-18.
- SHA-256 in [docs/evaluation-freeze.md](evaluation-freeze.md);
  model versions and hashes in [models.lock](../models.lock).
- The snapshot, sealed task set, and model weights stay out of the
  public repository.

Sealed scoring ran on 2026-12-31 local time (UTC+8; run log
2026-12-30T17:29Z), against core tag `47fe1d1` with scoring
scripts at commit `b296387`.

### Tasks

60 tasks in my own words:

| Split | Answerable | Unanswerable |
|---|---|---|
| Development | 14 | 6 |
| Sealed | 30 | 10 |

Queries are used verbatim; the current release does no rewriting. All 10
sealed unanswerable tasks were verified against the full
137-item corpus (post-hoc check, 2 January 2027): no item
answers any of them.

One sealed task labelled answerable turned out, under the strict
labelling standard below, to have only grade-1 items and no
actionable (1+ or 2) item. By the refusal rule it should be
refused. I keep the frozen labels and disclose the consequence:

- actionable Recall averages cover **29** sealed tasks;
- nDCG and ordinary Recall cover **30**;
- refusal counts use the original 30/10 assignment.

### Labelling

For each task, the pool is the union of BM25 top-20 and embedding
top-20, plus 5 randomly sampled residual items, shuffled blind to
source.

Grades:

- **0** — irrelevant
- **1** — partly relevant
- **1+** — partly relevant, but sufficient to act on alone
- **2** — highly relevant

The relevance standard is strict: only an item that directly
treats the topic counts as relevant. A sibling topic scores 0;
an item that contains the topic as part of a larger whole
counts.

After labelling, an AI assistant ran a targeted full-corpus
gap-filling pass and I adjudicated each proposed
addition. Per the labelling rules this pass is targeted,
non-exhaustive, and reviewer-dependent, so it cannot bound what
the pool still misses.

Three external reviews of the sealed labels were likewise
adjudicated item by item by me.

Final sealed judgments: **1581** (37 grade-2, 28 grade-1+,
66 grade-1, 1450 grade-0).

Unlabelled items default to 0, so Recall figures are pooled
estimates, not exact recall (see Limitations).

### Metrics

In plain terms: nDCG@5 measures how well the top five results
are ordered; Recall@10 measures how many of the relevant items
appear in the first ten; actionable Recall counts only items
good enough to act on alone.

- **nDCG@5** — linear gain, relevance map 0/1/1+/2 → 0/1/1/2.
- **Recall@10** — over all relevant items {1, 1+, 2}.
- **Actionable Recall@10** — over {1+, 2}.

Means are over answerable tasks only, with the actionable
denominator noted above.

Ranking quality and refusal behaviour are measured separately:

- `score.py` applies no threshold and no serving limit, so all
  ranking scores are **pre-refusal**.
- `top_scores.py` checks the top-1 reranker score against the
  threshold.

## 2. Systems Compared

- **BM25** — lexical baseline.
- **In-site search** — faithful replica of the production
  MiniSearch configuration, run over the frozen snapshot (the live
  corpus has since changed). The strongest non-AI baseline.
- **Embedding** — bge-m3 dense retrieval only.
- **Fusion** — BM25 top-20 + embedding top-20 merged by
  reciprocal-rank fusion (RRF constant k = 60, equal weights).
- **Fusion + rerank** — all fused candidates reranked by
  bge-reranker-v2-m3 (Q8_0 GGUF). In serving, results are then
  filtered by the refusal threshold (-2.4, calibrated on the
  development set only) and limited to five.

A full-context baseline was not run (see Limitations).

## 3. Results

### Development set (14 answerable tasks)

| System | nDCG@5 | Recall@10 | Actionable |
|---|---|---|---|
| BM25 | 0.398 | 0.490 | 0.595 |
| In-site search | 0.689 | 0.707 | 0.758 |
| Fusion | 0.680 | 0.757 | 0.855 |
| Fusion + rerank | 0.817 | 0.826 | 0.910 |
| Embedding | 0.827 | 0.841 | 0.937 |

### Sealed set (30 answerable tasks; actionable over 29)

| System | nDCG@5 | Recall@10 | Actionable |
|---|---|---|---|
| BM25 | 0.451 | 0.481 | 0.539 |
| In-site search | 0.662 | 0.699 | 0.798 |
| Fusion | 0.636 | 0.744 | 0.839 |
| Embedding | 0.717 | 0.792 | 0.869 |
| Fusion + rerank | **0.784** | **0.808** | **0.897** |

### Reading the results

The acceptance hypothesis was beating the strongest non-AI
baseline by 0.10 on nDCG@5 and Recall@10. On pre-refusal sealed
rankings the pipeline exceeds in-site search by **0.122** and
**0.109**: the hypothesis is met for ranking quality. Whether
the same margin holds after threshold filtering is not
established by these outputs.

Two patterns deserve note:

1. **Fusion alone underperforms embedding alone** on both sets. A
   plausible explanation: equal-weight, rank-only RRF lifts weak
   BM25 candidates into the merged ranking, and the reranker is
   what recovers and then exceeds embedding quality.
2. **Reranking flips sign between sets.** On development it
   trailed embedding by 0.010; on sealed it leads by 0.067.
   Per task, reranking beats embedding on 14 sealed answerable
   tasks, loses on 8, ties on 8.

The development set is small (14 tasks) and was inspected during
tuning, so its scores are optimistic and noisy. The sealed gap
is the credible estimate of the reranker's value.

My current judgment: keep the full pipeline. For personal use,
a few seconds of reranking is acceptable and ranking quality is
the point of the tool. The larger cost is elsewhere — of the
16.9-second median CLI time, roughly 13 seconds is re-embedding
the whole corpus at startup, a confirmed waste with a known fix
(cache embeddings keyed by corpus content). That fix comes
before query rewriting, which targets a hypothesised wording
mismatch and needs a fresh sealed set to evaluate. The 8 false
refusals are a calibration-sample problem; retuning the
threshold also waits for new sealed data.

## 4. Refusal Threshold

The threshold (-2.4) was calibrated on development top-1 scores,
balancing one false answer against two false refusals.

On the sealed set:

- **9 of 10** unanswerable tasks rejected (one false answer,
  top-1 score -2.069).
- **8 of 30** answerable-labelled tasks have top-1 scores below
  the line, including three whose top-1 item is grade 2.

The in-site search has no refusal mechanism: on sealed
unanswerable tasks it returns 31–104 results each, top-1 grade 0
every time.


## 5. Failure Analysis

Failures cluster into three classes. The common thread I
hypothesise is a mismatch between spoken-style queries and
formally worded bookmark titles. The outputs show the ranking
and threshold errors but do not isolate wording as the proven
cause. Sealed task content is not quoted here; classes are
described generically.

1. **Found but poorly ranked.** Scenario-style queries retrieve
   the right area but rank it low. The reranker recovers part of
   the loss, not all.
2. **Threshold false refusals.** Three tasks rank a grade-2 item
   first but score below -2.4, including one cross-language case
   (Chinese query, English title). The line calibrated on
   development wording appears strict for spoken and
   cross-language queries.
3. **Reranker disturbance.** On explicit, keyword-matching tasks
   (known-item and named-topic queries) embedding alone ranks
   better; reranking reshuffles an already correct order (8 of 30
   sealed answerable tasks lose nDCG to reranking). The most
   severe case scores nDCG@5 0 after reranking even though
   upstream retrieval had relevant items in its top 10: the query
   asks for sources or channels while the corpus stores the
   things themselves, and reranking demoted every relevant item
   out of the top ranks. The net effect of reranking is
   positive, but the trade-off is real.

## 6. Latency

Measured 2027-01-02 on my MacBook Pro (M3), machine
otherwise idle. The 20 development queries, three repetitions
each: 60 samples, plus one initial invocation excluded from the
summaries. P95 is the 57th of 60 sorted values. Timed from the
pipeline's structured logs.

| Stage | Median | P95 |
|---|---|---|
| BM25 | 1.8 ms | — |
| Embedding | 27 ms | — |
| Fusion | 0.1 ms | — |
| Reranker | 3.84 s | 4.78 s |
| **Pipeline total** | **3.87 s** | **4.82 s** |
| **CLI wall time** | **16.9 s** | **18.0 s** |

The gap between pipeline total and CLI wall time is startup:
the embedding retriever re-embeds the whole corpus through
per-item HTTP calls on every invocation and keeps no persistent
index. Caching corpus embeddings keyed by corpus content is the
obvious fix.

Model requests go to localhost endpoints only, so there are no
external API charges. Local power use was not measured.

## 7. Limitations and Next Steps

### Limitations

- The corpus is small (137 items) and single-user; results do
  not transfer automatically to larger or shared collections.
- Recall is a pooled estimate, not exact recall: unlabelled
  items default to 0. The residual samples were meant to estimate
  how often both retrievers miss a relevant item, but that
  outcome was not recorded separately, so no residual miss rate
  can be reported and compliance with the pool-deepening rule
  cannot be verified after the fact. This is a reporting gap;
  the absence of a recorded rate is not evidence that deepening
  was unnecessary. Incomplete judgments can also disadvantage
  systems that did not contribute to the pool, notably the
  in-site search baseline.
- The full-context baseline, part of the original evaluation
  plan, was not run: no suitable local generative model was
  available, so it is recorded as unrunnable for this round and
  deferred to a later comparison. For scale: all 137
  titles and descriptions total about 10,700 characters; adding
  summaries, notes, tags, and topics (the fields the gateway
  retrievers use) brings the corpus text to about 57,600
  characters. These are scale estimates only: token counts are
  tokenizer-dependent and were not measured, and no specific
  model's context feasibility was benchmarked. It was skipped
  because the current release targets a locally deployable pipeline with no
  generative model in the loop, and a full-context system
  answers a different design question. No claim is made against
  it.
- The threshold is calibrated on 20 development tasks and is
  visibly strict on sealed wording.

### Next step: query rewriting

Query rewriting (expanding spoken terms, generating bilingual
variants, always keeping the original query) targets the
hypothesised wording mismatch. It is reserved for a later
iteration, evaluated against a fresh sealed set.

## Appendix: Anonymous Per-Task Sealed Scores

Per-task scores for the 30 sealed answerable tasks, labelled by
task ID only; query text is withheld. Each cell is
nDCG@5 / Recall@10 / actionable Recall@10. Actionable Recall
is n/a for the task with no actionable item.

| Task | BM25 | Embedding | Fusion | Rerank |
|---|---|---|---|---|
| A1 | 0.000 / 0.000 / 0.000 | 0.384 / 0.800 / 1.000 | 0.360 / 0.600 / 0.667 | 0.640 / 1.000 / 1.000 |
| A10 | 1.000 / 1.000 / 1.000 | 0.631 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A12 | 0.312 / 0.286 / 0.000 | 0.356 / 0.429 / 0.667 | 0.575 / 0.429 / 0.333 | 0.437 / 0.571 / 0.667 |
| A13 | 0.339 / 0.375 / 0.600 | 0.684 / 0.500 / 0.800 | 0.655 / 0.625 / 1.000 | 0.869 / 0.625 / 1.000 |
| A16 | 0.445 / 0.286 / 0.667 | 0.782 / 0.714 / 0.667 | 0.521 / 0.714 / 1.000 | 0.906 / 0.857 / 1.000 |
| A17 | 0.000 / 0.091 / n/a | 0.655 / 0.545 / n/a | 0.515 / 0.364 / n/a | 0.723 / 0.364 / n/a |
| A18 | 0.639 / 0.333 / 1.000 | 0.639 / 1.000 / 1.000 | 0.639 / 0.333 / 1.000 | 0.798 / 0.667 / 1.000 |
| A21 | 0.319 / 0.333 / 0.500 | 0.776 / 1.000 / 1.000 | 0.457 / 1.000 / 1.000 | 0.754 / 1.000 / 1.000 |
| A22 | 0.521 / 0.667 / 0.500 | 0.882 / 1.000 / 1.000 | 0.644 / 1.000 / 1.000 | 0.768 / 1.000 / 1.000 |
| A23 | 0.760 / 0.500 / 1.000 | 0.760 / 0.500 / 1.000 | 0.760 / 0.500 / 1.000 | 0.907 / 1.000 / 1.000 |
| A24 | 0.000 / 0.000 / 0.000 | 1.000 / 1.000 / 1.000 | 0.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A25 | 0.000 / 0.000 / 0.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A26 | 0.000 / 0.333 / 0.500 | 0.639 / 0.667 / 1.000 | 0.639 / 0.333 / 0.500 | 0.639 / 0.667 / 1.000 |
| A27 | 0.000 / 0.000 / 0.000 | 0.978 / 1.000 / 1.000 | 0.000 / 0.667 / 1.000 | 0.922 / 1.000 / 1.000 |
| A3 | 0.559 / 0.217 / 0.111 | 0.782 / 0.435 / 0.889 | 0.644 / 0.391 / 0.333 | 0.753 / 0.391 / 0.333 |
| A31 | 0.671 / 1.000 / 1.000 | 0.765 / 0.667 / 0.667 | 0.704 / 1.000 / 1.000 | 0.651 / 1.000 / 1.000 |
| A32 | 1.000 / 1.000 / 1.000 | 0.431 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A35 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A36 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A37 | 0.924 / 1.000 / 1.000 | 0.950 / 1.000 / 1.000 | 0.924 / 1.000 / 1.000 | 0.760 / 1.000 / 1.000 |
| A38 | 0.109 / 0.500 / 0.500 | 0.140 / 0.500 / 0.500 | 0.458 / 0.500 / 0.500 | 0.281 / 0.250 / 0.500 |
| A4 | 0.625 / 0.500 / 0.600 | 0.906 / 0.750 / 1.000 | 0.916 / 0.750 / 1.000 | 0.891 / 0.750 / 1.000 |
| A40 | 0.000 / 0.000 / 0.000 | 1.000 / 1.000 / 1.000 | 0.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A41 | 0.562 / 0.750 / 1.000 | 0.670 / 1.000 / 1.000 | 0.988 / 1.000 / 1.000 | 0.879 / 1.000 / 1.000 |
| A42 | 1.000 / 1.000 / 1.000 | 0.798 / 1.000 / 1.000 | 0.978 / 1.000 / 1.000 | 0.936 / 1.000 / 1.000 |
| A43 | 0.000 / 0.000 / 0.000 | 0.731 / 0.600 / 1.000 | 0.320 / 0.600 / 1.000 | 0.631 / 0.600 / 1.000 |
| A5 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| A7 | 0.131 / 0.167 / 0.000 | 0.170 / 0.333 / 0.000 | 0.214 / 0.167 / 0.000 | 0.384 / 0.500 / 0.500 |
| A8 | 0.000 / 0.333 / 0.000 | 0.000 / 0.333 / 0.000 | 0.235 / 0.333 / 0.000 | 0.000 / 0.000 / 0.000 |
| A9 | 0.610 / 0.750 / 0.667 | 0.991 / 1.000 / 1.000 | 0.939 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
