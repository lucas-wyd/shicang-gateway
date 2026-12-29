import io
import json
import unittest
from unittest.mock import patch

from gateway.retrieval_pipeline.components.bm25 import BM25Retriever
from gateway.retrieval_pipeline.components.embedding import EmbeddingRetriever


def item(item_id: str, title: str) -> dict:
    return {
        "id": item_id,
        "title": title,
        "description": "",
        "summary": "",
        "tags": [],
        "topics": [],
        "note": None,
    }


ITEMS = [
    item("a", "agent tutorial"),
    item("b", "cooking recipe"),
    item("c", "agent memory"),
]


class TestBM25Retriever(unittest.TestCase):
    def test_matching_items_rank_and_zero_scores_filtered(self):
        retriever = BM25Retriever(ITEMS)
        ranking = retriever.search("agent")
        self.assertEqual({c.item["id"] for c in ranking}, {"a", "c"})
        self.assertTrue(all(c.score > 0 for c in ranking))
        self.assertTrue(all(c.source == "bm25" for c in ranking))

    def test_empty_items_raises(self):
        with self.assertRaises(ValueError):
            BM25Retriever([])

    def test_corpus_size(self):
        self.assertEqual(BM25Retriever(ITEMS).get_corpus_size(), 3)


def fake_embedding(self, text: str) -> list[float]:
    if text.startswith("agent tutorial"):
        return [1.0, 0.0]
    if text.startswith("cooking recipe"):
        return [0.0, 1.0]
    if text.startswith("agent memory"):
        return [0.6, 0.8]
    return [1.0, 0.0]  # query


class TestEmbeddingRetriever(unittest.TestCase):
    def test_cosine_order_and_zero_scores_filtered(self):
        with patch.object(EmbeddingRetriever, "get_embedding", fake_embedding):
            retriever = EmbeddingRetriever(ITEMS, "http://localhost:11434", "bge-m3")
            ranking = retriever.search("agent")
        self.assertEqual([c.item["id"] for c in ranking], ["a", "c"])
        self.assertAlmostEqual(ranking[0].score, 1.0)
        self.assertAlmostEqual(ranking[1].score, 0.6)
        self.assertTrue(all(c.source == "embedding" for c in ranking))

    def test_malformed_response_raises_value_error(self):
        fake_response = io.BytesIO(json.dumps({"unexpected": []}).encode("utf-8"))
        with patch(
            "gateway.retrieval_pipeline.components.embedding.urllib.request.urlopen",
            return_value=fake_response,
        ):
            with self.assertRaises(ValueError):
                EmbeddingRetriever(ITEMS, "http://localhost:11434", "bge-m3")

    def test_empty_items_raises(self):
        with self.assertRaises(ValueError):
            EmbeddingRetriever([], "http://localhost:11434", "bge-m3")

    def test_empty_endpoint_or_model_raises(self):
        with self.assertRaises(ValueError):
            EmbeddingRetriever(ITEMS, "", "bge-m3")
        with self.assertRaises(ValueError):
            EmbeddingRetriever(ITEMS, "http://localhost:11434", "")


if __name__ == "__main__":
    unittest.main()
