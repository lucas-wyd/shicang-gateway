import json
import os
import tempfile
import unittest

from gateway.config import load_config
from gateway.corpus import load_corpus


def write_temp(content: str, suffix: str) -> str:
    fd, path = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(content)
    return path


class TestLoadCorpus(unittest.TestCase):
    def test_valid_snapshot_loads_items(self):
        path = write_temp(
            json.dumps({"version": 1, "items": [{"id": "a"}, {"id": "b"}]}),
            ".json",
        )
        self.addCleanup(os.unlink, path)
        items = load_corpus(path)
        self.assertEqual([item["id"] for item in items], ["a", "b"])

    def test_empty_path_raises(self):
        with self.assertRaises(ValueError):
            load_corpus("")

    def test_unsupported_version_raises(self):
        path = write_temp(json.dumps({"version": 2, "items": [{"id": "a"}]}), ".json")
        self.addCleanup(os.unlink, path)
        with self.assertRaises(ValueError):
            load_corpus(path)

    def test_empty_items_raises(self):
        path = write_temp(json.dumps({"version": 1, "items": []}), ".json")
        self.addCleanup(os.unlink, path)
        with self.assertRaises(ValueError):
            load_corpus(path)


class TestLoadConfig(unittest.TestCase):
    def test_valid_config_loads_fields(self):
        path = write_temp(
            'corpus_path = "data/x.json"\n'
            'llama_cpp_endpoint = "http://localhost:8080"\n'
            'ollama_endpoint = "http://localhost:11434"\n'
            'embedding_model = "bge-m3"\n'
            "refusal_threshold = -2.4\n",
            ".toml",
        )
        self.addCleanup(os.unlink, path)
        config = load_config(path)
        self.assertEqual(config.corpus_path, "data/x.json")
        self.assertEqual(config.embedding_model, "bge-m3")
        self.assertEqual(config.refusal_threshold, -2.4)


if __name__ == "__main__":
    unittest.main()
