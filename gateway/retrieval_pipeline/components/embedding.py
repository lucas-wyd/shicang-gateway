import numpy as np
import json
import urllib.request
from gateway.retrieval_pipeline.types import Candidate

class EmbeddingRetriever:
    items: list[dict]
    endpoint: str
    model: str
    items_embeddings_normalized: np.ndarray

    def __init__(self, items: list[dict], endpoint: str, model: str):
        if not items or not endpoint or not model:
            raise ValueError("embedding error: items/endpoint/model is(are) empty")
        self.items = items
        self.endpoint = endpoint
        self.model = model

        items_texts = [" ".join([
            item["title"],
            item["description"], 
            item["summary"], 
            " ".join(item["tags"]), 
            " ".join(item["topics"]), 
            item.get("note") or "",
            ]) for item in items]

        items_embeddings = np.array([self.get_embedding(item_text) for item_text in items_texts])
        norms = np.linalg.norm(items_embeddings, axis=1, keepdims=True)
        items_embeddings_normalized = items_embeddings / norms
        self.items_embeddings_normalized = items_embeddings_normalized

    def get_embedding(self, text: str) -> list[float]:
        body = json.dumps({"model": self.model, "prompt": text}).encode("utf-8")
        url = self.endpoint + "/api/embeddings"

        request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)

        try:
            embedding = data["embedding"]
        except (KeyError, TypeError) as e:
            raise ValueError(f"embedding error: malformed response: {e}") from e
        if not embedding:
            raise ValueError("embedding error: malformed response: empty embedding")

        return embedding

    def search(self, query: str, top_k: int=20) -> list[Candidate]:
        query_embedding = np.array(self.get_embedding(query))
        norm = np.linalg.norm(query_embedding)
        query_embedding_normalized = query_embedding / norm

        scores = self.items_embeddings_normalized @ query_embedding_normalized 
        order_top_k = np.argsort(scores)[::-1][:top_k]
        candidates = [Candidate(source="embedding", item=self.items[i], score=float(scores[i])) for i in order_top_k if scores[i] > 0]

        return candidates

    def get_corpus_size(self):
        return len(self.items)

