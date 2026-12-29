# Labelling Rules

Agreed 2026-12-18. Labels are the ground truth the evaluation scores
against: nDCG@5 for ranking quality, Recall@10 for completeness, refusal
accuracy on unanswerable tasks.

## Grades

Each pooled entry is judged on relevance, and grade-1 entries also on
answerability.

- **2** — highly relevant; fully or mostly solves the task. Answerable.
- **1+** — partly relevant, but this entry alone is enough to act on and
  follow the main path to a solution. Answerable.
- **1** — partly relevant; helps but cannot solve the task on its own.
  Not answerable.
- **0** — irrelevant, or relevance too weak to help. Not answerable.

Relevance and answerability are separate: an unanswerable task can still
have grade-1 entries (e.g. U4 domain vs the Cloady entry that mentions a
bundled domain).

## Refusal line

A task should be answered when its best entry is grade 2 or 1+. It should
be refused when the best entry is only grade 1 or 0.

## Task-specific rules

- Broad tasks (A3, A17, A26, A44): a general directory entry that contains
  a usable path to the topic is 1+, a directly on-topic entry is 2.
- A19: reference date 2026-12-18; "next semester" in the task means Y3S2.
- A31 (find-all): every Baoyu + agent entry is grade 2; completeness is
  measured by Recall@10, no special rule.
- A39: reproduction status is not in the frozen fields; labelling uses
  curator knowledge, and the report must state this limitation.
- A41: labelling judges only whether the right post is found; giving
  advice from it is generation, out of Tier 1 scope.
- Retrieval uses frozen snapshot fields only; no web access during
  evaluation.
- Labelling evidence: grades judge the frozen fields (title, description,
  summary, note). Curator knowledge of the original link may override
  only where the fields are silent (e.g. A28, A39, A44); each such case
  is a declared limitation in the report.

## Pooling

- Pool per task: top 20 from each system (BM25, vector), merged and
  deduplicated. Only pooled entries are labelled; entries outside the
  pool default to grade 0. Labelling is blind to which system surfaced
  an entry. (Amended 2026-12-27: site search dropped as a pooling
  system; the development pool was built this way, and the sealed pool
  must use the same method so scores stay comparable.)
- Gap filling: after labelling, an independent reviewer reads the full
  frozen corpus per task and flags relevant entries missing from the
  pool; confirmed misses are added with grades. This is targeted, not
  exhaustive, and is not reproducible across reviewers; the report must
  state the actual method.
- Residual check: 5 entries sampled at random from outside each pool.
  A sampled entry graded 1+ or 2 is added to the labels (pool expansion)
  and the task's scores are recomputed with the corrected denominator.
- If more than 5 of the 300 sampled entries are graded 1+ or 2, the pool
  is too shallow: deepen to top 30 and relabel affected tasks.
- Recall figures are reported as pooled Recall estimates, with the
  residual miss rate stated.
