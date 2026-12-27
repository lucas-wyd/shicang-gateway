import random
import re

from gateway.config import load_config
from gateway.corpus import load_corpus
from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.components.rrf import fuse

TASKS_PATH = "data/evaluation-tasks.md"
POOL_PATH = "data/pool-dev.md"
TOP_K = 20
RESIDUAL_COUNT = 5
SEED = 20261226


def load_dev_tasks(path):
    tasks = []
    in_dev = False
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("## Development set"):
                in_dev = True
            elif line.startswith("## Sealed set"):
                break
            elif in_dev:
                match = re.match(r"- ([AU]\d+)\. (.+)", line.strip())
                if match:
                    tasks.append((match.group(1), match.group(2)))
    return tasks


def main():
    config = load_config()
    items = load_corpus(config.corpus_path)
    bm25 = BM25Retriever(items)
    embedding = EmbeddingRetriever(items, config.ollama_endpoint, config.embedding_model)
    tasks = load_dev_tasks(TASKS_PATH)
    rng = random.Random(SEED)

    lines = ["# Development pool", "", "Fill grade with 0, 1, 1+ or 2.", ""]
    for task_id, query in tasks:
        bm25_ranking = bm25.search(query, TOP_K)
        embedding_ranking = embedding.search(query, TOP_K)
        fused_ranking = fuse([bm25_ranking, embedding_ranking])[:TOP_K]

        pool = {}
        for ranking in [bm25_ranking, embedding_ranking, fused_ranking]:
            for candidate in ranking:
                pool[candidate.item["id"]] = candidate.item

        outside = [item for item in items if item["id"] not in pool]
        for item in rng.sample(outside, RESIDUAL_COUNT):
            pool[item["id"]] = item

        candidates = list(pool.values())
        rng.shuffle(candidates)

        lines.append(f"## {task_id} {query}")
        lines.append("")
        for item in candidates:
            lines.append(f"- grade= | {item['title']}")
            lines.append(f"  desc: {item['description']}")
            lines.append(f"  tags: {' '.join(item['tags'])}")
            lines.append(f"  id: {item['id']}")
        lines.append("")
        print(task_id, len(candidates))

    with open(POOL_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"written to {POOL_PATH}")


if __name__ == "__main__":
    main()
