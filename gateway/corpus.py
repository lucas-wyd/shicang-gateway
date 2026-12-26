import json

CORPUS_FORMAT_VERSION = 1

def load_corpus(path: str) -> list[dict]:
    if not path:
        raise ValueError("corpus error: corpus path is empty")

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    version = data["version"]
    items = data["items"]

    if version != CORPUS_FORMAT_VERSION:
        raise ValueError("corpus error: corpus format version is unsupported")
    if not isinstance(items, list) or not items:
        raise ValueError("corpus error: corpus items is not a list or is empty")

    return items
    