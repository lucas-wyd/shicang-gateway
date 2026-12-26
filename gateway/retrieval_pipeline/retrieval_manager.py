from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever
from gateway.retrieval_pipeline.components.rrf import fuse
from gateway.retrieval_pipeline.types import Candidate
from concurrent.futures import ThreadPoolExecutor

class RetrievalManager:
    bm25_retriever: BM25Retriever
    embedding_retriever: EmbeddingRetriever
    TOP_K_COMPONENT = 20

    def __init__(self, bm25_retriever: BM25Retriever, embedding_retriever: EmbeddingRetriever):
        self.bm25_retriever = bm25_retriever
        self.embedding_retriever = embedding_retriever

    def search(self, query: str, topk=5) -> list[Candidate]:
        with ThreadPoolExecutor(max_workers=2) as pool:
            bm25_future = pool.submit(self.bm25_retriever.search, query, self.TOP_K_COMPONENT)
            embedding_future = pool.submit(self.embedding_retriever.search, query, self.TOP_K_COMPONENT)
            bm25_ranking = bm25_future.result()
            embedding_ranking = embedding_future.result()

        rrf_ranking = fuse([bm25_ranking, embedding_ranking])[:topk]
        return rrf_ranking

