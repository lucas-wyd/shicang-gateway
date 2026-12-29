import unittest
from unittest.mock import patch
from gateway.retrieval_pipeline.retrieval_manager import RetrievalManager
from gateway.retrieval_pipeline.types import Candidate

def candidate(item_id: str, score: float) -> Candidate:
    return Candidate(source="reranker", item={"id": item_id}, score=score)

class FakeRetriever:
    def __init__(self, ranking):
        self.ranking = ranking

    def search(self, query, top_k):
        return self.ranking

    def get_corpus_size(self):
        return 137

class TestManager(unittest.TestCase):
    def test_scores_below_threshold_are_filtered(self):
        bm25_retriever = FakeRetriever([candidate("a", 3.0), candidate("b", 2.0)])
        embedding_retriever = FakeRetriever([candidate("b", 0.9), candidate("c", 0.8)])
        retrieval_manager = RetrievalManager(bm25_retriever, embedding_retriever, "http://localhost:8080", -2.4)
        with patch(
            "gateway.retrieval_pipeline.retrieval_manager.rerank",
            return_value=[
                candidate("a", 0.5),
                candidate("b", -1.0),
                candidate("c", -3.0),
            ],
        ):
            result = retrieval_manager.search("query")

        self.assertEqual([c.item["id"] for c in result], ["a", "b"])

    def test_all_scores_below_threshold_refuses(self):
        bm25_retriever = FakeRetriever([candidate("a", 3.0), candidate("b", 2.0)])
        embedding_retriever = FakeRetriever([candidate("b", 0.9), candidate("c", 0.8)])
        retrieval_manager = RetrievalManager(bm25_retriever, embedding_retriever, "http://localhost:8080", -2.4)
        with patch(
            "gateway.retrieval_pipeline.retrieval_manager.rerank",
            return_value=[
                candidate("a", -3.0),
                candidate("b", -5.0),
                candidate("c", -6.0),
            ],
        ):
            result = retrieval_manager.search("query")

        self.assertEqual([c.item["id"] for c in result], [])

    def test_empty_fusion_refuses_without_rerank(self):
        bm25_retriever = FakeRetriever([])
        embedding_retriever = FakeRetriever([])
        retrieval_manager = RetrievalManager(bm25_retriever, embedding_retriever, "http://localhost:8080", -2.4)
        with patch(
            "gateway.retrieval_pipeline.retrieval_manager.rerank",
            side_effect=AssertionError("rerank should not be called"),
        ):
            result = retrieval_manager.search("query")

        self.assertEqual([c.item["id"] for c in result], [])


    def test_empty_query_raises(self):
        retrieval_manager = RetrievalManager(FakeRetriever([]), FakeRetriever([]), "http://localhost:8080", -2.4)
        with self.assertRaises(ValueError):
            retrieval_manager.search("   ")

    def test_score_exactly_at_threshold_is_kept(self):
        bm25_retriever = FakeRetriever([candidate("a", 3.0), candidate("b", 2.0)])
        embedding_retriever = FakeRetriever([candidate("b", 0.9), candidate("c", 0.8)])
        retrieval_manager = RetrievalManager(bm25_retriever, embedding_retriever, "http://localhost:8080", -2.4)
        with patch(
            "gateway.retrieval_pipeline.retrieval_manager.rerank",
            return_value=[
                candidate("b", -2.4),
            ],
        ):
            result = retrieval_manager.search("query")

        self.assertEqual([c.item["id"] for c in result], ["b"])


if __name__ == "__main__":
    unittest.main()

