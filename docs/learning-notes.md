# Learning Notes

## Retrieval and evaluation

### nDCG
- gain = 2^grade - 1, discounted by log2(rank + 1), rank starting at 1.
  DCG is the sum over positions; nDCG divides by IDCG, the DCG of the ideal
  ordering (grades sorted descending).
- Example: grades [2, 0, 1, 0, 0] give DCG = 3 + 1/2 = 3.5; ideal
  [2, 1, 0, 0, 0] gives IDCG = 3 + 1/log2(3) ≈ 3.631; nDCG@5 ≈ 0.964.

### Recall@10
- Of all relevant entries, how many appear in the top 10. Order does not
  matter; it measures coverage. Find-all tasks (e.g. every entry by one
  author on one topic) are judged by Recall@10.

### RRF (Reciprocal Rank Fusion)
- Merges several ranked lists by rank only: score = sum of 1/(60 + rank)
  over the lists an entry appears in. Raw scores from different systems
  (BM25 vs vector similarity) are not comparable; rank is the common scale.
  The constant 60 flattens the gap between top ranks.
- Pipeline position: after BM25 recall and vector recall, before the
  reranker. RRF quality decides which entries reach the reranker shortlist.

### Reranker vs RRF
- RRF merges rankings without reading content. A reranker reads each
  query-entry pair and scores it. They solve different problems and both
  stay in the pipeline until evaluation says otherwise.

### Pooling
- Labelling only the merged, deduplicated top-20 candidate pool from several
  systems, blind to which system produced each candidate. Entries outside
  the pool default to grade 0, with random out-of-pool spot checks to
  estimate what pooling missed.

### Relevance grades and answerability
- Relevance 0/1/2 and answerability are judged separately. Grade 1 splits
  into 1+ (this entry alone is enough to act on the main path) and 1 (helps
  but cannot solve alone). Answer when the best entry is 2 or 1+; refuse
  when the best is only 1 or 0.

### Sealed evaluation set
- The sealed 40 tasks stay private and untouched until the final test. If
  they were public, tuning would unconsciously optimise toward them and the
  score would inflate. Only the development 20 and the corpus freeze hash
  are public.

### Queries verbatim
- Tier 1 sends the task text unchanged as the query. Query rewriting is a
  later controlled experiment, not a silent default.

## Models and tools

### Ollama vs llama.cpp
- Ollama: easy model management (`ollama pull`), HTTP API for generation and
  embeddings, but no rerank endpoint. Models auto-unload after 5 min idle;
  the next request pays a cold-start reload.
- llama.cpp: inference engine; `llama-server --reranking` exposes
  `POST /v1/rerank`. Model files (GGUF) are downloaded and managed manually,
  and startup parameters (port, GPU layers, context) are set by hand.
- Names are similar by coincidence/branding: llama.cpp is named after Meta's
  LLaMA; Ollama is a separate product built on similar tech.

### Embeddings
- bge-m3 returns 1024-dimensional vectors. Dimension is fixed by model
  design; higher dimension holds more semantic detail at more storage and
  compute cost.
- Embedding = query and document encoded separately, compared by vector
  similarity. Fast (document vectors precomputed), but lossy: the two texts
  never actually meet.

### Reranking
- Cross-encoder: query and document are concatenated with separator tokens
  and read together; attention compares them token by token; the [CLS]
  vector goes through a linear layer to one relevance score.
- Scores are raw logits, can be negative, only comparable within one query's
  candidate set. Refusal thresholds must be calibrated, not assumed 0-1.
- Pipeline: BM25 + vector recall, RRF merge, reranker reorders the
  shortlist, threshold refusal, field-evidence output.

### GGUF and quantization
- GGUF is llama.cpp's model file format, one file holding all weights.
  Q8_0 stores weights as 8-bit integers instead of 16-bit floats: half the
  size, small accuracy loss. Q4 is smaller and faster but loses more.

