import os
import tempfile
import unittest

from scripts.score_dev import load_pool, ndcg_at_5, recall_at_10


def write_temp(content: str) -> str:
    fd, path = tempfile.mkstemp(suffix=".md")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(content)
    return path


class TestLoadPool(unittest.TestCase):
    def test_empty_desc_and_tags_still_parse(self):
        path = write_temp(
            "## A1 test query\n"
            "- grade=2 | Title one\n"
            "  desc: \n"
            "  tags: \n"
            "  id: id-1\n"
            "- grade=0 | Title two\n"
            "  desc: something\n"
            "  tags: a b\n"
            "  id: id-2\n"
        )
        self.addCleanup(os.unlink, path)
        tasks = load_pool(path)
        self.assertEqual(tasks["A1"][1], {"id-1": "2", "id-2": "0"})

    def test_unknown_grade_raises(self):
        path = write_temp(
            "## A1 test query\n"
            "- grade=3 | Title\n"
            "  desc: x\n"
            "  tags: y\n"
            "  id: id-1\n"
        )
        self.addCleanup(os.unlink, path)
        with self.assertRaises(ValueError):
            load_pool(path)

    def test_missing_id_line_raises(self):
        path = write_temp(
            "## A1 test query\n"
            "- grade=2 | Title\n"
            "  desc: x\n"
            "  tags: y\n"
        )
        self.addCleanup(os.unlink, path)
        with self.assertRaises(ValueError):
            load_pool(path)


class TestMetrics(unittest.TestCase):
    def test_ndcg_known_value(self):
        grades = {"a": "2", "b": "1", "c": "0"}
        # ranking b, a, c: DCG = 1 + 2/log2(3), IDCG = 2 + 1/log2(3)
        self.assertAlmostEqual(ndcg_at_5(["b", "a", "c"], grades), 0.8597, places=4)

    def test_ndcg_perfect_ranking_is_one(self):
        grades = {"a": "2", "b": "1+"}
        self.assertAlmostEqual(ndcg_at_5(["a", "b"], grades), 1.0)

    def test_recall_counts_wanted_grades(self):
        grades = {"a": "2", "b": "1", "c": "1+", "d": "0"}
        self.assertEqual(recall_at_10(["a", "d"], grades, {"1", "1+", "2"}), 1 / 3)
        self.assertEqual(recall_at_10(["a", "d"], grades, {"1+", "2"}), 1 / 2)


if __name__ == "__main__":
    unittest.main()
