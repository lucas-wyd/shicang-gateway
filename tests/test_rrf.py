import unittest

from gateway.retrieval_pipeline.components.rrf import fuse
from gateway.retrieval_pipeline.types import Candidate


def candidate(item_id: str) -> Candidate:
    return Candidate(source="test", item={"id": item_id}, score=0.0)


class TestFuse(unittest.TestCase):
    def test_item_in_both_rankings_wins(self):
        bm25 = [candidate("a"), candidate("b"), candidate("c")]
        embedding = [candidate("b"), candidate("d"), candidate("a")]
        fused = fuse([bm25, embedding])
        self.assertEqual([c.item["id"] for c in fused], ["b", "a", "d", "c"])

    def test_scores_accumulate_across_rankings(self):
        fused = fuse([[candidate("a")], [candidate("a")]])
        self.assertEqual(len(fused), 1)
        self.assertAlmostEqual(fused[0].score, 2 / 61)
        self.assertEqual(fused[0].source, "rrf")

    def test_empty_rankings_fuse_to_empty(self):
        self.assertEqual(fuse([[], []]), [])


if __name__ == "__main__":
    unittest.main()