### HTTP / TCP / UDP
- HTTP runs on top of TCP; they are not alternatives. TCP guarantees
  reliable ordered delivery; UDP does not. Model inference needs
  reliability, so HTTP over TCP.
- `curl` is a command-line HTTP client (client URL); `-s` silent, `-L`
  follow redirects, `-d` send data, `-o` save response to file.

## Engineering habits

- models.lock records runtime versions, model names/files, hashes, endpoints
  and verification date, so a silent model or runtime change is detectable.
- Tag the last commit of a level, not the first: the tag marks the completed
  state. One commit can carry multiple tags.
- Direct commits to main for small safe changes; branch + PR for large or
  risky work that needs review.
- Corpus snapshot and sealed tasks never enter the public repo, including
  history; the freeze hash is public evidence instead.
- Explain what a command does before running it; copy-pasting teaches
  nothing.

## 2026-12-19 — 3.2.1 concepts

### BM25
- Keyword matching with smarter scoring, three factors: term-frequency
  saturation (repeat occurrences add less and less), IDF (rare terms weigh
  more), document-length normalisation (long documents are discounted).
  Defaults k1=1.2 (saturation), b=0.75 (length correction).
- Chinese has no spaces, so tokenisation comes first: dictionary-based
  (jieba) or character n-grams (bigram). Choice pending for Level 3A.
- MiniSearch (current Shicang search) is a BM25+ variant with field weights.

### Precision@K and false-positive rate
- Precision@K = relevant entries in top K / K. Precision measures purity,
  Recall measures coverage, nDCG also weighs order and grade.
- False-positive rate on unanswerable tasks = wrongly answered / total
  unanswerable. Core refusal-threshold metric; raising the threshold cuts
  false positives but risks refusing answerable tasks.

### Latency percentiles
- P95 = 95% of requests faster than this value. Averages hide the tail;
  P50 is the typical case, P95/P99 the worst batch. Cold model reloads are
  a typical P99 source. TTFT/TPOT are generation metrics, not used here.

### Exact scan vs HNSW
- Exact scan compares the query vector against every entry: exact, O(n),
  fine at 137 entries. HNSW is an approximate graph index for scale.
- HNSW layers borrow the skip-list idea: sparse top layers jump quickly to
  the target region, dense bottom layer (all nodes) searches finely.
  Greedy distance-based walking; may miss the true nearest neighbour.
- Building: random layer height per node; insert top-down, connect to M
  nearest neighbours per layer, prune overflow edges. M = graph density,
  efConstruction = build search width, efSearch = query search width.
- Tier 1B synthetic 10,000-entry test finds the crossover where exact scan
  gets too slow and HNSW starts paying off.

### llama-server modes, pooling, health
- `--reranking` / `--embedding` are startup modes deciding which endpoint
  exists (`/v1/rerank` / `/v1/embeddings`). One process, one mode, so two
  processes and ports.
- Pooling merges per-token vectors into one: mean, cls, last. Must match
  how the model was trained. Reranking uses rank pooling over [CLS].
- Both embedding and reranker models use [CLS], the sequence-summary token:
  embedding takes it as the text vector; reranker feeds query+document
  together and compresses [CLS] into one relevance score.
- `/health` reports service/model readiness; probe it at startup so an
  unavailable model fails loudly instead of timing out.

## 2026-12-19 — 3.2.2 directory layout design

Language: Python (rank_bm25, jieba, numpy available; evaluation scripting is
natural in Python; corpus is small and the bottleneck is model inference).
Python convention, not Java src/main + src/test: package directory at repo
root, tests/ and scripts/ beside it. Scripts are manually run tools, not
imported by the gateway, so they stay out of the package.

Design method: group what changes together. Ask which parts depend on
external services, which are pure computation, what evaluation needs to
switch on/off and time separately, and what is most likely to be replaced.

