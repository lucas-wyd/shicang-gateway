import math
import re
import sys

from gateway.config import load_config
from gateway.corpus import load_corpus
from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.components.rrf import fuse
from gateway.retrieval_pipeline.components.reranker import rerank

POOL_PATH = "data/pool-dev.md"
RELEVANCE = {"0": 0, "1": 1, "1+": 1, "2": 2}


def load_pool(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    tasks = {}
    for section in re.split(r"(?m)^## ", text):
        m = re.match(r"([AU]\d+) (.+)", section)
        if not m:
            continue
        task_id = m.group(1)
        grades = {}
        for grade, item_id in re.findall(
            r"- grade=(\S+) \|.*\n  desc:.*\n  tags:.*\n  id: (\S+)",
            section,
        ):
            if grade not in RELEVANCE:
                raise ValueError(f"{task_id}: unknown grade {grade!r}")
            grades[item_id] = grade
        expected = section.count("- grade=")
        if len(grades) != expected:
            raise ValueError(
                f"{task_id}: parsed {len(grades)} judgments, "
                f"expected {expected}"
            )
        tasks[task_id] = (m.group(2), grades)
    return tasks


def ndcg_at_5(ranking_ids, grades):
    dcg = sum(
        RELEVANCE[grades.get(i, "0")] / math.log2(rank + 1)
        for rank, i in enumerate(ranking_ids[:5], start=1)
    )
    ideal = sorted((RELEVANCE[g] for g in grades.values()), reverse=True)[:5]
    idcg = sum(rel / math.log2(rank + 1) for rank, rel in enumerate(ideal, start=1))
    return dcg / idcg if idcg else None


def recall_at_10(ranking_ids, grades, wanted):
    total = sum(1 for g in grades.values() if g in wanted)
    if not total:
        return None
    hit = sum(1 for i in ranking_ids[:10] if grades.get(i, "0") in wanted)
    return hit / total


def main():
    config = load_config()
    items = load_corpus(config.corpus_path)
    bm25 = BM25Retriever(items)
    embedding = EmbeddingRetriever(items, config.ollama_endpoint, config.embedding_model)
    pool_path = sys.argv[1] if len(sys.argv) > 1 else POOL_PATH
    tasks = load_pool(pool_path)

    systems = {"bm25": [], "embedding": [], "fusion": [], "rerank": []}
    for task_id, (query, grades) in sorted(tasks.items()):
        rankings = {
            "bm25": bm25.search(query, 20),
            "embedding": embedding.search(query, 20),
        }
        rankings["fusion"] = fuse([rankings["bm25"], rankings["embedding"]])
        rankings["rerank"] = rerank(query, rankings["fusion"], config.llama_cpp_endpoint)
        print(task_id, query)
        for name, ranking in rankings.items():
            ids = [c.item["id"] for c in ranking]
            score = (
                ndcg_at_5(ids, grades),
                recall_at_10(ids, grades, {"1", "1+", "2"}),
                recall_at_10(ids, grades, {"1+", "2"}),
            )
            systems[name].append(score)
            print(
                f"  {name:9s} nDCG@5={score[0]} "
                f"Recall@10={score[1]} actionable={score[2]}"
            )

    print("\nmean over answerable tasks (A*)")
    answerable = [i for i, t in enumerate(sorted(tasks)) if t.startswith("A")]
    for name, scores in systems.items():
        picked = [scores[i] for i in answerable]
        means = [
            sum(s[k] for s in picked if s[k] is not None)
            / sum(1 for s in picked if s[k] is not None)
            for k in range(3)
        ]
        print(
            f"{name:9s} nDCG@5={means[0]:.3f} "
            f"Recall@10={means[1]:.3f} actionable={means[2]:.3f}"
        )


if __name__ == "__main__":
    main()
