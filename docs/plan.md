Shicang Local Retrieval Gateway — Project Plan

# Shicang Local Retrieval Gateway — Project Plan

* **Issue date:** 10 December 2026
* **Mid-assignment submission:** 16 December 2026
* **Final submission:** 10 January 2027
* **Format:** AI-Guided Learning · Levelled objectives
  and checkpoints
* **Project window:** 9 December 2026 – 10 January 2027
  (32 days)

## Table of Contents

[1 Overview](#1-overview)

[2 Project Overview](#2-assignment-overview)

[2.1 Goal: A Local Retrieval Gateway](#21-goal-a-local-retrieval-gateway)

[2.2 Midpoint Deliverables (Level 1)](#22-mid-submission-deliverables-level-1)

[2.3 Final Deliverables (Level 2 – 5)](#23-final-submission-deliverables-level-2--5)

[2.4 AI Usage Declaration and Documentation](#24-ai-usage-declaration-and-documentation)

[2.5 Self-review](#25-grading-scheme)

[3 Project Guide](#3-assignment-guide)

[3.1 Level 1: Make a plan](#31-level-1-make-a-plan)

[3.1.1 User requirements](#311-user-requirements)

[3.1.2 Overview of tools](#312-overview-of-tools)

[3.1.3 Data](#313-data)

[3.2 Level 2: Getting started (recommended warm-up, no more than 1.5 days)](#32-level-2-getting-started-recommended-warm-up-no-more-than-15-days)

[3.2.1 Tutorials](#321-tutorials)

[3.2.2 Best practices](#322-best-practices)

[3.2.3 Practice ground](#323-practice-ground)

[3.3 Level 3: Implement your app (compulsory; 19 December — 7 January)](#33-level-3-implement-your-app-compulsory-19-december--7-january)

[3.3.1 Stage 3A — Shortest retrieval loop (by 20 December 2026, 23:59)](#stage-3a--shortest-retrieval-loop-by-20-december-2026-2359)

[3.3.2 Stage 3B — Runnable v1 and core freeze (by 23 December 2026, 23:59)](#stage-3b--runnable-v1-and-core-freeze-by-23-december-2026-2359)

[3.3.3 Stage 3C — Sealed final test and system analysis (baselines frozen 27 December; by 7 January 2027, 23:59)](#stage-3c--sealed-final-test-and-system-analysis-baselines-frozen-27-december-by-7-january-2027-2359)

[3.4 Level 4: Deploy your app (compulsory; by 10 January 2027)](#34-level-4-deploy-your-app-compulsory-by-10-january-2027)

[3.5 Level 5: Further your learning (optional; after the core delivery)](#35-level-5-further-your-learning-optional-after-the-core-delivery)

[4 Completion Criteria](#4-completion-criteria)


[A.1 The student and the goal](#a1-the-student-and-the-goal)

[A.2 Foundation](#a2-foundation)

[A.3 Shicang, the data](#a3-shicang-the-data)

[A.4 Decisions already made](#a4-decisions-already-made)

[A.5 Verified runtime facts (10 December 2026, evening)](#a5-verified-runtime-facts-10-december-2026-evening)

[A.6 How this assignment was made](#a6-how-this-assignment-was-made)

[Appendix B Resources by Level](#appendix-b-resources-by-level)

[B.1 Level 1 — Plan and freeze](#b1-level-1--plan-and-freeze)

[B.2 Level 2 — Getting started](#b2-level-2--getting-started)

[B.3 Level 3 — Implement and evaluate](#b3-level-3--implement-and-evaluate)

[B.4 Level 4 — Package, measure and deliver](#b4-level-4--package-measure-and-deliver)

[B.5 Level 5 — Further learning](#b5-level-5--further-learning)

## 1 Overview

You will build a local retrieval gateway for your personal knowledge
base, Shicang. A retrieval gateway accepts a task and finds useful saved
items.

Shicang holds about 137 items. Each has a title, a one-sentence
description, a topic and tags. Uploading is easy, but finding items is
hard. Keyword search often returns incomplete or inaccurate results.

The project asks one testable question. Given a real task, can a
local system find useful items better than simple lexical search, while
keeping response time and resource cost acceptable? AI is not assumed to
win.

You will complete an AI systems engineering cycle on a
resource-limited personal laptop. You will work on:

* Backend service boundaries.
* Lightweight [**local model inference**](#resource-server): running models locally to produce
  results.
* Rigorous controlled evaluation.
* Honest failure review.

The goal is not a feature-rich website or a thin cloud LLM API
wrapper (an interface around a large language model). It is to build a
reliable AI-powered tool. Use experiments to explain where it succeeds
and fails.

The levels develop your understanding of engineering principles
incrementally. You will deliver a local retrieval gateway that someone
else can run cleanly and evaluate fairly.

**Reminder:** Please read the entire assignment —
including the AI usage rules and the acceptance criteria — before
starting Level 1.

## 2 Project Overview

The assignment has 2 deliverables and a step-by-step guide with 5
levels:

1. Mid submission: planning and experiment freeze package
2. Final submission: local retrieval gateway with full report

The self-contained levels build knowledge and skills incrementally.
You can attempt them at your own pace. If you get stuck, first check the
documentation and run your own experiments. Ask AI only after that (see
Section 2.4).

### 2.1 Goal: A Local Retrieval Gateway

You will build a local retrieval gateway that meets at least the
following requirements:

* **Input:** Use a natural-language task description.
  Draw it from real coursework, chat questions or study notes. Do not
  reverse-write it from a saved item's title.
* **[**Retrieval pipeline**](#resource-pipeline):** Lexical recall uses `BM25`, a
  keyword ranking method, to return the top 30. Vector recall compares
  [**embeddings**](#resource-embeddings) (numerical representations) to return the top 30. Merge and
  deduplicate both lists. A local [**reranker**](#resource-server) then reorders the candidates to
  the top 5. Each stage has its own switch, runs on its own and reports
  its own score.
* **Output:** Return 0–5 items. If nothing is
  sufficiently relevant, say so clearly instead of padding the list. Show
  only field evidence that exists, such as matched topic, tags and `BM25`
  hit words. A rerank score may be shown as a ranking signal. Do not
  present it as a content-level explanation or as a confidence score
  comparable across tasks.
* **Local inference:** Run both embedding and reranking
  locally. The gateway calls them over `HTTP` through unified interfaces,
  such as `RerankerClient` and `EmbeddingClient`.
  Pin every model file, [**quantization**](#resource-inference-metrics) specification and runtime version in
  `models.lock`. Quantization changes how model values are
  represented.
* **Portable architecture:** Keep the gateway stateless
  and separate configuration from code. Route storage through a unified
  interface. Within the 32 days, use only a one-off read-only snapshot
  exported from Azure (`SQLite` / `JSON`). Freeze remote Azure `Postgres`
  writes. Do not modify the Shicang website.
* **Rigorous evaluation:** Use 60 real tasks. The
  development set has 20 (14 answerable, 6 unanswerable). The [**sealed set**](#resource-heldout)
  has 40 (30 answerable, 10 unanswerable). Use 0/1/2 [**graded relevance**](#resource-grades). Use
  post-hoc anonymised [**blind pooling**](#resource-pooling) on the sealed set: combine candidates
  after the runs, hide their sources and label them without knowing those
  sources. Compare fairly against the site's own search, `BM25`,
  vector-only, fusion, fusion + rerank, and dumping everything into a
  local model.

The minimum viable product (MVP) is like a local Shicang search
engine that understands tasks. It must also make each stage
inspectable.

* Switch off a stage or swap a [**baseline**](#resource-baseline), a method used for comparison.
  Re-run the same tasks and see how much each stage contributed.
* Given a task description, return 0–5 items with field evidence.
* Given an unanswerable task, refuse clearly.
* Remove the reranker or vector recall and show the per-task score
  change.

The UI's appearance does not matter. What matters is that every stage
can be inspected.

On top of the Tier 1 core, Tier 1B contains quantization trade-off
analysis, `HNSW` inflection analysis and concurrency tests. `HNSW` is a
graph-based approximate vector index. Tier 1B is mandatory once v1 is
stable.

Extra credit will be given for the Tier 2 write-path content review,
query-rewriting experiments and server migration (see Level 5). These
are examples, not an exhaustive list. Other appropriate extensions will
also be credited.

The following are outside the 32-day core:

* The write-path quality review layer (Tier 2; see Level 5).
* Automatic association suggestions for new items.
* Delete-importance triage.
* A general web crawler.
* Remote `Postgres` writes.
* Full dual-database switching.
* Public deployment.

Caller-supplied text can only support a judgement of “consistent with
the supplied text”. If content is missing, do not claim the original
page was verified.

Tier 1B is mandatory once v1 is stable. Its three pressure tests sit
outside the Tier 1 core. They must not block the 20 December
shortest-chain milestone or the 23 December v1.

* Q4/Q8 quantization trade-off analysis.
* `HNSW` inflection analysis: finding where the index becomes
  worthwhile.
* Concurrency tests.

Take these up after v1 is stable (see Level 5).

### 2.2 Midpoint Deliverables (Level 1)

**Deadline:** 16th December 2026, 23:59

Submit a planning and experiment freeze package, including:

* A concise architecture and execution plan of no more than 3 A4
  pages. Include [**ADRs**](#resource-adr) (Architecture Decision Records) explaining “why only
  these things, and not those”.
* A locked 60-task evaluation split and labelling rules. Include the
  development 20 / sealed 40 split, 0/1/2 graded relevance definitions,
  unanswerable-task rules and the sealed-set post-hoc anonymised
  blind-pooling protocol. Freeze these with a git tag.
* `models.lock`. Record the exact source, quantization
  version, checksum and runtime version for the embedding model, reranker
  and any optional small model.
* A one-off de-identified export of the 137 read-only items, with a
  field schema note. Include the content hash and export time. Exclude
  private and red-line sensitive information.

**Tip:** You may find Level 1 of the assignment guide
useful to get started.

### 2.3 Final Deliverables (Level 2 – 5)

**Deadline:** 10th January 2027, 23:59

Note: Please refrain from pushing more commits to the Github
repositories of your project after the deadline.

Submission requirements:

* A README with your name, clear local start-up instructions and an AI
  usage record (see Section 2.4). Cover these 8 items:
  1. The project problem and the must-do / optional boundary.
  2. The snapshot, tasks, privacy handling and versions.
  3. Component responsibilities and model / runtime versions.
  4. Laptop requirements and clean-environment start-up.
  5. Input, 0–5 output, refusal and field-evidence usage.
  6. Baselines, labelling and metric definitions.
  7. Test, [**CI**](#resource-ci) and performance measurement conditions. CI is continuous
     integration: automated checks run as code changes.
  8. Known failures, abandoned alternatives, limitations and the AI usage
     record.
* A link to your git repository. It must contain the application
  source code and frozen tags.
* A local `Docker` gateway deliverable. Include a real-model mode and a
  no-model Mock verification mode. Someone else must be able to start it
  cleanly in a supported local environment by following the
  documentation.
* A short write-up containing:
  + A reflection on your accomplishments.
  + A short user manual.
  + An appendix with an exhaustive list of implemented features; at
    least 1 reviewed real failure case and 1 reviewed actively abandoned
    alternative; and a resume-claim verification table. Every claim must be
    checkable line by line.

This write-up must be no longer than 3 A4 sides, with a 12pt Georgia
or equivalent font-face. Please submit in PDF format. The appendix does
not count toward the page limit.

**Tip:** You may find Level 2 to Level 5 of the
assignment guide useful here.

### 2.4 AI Usage Declaration and Documentation

Use AI-Guided Learning. AI provides limited, necessary help and
related resources. It does not provide the full process or full line of
thinking.

Treat AI as a teacher, research assistant and code reviewer. Do not
use it as a contractor who writes code for you.

Milestones describe outcomes that can be verified. For example,
“implement a retrieval endpoint that returns the top 5 items and produce
per-task scores on 15 development tasks”. They do not prescribe a
sequence such as “first write `BM25`, then vector recall, then fusion,
step by step”. Breaking down problems, reading documentation, hitting
dead ends and making trade-offs are core training.

As a guideline, you should only ask the AI to verify something you
can already roughly write yourself or whose principles you already
understand.

### Do’s and don’ts

* **Do:** Ask about concept differences, such as what
  `BM25` means, [**RRF**](#resource-rrf) (reciprocal rank fusion, which combines rankings) versus linear score weighting, and the trade-offs of M
  and `efSearch` in HNSW.
* **Don’t:** Ask AI to directly generate the full
  implementation code for the retrieval orchestration layer, fusion
  algorithm, evaluation scripts, or service framework.
* **Do:** Send AI an interface contract, evaluation
  protocol, or code you have already written, and ask it to review them,
  identify edge-case holes, or ask follow-up questions.
* **Don’t:** Give AI an error stack trace and a whole
  block of source code, let it fix the code, and paste the result back
  without understanding it.
* **Do:** Use AI to find documentation directions, verify
  a maths formula (such as the DCG discount in [**nDCG**](#resource-ranking-metrics), a ranked relevance metric), or check whether
  your boundary test cases miss anything.
* **Don’t:** Introduce a heavy third-party orchestration
  framework whose internals you cannot explain (such as LangChain /
  LlamaIndex), or submit AI-generated code you have not understood line by
  line.
* **Do:** Discuss possible explanations for an
  experimental observation with AI, but verify the final diagnosis
  yourself with data.
* **Don’t:** Let AI fabricate experimental numbers,
  synthesise evaluation conclusions, or fill in your failure review.

If you use AI, clearly declare the tools and their purposes in a
dedicated AI Usage Log section in the project README. Regularly updating
it as the project evolves is recommended.

**One-vote self-check red line:** You must be able to explain every submitted line of core code, every configuration parameter and every experimental chart. Do this without a screen, on a whiteboard, to an interviewer. Explain:

* What it does.
* Why you chose it.
* What would happen if you had not.

If you cannot explain it, it is not allowed into the main branch.
Code you submit is your own decision, not “copied from the AI”. Do not
present AI-generated failure cases, evaluation numbers or performance
results as your own evidence.

**Warning:** If the work contains unvetted or inappropriate AI-generated code, treat the project as not completed.

### 2.5 Self-review

Use these points to review what you have learned and built:

1. **Code quality:** Check code organisation, appropriate
   data structures such as backend models, variable names and
   abstraction.
2. **Logic and evaluation rigour:** Check input validation
   and edge cases. Check that evaluation is fair and reproducible, and
   development and sealed sets are strictly separated. Be willing to report
   that AI did not win, or only won on specific dimensions.
3. **System understanding:** Explain the core pipeline,
   latency breakdown, quantization trade-offs, metric calculations and
   fallback logic without a screen. Document key trade-offs in ADRs.
4. **Effort and documentation:** Review deployment,
   documentation, tests and CI. Include optional requirements and
   additional features beyond the must-do scope. Review the quality of the
   failure list and abandoned-alternative review.

The key is to demonstrate what you have learned. The list is
non-exhaustive, and the review is flexible.

Check for plagiarism. Do not copy code from peers or past
submissions. 1:1 replicas of online tutorials also lead to
disqualification. Develop your own design and trade-offs.

**Reminder:** If you are scared and overwhelmed, don’t
be! The rest of this document is designed to guide you along the
way.

## 3 Project Guide

The plan has 5 levels. Levels 1 and 3 are compulsory. Level 4 is
highly recommended. The other levels are stepping stones or ways to
extend your learning.

### 3.1 Level 1: Make a plan

“If You Fail to Plan, You Are Planning to Fail.” — Benjamin
Franklin

This level starts your development journey by introducing some ways
to plan for a software project. In this case, you will be planning for a
local retrieval gateway. Remember to look through the entire assignment
before diving into the level!

#### 3.1.1 User requirements

Before building software, define its purpose, audience and
capabilities by gathering requirements. As a user, consider what
retrieval is useful and what is wrong with the existing search.
Developers organise requirements in different ways; one is user stories,
which are required for the mid submission.

Write down what you will and will not do. Map these core user
stories:

* Answerable retrieval.
* Unanswerable refusal.
* Per-stage on/off evaluation.
* Behaviour when the host inference service is unavailable.

List the 3–5 most likely failure cases.

#### 3.1.2 Overview of tools

Plan the technical aspects of the app. The local gateway runs in
`Docker`; models run on the host, with `Ollama` / `llama.cpp` exposing `HTTP`
interfaces. If these terms are new, do not worry about programming yet.
First, look up these retrieval-system concepts:

* Retrieval pipeline
* Lexical retrieval and vector retrieval
* Reranking
* Local inference serving
* Evaluation metrics (nDCG, Recall)

Write the first batch of ADRs. Explain:

* Why `Ollama` was dropped as the reranker.
* Why `Postgres` writes are frozen.
* Why field evidence replaces small-model-generated reasons.

Record the hands-on testing lessons in `models.lock`.
Include the `llama-server --reranking` +
`bge-reranker-v2-m3` combination and the old-version loading
failure.

#### 3.1.3 Data

Consider what data the app needs and how to keep track of it. The
resources in Appendix B may help.

Export the 137 read-only, de-identified items from Shicang. Define
their schema. Draw and build 60 real tasks from coursework, chat
questions and study notes.

Before running any retrieval model, complete these steps:

* Split the tasks into 20 development tasks (14 answerable, 6
  unanswerable) and 40 sealed tasks (30 answerable, 10 unanswerable).
* Write the 0/1/2 graded-relevance definitions and unanswerable-task
  rules.
* Write the sealed-set post-hoc anonymised blind-pooling protocol.
  Every frozen system returns its top 10. Merge and deduplicate the
  results. Strip source labels and shuffle them. Label them blind, then
  map scores back to compute metrics. State explicitly that Recall is
  computed on an incomplete pool and includes out-of-pool spot
  checks.

**Checkpoint:** A reviewer using only the plan and version records can determine the real tasks, input data, evaluation criteria, sealed tasks and materials that can be legally and safely re-run.

The repository and snapshot must show:

* `docs/plan.md` or an equivalent planning document, plus
  at least 3 ADRs.
* A recorded `models.lock`.
* The 137-item read-only snapshot on disk, with no private or red-line
  sensitive information.
* The 60 tasks, the 20/40 split list and labelling rules, committed
  and tagged (e.g. `eval-v1-frozen`).

Do not look at or tune against the sealed set before Level 3B is
complete. Without these materials, do not enter formal effectiveness
claims.

**Checkpoint:** Remember to submit your write-up by 16th
December 2026, 23:59.

### 3.2 Level 2: Getting started (recommended warm-up, no more than 1.5 days)

This warm-up helps you learn the tools and avoid toolchain pitfalls
before building the full application. Independent learning and
resourcefulness are key.

#### 3.2.1 Tutorials

If these tools are new to you, practise with these short tutorials.
They are optional: choose what helps you learn, and get small
functionalities working first:

* **Core concepts:** Speed-read the four groups below.
  Build your own understanding of the maths definitions or system
  intuition. You do not need to memorise them, but you must be able to
  hand-compute a small example.
  + Lexical retrieval and fusion: `BM25` term-frequency saturation and
    document-length normalisation; RRF (reciprocal rank fusion) versus score
    normalisation.
  + Retrieval metrics: Precision@K, [**Recall@K**](#resource-ranking-metrics), DCG@K and nDCG@K,
    especially with 0/1/2 graded relevance; and the false-positive rate on
    unanswerable tasks. These metrics measure ranking or retrieval
    quality.
  + Inference performance: cold model-load time, `TTFT` (time to first
    token), `TPOT` (time per output token), `P50/P95/P99` latency percentiles
    and Q4/Q8 quantization trade-offs.
  + Vector retrieval at scale: exact / flat scan versus `HNSW` graph index
    time and memory complexity; and the effects of M,
    `efConstruction` and `efSearch`.
* **Official documentation:** Read the
  `llama.cpp` `llama-server` documentation. Focus on
  `--reranking`, `--embedding`,
  `--pooling`, `/health`, `/v1/rerank`
  and `/v1/embeddings`.

#### 3.2.2 Best practices

Learn good coding practices and apply them as much as possible. They
help produce bug-free code and a more extensible project.

* Set the repository directory layout.
* Set a structured log format so stage-by-stage latency can later be
  split apart automatically.
* Choose a configuration loading method: environment variables /
  config files.
* Create a `docs/failures.md` template. Record real
  pitfalls from day one. The first real record already exists: Ollama has
  no native `/v1/rerank`, and the old `llama-server`
  build failed to load the `Qwen3-Reranker`.

#### 3.2.3 Practice ground

Use a standalone throwaway script outside the formal gateway code.
Complete one end-to-end tool verification:

* Confirm the chosen local embedding runtime and the already-working
  `llama-server --reranking` both respond stably. They must
  reproducibly return vectors and scores of the expected dimensions.
* Hand-compute `nDCG@5` once on 5 hand-made examples. Confirm that your
  understanding matches the standard formula exactly.

Do not write formal project code here.

**Checkpoint (recommended 17 December; hard deadline 18 December):**

* The local embedding endpoint and
  `llama-server --reranking` endpoint each pass an independent
  command-line health check. Both return JSON in the expected format.
* The `Docker` gateway can reach the host's local embedding service and
  the designated `llama-server` reranker. When a model is
  unavailable, a clear failure is observable instead of a silently faked
  result.
* `docs/failures.md` exists and records at least 1 real
  environment troubleshooting lesson.
* You can hand-compute, on paper in 3 minutes, the `nDCG@5` of a
  length-5 list with 0/1/2 scores. You can explain where the denominator
  IDCG comes from.
* Item and query vectors come from the same recorded model
  version.
* The previously successful three-document ranking test need not be
  re-explored. Include it as version-locking evidence.

### 3.3 Level 3: Implement your app (compulsory; 19 December — 7 January)

Implement the retrieval gateway, the core work of the winter break.
Three stages keep progress manageable and on course.

#### Stage 3A — Shortest retrieval loop (by 20 December 2026, 23:59)

**Outcome to reach:** Run a task description through
lexical + vector recall and show the top five. The development set must
produce:

* Per-task ranking scores for answerable tasks.
* Per-task false-recommendation / refusal records for unanswerable
  tasks.

The evaluation can still read the top ten internally. No review
layer, `Postgres` or frontend integration is required on this day.

**Deliverables:**

* A shortest retrieval loop callable via `CLI` or `HTTP`: `BM25` + vector
  recall with top 5 output.
* An automated scoring script for the 20 development tasks. It must
  run and produce the first per-task baseline scores.

#### Stage 3B — Runnable v1 and core freeze (by 23 December 2026, 23:59)

**Outcome to reach:** v1 has the following:

* The now-fixed local reranker and at most five returned items.
* Unanswerable-task handling and evidence based on real fields. State
  rerank scores and textual evidence separately.
* Inspectable behaviour for normal, boundary and model-failure
  cases.
* Deterministic automated tests for normal, failure and boundary
  cases. Wire them into CI and ensure all are green.

After this day, add no new must-do features. The core scope is
formally frozen. Accept no new business requirements.

#### Stage 3C — Sealed final test and system analysis (baselines frozen 27 December; by 7 January 2027, 23:59)

**Outcome to reach:** By 27 December, fix the run
conditions for the site's own search, `BM25`, vector-only, fusion, fusion
+ rerank and the feasible full-context local-model baseline. A
full-context baseline gives the local model the complete data.

* If the full-context model cannot fit the same data, explicitly
  record that it is incomparable or unrunnable. Do not present truncated
  input as full context.
* Freeze parameters and baseline implementations. Hide the sealed
  tasks' system sources and rankings during labelling.
* By 7 January, complete one formal scoring run on the 40 sealed
  tasks.
* Merge each frozen system's top 10 into a candidate pool.
  Deduplicate, anonymise and shuffle it. Keep out-of-pool spot-check
  records.
* Check unanswerable tasks against all 137 items. Otherwise mark them
  “answer unknown” and exclude them from the confirmed-unanswerable
  false-positive rate.

The report must include:

* `nDCG@5` for answerable tasks and `Recall@10` on judged-relevant
  items.
* False-recommendation rates on unanswerable tasks.
* Per-stage contributions and per-task differences.
* An explicit statement if +0.10 was not reached.

**Deliverables:**

* The sealed-set 40-task blind-review final report.
* A local inference analysis covering load time, Q4/Q8, `TTFT/TPOT`,
  `P50/P95` and cache hit rate.
* A 1k–10k `HNSW` inflection report.

Archive raw data under `benchmarks/`. The local inference
analysis and HNSW inflection report are Tier 1B work, not Tier 1
core.

**Checkpoint:**

* Any development task can be traced to its input, top ten, outward
  0–5 items, field evidence and per-task evaluation.
* The sealed report traces to the same corpus, model and labelling
  versions. There is no record of using sealed scores for
  tuning.

**Checkpoint:** Once completed, you can submit your
application. The submission will not be locked until the final deadline,
so feel free to continue polishing your application and editing your
submission.

### 3.4 Level 4: Deploy your app (compulsory; by 10 January 2027)

“Deployment” here means someone else runs the `Docker` gateway and the
host models on their own laptop or an equivalent supported environment
by following the documentation. It does not require putting personal
items or model services on the public internet.

Outcomes to reach:

The delivery should meet these outcomes:

* A person outside development can follow the documentation and run
  the app locally with safe sample material. They can see real requests,
  refusals and error messages. Configuration is separated from code.
* Automated tests run in CI. They cover normal retrieval, unanswerable
  tasks, boundary inputs, model-service failure and version / data
  mismatch. Someone else can check that they pass.
* Keep quality reports separate from [**load-test reports**](#resource-load). Use the real
  137 items for task quality. Use the same real load to measure cold / hot
  P50/P95. Give per-call cost with an explicit local calculation and
  resource basis. Limit offline privacy claims to the locally verified
  query / inference scope.
* For the 10,000-item synthetic scaling experiment, state data
  properties, hardware conditions, resources and latency. It does not
  replace real-task relevance evidence. Do not force HNSW.
* Cover the eight README items in Section 2.3. Include at least one
  failure, one compared-but-abandoned alternative and evidence for every
  resume claim in the delivery report.
* **Plug-and-play reuse is optional.** Try it only if
  time allows; skip it if time is short. Publish a documented item schema
  (id, title, description, tags, link) and a generic `JSON` snapshot
  ingestion path. Another website can then map its data to the schema,
  feed it in and call the one search endpoint, without changing core code.
  The refusal threshold and evaluation do not transfer. A new corpus needs
  its own calibration tasks and scores. State this in the
  documentation.

**Checkpoint:** Another reader can:

* Start cleanly and run a sample.
* View CI and re-run the publicly shareable part of the
  evaluation.
* Identify conclusions that apply only to private data or a specific
  laptop.

By 10 January, submit the source code, documentation, reports and
failure list.

### 3.5 Level 5: Further your learning (optional; after the core delivery)

This level introduces additional tools and directions for the
project. Start only after the 23 December freeze and when Tier 1 is
fully delivered. Tier 1B items are mandatory once v1 is stable; Tier 2
items are optional. Attempts may receive extra credit depending on
implementation completeness.

* **Content quality review and real `Postgres` writes (Tier
  2):** Review content automatically with programmatic checks; the
  exact checklist is to be decided. Allow agent revision with chat
  confirmation. Permit INSERT / UPDATE after review passes. Triage DELETE
  by importance score and confirm important deletes with the user first.
  Write to Azure `Postgres` through a [**restricted account**](#resource-privileges) over a tunnel. If
  the tunnel cannot connect or permissions cannot be obtained, do
  retrieval first and defer writes.
* **Quantization quality / latency trade-offs (Tier
  1B):** Compare Q4 / Q8 and other quantization variants on quality
  versus latency.
* **Approximate vector index versus exact scan at synthetic
  scale (Tier 1B):** Analyse the `HNSW` versus brute-force scan
  inflection at 1k–10k synthetic scale.
* **Concurrency tests (Tier 1B):** Measure latency and
  failure behaviour under concurrent requests. Include backpressure when
  the host inference service is saturated.
* **Query rewriting:** Use a controlled experiment to
  verify whether rewriting queries really improves scores. Do not add it
  on assumption.
* **Server migration:** Move the local gateway to a
  server, such as Oracle Cloud Always Free. Verify whether the
  portable-architecture boundary holds.

**Checkpoint:** each optional extension has its own
results, applicability boundaries and failure records; an unfinished
extension does not appear in the 10 January “implemented features” or in
resume descriptions. Anything attempted in this level should be
submitted as part of the deliverables in the final submission.

## 4 Completion Criteria

| Standard | Minimum visible evidence |
| --- | --- |
| G1–G2: Real problem and falsifiable AI work | Original tasks and search failures, fixed baselines, per-stage results, and honest reporting of negative results. |
| G3, G6: Own it and explain it | Code and decision records, failures and abandoned alternatives, independent walkthrough, AI usage declaration. |
| G4: Evaluation designed before starting | Task bank, labelling rules, corpus hash, development / sealed discipline, anonymised relevance labelling. |
| G5: Delivered inside the window | 20 December shortest loop, 23 December v1, 10 January must-do items complete. |
| D1–D5: Deliverables checkable | Clean run; tests and CI; fair re-runs with boundary notes; README eight items; verifiable resume claims and review. |

Four one-vote veto lines apply:

* Fabricating or tampering with experimental evidence.
* Core materials that cannot be obtained legally and safely.
* Still being unable to deliver a runnable, checkable core in 32 days
  after shrinking scope.
* AI having no definable, checkable job anywhere in the system.

If the model performs the same as, or worse than, the simple methods,
the project can still be delivered on honest evaluation and engineering
quality; do not claim to have proven that AI retrieval is better.
Whether it becomes the resume's main project should be judged only after
the final report and re-runnable evidence are complete.


## Appendix B Resources by Level

Each entry below explains one concept named in the guide, links to
a resource for it, and says when you need that resource. Read an entry
when the guide first names the concept and the meaning is not yet
clear. You do not need to read every resource cover to cover.

### B.1 Level 1 — Plan and freeze

* **ADR (Architecture Decision Record).** An ADR records a design decision and its alternatives. Use this template for the at least three ADRs in Section 3.1.2, such as why Ollama was dropped: <https://adr.github.io/madr/>.
* **Relevance judgements and pooling.** Relevance judgements label how useful an item is. Pooling merges and deduplicates systems’ top results for blind labelling in Section 3.1.3; Recall is therefore based on an incomplete pool. See the TREC 2021 overview: <https://trec.nist.gov/pubs/trec30/papers/Overview-2021.pdf>.
* **Graded relevance (0/1/2).** A grade distinguishes not relevant (0), partly useful (1) and directly useful (2); nDCG rewards placing grade-2 items first. For the 0/1/2 rules in Section 3.1.3, see Chapter 8 of <https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-in-information-retrieval-1.html>.
* **Held-out set and leakage.** A held-out set stays separate from building and tuning; leakage lets test information influence choices. The 40 sealed tasks stay untouched until Stage 3C. See [information retrieval evaluation](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-in-information-retrieval-1.html); search keywords: held-out test set leakage, data snooping in ML evaluation.
* **Model and runtime lock.** `models.lock` records pinned model and runtime versions for reproducibility. Use the verified combinations in `models.lock` and the [llama-server documentation](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md).

### B.2 Level 2 — Getting started

* **Local inference serving and reranking.** Models run on the host and serve the Docker gateway over HTTP. For the Level 2 practice ground, search the <https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md> for `--reranking`, `--embedding`, `--pooling`, `/health`, `/v1/rerank` and `/v1/embeddings`; copy the request formats without reading it all.
* **BM25 (lexical retrieval).** BM25 ranks keyword matches using term rarity, length and saturated word frequency. Use <https://www.sqlite.org/fts5.html> to check scores; search keywords: Okapi BM25 Robertson Zaragoza.
* **RRF (Reciprocal Rank Fusion).** RRF merges ranked lists using ranks rather than comparable scores. Each item earns 1 / (60 + rank) per list; for the constant 60 and the formula, see Cormack, Clarke and Büttcher, 2009: <https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf>. Extract the formula and hand-compute one example.
* **Embeddings (vector retrieval).** Embeddings represent text as vectors; nearby vectors can match tasks to items with different words. Use the <https://docs.ollama.com/capabilities/embeddings> for the Level 2 runtime.
* **Inference performance metrics and quantization.** TTFT is time to first token; TPOT is time per following token. P50/P95/P99 means 50%, 95% or 99% of requests finish within that time. Q4/Q8 stores weights in fewer bits, trading accuracy for speed and memory; compare Q4 and Q8 in Tier 1B. See [latency metric definitions](https://grafana.com/docs/k6/latest/using-k6/metrics/reference/). Search keywords: LLM inference metrics TTFT TPOT ITL; Roofline model LLM inference memory bandwidth bound.
* **HNSW (approximate nearest neighbour index).** HNSW searches a vector graph approximately, while exact scan checks every vector. For the 1k–10k inflection experiment and M, efConstruction and efSearch, see <https://arxiv.org/abs/1603.09320v4>.
* **Retrieval pipeline.** The project combines keyword and vector recall, merges candidates, then reranks them. See the [information retrieval evaluation guide](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-in-information-retrieval-1.html).

### B.3 Level 3 — Implement and evaluate

* **nDCG@5 and Recall@10.** nDCG@5 measures ranking quality in the top five relative to the ideal (IDCG), from 0 to 1; Recall@10 measures the fraction of judged-relevant items in the top ten. Stage 3C reports both; see <https://github.com/usnistgov/trec_eval>.
* **SQLite FTS5.** FTS5 tokenizes text and ranks keyword matches with BM25. Use the <https://www.sqlite.org/fts5.html> to check tokenization, including mixed Chinese and English text.
* **Limits of pooled evaluation.** Relevant items outside the labelled pool may be missed, so measured Recall can be overestimated. Use out-of-pool spot checks and state the limitation in the Stage 3C report; see the <https://trec.nist.gov/pubs/trec30/papers/Overview-2021.pdf>.
* **Baselines.** Baselines provide comparison systems for evaluating retrieval; the full-context baseline gives the local model all 137 items at once. See [information retrieval evaluation](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-in-information-retrieval-1.html).

### B.4 Level 4 — Package, measure and deliver

* **Docker Compose networking.** The container needs a route to model services on the host. Use the <https://docs.docker.com/compose/how-tos/networking/> for connectivity and run instructions.
* **CI (continuous integration).** Automated tests run on each push so others can check them. Stage 3B wires tests into CI and Level 4 delivers them; see <https://docs.github.com/en/actions/tutorials/build-and-test-code>.
* **Load-test metrics.** Latency percentiles and request rates measure performance under load, not relevance. Keep load and quality reports separate; for cold and hot P50/P95, see <https://grafana.com/docs/k6/latest/using-k6/metrics/reference/>.

### B.5 Level 5 — Further learning

* **PostgreSQL privileges and roles.** A role is a database identity; privileges control what it can read or write. Use the <https://www.postgresql.org/docs/current/ddl-priv.html> to design the Tier 2 restricted account.
* **pgvector.** This PostgreSQL extension stores vectors and supports exact and HNSW search. Use the <https://github.com/pgvector/pgvector> to compare them in Level 5.
* **llama.cpp server benchmarking.** These notes cover repeatable latency and throughput measurements. Use them to investigate inconsistent results: <https://github.com/ggml-org/llama.cpp/blob/master/tools/server/bench/README.md>.

The end: Good luck and have fun!