Iterations:
1. First draft: gateway manager + pipeline + server (Ollama/llama.cpp
   scripts), per-component dirs each with api + models. Problems: the model
   servers are external processes, not source code; two managers overlapped;
   per-component models would collide and force format conversions between
   stages; corpus loading and config were missing.
2. Second draft: config and corpus parser inside the pipeline. Problems:
   config is global (entry point needs it too); "parser" misnames corpus
   loading, and evaluation scripts also need the corpus; one directory per
   component is heavier than needed.
3. Final: entry point named main.py (manager is too vague to show duty),
   config.py and corpus.py at package level, pipeline manager plus one file
   per stage, unified candidate format in types.py so stages only change
   scores and order.

Final layout:

    gateway/
      main.py
      config.py
      corpus.py
      retrieval_pipeline/
        manager.py
        types.py
        components/
          bm25.py
          embedding.py
          rrf.py
          reranker.py
    tests/
    scripts/

### Structured logging
- Plain logs are sentences for humans; structured logs are fields for
  programs, one JSON object per line. Evaluation reads fields directly
  instead of regex-scraping numbers out of sentences.
- Per stage: stage, latency_ms, candidates_in, candidates_out. Stage names
  are bm25, embedding, rrf, reranker, plus a final summary line. Manager
  adds a summary line: total_ms, refused, top_score (for threshold
  calibration).
- Rankings are results, not logs: results go to the caller, logs record the
  process. Log raw per-request latency; P95 (whole pipeline for the report,
  per stage for bottleneck hunting) is computed afterwards from raw values.
- candidates_in/out shows how much each stage filters; refusal logging feeds
  false-positive and false-refusal rates without reverse-engineering results.
  Example: bm25 in=137 out=20, embedding in=137 out=20, rrf in=40
  out=31, reranker in=31 out=31, summary out=5. When results look wrong,
  this chain shows which stage lost candidates.
- top_score is the reranker's best score for the query. It explains why
  this request was answered or refused (above or below the threshold) and
  builds a real score distribution for later threshold review, without
  re-running queries to collect one.
- Threshold filtering and top-k truncation are not part of the reranker
  stage: the reranker only reorders and scores (in = out). Filtering is
  the manager's refusal decision, recorded in the summary line
  (refused, top_score, final candidates_out). Mixing them would hide
  whether a candidate vanished because the model dropped it or because
  the threshold filtered it.

### Configuration loading
- config.py is code that reads configuration; config.toml is the data file
  (structured, committable); .env is flat KEY=value pairs, conventionally
  for secrets, gitignored, loaded explicitly (--env-file for Docker,
  python-dotenv locally).
- Layering: config file holds defaults, environment variables override,
  config.py is the only module that reads either. Priority: env > file >
  code default.
- Overrides are for environment differences: Docker reaching host models
  (host.docker.internal instead of localhost), parameter sweeps in
  evaluation, secrets that must never enter files or git.
- Changing a config file baked into a Docker image needs a rebuild unless
  the file is mounted from the host; environment variables are passed at
  container start, which is why Docker favours them.

### Docker in this project
- Docker packages the program and its dependencies into an image that runs
  in an isolated container: own filesystem and network, shared host kernel.
- Here the gateway runs in the container; models stay on the host (Ollama,
  llama.cpp) and are reached over HTTP via host.docker.internal.
- Key reasons: reproducible delivery (image runs identically anywhere,
  Level 4 deliverable) and isolation (the gateway can only reach model
  services over HTTP, so the Tier 1 read-only boundary holds at deployment
  level, not just in code). Server migration later is a side benefit.
- When Docker is not worth it: direct hardware/GPU use, desktop GUI apps,
  extreme latency sensitivity, single-machine small tools, state-heavy
  services. Use it when reproducibility and isolation outweigh the extra
  layer's complexity.
