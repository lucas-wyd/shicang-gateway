import os
import tempfile
import unittest

from scripts.make_pool import load_tasks

TASKS = """# Evaluation tasks

## Development set

- A1. dev query one
- U1. dev query two

## Sealed set

- A2. sealed query one
- U2. sealed query two
"""


class TestLoadTasks(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(TASKS)
        self.addCleanup(os.unlink, self.path)

    def test_dev_section_only(self):
        self.assertEqual(
            load_tasks(self.path, "dev"),
            [("A1", "dev query one"), ("U1", "dev query two")],
        )

    def test_sealed_section_only(self):
        self.assertEqual(
            load_tasks(self.path, "sealed"),
            [("A2", "sealed query one"), ("U2", "sealed query two")],
        )


if __name__ == "__main__":
    unittest.main()
