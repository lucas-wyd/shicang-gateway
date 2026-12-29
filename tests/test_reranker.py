import io
import json
import unittest
from unittest.mock import patch

from gateway.retrieval_pipeline.components.reranker import rerank
from gateway.retrieval_pipeline.types import Candidate


def candidate(item_id: str) -> Candidate:
    item = {
        "id": item_id,
        "title": item_id,
        "description": "",
        "summary": "",
        "tags": [],
        "topics": [],
        "note": None,
    }
    return Candidate(source="rrf", item=item, score=0.0)


class TestRerank(unittest.TestCase):
    def test_scores_map_back_to_right_items_sorted(self):
        candidates = [candidate("a"), candidate("b"), candidate("c")]
        payload = json.dumps(
            {
                "results": [
                    {"index": 2, "relevance_score": 0.9},
                    {"index": 0, "relevance_score": -3.0},
                    {"index": 1, "relevance_score": 0.1},
                ]
            }
        ).encode("utf-8")
        fake_response = io.BytesIO(payload)
        with patch(
            "gateway.retrieval_pipeline.components.reranker.urllib.request.urlopen",
            return_value=fake_response,
        ):
            ranked = rerank("query", candidates, "http://localhost:8080")
        self.assertEqual([c.item["id"] for c in ranked], ["c", "b", "a"])
        self.assertEqual([c.score for c in ranked], [0.9, 0.1, -3.0])
        self.assertTrue(all(c.source == "reranker" for c in ranked))

    def test_malformed_response_raises_value_error(self):
        fake_response = io.BytesIO(json.dumps({"unexpected": []}).encode("utf-8"))
        with patch(
            "gateway.retrieval_pipeline.components.reranker.urllib.request.urlopen",
            return_value=fake_response,
        ):
            with self.assertRaises(ValueError):
                rerank("query", [candidate("a")], "http://localhost:8080")

    def test_empty_candidates_raises(self):
        with self.assertRaises(ValueError):
            rerank("query", [], "http://localhost:8080")

    def test_empty_endpoint_raises(self):
        with self.assertRaises(ValueError):
            rerank("query", [candidate("a")], "")


if __name__ == "__main__":
    unittest.main()