- Files: image files are copied into a writable layer per container;
  changes die with the container. A mount (bind mount for a host directory,
  volume for Docker-managed storage) shares the same files both ways.
  Host code changes need an image rebuild unless the code directory is
  mounted. Containers are temporary by default; persist via mount or image.
- Tier 2 fits the container boundary: database connection string via
  environment variable, review layer is internal code. Only host-file or
  local-tool access would need mounts or HTTP.

## 2026-12-22 — Refusal threshold

### Calibrating the threshold
- Run the 20 development tasks through the full pipeline and record the
  reranker's top-1 score per task. Answerable tasks should score high,
  unanswerable tasks low; the threshold sits between the two groups.
- Cross-check against labels: the threshold should roughly separate best
  entries graded 2/1+ (answer) from 1/0 (refuse).
- Overlap is expected. Choosing the point is a trade-off: higher threshold
  means fewer false recommendations but more false refusals, and the
  reverse. Record the trade-off in the report.
- Calibrate on the development set only. Tuning on the sealed 40 would
  contaminate the final test.

### Judging a new request
- Run the pipeline, take the reranker's highest score: at or above the
  threshold, return top 5 with field evidence; below it, refuse and log
  the refusal.
- Reranker scores are raw logits and can be negative, so the threshold may
  be negative too. It is not a probability; it must be calibrated on this
  corpus, never copied from elsewhere.
- Level 3A has no reranker yet (that is 3B); 3A only records per-task
  score distributions, the threshold is formally set in 3B.


## 2026-12-22 — Config values vs code constants

- Config holds what may change at deployment time and what the user may
  legitimately change: file paths, ports, endpoints.
- A module-level constant holds what the code itself knows, e.g.
  EXPECTED_VERSION = 1 in corpus.py: which snapshot format this code can
  read. Putting it in config would let a user edit the check away without
  making the code able to read the new format.
- Test: if changing the value requires changing code to stay correct, it is
  a constant, not config. ALL_CAPS marks it as do-not-change; a format
  upgrade changes it in the same commit as the code.

## 2026-12-22 — Relative paths and working directory

- A relative path in open() resolves against the process working directory
  (cwd), where the command was run from, not the project root or the .py
  file's location.
- Convention for now: run from the project root, so config.toml and data/
  resolve correctly. Stated in README, not enforced by code.
- Production does not rely on a human remembering to cd: Docker WORKDIR
  /app fixes cwd inside the container; systemd WorkingDirectory= does the
  same on a server. Relative paths then work unchanged in both places as
  long as the files are copied/mounted at the same relative location.
- Relative paths are portable precisely because they do not hardcode one
  machine's absolute path. For extra robustness, anchor to __file__ or pass
  an absolute path via environment variable.

## 2026-12-22 — Candidate carries the item, not a key

- Candidate (types.py) holds source, item (the entry dict itself), score.
  One stage's result is list[Candidate]; stage-level facts (latency,
  candidates in/out) go to structured logs, not into Candidate.
- Carry the item dict rather than its id: output needs title/link/field
  evidence, and carrying the dict avoids a lookup back into the corpus at
  the end. A dict in Candidate is a reference, not a copy, so it costs no
  extra memory.
- Carrying the list index is worst: still a key needing lookup, and fragile
  because it depends on corpus list order; filtering or sorting breaks it.
  Id is stable but still a key. Ranking: item dict > id > index.
- No rank field: rank is the position in the list, computed with enumerate
  during RRF. Do not store what can be derived, stored copies go stale.
- Entry ids are UUID strings from the Shicang database, opaque identifiers
  for matching and deduplication, never parsed.

## 2026-12-23 — Class for state, function for pure transforms

- BM25Retriever and EmbeddingRetriever are classes because they hold state
  across calls: the BM25 index, the embedding matrix. Built once, queried
  repeatedly; the class binds state and operations together.
- RRF is a plain function: two candidate lists in, one merged list out, no
  state kept between calls. Input fully determines output.
