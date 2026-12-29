import logging
import time
import json
from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.components.rrf import fuse
from gateway.retrieval_pipeline.components.reranker import rerank
from gateway.retrieval_pipeline.types import Candidate
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

class RetrievalManager:
    bm25_retriever: BM25Retriever
    embedding_retriever: EmbeddingRetriever
    reranker_endpoint: str
    refusal_threshold: float

    TOP_K_COMPONENT = 20

    def __init__(self, bm25_retriever: BM25Retriever, embedding_retriever: EmbeddingRetriever, reranker_endpoint: str, refusal_threshold: float):
        self.bm25_retriever = bm25_retriever
        self.embedding_retriever = embedding_retriever
        self.reranker_endpoint = reranker_endpoint
        self.refusal_threshold = refusal_threshold

    def search(self, query: str, top_k=5) -> list[Candidate]:
        if not query.strip():
            raise ValueError("retrieval error: query is empty")
        total_start = time.perf_counter()

        with ThreadPoolExecutor(max_workers=2) as pool:
            bm25_future = pool.submit(self.timed_search, self.bm25_retriever, query, self.TOP_K_COMPONENT)
            embedding_future = pool.submit(self.timed_search, self.embedding_retriever, query, self.TOP_K_COMPONENT)

            bm25_ranking, bm25_latency_ms = bm25_future.result()
            self.log_stage("bm25", bm25_latency_ms, self.bm25_retriever.get_corpus_size(), len(bm25_ranking))

            embedding_ranking, embedding_latency_ms = embedding_future.result()
            self.log_stage("embedding", embedding_latency_ms, self.embedding_retriever.get_corpus_size(), len(embedding_ranking))

        rrf_start = time.perf_counter()
        rrf_ranking = fuse([bm25_ranking, embedding_ranking])
        rrf_latency_ms = round((time.perf_counter() - rrf_start) * 1000, 2)
        self.log_stage("rrf", rrf_latency_ms, len(bm25_ranking) + len(embedding_ranking), len(rrf_ranking))

        if not rrf_ranking:
            total_latency_ms = round((time.perf_counter() - total_start) * 1000, 2)
            self.log_summary(total_latency_ms, True, None, 0)
            return []

        reranker_start = time.perf_counter()
        reranker_ranking = rerank(query, rrf_ranking, self.reranker_endpoint)
        reranker_latency_ms = round((time.perf_counter() - reranker_start) * 1000, 2)
        self.log_stage("reranker", reranker_latency_ms, len(rrf_ranking), len(reranker_ranking))

        reranker_ranking_filtered = [candidate for candidate in reranker_ranking if candidate.score >= self.refusal_threshold][:top_k]

        total_latency_ms = round((time.perf_counter() - total_start) * 1000, 2)
        refused = not reranker_ranking_filtered 
        top_score = reranker_ranking[0].score
        self.log_summary(total_latency_ms, refused, top_score, len(reranker_ranking_filtered))

        return reranker_ranking_filtered

    def log_stage(self, stage: str, latency_ms: float, candidates_in: int, candidates_out: int):
        body = json.dumps({"stage": stage, "latency_ms": latency_ms, "candidates_in": candidates_in, "candidates_out": candidates_out})
        logger.info(body)

    def log_summary(self, total_latency_ms: float, refused: bool, top_score: float | None, candidates_out: int):
        body = json.dumps({"stage": "summary", "total_ms": total_latency_ms, "refused": refused, "top_score": top_score, "candidates_out": candidates_out})
        logger.info(body)

    def timed_search(self, retriever: BM25Retriever | EmbeddingRetriever, query: str, top_k_component: int) -> tuple[list[Candidate], float]:
        start = time.perf_counter()
        ranking = retriever.search(query, top_k_component)
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        return ranking, latency_ms

