import jieba
import logging
import numpy as np
from rank_bm25 import BM25Okapi
from gateway.retrieval_pipeline.types import Candidate

class BM25Retriever:
    index: BM25Okapi
    items: list[dict]

    def __init__(self, items: list[dict]):
        jieba.setLogLevel(logging.WARNING)

        if not items:
            raise ValueError("bm25 error: 'items' is empty")
        self.items = items

        items_texts = [" ".join([
            item["title"],
            item["description"], 
            item["summary"], 
            " ".join(item["tags"]), 
            " ".join(item["topics"]), 
            item.get("note") or "",
            ]) for item in items]

        tokenized_items = [self.tokenize(item_text) for item_text in items_texts]
        self.index = BM25Okapi(tokenized_items)


    def tokenize(self, text: str) -> list[str]:
        tokens = [t for t in jieba.cut(text) if t.strip()]
        return tokens

    def search(self, query: str, top_k: int=20) -> list[Candidate]:
        tokenized_query = self.tokenize(query)
        scores = self.index.get_scores(tokenized_query)
        order_top_k = np.argsort(scores)[::-1][:top_k]
        candidates = [Candidate(source="bm25", item=self.items[i], score=float(scores[i])) for i in order_top_k if scores[i] > 0]

        return candidates

    def get_corpus_size(self):
        return len(self.items)