- Rule: state that must survive across calls goes in a class; a pure
  transform is a function.
- Global variables can hold state but anyone can mutate them, tests pollute
  each other, and two retrievers with different parameters cannot coexist.
  A class instance keeps one copy of state with clear boundaries. Globals
  are only for truly unique, unchanging values such as constants.

## 2026-12-23 — Sorting dict keys by value with sorted(key=...)

- `sorted(scores, key=scores.get, reverse=True)` returns the dict's keys
  ordered by their values, highest first. Iterating a dict yields its keys;
  `key=scores.get` tells sorted to rank each key by `scores[key]` instead
  of by the key itself; `reverse=True` flips ascending to descending.
- Used in RRF: accumulate fused scores in a dict keyed by item id (each
  ranking scanned once, scores add up across rankings), then sort ids by
  score and wrap them as Candidates.
- `enumerate(ranking, start=1)` makes the counter the rank directly,
  matching the RRF formula 1/(60+rank) with no off-by-one fix.

## 2026-12-26 — Dependency injection: main assembles, manager orchestrates

- RetrievalManager receives the two retriever instances in its constructor;
  it does not build them. main.py is the assembly point: read config, load
  corpus, build retrievers, pass them to the manager.
- Why: tests can inject fake retrievers without a real Ollama; swapping a
  retriever implementation does not touch the manager. If the manager built
  its own retrievers it would need config, corpus path and endpoint details,
  blurring its one job (orchestration).
- The loaded corpus is not passed to the manager: its only use is building
  the retrievers' indexes, and the items already live inside them.
- Pure functions like fuse are imported and called, not injected: injection
  is for stateful dependencies.
- ThreadPoolExecutor: submit(fn, args) returns a Future immediately;
  .result() blocks for the value. Two submits back to back run in parallel;
  total time is the slower path, not the sum. Embedding search waits on
  Ollama (I/O), releasing the GIL while waiting, so parallelism is real.

## 2026-12-27 — nDCG measures relevance only; 1+ counts as 1

- 1+ and 1 are similar in relevance; they differ in whether the entry
  alone can solve the task. That is answerability, not relevance.
- nDCG answers "how well is this ranked", scored by relevance;
  answerability is governed by the refusal line (best entry 1+/2
  answers, best entry 1 refuses).
- Counting 1+ as 1.5 would claim it is 50% more relevant than 1 with
  no basis, and would make "1+ first, grade 2 second" look near-perfect,
  hiding that the entry the user wants most was pushed down.
- Convention: relevance mapping 0→0, 1→1, 1+→1, 2→2; answerability
  reported separately as actionable Recall@10. Recall@10 is reported
  both ways: all relevant (1/1+/2) measures completeness, actionable
  only (1+/2) measures usefulness.

## 2026-12-28 — JSON is a string; dumps / loads directions

- JSON is a text format: in files, over the network, and in logs it is
  a string (str) or bytes. A dict is a Python object, usable only
  inside the program.
- `json.dumps(dict)`: dict to JSON string. The s stands for string.
  Sending a request adds `.encode("utf-8")` to get bytes; structured
  logging hands the string directly to `logger.info()`.
- `json.loads(str)`: JSON string back to dict. Reading a file or
  response body uses `json.load(file)` without the s, because it reads
  a file object, not a string.
- Passing a dict straight to `logger.info()` does not error, but it
  prints Python syntax (single quotes), not standard JSON, which is
  hard to parse later. Always dumps first.

## 2026-12-28 — Timing wrapper in the manager, not component return values

- First version put timing inside the bm25/embedding components,
  changing `search` from returning `list[Candidate]` to
  `(candidates, latency_ms)`. Problems: scripts (make_pool /
  score_dev / top_scores) call `search` directly and treat the result
  as a list, so all of them break; and the components start caring
  about logging, dirtying their one job.
