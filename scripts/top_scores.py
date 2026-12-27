from gateway.config import load_config
from gateway.corpus import load_corpus
from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.components.rrf import fuse
from gateway.retrieval_pipeline.components.reranker import rerank
from scripts.score_dev import load_pool, POOL_PATH


def main():
    config = load_config()
    items = load_corpus(config.corpus_path)
    bm25 = BM25Retriever(items)
    embedding = EmbeddingRetriever(items, config.ollama_endpoint, config.embedding_model)
    tasks = load_pool(POOL_PATH)

    rows = []
    for task_id, (query, grades) in sorted(tasks.items()):
        fusion = fuse([bm25.search(query, 20), embedding.search(query, 20)])
        ranked = rerank(query, fusion, config.llama_cpp_endpoint)
        top = ranked[0]
        rows.append((top.score, task_id, grades.get(top.item["id"], "0"), top.item["title"]))

    for score, task_id, grade, title in sorted(rows, reverse=True):
        print(f"{score:8.3f} {task_id:4s} grade={grade:2s} {title}")


if __name__ == "__main__":
    main()
