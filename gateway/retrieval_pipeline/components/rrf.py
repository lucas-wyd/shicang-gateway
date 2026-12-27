from gateway.retrieval_pipeline.types import Candidate

def fuse(rankings: list[list[Candidate]]) -> list[Candidate]:
    scores = {}
    items_by_id = {}

    for ranking in rankings:
        for rank, candidate in enumerate(ranking, start=1):
            item_id = candidate.item["id"]
            scores[item_id] = scores.get(item_id, 0) + 1 / (60 + rank)
            items_by_id[item_id] = candidate.item

    sorted_items_ids = sorted(scores, key=scores.get, reverse=True)
    candidates = [Candidate(source="rrf", item=items_by_id[item_id], score=scores[item_id]) for item_id in sorted_items_ids]

    return candidates