- Fix: components go back to returning only the candidate list. The
  manager wraps the call in `timed_search`, which records the start
  inside the thread, calls `retriever.search`, computes latency, and
  returns `tuple[list[Candidate], float]` to the main thread.
- Timing must happen inside the thread: stamping the second stage's
  end time in the main thread after waiting for the first result
  counts waiting time as the second stage's latency.
- Principle: changing the observed object's interface for observation
  (logging/timing) spreads the cost to every caller; wrapping at the
  caller keeps the cost at the caller.

## 2026-12-29 — Deciding what to test

- Ask three questions. (1) Would a bug here fail silently, returning
  wrong results without an error? Those are the highest-value tests
  (reranker index mapping, pool parsing swallowing a judgment,
  threshold filtering inverted). Code that crashes loudly needs less
  testing because the failure announces itself.
- (2) Is this a promised behaviour: given this input, this output,
  these inputs raise? Test the promise, not the internals. Internals
  may change in a refactor; the promise must not. Tests pinned to
  internals go red on every refactor without proving anything broke.
- (3) Where are the boundaries? Empty list, empty string, exactly
  at the threshold, single element, all-zero scores. The normal path
  gets exercised by hand constantly; bugs hide at the edges.
- Do not test third-party libraries (jieba tokenisation is jieba's
  problem), do not test model quality in unit tests (that is the
  evaluation set's job), and do not chase coverage numbers: tests
  written for coverage prove code runs, not that behaviour is right.
- One line: test silent-failure promises and boundaries, not
  implementation details and other people's code.

## 2026-12-29 — Mocking with patch: replace only the outside world

- Problem: code under test calls something external and
  non-deterministic (an HTTP request to llama-server, an embedding
  call to Ollama). A unit test must not depend on a server being up
  or on model outputs.
- `unittest.mock.patch(target, return_value=...)` temporarily
  replaces a function with a fake that returns a preset value
  without executing the real code. Inside the `with` block the
  replacement is active; leaving the block restores the original,
  so other tests are unaffected.
- Patch where the function is used, not where it is defined. The
  manager test patches
  `gateway.retrieval_pipeline.retrieval_manager.rerank` because
  that is the reference the manager actually calls; patching the
  reranker component's own module would leave the manager's
  imported reference untouched.
- The fake returns exactly the shape the real function returns
  (preset Candidates with preset scores, or a BytesIO of preset
  JSON for urlopen), so everything downstream runs for real:
  fusion, threshold filtering, refusal. Only the outside world is
  acting; the logic under test is genuine.
- Same idea for fake objects: a FakeRetriever with only `search`
  and `get_corpus_size` methods satisfies the manager because
  Python checks behaviour, not class (duck typing). No need to
  construct the real retriever or its index.

## 2026-12-29 — YAML and the CI workflow

- YAML is a configuration file format: `key: value` pairs, nesting
  by indentation, lists marked with `-`. No braces or quotes
  needed; it reads like an outline. Same job as config.toml,
  different syntax. Common in CI, Docker Compose, Kubernetes.
  Trap: indentation must be spaces, never tabs; wrong indentation
  silently changes the structure.
- `.github/workflows/tests.yml` tells GitHub Actions: on push and
  pull_request, on a clean Ubuntu machine, check out the code,
  install Python 3.12, `pip install -r requirements.txt`, run
  `python -m unittest discover tests -v`. A red cross on the
  commit or PR means tests failed before merge.
- `actions/checkout@v4` downloads the repo onto the CI machine at
  the pushed commit, like a `git clone` there; the machine starts
  empty, so without this step there is no code to test. `@v4` pins
  the action's version so upstream upgrades cannot silently change
  behaviour.
- CI only sees git-tracked files. `data/` and `agent/` are
  gitignored and never reach the CI machine; the tests need no
  private files or secrets because they use synthetic items and
  mocks. If a future test needs private-shaped data, make a
  synthetic fixture instead of shipping the real file.
