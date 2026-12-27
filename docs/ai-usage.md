# AI usage

## 2026-12-18 · Evaluation review

OpenAI Codex reviewed student-provided intent summaries and revision notes for answerability, overlap, coverage and freeze risks. It did not inspect private corpus records, change task wording or labels, or run retrieval. Findings are provisional and require student verification.

## 2026-12-18 · Split review

OpenAI Codex checked the supplied split counts, unanswerable partition and declared cluster boundaries, and reviewed the manual adjustment for coverage. The original draw was not reproduced. No assignments changed and no retrieval was run.

## 2026-12-26 · Development-label second review

OpenAI Codex read all 137 frozen private corpus records, all 786 judgments across the 20 development tasks, the previous review, and the labelling rules. It respected the student's settled curator decisions, checked IDs, duplicates, grade counts and answerability constraints, and assessed remaining grading disagreements, pool coverage and scoring readiness. It also inspected the pool-building code and local metric notes to identify protocol and scoring ambiguities. The full review is stored locally at `data/label-review-gpt-2.md` under the ignored private data directory; it must not be published with private material. Recommendations require curator adjudication. No grades, tasks, corpus records or retrieval code were changed, no models or benchmarks were run, and no sealed tasks were read. Input hashes and structural checks identify the reviewed versions; no relevance scores, residual miss rates or experimental results were invented.
